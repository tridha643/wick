# takes everybody else's newest files, keeps my creatures, and points the two slice toughs at their new moves
S=$(cd "$(dirname "$0")/.." && pwd)
Q=${WICK:?set WICK to the project folder}
cd $S/wick-beasts
for f in $Q/*.blood; do n=$(basename $f); [ $n = knight_beasts.blood ] || cp $f rom/$n; done
python3 - <<'P'
f='rom/knight.blood'; t=open(f).read()
for a,b in (('name: "crawler", hits: 4, wax: 2, think: "think_crawler"','name: "crawler", hits: 4, wax: 2, think: "think_creeper"'),('wax: 6, think: "think_crawler"','wax: 6, think: "think_brute"'),('wax: 4, think: "think_fly"','wax: 4, think: "think_needle_fly"')): t=t.replace(a,b)
import re  # gnat: near either edge of the room its target wrapped round to the far side
a="""    p.load("m_i")
    p.op([0xCB, 0x3F])
    p.add_var("px")
    p.sub(32)
"""
assert t.count(a)==1; t=t.replace(a,"""    p.load("px")
    p.sub(32)
    p.when(.C) { p => p.a(0) }
    p.op([0x47])
    p.load("m_i")
    p.op([0xCB, 0x3F, 0x80])
    p.when(.C) { p => p.a(0xFF) }
""")
open(f,'w').write(t)
P
