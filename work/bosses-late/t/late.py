"""Fights in the real arenas: B('moth'), B('snuffer', flip=1)."""
import os; WORK=os.environ['WORK']; OUT=os.environ['OUT']
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../bosses-early/tests'))
from bossroom import *
FLOOR_Y=144
class B(G):
    def __init__(s,boss='moth',flip=0,x=100,god=False,**k):
        super().__init__(boot=150,**k); s.god=god; s.boss=boss; s.flip=flip
        s.num=enter(s,boss,flip); s.place(x); s.lines=[]
        assert s.c('boss_phase')==2 and s.hp()==scaled_hp(s)>0
        s.p.hook_register(0,SYM['wait_frame'],lambda _: s.lines.append((s.p.memory[0xFF44]-144)%154),None)
    def place(s,x,y=FLOOR_Y):
        s.w('px',240-x if s.flip else x); s.w('py',y); s.w('vy',0); s.step(2)
    def c(s,n,o=0): return s.p.memory[SYM[n]+o]
    def hp(s): return s.c('boss_hp')|s.c('boss_hp',1)<<8
    def tick(s,n=1,every=0):
        for _ in range(n):
            if s.god: s.w('masks',5); s.w('inv',9)
            s.step(1)
            if every and s.t%every==0: s.shot()
