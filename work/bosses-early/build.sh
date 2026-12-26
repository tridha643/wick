#!/bin/sh
# build.sh PROJECT: copies the project's sources to $WORK, puts these bosses in, builds and checks the banks. Never touches PROJECT.
set -e
export PATH="$HOME/.blood/bin:$PATH" WORK="${WORK:-/tmp/bosswork}"
PY="${PY:-$HOME/.wick-py/bin/python}"
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$WORK"
[ -z "$1" ] || cp "$1"/*.blood "$WORK/"
"$PY" "$HERE/src/join.py"
cd "$WORK" && blood check 2>&1 | head -40 && blood run 2>&1 | tail -5
"$PY" "$HERE/tests/banks.py" "$WORK" | tail -12
