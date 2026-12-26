#!/bin/sh
# Run this from a copy of the effects handoff. No writes to the game checkout.
set -eu
SRC=$(cd "${1:?usage: sh run.sh /path/to/wick-source}" && pwd)
cd "$(dirname "$0")"
P=${PYTHON:-python3}
for d in v1 combined; do
  (
    cd "$d"
    for f in main.blood package.blood sm83.blood knight_music.blood knight_sfx.blood knight_sfx_world.blood; do
      cp "$SRC/$f" "$f"
      if [ -s "$f.patch" ]; then patch -s -p1 < "$f.patch"; fi
    done
    if command -v sha256sum >/dev/null; then sha256sum -c sources.sha256; else shasum -a 256 -c sources.sha256; fi
    blood run
  )
done
(cd v1 && "$P" audit.py > inventory.txt)
cp v1/inventory.* .
"$P" mapping.py
(cd combined && "$P" arrange.py > run.log && "$P" check_outputs.py >> run.log)
cp combined/*.wav combined/*trace.tsv combined/solos.tsv combined/run.log .
cp -R combined/old combined/new .
"$P" chart.py
cat run.log
if command -v sha256sum >/dev/null; then sha256sum -c checksums.sha256; else shasum -a 256 -c checksums.sha256; fi
