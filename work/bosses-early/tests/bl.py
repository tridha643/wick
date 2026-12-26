"""Boss test helpers. ROM defaults to the scratch build."""
import os; WORK=os.environ.get('WORK','/tmp/bosswork'); os.environ.setdefault('ROM',WORK+'/build/wick-knight')
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from klib import *
import poolview
ROOM=dict(worm='thorn bed',bell='the bell chamber',drain='the last drain')
START=dict(worm=(70,128),bell=(60,144),drain=(60,144))
DIRS=('left','right')
class B(G):
    def __init__(s,boss,flip=0,x=None,god=False,**k):
        super().__init__(boot=150,**k); s.god=god
        if flip: s.w('flip_next',1); s.step(1)
        s.boss=boss; s.num=poolview.number(ROOM[boss]); s.flip=flip
        s.goto(s.num); hx,hy=START[boss]; sx=hx
        s.w('px',240-hx if flip else hx); s.w('py',hy); s.w('vy',0); s.w('masks',5); s.step(3)
        for _ in range(90):
            if s.p.memory[SYM['boss_phase']]==2: break
            s.step(1)
        assert s.p.memory[SYM['boss_phase']]==2,'the fight never started'
        if x is not None: s.w('px',240-x if flip else x); s.w('py',hy); s.step(1)
    def tick(s,n=1,shot=0):
        for _ in range(n):
            if s.god: s.w('masks',4)
            s.step(1)
            if shot and s.t%shot==0: s.shot()
    def hp(s): return s.r('boss_hp')|s.r('boss_hp',1)<<8
    def st(s): return s.r('boss_state')
    def c(s,n,o=0): return s.p.memory[SYM[n]+o]
