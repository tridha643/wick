from bossproofs import *
from multiprocessing import Pool
def run(a):
    flip,x,seed=a; g=B(b,flip,x=x); g.step(seed); L=Log(g); h=H(g); g.w('masks',5); hurts=0; last=5; hp=g.hp(); log={}
    for i in range(9000):
        h.frame(); g.step(1); m=g.c('masks'); hurts+=m<last; last=m
        if m<4: g.w('masks',5); last=5
        n=g.hp()
        if n<hp: log[g.c('boss_state')]=log.get(g.c('boss_state'),0)+hp-n
        hp=n
        if g.c('boss_phase')!=2: break
    return a,'%.0f s'%(i/60),'hurts',hurts,'left',g.hp(),'damage by state',log,'px',g.c('px'),'range',g.c('rig_min'),g.c('rig_max')
if __name__=='__main__':
    with Pool(8) as p:
        for r in p.imap(run,[(f,x,s) for f in(0,1) for x in SIDES for s in(0,7)]): print(*r)
