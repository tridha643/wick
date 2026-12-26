# can a plain jump cross a gap of n cells? tries every take-off pixel and the latest coyote frame
from klib import *
from multiprocessing import Pool
def tryit(a):
    n,late,haste=a
    g=G(boot=150); g.goto(4,60,176); g.clear(); g.w('waves',0); g.w('ambush',0); g.w('exit_left',255)
    for x in range(16):
        for y in range(1,12): g.w('cells',0,y*16+x)
        for y in(12,13): g.w('cells',0x80 if x<5 or x>=5+n else 0,y*16+x)
    g.w('px',4); g.w('py',176); g.w('masks',4); g.w('inv',250); g.step(3); g.hold('right'); c=0; ok=False
    if haste: pass
    for f in range(150):
        if haste: g.w('haste',60)
        g.w('inv',250); g.step(1)
        x=g.r('px'); gr=g.r('ground'); 
        if not gr and x>60 and c>=0: c+=1
        if (late<0 and x>=76+late and c>=0) or (late>=0 and c>late): g.hold('right','a'); c=-1
        if x>=(5+n)*16-11 and gr and g.r('py')==176: ok=True; break
        if g.r('py')>186: break
    return ok
if __name__=='__main__':
    jobs=[(n,l,h) for h in(0,1) for n in(3,4,5) for l in(-6,-4,-2,-1,0,1,2,3,4,5,6)]
    with Pool(6) as p: R=p.map(tryit,jobs)
    for h in(0,1):
        for n in(3,4,5): print('fast' if h else 'run',n,'cells',[(l,r) for (a,l,b),r in zip(jobs,R) if a==n and b==h and r])
