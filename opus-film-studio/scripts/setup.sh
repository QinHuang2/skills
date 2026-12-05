#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if command -v python3 >/dev/null 2>&1; then
  exec python3 "$here/setup_runtime.py" "$@"
fi
exec python "$here/setup_runtime.py" "$@"
