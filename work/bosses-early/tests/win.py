from bossproofs import *
from multiprocessing import Pool
def run(a):
    flip,x,seed=a; g=B(b,flip,x=x); g.step(seed); L=Log(g); h=H(g)
    if os.environ.get('HITS'):
        for n in('boss_hp','boss_most'): [g.w(n,int(os.environ['HITS'])*g.r('run_hits')>>8*k,k) for k in(0,1)]   # try another health without building
    hurts=0; last=g.c('masks'); hp=g.hp(); log={}
    for i in range(9000):
        h.frame(); g.step(1); m=g.c('masks'); hurts+=m<last; last=m
        n=g.hp()
        if n<hp: log[g.c('boss_state')]=log.get(g.c('boss_state'),0)+hp-n
        hp=n
        if g.c('boss_phase')!=2: break
    assert g.c('boss_phase')==3 and g.hp()==0 and last>0,(a,i,g.hp(),last)
    return a,'%.0f s'%(i/60),'hurts',hurts,'left',g.hp(),'damage by state',log,'px',g.c('px'),'range',g.c('rig_min'),g.c('rig_max')
if __name__=='__main__':
    with Pool(int(os.environ.get('JOBS','3'))) as p:
        for r in (rows:=p.map(run,[(f,x,s) for f in(0,1) for x in SIDES for s in(0,7,19)])): print(*r) if not os.environ.get('HITS') else 0
    print(b,os.environ.get('HITS','as built'),'seconds',sorted(int(r[1].split()[0]) for r in rows),'hurts',[r[3] for r in rows])
