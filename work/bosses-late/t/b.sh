#!/bin/sh
# Join, check, build, bank check. Stops at the first that fails.
. "$(dirname "$0")/env.sh"; set -e
"$PY" "$T/join.py"; cd "$WORK"
blood check > "$OUT/check.log" 2>&1 || { head -50 "$OUT/check.log"; exit 1; }
rm -f build/wick-knight.gbc; blood run > "$OUT/run.log" 2>&1 || { grep -v "ignoring cache" "$OUT/run.log" | head -30; exit 1; }
"$PY" "$REPO/work/engine/tools/banks.py" "$WORK" | tail -12
