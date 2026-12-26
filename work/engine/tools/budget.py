from klib import *
import poolview
# a boss fight at its busiest without the boss itself: hero swinging, six shots, eight throws, three crawlers
g=G(boot=150); g.goto(len(poolview.names()),100,144); g.step(70); end=[]; th=[]
import collections
L={}
def mark(n): return lambda _: L.setdefault(n,[]).append((g.p.memory[0xFF44]-144)%154)
g.p.hook_register(0,SYM['wait_frame'],mark('end'),None)
for n in('boss_update','throws_update','actors_update','waves_update','husk_think','husk_draw'): g.p.hook_register(BANK[n],SYM[n],mark(n),None)
for r in range(3):
    for i in range(3): g.put(i,CRAWLER,70+i*30,144,30,1,rest=1)
    g.w('masks',4); g.w('inv',100); g.w('glow',9)
    for i in range(8):
        for j,v in enumerate((60,60+i*20,0,40+i*8,0,0,0,1,14,6)): g.w('throws',v,i*16+j)
    for i in range(6):
        for j,v in enumerate((40,90,60+i*8,0,0)): g.w('shots',v,i*8+j)
    for f in range(40):
        if f%13==0: g.hold('b','right')
        if f%13==5: g.hold('right')
        g.step(1)
print({n:max(v) for n,v in L.items()}, 'boss part', max(b-a for a,b in zip(L['boss_update'],L['throws_update'])))
