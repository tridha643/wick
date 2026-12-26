"""Fights in the real arenas: B('moth'), B('snuffer', flip=1)."""
import os; os.environ.setdefault('ROM','/tmp/late/build/wick-knight')
from klib import *; import poolview, sys
ROOM=dict(moth="the moth's bed",snuffer='his room'); FLOOR_Y=144
class B(G):
    def __init__(s,boss='moth',flip=0,x=100,god=False,**k):
        super().__init__(boot=150,**k); s.god=god; s.boss=boss; s.flip=flip
        if flip: s.w('flip_next',1); s.step(1)
        s.num=poolview.number(ROOM[boss]); s.goto(s.num); s.place(x); s.lines=[]
        s.p.hook_register(0,SYM['wait_frame'],lambda _: s.lines.append((s.p.memory[0xFF44]-144)%154),None)
    def place(s,x,y=FLOOR_Y):
        s.w('px',240-x if s.flip else x); s.w('py',y); s.w('vy',0); s.w('masks',5); s.step(2)
    def c(s,n,o=0): return s.p.memory[SYM[n]+o]
    def hp(s): return s.c('boss_hp')|s.c('boss_hp',1)<<8
    def tick(s,n=1,every=0):
        for _ in range(n):
            if s.god: s.w('masks',5); s.w('inv',9)
            s.step(1)
            if every and s.t%every==0: s.shot()
