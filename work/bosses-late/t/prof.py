from late import *
boss=sys.argv[1]; low=int(sys.argv[2]); labs=sys.argv[3].split(',')
g=B(boss,god=True); g.tick(100); m=g.p.memory
if low: g.w('boss_low',1); g.tick(120)
seq=[]
def ly(k):
    def f(_): seq.append((k,m[0xFF44]*1.0+0))
    return f
for k in labs: g.p.hook_register(BANK[k],SYM[k],ly(k),None)
import collections; D=collections.defaultdict(list)
for i in range(600):
    seq.clear(); g.hold(*(('right',) if i//50%2 else ('left',))); g.tick(1)
    for (a,x),(b,y) in zip(seq,seq[1:]): D[a+' > '+b].append((y-x)%154)
for k,v in sorted(D.items(),key=lambda q:-sum(q[1])): 
    if sum(v)/600>.3: print('%-44s n/frame %.2f mean %.1f max %d'%(k,len(v)/600,sum(v)/len(v),max(v)))
