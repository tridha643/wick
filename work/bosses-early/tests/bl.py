"""Boss test helpers. ROM defaults to the scratch build."""
import os; WORK=os.environ.get('WORK',os.path.expanduser('~/.cache/wick/bosswork')); os.environ.setdefault('ROM',WORK+'/build/wick-knight')
from bossroom import *
START=dict(worm=(70,128),bell=(60,144),drain=(60,144))
DIRS=('left','right')
class B(G):
    def __init__(s,boss,flip=0,x=None,god=False,**k):
        super().__init__(boot=150,**k); s.god=god
        s.boss=boss; s.num=enter(s,boss,flip); s.flip=flip
        hx,hy=START[boss]
        s.w('px',240-hx if flip else hx); s.w('py',hy); s.w('vy',0); s.step(3)
        for _ in range(90):
            if s.p.memory[SYM['boss_phase']]==2: break
            s.step(1)
        assert s.p.memory[SYM['boss_phase']]==2,'the fight never started'
        assert s.c('boss_phase')==2 and s.hp()==scaled_hp(s)>0
        if x is not None: s.w('px',240-x if flip else x); s.w('py',hy); s.step(1)
    def tick(s,n=1,shot=0):
        for _ in range(n):
            if s.god: s.w('masks',4)
            s.step(1)
            if shot and s.t%shot==0: s.shot()
    def hp(s): return s.r('boss_hp')|s.r('boss_hp',1)<<8
    def st(s): return s.r('boss_state')
    def c(s,n,o=0): return s.p.memory[SYM[n]+o]
