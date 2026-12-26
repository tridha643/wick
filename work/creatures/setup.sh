#!/bin/bash
# Usage: WICK=<project folder> bash setup.sh <python with pyboy and pillow>. Builds both test ROMs beside this file.
set -e
: ${WICK:?set WICK to the project folder}; export WICK; H=$(cd "$(dirname "$0")" && pwd)
echo "${1:?give the python that has pyboy}" > $H/wick-run/py.path
mkdir -p $H/wick-beasts/rom $H/wick-run/keep; cp $H/knight_beasts.blood $H/wick-beasts/rom/
cp $H/wick-run/rom/main.blood $H/wick-run/keep/; for f in $WICK/*.blood; do cp $f $H/wick-run/rom/; done; cp $H/wick-run/keep/main.blood $H/wick-run/rom/
bash $H/wick-run/build.sh blood run | tail -1
bash $H/wick-beasts/sync.sh; bash $H/wick-beasts/build.sh
