from edk import Ed
P=Ed('proofs.py')
P.r("""def one(n):
    import io""","""HOOKS='power_reset power_hit power_kill power_move power_hurt power_wax page_open arm_look arm_start arm_active arm_shot'.split()
def listen(g):
    "every hook call from here on: name, C, B and E"
    log=[]; f=g.p.register_file
    for n in HOOKS: g.p.hook_register(BANK[n],SYM[n],lambda n: log.append((n,f.C,f.B,f.E)),n)
    return log
def calls(log,n,k=3): return [c[1:1+k] for c in log if c[0]==n]
@proof
def other_files_hear_every_blow():
    tick=[0]; g=arena(); g.p.hook_register(BANK['power_tick'],SYM['power_tick'],lambda _: tick.__setitem__(0,tick[0]+1),None); g.step(20); eq(tick[0],20,'one tick a frame')
    log=listen(g); g.put(2,CRAWLER,84,80,20,1); g.step(1); g.press('b',n=2); g.step(12)
    eq(calls(log,'power_hit'),[(2,0,0x20)],'a slash'); eq(calls(log,'arm_start',2),[(0,0)]); assert 3<=len(calls(log,'arm_active'))<=12,len(calls(log,'arm_active'))
    g=arena(); log=listen(g); g.put(0,CRAWLER,84,80,2,1); g.put(1,CRAWLER,120,80,4,1,rest=250); g.a(1,'open',200); g.step(1); g.press('b',n=3); g.step(40)
    eq(calls(log,'power_hit'),[(2,0,0),(4,4,0x10)],'a slash, then the body'); eq(calls(log,'power_kill'),[(0,0,0),(4,4,0x10)],'killed by a slash, then by a body, the last one'); eq(calls(log,'power_move',1),[(2,),(2,)],'both thrown'); g.step(60); assert calls(log,'power_wax',1)==[(1,)]*len(calls(log,'power_wax'))!=[]
    g=arena(); log=listen(g); g.put(0,CRAWLER,88,80,30,1); g.a(0,'state',2); g.a(0,'wait',10); g.step(1); g.press('b',n=3); g.step(16); g.press('b',n=3); g.step(20)
    eq(calls(log,'power_hit',2),[(0,10),(30,7)],'a clash and a finisher'); eq(calls(log,'power_kill',2),[(4,7)]); eq(calls(log,'arm_shot',2),[(8,0)],'its shot')
    g=arena(); log=listen(g); g.w('glow',9); g.put(0,BRUTE,110,80,90,1); g.step(1); g.hold('b'); g.step(40); g.hold(); s=[c for c in calls(log,'power_hit') if c[1]==3]; assert len(s)>1 and s[0][2]==0; assert len(calls(log,'arm_shot'))>=len(s)
    g=arena(); log=listen(g); g.put(0,CRAWLER,90,80,30,1); g.step(1); g.hold('down','a','right'); g.step(3); g.hold('right'); g.step(16); eq(calls(log,'power_move',1),[(0,)],'through it, once'); g.press('left'); g.step(3); g.press('a',n=2); g.step(3); eq(calls(log,'power_move',1),[(0,),(3,),(4,)],'a turn and a jump')
    g=arena(); log=listen(g); g.put(0,CRAWLER,62,80,30,1); g.step(25); eq(calls(log,'power_hurt',1),[(1,)])
    g=arena(); log=listen(g); g.press('start',n=2); g.step(10); eq(calls(log,'page_open',1),[(0,)]); g.press('start',n=2); g.step(4); g.goto(2); assert (0,) in calls(log,'power_reset',1)
@proof
def other_files_may_change_a_blow():
    "a stand-in for the power file: every blow becomes 5 and critical"
    def with_hook(name,code):
        g=arena()
        for i,b in enumerate(code): g.p.memory[0,SYM[name]+i]=b
        return g
    g=with_hook('power_hit',(0x3E,5,0x37,0xC9)); g.put(0,CRAWLER,84,80,40,1); g.put(1,CRAWLER,86,80,6,1); g.step(1); g.press('b',n=2); g.step(12); eq(g.a(0,'hits'),30,'5, doubled'); assert g.a(1,'state')>=5 or not g.a(1,'kind')
    g=with_hook('power_hit',(0x3E,200,0x37,0xC9)); g.put(0,CRAWLER,84,80,250,1); g.step(1); g.press('b',n=2); g.step(2); assert g.a(0,'state')==5 or g.a(0,'hits')==0,'doubling stops at 255'
def one(n):
    import io""")
P.save()
