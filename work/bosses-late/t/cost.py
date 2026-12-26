"""Machine cycles spent in a boss's think and draw, on its worst frames."""
from late import *
boss=sys.argv[1]; low=int(sys.argv[2]); n=int(sys.argv[3]); walk=len(sys.argv)>4
g=B(boss,god=True); g.tick(100); m=g.p.memory
if low: g.w('boss_low',1); g.tick(120)
a=[0]; T=[]; 
def cyc(): return g.p._cycles() if hasattr(g.p,'_cycles') else None
L={}
def ly(k):
    def f(_): L[k]=(m[0xFF44]-144)%154
    return f
for k in (boss[:4]+'_think',boss[:4]+'_draw','parts_loop'): g.p.hook_register(BANK[k],SYM[k],ly(k),None)
for i in range(n):
    L.clear()
    if walk: g.hold(*(('right',) if i//50%2 else ('left',)))
    g.tick(1)
    if len(L)==3: T.append((L['parts_loop']-L[boss[:4]+'_think'],L[boss[:4]+'_draw']-L[boss[:4]+'_think'],i,g.c('boss_state'),g.c('rig_time')))
T.sort(reverse=True); print('think+draw lines, worst',T[:6],'mean %.1f'%(sum(t[0] for t in T)/len(T)),'frame busiest',max(g.lines[100:]))
