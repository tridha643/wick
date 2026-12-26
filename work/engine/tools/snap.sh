# snap.sh NAME: keeps the working copy as $WORK.snaps/NAME. Refuses to overwrite.
d="${WORK:?}.snaps/$1"; [ -n "$1" ] && [ ! -e "$d" ] || { echo "snap exists or no name"; exit 1; }
mkdir -p "$d" && cp "$WORK"/*.blood "$d/" && chmod -R a-w "$d" && echo "saved $d"
