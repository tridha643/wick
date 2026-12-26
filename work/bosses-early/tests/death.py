from tempfile import gettempdir
from bl import *
from importlib import import_module
b=sys.argv[1]; H=getattr(import_module(b+'_hero'),b.capitalize()+'Hero'); step=int(sys.argv[2]) if len(sys.argv)>2 else 8
g=B(b,int(sys.argv[3]) if len(sys.argv)>3 else 0,god=True); h=H(g)
g.tick(200); hp_is(g,2*Q)
for i in range(4000):
    h.frame(); g.tick()
    if g.c('boss_phase')==3: break
print('dead at',i); g.hold()
for i in range(48): g.shot(); g.tick(step)
g.sheet(f'{gettempdir()}/death.png',8,1); print(g.info(),g.c('boss_phase'),[g.a(i,'kind') for i in range(12)])
