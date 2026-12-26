# par.sh script workers args... : don't mix stale reports into this run.
set -eu
cd "$(dirname "$0")"
PY=$(cat ../wick-run/py.path)
script=$1
n=$2
shift 2
((n >= 1 && n <= 4))
pids=()
files=()
for ((i=0; i<n; i++)); do
    files+=("out_$script$i.txt")
    "$PY" "$script.py" "$i" "$n" "$@" > "${files[i]}" 2>&1 &
    pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
cat "${files[@]}"
exit "$failed"
