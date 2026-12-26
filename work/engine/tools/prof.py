from klib import *
import sys
# how many scanlines each part of the busiest frame takes. usage: prof.py [labels...]
L=sys.argv[1:] or ['after_vblank','player','shots_update','actors_update','waves_update','beads_update','camera','status','draw_sprites','wait_frame']
g=G(boot=150); g.goto(96,100,176); g.clear(); g.w('masks',4); g.w('waves',0); g.w('ambush',0); g.step(2)
cur=[]; rows=[]
def hit(n):
    ly=g.p.memory[0xFF44]; 
    if n=='vblank': cur.clear()
    cur.append((n,(ly-144)%154))
    if n=='wait_frame': rows.append(list(cur)); cur.clear()
for n in ['vblank']+L:
    b=BANK[n]
    if n=='after_vblank': g.p.hook_deregister(0,SYM[n]); g.p.hook_register(0,SYM[n],lambda c:(hit('after_vblank'),g.flush()),None)
    else: g.p.hook_register(b,SYM[n],lambda c,n=n: hit(n),None)
for rnd in range(4):
    for i,(k,x) in enumerate([(CRAWLER,70),(CRAWLER,120),(FLY,80),(NEEDLEFLY,130),(BRUTE,140),(CRAWLER,60)]): g.put(i,k,x,176 if k in(CRAWLER,BRUTE) else 140,30,1,rest=1)
    g.w('masks',4); g.w('inv',100); g.w('glow',9); g.w('px',100); g.w('py',176)
    for i in range(8):
        for j,v in enumerate((1,100+i*3,150,1,1)): g.w('beads',v,i*8+j)
    for i in range(4):
        for j,v in enumerate((40,110,100+i*8,0,0)): g.w('shots',v,i*8+j)
    for f in range(40):
        if f%13==0: g.hold('b','right')
        if f%13==5: g.hold('right')
        g.step(1)
rows.sort(key=lambda r:-r[-1][1])
for r in rows[:3]+rows[len(rows)//2:len(rows)//2+1]:
    print(' '.join(f'{r[i][0]}={r[i+1][1]-r[i][1]}' for i in range(len(r)-1)),'END',r[-1][1])
