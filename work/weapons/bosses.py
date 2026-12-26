"""bosses.py BLADE BOSS: the boss workers' own winning players, with this blade in hand. They were written for the Pin, which hits at once and is
critical after the roll they come in with, so other blades take them longer. From the repo root, WORK=<build>."""
import os,sys
blade,b=int(sys.argv[1]),sys.argv[2]; here=os.path.dirname(os.path.abspath(__file__)); early=b in('worm','bell','drain')
for p in('../engine/tools','../rooms','../../tools','../bosses-early/tests','../bosses-late/t' if not early else '../bosses-early/tests'): sys.path.insert(0,os.path.join(here,p))
import bossroom,klib
from klib import *
step=bossroom.node_of
def armed(g,kind):
    "picks it up on the way in"
    if g.r('blade')!=blade:
        g.clear(); g.step(12); g.put(0,WEAPON,g.r('px'),g.r('py'),blade); g.q.append((0xDD02,1)); g.step(9); g.press('up',n=2); g.step(4)
    assert g.r('blade')==blade; return step(g,kind)
bossroom.node_of=armed
at=os.path.join(here,'../bosses-early/tests' if early else '../bosses-late/t','bossproofs.py')
sys.argv=[at,b,'nothing']
try: exec(compile(open(at).read(),at,'exec'))
except SystemExit: pass
for flip in (0,1):
    for x in SIDES:
        g,L,h,lost,i=(fight(flip,x,15000) if early else fight_on(flip,x,15000))
        won=g.c('boss_phase')==3 and g.hp()==0 and g.c('masks')>0
        print(b,'blade',blade,'flip',flip,'from',x,'won' if won else 'NOT WON','in %.0f s'%(i/60),'hurts',len(lost),'health left',g.hp(),flush=True); assert won
