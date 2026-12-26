# par.sh script workers args... : runs the parts side by side
PY=$(cat $(dirname $0)/../wick-run/py.path); s=$1; n=$2; shift 2
for i in $(seq 0 $((n-1))); do $PY $s.py $i $n "$@" > out_$s$i.txt 2>&1 & done; wait; cat out_$s?.txt
