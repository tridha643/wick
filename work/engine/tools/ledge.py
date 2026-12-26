"""How a jump feels, in numbers, on the real ROM. ./py ledge.py
First: from how far away, and with how short a press, does a run and a jump get onto a ledge two cells up? Both ways round.
Then the table in MOVEMENT.md: how high, how long and how far each press goes from a run on level floor."""
from klib import *
from multiprocessing import Pool
LAST=4
def bench(rows,left=False,**k):
    "a bare room of 16 cells by 14, with rock (or what a letter says) from `rows`: {row: text}. `left` turns it round"
    g=G(boot=150); g.goto(LAST,40,176); g.clear(); g.w('waves',0); g.w('ambush',0); g.w('run_exits',255); g.w('run_exits',255,1)
    kinds={'#':0x80,'-':1,'^':2,'v':3,'.':0}
    for y in range(1,14):
        row=rows.get(y,'#'*16 if y>=12 else '.'*16); row=row[::-1] if left else row
        for x in range(16): g.w('cells',kinds[row[x]],y*16+x)
    g.w('inv',250); g.w('vy',0)
    for n,v in k.items(): g.w(n,v)
    g.step(2); return g
def side(x,left): return 240-x if left else x
def go(a):
    hold,dist,left=a
    g=bench({10:'........########',11:'........########'},left); g.w('px',side(128-13-dist,left)); g.w('py',176); g.step(4)
    y0=g.r('py'); top=999; way='left' if left else 'right'
    g.hold(way); g.step(1); g.hold(way,'a')
    for f in range(70):
        g.w('inv',250)
        if f==hold: g.hold(way)
        g.step(1); top=min(top,g.r('py'))
        if g.r('py')==144 and g.r('ground'): return hold,dist,left,1,y0-top
    return hold,dist,left,0,y0-top
def arc(a):
    "one press of `hold` frames at a full run, and with `twice` a second one, held, at the top"
    hold,rush,twice=a; g=bench({}); g.w('px',20); g.w('py',176); g.w('haste',200 if rush else 0); g.step(3); g.hold('right'); g.step(24); x=g.r('px'); g.hold('right','a'); top=176; air=0; again=0
    for f in range(140):
        if f==hold or twice and g.r('vy')==0xFC: g.hold('right')
        if twice and not again and air and g.r('vy')<128: g.hold('right','a'); again=1
        g.step(1); top=min(top,g.r('py'))
        if g.r('ground'):
            if air: break
            x=g.r('px')
        else: air+=1
    return hold,rush,twice,176-top,air,g.r('px')-x
def climb(a):
    "whole jumps, each at the top of the one before, against a wall `n` cells high"
    n,wings=a; g=bench({y:'........########' for y in range(12-n,12)},abilities=wings); g.w('px',108); g.w('py',176); g.step(3); g.hold('right','a'); was=1
    for f in range(200):
        falling=g.r('vy')<128 and not g.r('ground')
        g.hold(*(['right'] if falling and was else ['right','a'])); was=not falling; g.step(1)
        if g.r('ground') and g.r('py')==176-n*16: return n,wings,1
    return n,wings,0
def gap(a):
    "a run over a gap `n` cells wide, jumping `late` frames after the edge (or before it), and again `again` frames later"
    n,late,again,rush=a; g=bench({y:'#####'+'.'*n+'#'*(11-n) for y in (12,13)}); g.w('px',20); g.w('py',176); g.w('haste',200 if rush else 0); g.step(3); g.hold('right'); jumped=None
    for f in range(160):
        x=g.r('px'); k=['right']
        if jumped is None and (late<=0 and x>=76+late or late>0 and not g.r('ground')): jumped=f+max(late,1)-1
        if jumped is not None and f>=jumped and not (again and f in (jumped+again-1,)): k.append('a')
        g.w('inv',250); g.hold(*k); g.step(1)
        if g.r('py')>180: return n,rush,late,again,0
        if g.r('ground') and g.r('px')>76+n*16-8: return n,rush,late,again,1
    return n,rush,late,again,0
if __name__=='__main__':
    H=(3,4,5,6,8,12,20); D=(0,8,16,20,22,24,28,32,40)
    with Pool(4) as p:
        R=p.map(go,[(h,d,l) for h in H for d in D for l in (False,True)])
        for h in H:
            q=[r for r in R if r[0]==h]; print('hold',h,'frames',round(h*16.7),'ms rise',max(r[4] for r in q),'px; lands',sum(r[3] for r in q),'of',len(q),'missed',[(r[1],'left' if r[2] else 'right') for r in q if not r[3]])
        for r in p.map(arc,[(h,k,t) for t in (0,1) for h in (1,2,4,6,8,12,60) for k in (0,1)]): print('hold %2d, rush %d, twice %d: %2d px high, %2d frames, %2d px far'%r)
        print('walls climbed (cells, abilities):',[r[:2] for r in p.map(climb,[(n,w) for n in range(2,7) for w in (0,4)]) if r[2]])
        for twice in (0,1):
            for n in range(3,10):
                for rush in (0,1):
                    q=[r for r in p.map(gap,[(n,l,a,rush) for l in (-6,-3,0,2,4,6,8) for a in ((20,28,34,38) if twice else (0,))]) if r[4]]
                    if q: print('gap',n,'rush',rush,'twice',twice,'from',sorted({r[2] for r in q}))
