"""Films the jumps on a real ROM, for gif.py. WORK="$(git rev-parse --show-toplevel)" [ROM=<path without .gbc>] python film.py OUT.npz [move...]
Each move is saved as its screens, one a frame."""
import os,sys; sys.path.insert(0,os.environ['WORK']+'/work/engine/tools')
from klib import *
import numpy as np
R,L,RA,A,N=('right',),('left',),('right','a'),('a',),()
ROOM=13                                                                           # flat floor, nothing overhead
ROOMS=dict(ledge=10)                                                              # a step two blocks high
MOVES=dict(run_jump=(20,160,0,[R]*34+[RA]*24+[R]*46),double=(20,160,0,[R]*30+[RA]*20+[R]*2+[RA]*22+[R]*60),hop=(20,160,0,[R]*24+[RA]*3+[R]*40),
    stand_double=(130,160,0,[N]*14+[A]*20+[N]*2+[A]*24+[N]*64),drop=(140,64,0,[('left',)]+[N]*110),run_land=(20,160,0,[R]*30+[RA]*8+[R]*46),
    triple=(130,160,4,[N]*14+[A]*20+[N]*2+[A]*20+[N]*2+[A]*24+[N]*70),
    dash=(40,160,1,[N]*10+[R]*3+[N]*3+[R]*2+[N]*32),dash_run=(40,160,1,[N]*10+[R]*3+[N]*3+[R]*32),dash_air=(100,160,1,[N]*8+[A]*17+[R]*3+[N]*3+[R]*30),
    dash_long=(12,160,1,[N]*10+[R]*3+[N]*3+[R]*27+[N]*24),dash_leap=(12,160,1,[N]*10+[R]*3+[N]*3+[R]*12+[RA]*20+[R]*30),
    dash_back=(60,160,1,[N]*10+[R]*3+[N]*3+[R]*12+[L]*2+[N]*2+[L]*30),
    ledge=(100,144,0,[R]*38+[RA]*14+[R]*30))
def film(x,y,wings,keys,room=ROOM):
    g=G(boot=150); g.goto(room,x,y,exits=(255,255,255,255)); g.clear(); g.w('waves',0); g.w('ambush',0); g.w('abilities',wings); g.w('masks',g.r('masks_max')); g.w('inv',0); g.w('vy',0); g.step(12)
    if y<100: g.w('px',x); g.w('py',y); g.w('vy',0); g.w('coyote',0)
    out=[]
    for k in keys: g.hold(*k); g.clear(); g.step(1); out.append(np.asarray(g.p.screen.image.convert('RGB')).copy())
    return np.array(out)
np.savez_compressed(sys.argv[1],**{n:film(*MOVES[n],ROOMS.get(n,ROOM)) for n in sys.argv[2:] or MOVES})
