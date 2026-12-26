#!/bin/sh
# six.sh moth|snuffer: six scripted fights, three at a time (eight cores are shared).
. "$(dirname "$0")/env.sh"; cd "$T"
r() { n=$1; shift; "$PY" try.py "$@" > "$OUT/o$n"; }
r 1 $1 0 100 0 3000 & r 2 $1 1 100 0 3000 1 & r 3 $1 0 100 1 10500 & wait
r 4 $1 1 160 2 10500 & r 5 $1 0 160 0 3000 1 & r 6 $1 1 160 0 3000 & wait
for n in 1 2 3 4 5 6; do cat "$OUT/o$n"; done
