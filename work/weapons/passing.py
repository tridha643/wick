"""The Pin, Scissors and Fishhook out of a dash. Run with WORK and PYTHONPATH=work/engine/tools."""
from arms_proofs import *

MOVES = {0:200, 3:201, 4:202}
HITS = {0:10, 3:12, 4:8}  # quarters, including the backstab
FIELDS = 'px py vy ground dash_time dash_long cut cut_next arm_arc cut_id heavy roll_time hit_on masks stop'.split()

def ready(i,d,air=False,terrain='',boss=False):
    g=equip(i,d); x=180 if d else 60
    g.goto(YARD if boss else GREAT_HALL,x,144 if boss else 176)
    g.clear()
    for k,v in dict(layout=1,dir=d,face=d,abilities=1,waves=0,inv=0,masks=4).items(): g.w(k,v)
    if terrain:
        for y in range(1,14):
            for c in range(16):
                solid = y>=12 if c<6 else y>=9 if terrain=='wall' else False
                g.w('cells',128 if solid else 0,y*16+(15-c if d else c))
    g.step(4)
    if air: g.hold('b'); g.step(14); g.hold(); g.step()
    return g

def play(g,d,press=2,held=2,n=38,extra=lambda f:(),each=None):
    side='left' if d else 'right'; log=[]; start=g.logic
    for f in range(-4,n):
        keys=[side] if f in (-4,-3) or 0<=f<held else []
        if f==press: keys.append('a')
        g.hold(*keys,*extra(f)); g.step()
        log.append({k:g.r(k) for k in FIELDS})
        if each: each(g,f)
    assert g.logic-start==n+4,(g.logic-start,n+4)
    return log

def travel():
    for i,d in itertools.product(MOVES,(0,1)):
        for air,terrain,held in [(0,'',2),(0,'',13),(0,'',28),(1,'',2),(0,'wall',30),(0,'ledge',30)]:
            g=ready(i,d,air,terrain); saved=io.BytesIO(); g.p.save_state(saved)
            plain=play(g,d,None,held); path=lambda log:[tuple(r[k] for k in FIELDS[:6]) for r in log]
            assert any(r['dash_time'] for r in plain)
            if terrain=='wall': assert abs(plain[-1]['px']-plain[0]['px'])<42
            if terrain=='ledge': assert any(not r['ground'] for r in plain)
            end=max(j for j,r in enumerate(plain) if r['dash_time'])-4
            for f in range(1,end+1):
                saved.seek(0); g.p.load_state(saved); g.held=set()
                log=play(g,d,f,held)
                assert path(log)==path(plain),(i,d,air,terrain,held,f)
                hits=[r for r in log if r['cut']]
                assert hits and all(r['arm_arc']==MOVES[i] and not r['heavy'] for r in hits),(i,d,air,terrain,held,f,hits[:1])
                assert all(r['hit_on'] for r in hits if r['dash_time'] and r['cut']>1)
                assert any(r['hit_on'] for r in hits)
        # Extend its timer in an empty room. A new wave would add hit stop to only one run.
        def extend(g,f):
            if f<12 and g.r('dash_time')==3: g.w('dash_time',12)
        plain=play(ready(i,d),d,None,each=extend)
        long=play(ready(i,d),d,each=extend)
        drive=[r for r in long if r['cut'] and r['dash_time']]
        assert path(long)==path(plain)
        assert len(drive)>15 and all(r['hit_on'] for r in drive[1:])
        g=ready(i,d)
        l=play(g,d,held=30,extra=lambda f:['down','b'] if f==7 else [])
        assert any(r['roll_time'] and not r['cut'] and not r['dash_time'] for r in l[11:14]),(i,d)
        g=ready(i,d); other='right' if d else 'left'
        l=play(g,d,held=10,extra=lambda f:[other] if f in (10,11,14,15) else ['a'] if f==16 else [])
        assert len({r['cut_id'] for r in l if r['arm_arc']==MOVES[i] and r['cut']})==2,(i,d)
        for step in range(g.r('w_steps')):
            g=ready(i,d);g.w('cut_next',step);g.w('chain_wait',35)
            l=play(g,d,held=30,n=65,extra=lambda f:['a'] if f>=30 and f%2 else [])
            swings=[r for r in l if r['cut']==1]; last=g.r('w_steps')-1
            assert swings[0]['cut_next']==min(step+1,last) and not swings[0]['heavy']
            assert swings[1]['heavy']==(step+1>=last),(i,d,step,swings)
    print('Every press in both directions, short, held, released, air, wall, ledge, roll, reversal and every chain step')

