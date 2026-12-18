#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v python >/dev/null 2>&1 || { echo "Python chybí: pkg install python"; exit 1; }
python - <<'PY'
import sys
if sys.version_info < (3, 10): raise SystemExit("Je vyžadován Python 3.10+.")
PY
command -v docker >/dev/null 2>&1 || {
  echo "Docker CLI chybí. Termux zpravidla potřebuje vzdálený Linux Docker host/context."
  exit 2
}
[ -f .env ] || cp .env.example .env
mkdir -p data/audit reports
python -m pip install -r requirements.txt
echo "Setup hotov. Spusťte: python honey.py doctor"
