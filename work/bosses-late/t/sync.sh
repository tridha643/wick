#!/bin/sh
# Fresh copies of everyone's files from the repo into $WORK. The late bosses' file is joined from parts/ by b.sh.
. "$(dirname "$0")/env.sh"
for f in "$REPO"/*.blood; do [ "$(basename "$f")" = knight_bosses_late.blood ] || cp "$f" "$WORK/"; done
cp -R "$REPO/emulator" "$REPO/tools" "$REPO/art" "$WORK/" 2>/dev/null; true
