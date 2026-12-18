#!/usr/bin/env python3
"""Spustí lokální Honey Honey UI a otevře jej v prohlížeči."""
from __future__ import annotations
import threading
import time
import webbrowser
from http.server import ThreadingHTTPServer
import server

def main() -> int:
    port = 8765
    try:
        httpd = ThreadingHTTPServer((server.HOST, port), server.Handler)
    except OSError as exc:
        print(f"Nelze spustit lokální server na portu {port}: {exc}")
        return 1
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    url = f"http://{server.HOST}:{port}/"
    print(f"Honey Honey běží na {url}")
    print("Server je dostupný pouze z tohoto počítače. Ukončení: Ctrl+C.")
    time.sleep(0.4)
    webbrowser.open(url)
    try:
        while thread.is_alive():
            thread.join(1)
    except KeyboardInterrupt:
        print("\nUkončuji Honey Honey…")
    finally:
        httpd.shutdown()
        httpd.server_close()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
