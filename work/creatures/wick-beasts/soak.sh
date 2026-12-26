set -eu
cd "$(dirname "$0")"
bash par.sh soak 4 "$@" > soak.txt
grep -c ':.*| slow' soak.txt
if grep -E 'LOST|IDLE' soak.txt; then exit 1; fi
python3 - <<'P'
import re,collections
w=collections.defaultdict(list)
for l in open('soak.txt'):
    if '| slow' not in l: continue
    n,rest=l.split(':',1)
    for k,v in re.findall(r"'(\w+)': (\([^)]*\)?.*?\), \d\))",rest.split('| slow')[1]): w[k].append((n,v))
for k in w: print(k,len(w[k])); [print('    ',a,b) for a,b in w[k][:5]]
P
