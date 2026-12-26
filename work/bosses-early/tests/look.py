"""look.py boss FRAMES EVERY OUT.png [flip] [low] [state]: the fight played by its hero, a picture every few frames, from where `state` begins."""
from bl import *
from importlib import import_module
a=sys.argv; b=a[1]; n,every,out=int(a[2]),int(a[3]),a[4]; flip=int(a[5]) if len(a)>5 else 0; low=int(a[6]) if len(a)>6 else 0; want=int(a[7]) if len(a)>7 else None
g=B(b,flip,god=True); h=None
if os.path.exists(os.path.dirname(os.path.abspath(__file__))+f'/{b}_hero.py') and os.environ.get('STILL') is None: h=getattr(import_module(b+'_hero'),b.capitalize()+'Hero')(g); h.plan=None
def go():
    if low: g.w('boss_low',1)
    if h: h.frame()
    g.tick()
if want is not None:
    for _ in range(4000):
        if g.st()==want: break
        go()
for i in range(n):
    if i%every==0: g.shot()
    go()
print('state',g.st(),'hp',g.hp(),g.info()); g.sheet(out,8,1)