def contact():
    for i,d in itertools.product(MOVES,(0,1)):
        s=1-2*d; x=180 if d else 60
        for air in (0,1):
            g=ready(i,d,air); y=g.r('py')
            g.put(0,FLY if air else CRAWLER,x+31*s,y,120,1-d);g.a(0,'open',80)
            snaps=[]
            def sample(g,f):
                if g.a(0,'hits')<120: snaps.append(g.r('px'))
            l=play(g,d,n=22,each=sample)
            assert g.a(0,'hits')==120-HITS[i],(i,d,air,g.a(0,'hits'),y)
            if i==3: assert (snaps[0]-x)*s>=31
            assert g.r('masks')==4 and not g.r('hang')
        g=ready(i,d)
        for j,dist in enumerate((34,50,68)):
            g.put(j,BRUTE if j==2 else CRAWLER,x+dist*s,176,120,1-d);g.a(j,'open',90)
        l=play(g,d,held=30,n=34)
        assert all(g.a(j,'hits')==120-HITS[i] for j in range(3)),(i,d,[g.a(j,'hits') for j in range(3)])
        assert g.a(2,'x')==x+68*s and not g.r('arm_drag',2)
        assert g.r('masks')==4 and abs(next(r['px'] for r in l if r['cut']==3)-x)==90
        if i==4:
            assert all(g.r('arm_drag',j) and 15<=(g.a(j,'x')-g.r('px'))*s<=27 for j in (0,1))
            g.press('a',n=2);g.step(6)
            assert all(g.a(j,'hits')==80 and not g.r('arm_drag',j) for j in (0,1))
        g=ready(i,d,terrain='wall');g.put(0,CRAWLER,x+55*s,176,120,1-d);g.a(0,'open',80)
        play(g,d,held=28);assert g.a(0,'hits')==120,(i,d,'wall')
        g=ready(i,d,boss=True);g.w('boss_x',x+28*s);g.w('boss_y',176);g.w('inv',80);g.w('boss_dir',1-d)
        hp=g.r('boss_hp');play(g,d,n=26)
        assert hp-g.r('boss_hp')==HITS[i],(i,d,hp,g.r('boss_hp'),g.info())
        if i==0:
            g=ready(i,d);g.w('after_roll',28);g.w('cut_next',2);g.w('chain_wait',30)
            g.put(0,CRAWLER,x+73*s,176,120,1-d);g.a(0,'open',60)
            play(g,d);assert g.a(0,'hits')==100 and g.r('cut_next')==2
        if i==3:
            g=ready(i,d);g.put(0,K['shield_bearer'],x+32*s,176,120,1-d)
            play(g,d,n=22);assert g.a(0,'hits')==108 and g.r('masks')==4
    print('Single contacts, backstab, roll bonus, drag into critical, heavies, wall and boss')

def crowd():
    worst=[0]; peak=0
    for i,d in itertools.product(MOVES,(0,1)):
        g=ready(i,d); x=g.r('px'); lost=[0]*6
        g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],lambda _:worst.__setitem__(0,max(worst[0],(g.p.memory[0xFF44]-144)%154)),None)
        for j in range(6):
            g.put(j,CRAWLER,x+(30+j*10)*(1-2*d),176,160,1-d);g.a(j,'open',90)
        for j in range(8):
            for k,v in enumerate((1,100+j*3,150,1,1)):g.w('beads',v,j*8+k)
        def seen(g,f):
            nonlocal peak
            o=g.p.memory[0xFE00:0xFEA0]; cut=set()
            for y in range(16,160):
                line=[k for k in range(0,160,4) if o[k]<=y<o[k]+16]
                cut.update(o[k+2]//8 for k in line[10:] if o[k+2]<48 and not o[k+3]&8 and 0<o[k+1]<168)
            for j in range(6):lost[j]=lost[j]+1 if j in cut else 0
            peak=max(peak,*lost);assert peak<=2,(i,d,f,lost)
        play(g,d,held=30,n=40,each=seen)
        assert all(g.a(j,'hits')==160-HITS[i] for j in range(6)),(i,d,[g.a(j,'hits') for j in range(6)])
    assert worst[0]<154,worst
    print('Six in a row, eight drops, worst line',worst[0],'longest loss',peak)

def dps():
    # Like bench(), ten seconds against a replenished, stationary brute. Reverse at the first
    # opportunity. The three older moves must finish recovering before another one can start.
    for i in (*MOVES,2,1,FISTS):
        g=equip(i);g.goto(GREAT_HALL,86,176);g.clear();g.w('waves',0);g.w('layout',1);g.step(5)
        g.put(0,BRUTE,108,176,240,1);g.w('inv',200);g.step(2)
        lost=0
        def count(_):
            nonlocal lost
            at=0xC400+F['hits'];lost+=240-g.p.memory[at];g.p.memory[at]=240
        register(g,BANK['camera'],SYM['camera'],count,None)
        side='right';t=0
        for f in range(600):
            for k,v in [('x',108),('state',0),('rest',200),('knock',0),('dir',int(side=='right'))]: g.a(0,k,v)
            g.w('inv',200)
            if g.r('dash_time'): t=-1
            elif t<0 and (i in MOVES or not g.r('cut')):
                side='left' if g.r('px')>108 else 'right';t=0
            if t>=0: t+=1
            g.hold(*([side] if t in (1,3,4) else [])+(['a'] if t==4 else []));g.step()
            assert not g.r('cut') or g.r('arm_arc')>=130
        check_hooks()
        rate=lost/Q/10; chain=bench(i)
        print('blade',i,'dash DPS',rate,'chain',chain,flush=True)
        assert 0<rate<chain

if __name__=='__main__':
    for f in (travel,contact,crowd,dps):
        if len(sys.argv)==1 or f.__name__ in sys.argv: f();print('ok',f.__name__,flush=True)
