"""WORK=$PWD OUT=/tmp python work/weapons/ember_boss.py EMBER BOSS.
Use the boss players' jumps, rolls and sword. Hold the attack into shots as glow allows.
"""
from pathlib import Path
import sys

ember, boss = int(sys.argv[1]), sys.argv[2]
early = boss in ('worm','bell','drain')
work = Path(__file__).resolve().parents[1]
for folder in (work/'engine/tools',work/'rooms',work.parent/'tools',work/'bosses-early/tests',work/('bosses-early/tests' if early else 'bosses-late/t')):
    sys.path.insert(0,str(folder))
import bossroom
from klib import G, WEAPON, SYM, BANK

node_of = bossroom.node_of
def armed(g,kind):
    g.clear()
    g.step(12)
    g.put(0,WEAPON,g.r('px'),g.r('py'),ember)
    g.q.append((0xDD02,1))
    g.step(9)
    g.press('up',n=2)
    g.step(4)
    assert g.r('ember')==ember
    return node_of(g,kind)
bossroom.node_of = armed
path = folder/'bossproofs.py'
sys.argv = [str(path),boss,'nothing']
scope = {'__name__':'ember_test'}
exec(compile(path.read_text(),str(path),'exec'),scope)
H = scope['H']
frame = H.frame
shots = []
hits = []
def firing(self):
    g = self.g
    if not self.t:
        def hit(_):
            if g.c('blow') & 127 == 3:
                hits.append(g.logic)
        g.p.hook_register(BANK['fire'],SYM['fire'],lambda _:shots.append(g.logic),None)
        g.p.hook_register(BANK['tell_boss'],SYM['tell_boss'],hit,None)
    frame(self)
    # Extend a slash when he can afford the follow-up. Leave the directions to the player.
    if boss=='snuffer' and len(hits)>=5:return
    if boss=='drain' and not hits and g.r('boss_state')==7:
        G.hold(g,'a','up','b')
        return
    if 'a' in g.held:
        self.follow = 12 if not g.r('gun_wait') and g.r('glow') else 0
    elif getattr(self,'follow',0) and 'down' not in g.held:
        self.follow -= 1
        G.hold(g,'b',*('a' if k=='b' else k for k in g.held))
H.frame = firing
for flip,x in [(0,scope['SIDES'][0]),(1,scope['SIDES'][1])]:
    shots.clear()
    hits.clear()
    g,L,h,lost,i = scope['fight' if early else 'fight_on'](flip,x,15000)
    won = g.c('boss_phase')==3 and g.hp()==0 and g.c('masks')>0
    print(boss,ember,flip,x,'won' if won else 'lost',i,'frames',len(shots),'volleys',len(hits),'contacts','hp',g.hp(),'peak lines',max(L.late if early else g.lines),flush=True)
    g.p.stop(save=False)
    if won and shots and hits:break
else:raise AssertionError((boss,ember))
