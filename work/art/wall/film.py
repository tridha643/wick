"""Films the wall moves on a real ROM. WORK="$(git rev-parse --show-toplevel)" python film.py OUT.npz
Each move is saved as its screens, one a frame, with `<move>_at`: where his feet are on the screen, and `<move>_is`: the animation."""
import os,sys,re; sys.path.insert(0,os.environ['WORK']+'/work/engine/tools')
import ledge; from klib import *
import numpy as np
AN=re.findall(r'Animation \{ name: "(\w+)"',open(os.environ['WORK']+'/knight_hero.blood').read())
R,RA,L,LA,N=('right',),('right','a'),('left',),('left','a'),()
# each move: a real room by its number, or bare rock by its rows (`ledge.bench`), which is felt but not seen; his place; the gifts he has; the buttons
MOVES=dict(slide=(62,168,30,0,[(R,54),(RA,14),(L,8),(R,40)]),climb=(28,186,88,2,[(R,24),(LA,14),(L,8),(RA,14),(R,14),(N,16)]),up=(10,100,144,0,[(R,38),(RA,14),(R,40)]))
def room(rows,x,y,gifts=0):
    if isinstance(rows,int): g=G(boot=150); g.goto(rows,x,y,exits=(255,)*4)
    else: g=ledge.bench(rows)
    g.clear(); g.w('waves',0); g.w('ambush',0); g.w('stagger',0); g.w('push',0); g.w('abilities',gifts); g.w('masks',4); g.w('px',x); g.w('py',y); g.w('vy',0); g.step(2); return g
def film(rows,x,y,gifts,keys):
    g=room(rows,x,y,gifts); shots,at,name=[],[],[]
    for hold,n in keys:
        g.hold(*hold)
        for _ in range(n): g.w('inv',0); g.step(1); shots.append(np.asarray(g.p.screen.image.convert('RGB')).copy()); at.append((g.r('px')-g.r('cam_x')+8,g.r('py')-g.r('cam_y')+16)); name.append(AN[g.r('anim_now')])
    return np.array(shots),np.array(at),np.array(name)
if __name__=='__main__':
    out={}
    for m,k in MOVES.items(): out[m],out[m+'_at'],out[m+'_is']=film(*k)
    np.savez_compressed(sys.argv[1],**out)
