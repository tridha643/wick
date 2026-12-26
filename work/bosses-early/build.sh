#!/bin/sh
# build.sh PROJECT: copies the project's sources to $WORK, puts these bosses in, builds and checks the banks. Never touches PROJECT.
set -e
export PATH="$HOME/.blood/bin:$PATH" WORK="${WORK:-$HOME/.cache/wick/bosswork}"
PY="${PY:-$HOME/.wick-py/bin/python}"
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$WORK"
[ -z "$1" ] || cp "$1"/*.blood "$WORK/"
"$PY" "$HERE/src/join.py"
cd "$WORK"
blood check
blood run
"$PY" "$HERE/../engine/tools/banks.py" "$WORK"
