#!/bin/bash
# Proves the art: compiles and tests the Blood files, writes the compiled bytes to ../build, compares every picture with its drawing.
# With "rebuild" first, it also writes every knight_*.blood again from the drawings; `git diff` should then be empty.
cd "$(dirname "$0")"; export PY=${PY:-python3} BLOOD=${BLOOD:-$HOME/.blood/bin/blood}; fail=0
all() { local pids=(); for f in "$@"; do ( o=$($PY $f.py 2>&1); r=$?; echo "$f: $([ $r = 0 ] && echo ok || echo FAILED) | $(echo "$o" | tail -1 | cut -c1-200)"; exit $r ) & pids+=($!); done; for p in "${pids[@]}"; do wait $p || fail=1; done; }
if [ "$1" = rebuild ]; then all export export_hero export_bugs export_boss; all export_arms export_toys export_ui export_fx; fi
cd ..; $BLOOD check 2>&1 | tail -1; $BLOOD run >/dev/null || fail=1; $BLOOD test 2>&1 | tail -1; cd draw
all verify_hero verify_arms verify_bugs verify_boss; all verify_toys verify_ui verify_fx
[ $fail = 0 ] && echo ALL GOOD || { echo SOMETHING FAILED; exit 1; }
