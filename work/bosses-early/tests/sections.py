from bossproofs import *
g=B(b,0,x=30); h=H(g); g.w('masks',5); m=g.p.memory; ev=[]
labs=[b+x for x in('_think','_rig','_cue','_parts','_draw','_draw_all','_send')]+['parts_loop','send_soon','add_back']
for l in labs:
    if l in SYM: g.p.hook_register(BANK[l],SYM[l],lambda _,l=l:ev.append((l,m[0xFF44])),None)
from collections import defaultdict; tot=defaultdict(list)
for i in range(2500):
    h.frame(); g.w('masks',5); ev.clear(); g.step(1); s=g.c('boss_state')
    d=dict(); 
    for l,y in ev: d.setdefault(l,y)
    if b+'_think' in d and 'parts_loop' in d:
        f=lambda a,c:(d[c]-d[a])%154 if a in d and c in d else -1
        tot[s].append((f(b+'_think',b+'_parts'),f(b+'_parts',b+'_draw'),f(b+'_draw','parts_loop'),sum(l==b+'_send' for l,_ in ev)))
for s,v in tot.items(): print('state',s,'n',len(v),'rig mean %.1f max %d'%(sum(a[0] for a in v)/len(v),max(a[0] for a in v)),'boxes %.1f %d'%(sum(a[1] for a in v)/len(v),max(a[1] for a in v)),'draw %.1f %d'%(sum(a[2] for a in v)/len(v),max(a[2] for a in v)))
