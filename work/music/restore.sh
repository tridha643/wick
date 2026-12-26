#!/bin/sh
# Run with an unchanged Wick source tree and a new output path.
set -eu
src=$(cd "$1" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
mkdir "$2"
out=$(cd "$2" && pwd)
for dir in approved/baseline approved areas current; do
 mkdir -p "$out/$dir"
 cd "$out/$dir"
 cp "$here/main.blood" "$here/package.blood" "$src/sm83.blood" "$src/knight_sfx.blood" "$src/knight_sfx_world.blood" .
 case "$dir" in
  approved/baseline) cp "$src/knight_music.blood" . ;;
  approved)
   cp "$here/approved/"*.py "$here/approved/"*.tsv "$here/approved/"*.txt "$here/approved/knight_music.blood" .
   patch -p1 < "$here/approved/knight_sfx.blood.patch"
   patch -p1 < "$here/approved/knight_sfx_world.blood.patch" ;;
  areas|current)
   cp "$here/"*.py .
   mkdir approved
   cp "$out/approved/test.gbc" "$out/approved/test.sym" "$here/approved/knight_music.blood" "$here/package.blood" approved/
   patch -p1 < "$here/knight_sfx_world.blood.patch"
   if [ "$dir" = areas ]; then
    cp "$here/areas/knight_music.blood" .
    patch -p1 < "$here/areas/knight_sfx.blood.patch"
   else
    patch -p1 < "$here/knight_sfx.blood.patch"
    python3 -c 'from songs import *; generate(songs)'
    cmp knight_music.blood "$here/knight_music.blood"
   fi ;;
 esac
 blood run
done
cd "$out/current"
python3 verify.py
cd "$out"
mkdir wav
python3 -c 'import sys,tarfile; tarfile.open(sys.argv[1]).extractall("wav",filter="data")' "$here/approved-wavs.tar.xz"
(cd wav && shasum -a 256 -c "$here/wav.sha256")
