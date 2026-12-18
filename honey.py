#!/usr/bin/env python3
"""Portable Honey Honey controller for Termux, Linux and PowerShell 7."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterable

import detections

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"
MAX_EVENT_FILES = 80
MAX_EVENTS = 5000
MAX_FILE_BYTES = 8 * 1024 * 1024
LOOPBACK_BINDS = {"127.0.0.1", "::1", "localhost"}


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def load_env() -> dict[str, str]:
    values: dict[str, str] = {}
    if not ENV_FILE.exists():
        return values
    for raw in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def ensure_dirs() -> tuple[Path, Path]:
    audit = ROOT / "data" / "audit" / "events.jsonl"
    reports = ROOT / "reports"
    audit.parent.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    return audit, reports


def audit(action: str, details: dict[str, Any] | None = None) -> None:
    path, _ = ensure_dirs()
    record = {
        "timestamp": utc_now(),
        "action": action,
        "details": details or {},
        "actor": os.environ.get("USERNAME") or os.environ.get("USER") or "local-user",
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def docker_compose(args: list[str], *, capture: bool = False, timeout: int = 120) -> subprocess.CompletedProcess[str]:
    docker = shutil.which("docker")
    if not docker:
        raise RuntimeError("Docker CLI nebylo nalezeno v PATH.")
    command = [
        docker, "compose", "--project-directory", str(ROOT),
        "-f", str(ROOT / "docker-compose.yml"), *args,
    ]
    return subprocess.run(
        command, cwd=ROOT, text=True, capture_output=capture,
        check=False, timeout=timeout,
    )


def require_loopback() -> None:
    # Docker Compose gives process environment variables precedence over .env.
    # Validate the same effective value to prevent an environment override bypass.
    bind = os.environ.get("HONEYPOT_BIND", load_env().get("HONEYPOT_BIND", "127.0.0.1"))
    if bind not in LOOPBACK_BINDS:
        raise RuntimeError(
            f"Bind '{bind}' odmítnut. Výchozí verze povoluje pouze loopback "
            "(127.0.0.1, ::1 nebo localhost)."
        )


def cmd_init(_: argparse.Namespace) -> int:
    if not ENV_FILE.exists():
        shutil.copyfile(ROOT / ".env.example", ENV_FILE)
    ensure_dirs()
    audit("init")
    print("Lokální konfigurace a adresáře jsou připravené.")
    return 0


def cmd_doctor(_: argparse.Namespace) -> int:
    print(f"Honey Honey doctor | Python {sys.version.split()[0]} | {sys.platform}")
    if sys.version_info < (3, 10):
        print("[FAIL] Je vyžadován Python 3.10+.")
        return 1
    try:
        version = docker_compose(["version"], capture=True, timeout=15)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"[FAIL] Docker Compose: {exc}")
        return 1
    if version.returncode:
        print("[FAIL] Docker Compose plugin není dostupný.")
        if version.stderr:
            print(version.stderr.strip())
        return 1
    print("[OK] " + (version.stdout or version.stderr).strip())
    try:
        daemon = subprocess.run(
            [shutil.which("docker") or "docker", "info"],
            text=True, capture_output=True, check=False, timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"[FAIL] Docker daemon: {exc}")
        return 1
    if daemon.returncode:
        print("[FAIL] Docker daemon není dostupný. Zkontrolujte Docker Desktop, context nebo DOCKER_HOST.")
        return 1
    print("[OK] Docker daemon je dostupný.")
    try:
        require_loopback()
    except RuntimeError as exc:
        print(f"[FAIL] Bezpečnostní konfigurace: {exc}")
        return 1
    print("[OK] Bind je omezen na loopback.")
    audit("doctor", {"result": "ok"})
    return 0


def cmd_up(_: argparse.Namespace) -> int:
    require_loopback()
    validation = docker_compose(["config", "--quiet"], capture=True, timeout=30)
    if validation.returncode:
        message = (validation.stderr or validation.stdout).strip()
        print("Compose config není validní: " + message, file=sys.stderr)
        audit("up_rejected", {"reason": "compose_config_invalid"})
        return validation.returncode
    result = docker_compose(["up", "-d", "--remove-orphans"])
    audit("up", {"exit_code": result.returncode})
    return result.returncode


def cmd_down(_: argparse.Namespace) -> int:
    result = docker_compose(["down"])
    audit("down", {"exit_code": result.returncode})
    return result.returncode


def cmd_status(_: argparse.Namespace) -> int:
    result = docker_compose(["ps"], capture=True)
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    audit("status", {"exit_code": result.returncode})
    return result.returncode


def cmd_logs(args: argparse.Namespace) -> int:
    result = docker_compose(
        ["logs", *(["--follow"] if args.follow else []), "cowrie"],
        timeout=24 * 60 * 60 if args.follow else 120,
    )
    audit("logs", {"follow": args.follow, "exit_code": result.returncode})
    return result.returncode


def parse_json_lines(content: str) -> list[dict[str, Any]]:
    parsed: list[dict[str, Any]] = []
    for line in content.splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict):
            parsed.append(item)
    return parsed


def read_cowrie_events() -> tuple[list[dict[str, Any]], str | None]:
    # The official Cowrie runtime image is distroless (no /bin/sh, find or cat).
    # docker cp reads the persistent volume through the Docker API instead.
    cache = ROOT / "data" / "cowrie-logs"
    cache.mkdir(parents=True, exist_ok=True)
    docker = shutil.which("docker")
    if not docker:
        return [], "Docker CLI nebylo nalezeno."
    copied = subprocess.run(
        [docker, "cp", "honey-honey-cowrie:/cowrie/cowrie-git/var/log/cowrie/.", str(cache)],
        cwd=ROOT, text=True, capture_output=True, check=False, timeout=45,
    )
    if copied.returncode:
        detail = (copied.stderr or copied.stdout).strip()
        return [], "Cowrie logy nejsou dostupné; kontejner neběží nebo ještě nevytvořil logy. " + detail[:400]
    files = sorted(
        p for p in cache.rglob("*")
        if p.is_file() and p.suffix.lower() in {".json", ".jsonl"}
    )[-MAX_EVENT_FILES:]
    events: list[dict[str, Any]] = []
    for path in files:
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
            events.extend(parse_json_lines(path.read_text(encoding="utf-8", errors="replace")))
        except OSError:
            continue
        if len(events) >= MAX_EVENTS:
            break
    return events[-MAX_EVENTS:], None

def ollama_summary(summary: dict[str, Any]) -> str:
    env = load_env()
    host = env.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
    model = env.get("OLLAMA_MODEL", "qwen2.5:7b")
    if not host.startswith(("http://127.0.0.1", "http://localhost", "http://[::1]", "https://")):
        raise RuntimeError("OLLAMA_HOST musí být localhost nebo explicitně zabezpečený HTTPS endpoint.")
    prompt = (
        "Jsi analytik obranné honeypot telemetrie. Shrň pouze poskytnutá metadata. "
        "Neprováděj atribuci osob, neurčuj identitu útočníka a odliš fakta od hypotéz. "
        "Uveď limity dat a praktická obranná doporučení. Vstup JSON:\n"
        + json.dumps(summary, ensure_ascii=False)[:18000]
    )
    request = urllib.request.Request(
        host + "/api/generate",
        data=json.dumps({"model": model, "prompt": prompt, "stream": False}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        payload = json.loads(response.read())
    return str(payload.get("response", ""))


def cmd_analyze(args: argparse.Namespace) -> int:
    try:
        events, warning = read_cowrie_events()
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        events, warning = [], str(exc)
    counts: dict[str, int] = {}
    for event in events:
        event_type = str(event.get("eventid", "unknown"))
        counts[event_type] = counts.get(event_type, 0) + 1
    fields = ("eventid", "src_ip", "username", "protocol", "input", "session")
    summary: dict[str, Any] = {
        "detections": detections.analyze_events(events),
        "generated_at": utc_now(),
        "events_parsed": len(events),
        "event_types": counts,
        "sample_events": [
            {key: event.get(key) for key in fields if key in event}
            for event in events[-30:]
        ],
        "warning": warning,
        "privacy_note": "Source IP and submitted usernames may be personal data; restrict report access.",
    }
    if args.ollama and events:
        try:
            summary["local_llm_summary"] = ollama_summary(summary)
        except (OSError, urllib.error.URLError, TimeoutError, ValueError, RuntimeError) as exc:
            summary["local_llm_error"] = str(exc)
    _, report_dir = ensure_dirs()
    output = report_dir / f"analysis-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    output.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    audit("analyze", {"events": len(events), "ollama": args.ollama, "report": str(output.relative_to(ROOT))})
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"Report: {output}")
    return 0


def cmd_report(_: argparse.Namespace) -> int:
    audit_file, report_dir = ensure_dirs()
    records = parse_json_lines(audit_file.read_text(encoding="utf-8", errors="replace")) if audit_file.exists() else []
    payload = {
        "generated_at": utc_now(),
        "project": "honey-honey",
        "audit_event_count": len(records),
        "events": records[-5000:],
    }
    output = report_dir / f"audit-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    output.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Audit report: {output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Honey Honey — portable honeynet controller")
    sub = parser.add_subparsers(dest="command", required=True)
    commands: Iterable[tuple[str, Any, str]] = (
        ("init", cmd_init, "Inicializace lokálních dat"),
        ("doctor", cmd_doctor, "Kontrola závislostí a bezpečné konfigurace"),
        ("up", cmd_up, "Spuštění Cowrie honeypotu"),
        ("down", cmd_down, "Zastavení honeypotu"),
        ("status", cmd_status, "Stav kontejnerů"),
        ("config", None, "Výpis bezpečných konfiguračních hodnot"),
        ("report", cmd_report, "Export CLI auditu do JSON"),
    )
    for name, function, help_text in commands:
        subparser = sub.add_parser(name, help=help_text)
        if name == "config":
            subparser.set_defaults(func=cmd_config)
        else:
            subparser.set_defaults(func=function)
    logs = sub.add_parser("logs", help="Zobrazení Cowrie logů")
    logs.add_argument("--follow", action="store_true", help="Sledovat průběžně")
    logs.set_defaults(func=cmd_logs)
    analyze = sub.add_parser("analyze", help="Lokální souhrn Cowrie událostí")
    analyze.add_argument("--ollama", action="store_true", help="Použít lokální Ollama LLM")
    analyze.set_defaults(func=cmd_analyze)
    return parser


def cmd_config(_: argparse.Namespace) -> int:
    env = load_env()
    safe = {
        "HONEYPOT_BIND": env.get("HONEYPOT_BIND", "127.0.0.1"),
        "COWRIE_SSH_PORT": env.get("COWRIE_SSH_PORT", "2222"),
        "COWRIE_TELNET_PORT": env.get("COWRIE_TELNET_PORT", "2223"),
        "OLLAMA_MODEL": env.get("OLLAMA_MODEL", "qwen2.5:7b"),
    }
    print(json.dumps(safe, indent=2, ensure_ascii=False))
    audit("config")
    return 0


def main() -> int:
    args = build_parser().parse_args()
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        print("\nPřerušeno.", file=sys.stderr)
        return 130
    except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
