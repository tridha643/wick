"""Damage a second to one creature and to four, for every blade: ./py group4.py [id ...]"""
from arms import *
from multiprocessing import Pool
def rate(i,d,at,k=BRUTE):
 g=equip(i,d);s=1-2*d;px=120 if d else 72;xs=[px+a*s for a in at];lost=[0]
 for j,x in enumerate(xs):g.put(j,k,x,80,240,1-d)
 def count(_):
  for j in range(len(xs)):
   a=0xC400+16*j+F['hits'];lost[0]+=240-g.p.memory[a];g.p.memory[a]=240
 g.w('px',px);g.step(2);g.p.hook_register(BANK['camera'],SYM['camera'],count,None)
 for f in range(600):
  for n,v in [('px',px),('push',0),('inv',100),('glow',9)]:g.w(n,v)
  for j,x in enumerate(xs):
   for n,v in [('x',x),('state',0),('dir',1-d),('rest',200),('knock',0)]:g.a(j,n,v)
  g.hold('a') if not f%2 else g.hold();g.step()
 return lost[0]/Q/10
def row(i):return i,[rate(i,d,at) for at in ((24,),(16,28,42,58),(16,34,52,70)) for d in (0,1)]
if __name__=='__main__':
 with Pool(2) as p:
  for r in p.imap(row,[int(x) for x in sys.argv[1:]] or range(8)):print(*r,flush=True)
