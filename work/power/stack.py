"""Observe stack depth on real hook calls, including the caller's return address.
Seed only unused stack below SP. Ignore nested returns until the outer far RET.
"""
from collections import Counter
from proofs import SYM
from buttons import cases, game, press, book, fight, ball, WEAPON

depth=Counter()
errors=[]
def probe(g):
    active=[]
    mem=g.p.memory
    def entry(name):
        sp=g.p.register_file.SP
        if name=="move" and g.p.register_file.C==2:
            return  # automatic throw returns in bank zero
        if active:
            return
        if sp-46 < 0xff8c:
            errors.append((name,sp))
            return
        active.append((name,sp))
        for i in range(1,47):
            mem[sp-i]=0xa5
    def done(_):
        if not active or g.p.register_file.SP!=active[0][1]:
            return
        name,sp=active.pop()
        deepest=max(i for i in range(1,47) if mem[sp-i]!=0xa5)
        depth[name]=max(depth[name],deepest+2)
    for name in 'hit kill tick draw shot move wax hurt restrike grade flush actor drop weapon flare change reset cause'.split():
        g.p.hook_register(0,SYM['power_'+name],entry,name)
    ret=SYM['far']+32
    assert list(mem[ret-3:ret+1])==[0xf1,0x33,0x33,0xc9]
    g.p.hook_register(0,ret,done,None)

for row,(name,fx,first,last) in enumerate(cases):
    g=game(**fx)
    probe(g)
    press(g,first+' '+last+' 80')
    assert book(g)&1<<row
    g.p.stop(False)
for crowded in (0,1):
    g=fight(oil=128,flare=4,hp=4,had_life=1,run_peak=9)
    probe(g)
    if crowded:
        for i in range(8):
            g.w('beads',1,i*8)
    press(g,'a 50')
    g.walk(1)
    g.p.stop(False)
# The twelfth kill goes through the extra random draw for a flare.
g=fight(hp=4,run_met=255,run_flare_kills=11,run_flare_due=0)
probe(g)
press(g,'a 60')
assert g.r('run_flare_kills')==0 and g.r('pw_drop_left') and g.r('pw_flare_id')<5
g.p.stop(False)
g=game(actors=[],inv=0)
probe(g)
g.put(0,WEAPON,60,80,1)
g.q.append((0xdd02,1))
g.step(3)
press(g,'s 10')
g.put(1,ball[2],60,80,4)
g.step(5)
g.p.stop(False)
g=game(actors=[(76,80,ball[2],4)])
probe(g)
press(g,'a 16 r10 ra 13 ra 16')
g.p.stop(False)
print(depth)
assert not errors and max(depth.values())<=20,errors
