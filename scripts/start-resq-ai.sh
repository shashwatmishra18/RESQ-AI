#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd -P)"
python="$root/backend/.venv/bin/python"
if [[ ! -x "$python" ]]; then
  echo "Missing backend/.venv. Run bash scripts/setup-resq-ai.sh first." >&2
  exit 1
fi
# Keep the supervisor in the foreground so it receives Ctrl+C directly.
exec "$python" "$root/scripts/run_local.py" "$@"
