#!/bin/sh
# Fresh copies of everyone else's files and the shared rig (with my patch for its gaps). Mine stays.
P=$(git rev-parse --show-toplevel); cd /tmp/late
for f in $P/*.blood; do b=$(basename $f); [ $b = knight_bosses_late.blood ] || cp $f .; done
W="$P/work/engine/tools"
for f in klib.py proofs.py yard.py banks.py; do cp $W/$f t/; done
