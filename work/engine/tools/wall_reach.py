"""What a wall lets him reach that two plain jumps don't. ./py wall_reach.py
The same presses against rock and against slick rock, which he can't grip. For each: how high he gets, and how far from the
wall he still is at each height on the way down."""
from proofs import *
from multiprocessing import Pool
def one(a):
    slick,wings,gap=a; g=ledge.bench({y:'...............#' for y in range(1,12)},abilities=wings)
    if slick:
        for y in range(1,12): g.w('cells',0x82,y*16+15)
    g.step(1); out={}
    for first in (3,60):
        for second in range(6,64,3):
            for turn in (-1,0,8):
                for n,v in dict(px=227-gap,py=176,vy=0,vfrac=0,hfrac=0,speed=0,dir=0,winged=0,jump_wait=0,grip=0,wall_grace=0,kick_time=0,cut=0,inv=250).items(): g.w(n,v)
                g.hold(); g.step(2); top=176; far={}; kicked=0
                for f in range(130):
                    side='right' if turn<0 and f<second or turn>=0 and f<second+turn else 'left'
                    k=[side]+(['a'] if f<first and f!=second-1 or f>=second else []); g.hold(*k); g.step(1); y=g.r('py'); top=min(top,y); kicked|=g.r('kick_time')>0
                    if f>second and g.r('vy')<128: far[y//8]=max(far.get(y//8,0),227-g.r('px'))
                    if f>4 and g.r('ground'): break
                out[first,second,turn]=(176-top,far,kicked)
    return a,out
if __name__=='__main__':
    with Pool(4) as p: R=dict(p.imap_unordered(one,[(s,w,d) for w in (0,4) for d in (0,6,16,30) for s in (0,1)],1))
    for w in (0,4):
        for d in (0,6,16,30):
            far=[{},{}]; high=[0,0]; kicks=[0,0]
            for s in (0,1):
                for h,o,k in R[s,w,d].values():
                    high[s]=max(high[s],h); kicks[s]+=k
                    for y,x in o.items(): far[s][y]=max(far[s].get(y,0),x)
            print(f'abilities {w}, from {d:2} px off: highest, rock then slick {high}; kicks {kicks} of {len(R[0,w,d])}; farthest out by height',{176-y*8:(far[0].get(y,0),far[1].get(y,0)) for y in sorted(set(far[0])|set(far[1]))})
