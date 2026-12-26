#!/usr/bin/env bash
# Compatible with the Bash 3.2 shipped by macOS.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$root"
venv=backend/.venv
fail() { printf '%s\n' "$1" >&2; exit 1; }

case "$*" in
  ""|--skip-install) ;;
  *) fail "Usage: bash scripts/setup-resq-ai.sh [--skip-install]" ;;
esac

python312() {
  "$1" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))' 2>/dev/null
}

python=""
for candidate in python3.12 python3 python; do
  if command -v "$candidate" >/dev/null && python312 "$candidate"; then
    python="$candidate"
    break
  fi
done
[[ -n "$python" ]] || fail "Install Python 3.12 with venv support and put python3.12 on PATH."
node -e 'const [major, minor] = process.versions.node.split(".").map(Number); process.exit(major > 22 || (major === 22 && minor >= 12) ? 0 : 1)' 2>/dev/null ||
  fail "Install Node.js 22.12 or newer and put node on PATH."
command -v npm >/dev/null || fail "Install npm alongside Node.js and put npm on PATH."

if [[ ! -e "$venv" ]]; then
  "$python" -m venv "$venv" || fail "Could not create $venv. Install the Python 3.12 venv package and retry."
fi
python312 "$venv/bin/python" || fail "Existing $venv needs Python 3.12. Move it aside and run setup again."
if [[ "${1:-}" != --skip-install ]]; then
  "$venv/bin/python" -m pip install -r backend/requirements.txt
  (cd frontend && npm ci)
fi
printf '%s\n' "Run bash scripts/start-resq-ai.sh after installing dependencies."
