from tempfile import gettempdir
from bl import *
g=G(boot=150); enter(g,'drain',0); g.w('px',120); g.w('py',112); g.w('masks',5); g.step(90); print('phase',g.r('boss_phase'),g.r('boss')); g.shot(); m=g.p.memory; print(g.info(),g.r('cam_y'));
print('\n'.join(' '.join('%02x'%m[SYM['cells']+r*16+c] for c in range(16)) for r in range(11)))
g.w('px',120); g.w('py',128); g.step(30); g.shot(); g.w('px',70); g.w('py',120); g.step(40); g.shot(); print(g.info()); g.sheet(f'{gettempdir()}/arena.png',3,2)
