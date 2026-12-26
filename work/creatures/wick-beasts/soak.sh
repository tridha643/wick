cd $(dirname $0); PY=$(cat ../wick-run/py.path); for i in 0 1 2 3 4; do $PY soak.py $i 5 "$@" > soak$i.txt 2>&1 & done; wait; cat soak?.txt > soak.txt
grep -c : soak.txt; grep IDLE soak.txt | sed 's|. slow.*||;s|:.*IDLE|: IDLE|' ; grep LOST soak.txt | sed 's/|.*//' ; grep Trace -A8 soak.txt | head -20
python3 - <<'P'
import re,collections
w=collections.defaultdict(list)
for l in open('soak.txt'):
    if '| slow' not in l: continue
    n,rest=l.split(':',1)
    for k,v in re.findall(r"'(\w+)': (\([^)]*\)?.*?\), \d\))",rest.split('| slow')[1]): w[k].append((n,v))
for k in w: print(k,len(w[k])); [print('    ',a,b) for a,b in w[k][:5]]
P
