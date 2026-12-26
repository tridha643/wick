cd "$(dirname "$0")"
PY=${PY:-python3}
for a in "$@"; do $PY view.py $a; done
