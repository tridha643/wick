#!/bin/sh
# Builds the cartridge that only plays, outside the repo.
set -e
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
mkdir -p /tmp/sound/cart
cp "$root/sm83.blood" "$root/package.blood" "$root/wick_sound.blood" /tmp/sound/cart/
cp "$here/cartridge.txt" /tmp/sound/cart/main.blood
cd /tmp/sound/cart
BLOOD=${BLOOD:-$HOME/.blood/bin/blood}
"$BLOOD" check
"$BLOOD" run
awk '$2=="bank_end"{print "bank bytes", $1-16384} $2=="cost"{c=$1} $2=="ws_song"{s=$1} END{print "work RAM", c-s}' build/sound.sym
