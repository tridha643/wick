"""dodge.py part parts : every attack against a candle that only stands, only rolls once or only jumps once, at three-frame intervals"""
from lab import *
import itertools
part,parts=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]
AIR=dict(wisp=-34,lit_wisp=-34,diver=-72,dropper=-64,tough_dropper=-64,fly=-40,needle_fly=-40)
WHO='crawler brute fly needle_fly hopper tough_hopper charger tough_charger spitter shield_bearer tough_shield_bearer wisp lit_wisp diver lunger dropper tough_dropper acolyte tough_acolyte gunner ringer'.split()
FAR=dict(charger=(40,70,95),tough_charger=(40,70,95),spitter=(40,60,90),gunner=(40,60,100),ringer=(24,45,75),hopper=(28,45,65),tough_hopper=(28,45,65),diver=(4,30),dropper=(4,30),tough_dropper=(4,30))
def save(g): b=io.BytesIO(); g.p.save_state(b); return b.getvalue()
def load(g,s): g.p.load_state(io.BytesIO(s)); [g.p.button_release(k) for k in ('left','right','up','down','a','b')]; g.held=set(); g.q=[]
SHOTS=[SYM['throws']+i*16 for i in range(8)]
def flying(g): return any(g.p.memory[a] for a in SHOTS)
def trial(g,s,kind,at,way,life):
    "the health lost, and how long it went on"
    load(g,s); keys={None:(),1:('right',),-1:('left',)}[way]; seen2=False; over=0
    for f in range(230):
        if kind and f==at: g.hold(*keys,'a',*(('down',) if kind=='roll' else ()))
        elif kind and f==at+3 and kind=='roll': g.hold()
        elif kind and f==at+16 and kind=='jump': g.hold(*keys)
        elif kind and f==at+34: g.hold()
        g.p.tick(1,False); g.t+=1; st=g.p.memory[0xC400+F['state']]
        if g.p.memory[SYM['masks']]<life: return True,f
        seen2|=st==2 or flying(g)
        if seen2 and st==1: return False,f
        over+=seen2 and st not in(1,2) and not flying(g)
        if over>8: return False,f
    return False,f
def flat(g):
    w,h=g.r('room_w'),g.r('room_h')
    for y in range(1,12):
        for c in range(1,w-1): g.p.memory[0xC700+y*16+c]=0
    for c in range(w): g.p.memory[0xC700+12*16+c]=0x80
def start(n,d,side):
    g=lab(4,110,176); g.w('waves',0); x=110+d*side; g.clear(); flat(g); g.step(1); g.w('stagger',0); g.put(0,K[n],x,176+AIR.get(n,0),60,int(side>0),rest=0); g.w('masks',4); g.w('inv',0); g.step(1); return g
def spans(ok,step): 
    best=(0,0,0); 
    for k,v in itertools.groupby(enumerate(ok),lambda t:t[1]):
        v=[i for i,_ in v]; 
        if k and len(v)*step>best[0]: best=(len(v)*step,v[0]*step,v[-1]*step)
    return best
for n,side in [(n,s) for n in (only or WHO) for s in(1,-1)][part::parts]:
    for d in FAR.get(n,(18,26,34) if AIR.get(n) is None else (30,55)):
        g=start(n,d,side); shots=0
        for w in range(400):
            g.w('inv',9); g.w('px',110) if w%8==0 else 0; g.step(1)
            if g.a(0,'state')==1: break
        else: raise AssertionError((n,d*side,'never attacked'))
        g.w('inv',0); g.step(1); life=g.r('masks'); 
        for second in (0,1):
            s=save(g); 
            # how long from here to the first frame that can hurt
            warn=int(not second)
            while g.p.memory[0xC400+F['state']]==1 and not flying(g): g.p.tick(1,False); warn+=1
            hurt,when=trial(g,s,None,0,None,life); res=[]; end=min(when if hurt else warn+40,110)
            for kind,way in (('roll',1),('roll',-1),('jump',None),('jump',1),('jump',-1)):
                ok=[not trial(g,s,kind,at,way,life)[0] for at in range(0,end,3)]; res.append((kind+{None:'',1:'>',-1:'<'}[way],)+spans(ok,3))
            print(f"{n} {d*side:4} {'2nd' if second else '1st'} warn {warn} still {'hurt at %d'%when if hurt else 'safe'} | "+' '.join(f'{a}:{b}f({c}-{e})' for a,b,c,e in res if b),flush=True)
            heavy=n.startswith('tough') or n in ('needle_fly','brute','ringer')
            assert warn >= (24 if heavy else 18) and any(r[1] for r in res), (n,d*side,warn,res)
            if second or n not in('tough_charger','tough_shield_bearer','needle_fly'): break
            # past the first with a roll in the middle of its best moment, and on to the second
            rolls=[r for r in res if 'roll' in r[0] and r[1]]
            assert rolls, (n,d*side,'no roll')
            way,_,c,e=max(rolls,key=lambda r:r[1]); at=(c+e)//2; load(g,s); left=False
            for f in range(260):
                if f==at: g.hold('right' if '>' in way else 'left','a','down')
                if f==at+3: g.hold()
                g.p.tick(1,False); st=g.p.memory[0xC400+F['state']]
                if st!=1: left=True
                if left and st==1: break
            else: raise AssertionError((n,d*side,'no second'))
            assert g.p.memory[SYM['masks']]==life, (n,d*side,'hurt on the way')
