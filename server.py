#!/usr/bin/env python3
"""Loopback-only local API and static UI server for Honey Honey."""
from __future__ import annotations

import argparse
import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
UI_ROOT = ROOT / "ui"
INTEL_FILE = ROOT / "data" / "intel" / "vulnerabilities.json"
NEWS_FILE = ROOT / "data" / "intel" / "cyber-news.json"
HOST = "127.0.0.1"
MAX_JSON_BYTES = 16 * 1024 * 1024


def read_json(path: Path, fallback: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return fallback
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError("Lokální datový soubor překročil bezpečnostní limit.")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Lokální datový soubor nemá objektové schéma.")
    return payload


class Handler(BaseHTTPRequestHandler):
    server_version = "HoneyHoneyLocal/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        # Keep access logs minimal; no query strings or user-supplied payloads.
        sys.stderr.write("[honey-http] " + (fmt % args).split("?")[0] + "\n")

    def send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/api/health":
                self.send_json({"ok": True, "service": "honey-honey-local", "bind": HOST})
                return
            if path == "/api/intel":
                payload = read_json(INTEL_FILE, {"schema_version": 1, "records": [], "record_count": 0})
                self.send_json(payload)
                return
            if path == "/api/news":
                payload = read_json(NEWS_FILE, {"schema_version": 1, "items": [], "item_count": 0})
                self.send_json(payload)
                return
            if path in {"/", "/index.html"}:
                target = UI_ROOT / "index.html"
            else:
                self.send_json({"error": "Not found"}, 404)
                return
            if not target.is_file():
                self.send_json({"error": "UI file not found"}, 404)
                return
            body = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'")
            self.end_headers()
            self.wfile.write(body)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self.send_json({"error": str(exc)}, 500)


def main() -> int:
    parser = argparse.ArgumentParser(description="Honey Honey — lokální UI a read-only API")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Port musí být v rozsahu 1024–65535.")
    try:
        server = ThreadingHTTPServer((HOST, args.port), Handler)
    except OSError as exc:
        print(f"ERROR: Nelze spustit lokální server: {exc}", file=sys.stderr)
        return 1
    print(f"Honey Honey UI: http://{HOST}:{args.port}/")
    print("API: /api/health · /api/intel · /api/news")
    print("Server naslouchá pouze na loopback; není dostupný z LAN ani internetu.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nUkončuji lokální server.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
