#!/usr/bin/env python3
"""Honey Honey portable controller: Termux, Linux and PowerShell 7."""
from __future__ import annotations
import argparse, datetime as dt, json, os, shutil, subprocess, sys, urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"

def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()

def env_values() -> dict[str, str]:
    result = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                result[k.strip()] = v.strip().strip('"').strip("'")
    return result

def config() -> dict[str, Any]:
    try: import yaml
    except ImportError as e: raise RuntimeError("Chybí PyYAML. Spusťte pip install -r requirements.txt.") from e
    with (ROOT / "config/config.yaml").open(encoding="utf-8") as f: return yaml.safe_load(f) or {}

def dirs():
    audit = ROOT / "data/audit/events.jsonl"
    reports = ROOT / "reports"
    audit.parent.mkdir(parents=True, exist_ok=True); reports.mkdir(parents=True, exist_ok=True)
    return audit, reports

def record(action: str, details=None):
    audit, _ = dirs()
    item = {"timestamp": now(), "action": action, "details": details or {},
            "actor": os.environ.get("USERNAME") or os.environ.get("USER") or "local-user"}
    with audit.open("a", encoding="utf-8") as f: f.write(json.dumps(item, ensure_ascii=False) + "\n")

def compose(args: list[str], capture=False) -> int:
    if not shutil.which("docker"): raise RuntimeError("Docker CLI nebylo nalezeno v PATH.")
    cmd = ["docker", "compose", "-f", str(ROOT / "docker-compose.yml"), "--project-directory", str(ROOT), *args]
    print("$ " + " ".join(cmd))
    p = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=capture, check=False)
    if capture:
        if p.stdout: print(p.stdout, end="")
        if p.stderr: print(p.stderr, end="", file=sys.stderr)
    return p.returncode

def doctor(_):
    print("Honey Honey doctor")
    print("Python:", sys.version.split()[0], "|", sys.platform)
    if not shutil.which("docker"): print("[ERROR] Docker CLI nenalezen."); return 1
    v = subprocess.run(["docker","compose","version"], text=True, capture_output=True)
    if v.returncode: print("[ERROR] Docker Compose plugin není dostupný."); return 1
    print("[OK]", (v.stdout or v.stderr).strip())
    d = subprocess.run(["docker","info"], text=True, capture_output=True)
    if d.returncode: print("[ERROR] Docker daemon není dostupný. Zkontrolujte Docker Desktop/context/DOCKER_HOST."); return 1
    print("[OK] Docker daemon dostupný.")
    return 0

def safe_bind():
    bind = env_values().get("HONEYPOT_BIND", "127.0.0.1")
    if bind not in ("127.0.0.1", "::1", "localhost"):
        raise RuntimeError(f"Bind '{bind}' odmítnut: bezpečný režim povoluje pouze loopback.")

def init(_):
    if not ENV_FILE.exists(): shutil.copyfile(ROOT / ".env.example", ENV_FILE)
    dirs(); record("init"); print("Konfigurace a lokální adresáře připraveny."); return 0

def up(_):
    safe_bind(); rc = compose(["up","-d","--remove-orphans"]); record("up", {"exit_code":rc}); return rc

def down(_):
    rc = compose(["down"]); record("down", {"exit_code":rc}); return rc

def status(_):
    rc = compose(["ps"], True); record("status", {"exit_code":rc}); return rc

def logs(args):
    rc = compose(["logs", *(["--follow"] if args.follow else []), "cowrie"], False)
    record("logs", {"follow":args.follow, "exit_code":rc}); return rc

def config_cmd(_):
    cfg = config(); env = env_values()
    print(json.dumps({"config":cfg, "environment":{
        "HONEYPOT_BIND":env.get("HONEYPOT_BIND","127.0.0.1"),
        "COWRIE_SSH_PORT":env.get("COWRIE_SSH_PORT","2222"),
        "COWRIE_TELNET_PORT":env.get("COWRIE_TELNET_PORT","2223"),
        "OLLAMA_MODEL":env.get("OLLAMA_MODEL","qwen2.5:7b")}}, indent=2, ensure_ascii=False))
    record("config"); return 0

