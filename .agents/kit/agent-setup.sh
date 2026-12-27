#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

command -v python3 >/dev/null 2>&1 || {
  echo "agent-setup.sh: python3 is required" >&2
  exit 2
}

command -v git >/dev/null 2>&1 || {
  echo "agent-setup.sh: git is required" >&2
  exit 2
}

python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 2)' || {
  echo "agent-setup.sh: python3 3.12 or newer is required" >&2
  exit 2
}

exec python3 "$SCRIPT_DIR/agent-setup.py" "$@"
