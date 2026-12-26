#!/bin/bash
# Joins the module, copies what it needs from the project and builds the test cartridge.
set -e
S=$(cd "$(dirname "$0")" && pwd); P=${WICK:?set WICK to the project folder}
export PATH="$HOME/.blood/bin:$PATH"
cd "$S/rom"
[ -f part1.txt ] && cat part[1-8].txt > knight_run.blood || cp "$P/knight_run.blood" .

"$@"