def analyze(args):
    find_cmd = ["docker","compose","-f",str(ROOT/"docker-compose.yml"),"exec","-T","cowrie",
                "sh","-lc","find /cowrie/var/log/cowrie -type f"]
    p = subprocess.run(find_cmd, cwd=ROOT, text=True, capture_output=True)
    events=[]; warning=None
    if p.returncode: warning="Cowrie logy zatím nejsou dostupné nebo kontejner neběží."
    else:
        for name in p.stdout.splitlines():
            if not (name.endswith(".json") or name.endswith(".jsonl")): continue
            cat=subprocess.run(["docker","compose","-f",str(ROOT/"docker-compose.yml"),"exec","-T","cowrie","cat",name],
                               cwd=ROOT,text=True,capture_output=True)
            for line in cat.stdout.splitlines():
                try:
                    obj=json.loads(line)
                    if isinstance(obj,dict): events.append(obj)
                except json.JSONDecodeError: pass
    counts={}
    for e in events:
        k=str(e.get("eventid","unknown")); counts[k]=counts.get(k,0)+1
    summary={"generated_at":now(),"events_parsed":len(events),"event_types":counts,
             "sample_events":[{k:e.get(k) for k in ("eventid","src_ip","username","protocol","input","session") if k in e}
                              for e in events[-30:]],"warning":warning}
    if args.ollama and events:
        env=env_values(); host=env.get("OLLAMA_HOST","http://127.0.0.1:11434").rstrip("/")
        model=env.get("OLLAMA_MODEL","qwen2.5:7b")
        prompt=("Jsi analytik honeypot telemetrie. Shrň dodaná metadata, vyhni se atribuci osob, "
                "uveď limity a obranná doporučení. Vstup JSON:\n"+json.dumps(summary,ensure_ascii=False)[:18000])
        req=urllib.request.Request(host+"/api/generate",data=json.dumps(
            {"model":model,"prompt":prompt,"stream":False}).encode(),
            headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=90) as r: summary["local_llm_summary"]=json.loads(r.read()).get("response","")
        except Exception as e: summary["local_llm_error"]=str(e)
    _, report_dir=dirs()
    out=report_dir/f"analysis-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    out.write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    record("analyze",{"events":len(events),"ollama":args.ollama,"report":str(out.relative_to(ROOT))})
    print(json.dumps(summary,indent=2,ensure_ascii=False)); print("Report:",out)
    return 0

def report(_):
    audit, report_dir=dirs(); records=[]
    if audit.exists():
        for line in audit.read_text(encoding="utf-8",errors="replace").splitlines():
            try: records.append(json.loads(line))
            except json.JSONDecodeError: pass
    payload={"generated_at":now(),"project":"honey-honey","audit_event_count":len(records),"events":records[-5000:]}
    out=report_dir/f"audit-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    out.write_text(json.dumps(payload,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Audit report:",out); return 0

def main():
    parser=argparse.ArgumentParser(description="Honey Honey — portable honeynet controller")
    sub=parser.add_subparsers(dest="command",required=True)
    for name,fn,desc in [("doctor",doctor,"Kontrola závislostí"),("init",init,"Inicializace"),
                         ("up",up,"Spuštění"),("down",down,"Zastavení"),("status",status,"Stav"),
                         ("config",config_cmd,"Konfigurace bez tajných údajů"),("report",report,"Export auditu")]:
        q=sub.add_parser(name,help=desc); q.set_defaults(func=fn)
    q=sub.add_parser("logs"); q.add_argument("--follow",action="store_true"); q.set_defaults(func=logs)
    q=sub.add_parser("analyze"); q.add_argument("--ollama",action="store_true"); q.set_defaults(func=analyze)
    args=parser.parse_args()
    try: return args.func(args)
    except KeyboardInterrupt: print("\nPřerušeno.",file=sys.stderr); return 130
    except (RuntimeError,OSError,ValueError) as e: print(f"ERROR: {e}",file=sys.stderr); return 1

if __name__=="__main__": raise SystemExit(main())
