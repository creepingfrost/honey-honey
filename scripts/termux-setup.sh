#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

command -v python >/dev/null 2>&1 || {
  echo "Python chybí. Nainstalujte jej: pkg install python"
  exit 1
}
python - <<'PY'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("Je vyžadován Python 3.10+.")
PY

command -v docker >/dev/null 2>&1 || {
  echo "Docker CLI chybí. Termux obvykle potřebuje vzdálený Linux Docker host/context."
  exit 2
}

[ -f .env ] || cp .env.example .env
mkdir -p data/audit reports
python -m py_compile honey.py
echo "Setup hotov. Žádné pip balíčky ani placené API nejsou potřeba."
echo "Další krok: python honey.py doctor"
