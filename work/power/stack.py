from proof_power import *
s=Cart()
s.calls=0;s.used={}
def start(_):
    s.base=s.f.SP;s.calls+=1
    for i in range(1,49):s.m[s.base-i]=203
def end(_):
    name=next((n for n,a in SYM.items() if a==s.m[0xdf05]+256*s.m[0xdf06] and n.startswith(('run_','power_'))),'x')
    s.used[name]=max(s.used.get(name,0),max(i for i in range(1,49) if s.m[s.base-i]!=203))
s.p.hook_register(0,SYM['test_enter'],start,None)
s.p.hook_register(0,SYM['test_exit'],end,None)
for i,seq in enumerate(combos):
    setup(s,i)
    s.w("run_met",255)
    s.seq(seq)
print(s.used)
s.reset(temper=6,flare=4,oils=255);s.w('run_met',255)
for i in range(25):
    s.call("kill",1,4)
    s.call("wax",200);s.call('flush');s.call('beads');s.tick()
    s.call('draw')
    s.call('hurt',1)
print(s.used)
