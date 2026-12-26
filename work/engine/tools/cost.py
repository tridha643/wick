# lines spent inside each routine (its children included) on the busiest frames. usage: cost.py label...
from klib import *
import sys
g=G(boot=150); g.goto(96,100,176); g.clear(); g.w('masks',4); g.w('waves',0); g.w('ambush',0); g.step(2)
m=g.p.memory; reg=g.p.register_file; tot={}; frame=[{}]; allf=[]
def now(): return ((m[0xFF44]-144)%154)*114+ (0)
open_=[]
def enter(n):
    sp=reg.SP; open_.append((n,sp,g.p._cycles() if 0 else now()))
def tick(_):
    allf.append(frame[0]); frame[0]={}
for n in sys.argv[1:]:
    def f(c,n=n): frame[0][n]=frame[0].get(n,0)+1
    g.p.hook_register(BANK[n],SYM[n],f,None)
g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],tick,None)
for i,(k,x) in enumerate([(CRAWLER,70),(CRAWLER,120),(FLY,80),(NEEDLEFLY,130),(BRUTE,140),(CRAWLER,60)]): g.put(i,k,x,176 if k in(CRAWLER,BRUTE) else 140,30,1,rest=1)
for f in range(80): g.w('masks',4); g.w('inv',100); g.step(1)
for n in sys.argv[1:]: print(n,'calls a frame: most',max(a.get(n,0) for a in allf),'mean %.1f'%(sum(a.get(n,0) for a in allf)/len(allf)))
