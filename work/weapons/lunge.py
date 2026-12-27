"""The strike out of a dash. Run like speeds.py: WORK=<build> PY=python ./py ../../weapons/lunge.py"""
from arms_proofs import *

def dash(i,press=None,d=0,then=(),n=80,longer=0,room=GREAT_HALL,x=None,y=176):
    """Taps twice at frame 0, presses A at dash frame `press`. One row a frame."""
    g=equip(i,d); g.goto(room,x or (190 if d else 60),y); g.clear(); g.w('layout',1); g.w('glow',9); g.step(4)
    side='left' if d else 'right'; g.w('dir',d); g.w('face',d)
    for keys in ([side],[side],[],[]): g.hold(*keys); g.step()
    log=[]
    for f in range(n):
        g.hold(*([side] if f<2 else ['a'] if press is not None and f==press+1 else [])+list(then(f) if then else [])); g.step()
        if longer and g.r('dash_time')==3: g.w('dash_time',3+longer); longer=0
        log.append({k:g.r(k) for k in ('px','dash_time','cut','arm_arc','roll_time','heavy','cut_next','fire_run','fire_age','fire_x','hit_on')})
    return g,log
def far(log): return abs(log[-1]['px']-log[0]['px'])

@proof
def distance():
    plain=[far(dash(2,None,d,n=45)[1]) for d in (0,1)]
    for d in (0,1):
        for press in (1,2,4,7,10):
            g,l=dash(2,press,d,n=45); assert abs(far(l)-plain[d])<=1,(d,press,far(l),plain)
            hit=[r for r in l if r['cut']]; assert hit and all(r['arm_arc']==130 for r in hit),(d,press)
    print('   as far as a plain dash from any frame of it:',plain)

@proof
def length():
    g,l=dash(2,2,longer=9); drive=[r for r in l if r['dash_time'] and r['cut']]
    assert len(drive)>15 and all(r['cut']<3 and r['hit_on'] for r in drive),len(drive)
    print('   a dash of',len(drive)+1,'frames is one strike all the way')

@proof
def held():
    for d in (0,1):
        for press in (2,6):
            g=equip(2,d); x=190 if d else 36; side='left' if d else 'right'; g.goto(GREAT_HALL,x,176); g.clear(); g.w('layout',1); g.step(4); g.w('dir',d); g.w('face',d)
            for j,far in enumerate((60,76,94)): g.put(j,CRAWLER,x+(-far if d else far),176,30,1,rest=1)
            m=g.r('masks'); drive=0; over=None
            for keys in ([side],[side],[],[]): g.hold(*keys); g.step()
            for f in range(80):
                g.hold(*([side] if f<30 else [])+(['a'] if f==press+1 or over and f>over and (f-over)%14==8 else [])); g.step()
                if g.r('cut') and g.r('dash_time'): drive+=1
                elif drive and not over: over=f
            assert drive>=14 and g.r('masks')==m,(d,press,drive,m,g.r('masks'))
    print('   a held dash is one strike as well, and nobody it went through wakes before the next one')

@proof
def others():
    for i in (0,3,4,5,6,7):
        g,l=dash(i,3); k=next(j for j,r in enumerate(l) if r['cut'])
        if i in (0,3,4): assert l[k]['dash_time'] and l[k]['arm_arc']>=130,(i,l[k])
        else: assert l[k]['dash_time']==0 and l[k]['arm_arc']<120,(i,l[k])
    print('   the Pin, Scissors and Fishhook run on. The others slash out of it')

@proof
def threads():
    for d in (0,1):
        g=equip(1,d); s=1-2*d; x=190 if d else 60; g.goto(GREAT_HALL,x,176); g.clear(); g.w('layout',1); g.step(4); g.w('dir',d); g.w('face',d)
        for j,far in enumerate((44,58,72)): g.put(j,CRAWLER,x+far*s,176,200,1-d); g.a(j,'open',200)
        side='left' if d else 'right'; log=[]; sewn=0
        for f in range(70):
            g.hold(*([side] if f in (0,1,4,5) else ['a'] if f==8 else [])); g.step(); sewn=max(sewn,g.r('sewn')); log.append([200-g.a(j,'hits') for j in range(3)]+[g.r('burst_age')])
        met=next(j for j,r in enumerate(log) if r[3]); assert sewn==3 and log[met-2][:3]==[4,4,4] and min(log[-1][:3])>=12,(d,sewn,log[met-2],log[-1])
        at=[g.a(j,'x') for j in range(3)]; assert max(at)-min(at)<24,(d,at)
    print('   the needles sew three on in one dash, and they meet where he skids')

@proof
def rolls():
    # Layout 1 rolls on down and jump.
    g,l=dash(2,2,then=lambda f:['down','b'] if f==7 else []); k=next(j for j,r in enumerate(l) if r['roll_time'])
    assert k<=8 and l[k]['cut']==0 and l[k]['dash_time']==0,(k,l[k])
    print('   a roll cancels it')

@proof
def chain():
    g,l=dash(2,2,then=lambda f:['a'] if f>14 and f%2 else [],n=90); s=[]
    for a,b in zip(l,l[1:]):
        if b['cut']==1 and a['cut']!=1: s.append((b['arm_arc'],b['heavy']))
    assert [q[0] for q in s[:3]]==[130,33,36] and [q[1] for q in s[:3]]==[0,0,1],s
    print('   lunge, thrust, ignite')

@proof
def trail():
    for d in (0,1):
        g,l=dash(2,1,d); most=0
        for r in l:
            n=r['fire_run']&15
            if not r['fire_age'] or not n: continue
            most=max(most,n); end=r['fire_x']+(n-1)*8*(1-2*d)
            assert (r['px']+8-end if not d else end-r['px']+0)>=0,(d,r)
        assert 3<=most<=7,most
    print('   the fire stays behind him,',most,'flames')

@proof
def crowd():
    g,l=dash(2,None,n=1); worst=0
    for j,(k,x) in enumerate([(CRAWLER,40),(CRAWLER,56),(BRUTE,74)]): g.put(j,k,g.r('px')+x,176,30,1,rest=1)
    g.w('masks',g.r('masks_max')); m=g.r('masks'); hit=set()
    before=[g.a(j,'hits') for j in range(3)]
    for f in range(45):
        g.hold(*(['a'] if f==2 else [])); g.step()
        rows=[0]*144
        for s in range(40):
            y,x=g.p.memory[0xFE00+s*4],g.p.memory[0xFE01+s*4]
            if 0<y<160 and 0<x<168:
                for q in range(max(0,y-16),min(144,y)): rows[q]+=1
        worst=max(worst,max(rows))
        hit|={j for j in range(3) if g.a(j,'hits')!=before[j]}
    assert hit=={0,1,2},hit; assert g.r('masks')>=m,(m,g.r('masks'))
    print('   goes through three and none of them hurts him; up to',worst,'sprites asked for on a line')

@proof
def full():
    # The ambush of speeds.py, driven through again and again.
    g=equip(2); g.goto(GREAT_HALL,60,176); g.clear(); g.w('layout',1); g.w('waves',0); g.step(2); worst=[0]
    g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],lambda _:worst.__setitem__(0,max(worst[0],(g.p.memory[0xFF44]-144)%154)),None)
    drops=0
    for d in (0,1,0,1):
        side='left' if d else 'right'; x=60+90*d
        for i,(k,at) in enumerate([(CRAWLER,30),(CRAWLER,46),(FLY,40),(NEEDLEFLY,60),(BRUTE,64),(CRAWLER,76)]): g.put(i,k,x+at*(1-2*d),176 if k in(CRAWLER,BRUTE) else 150,30,1-d,rest=1)
        for n,v in (('px',x),('py',176),('masks',4),('inv',100),('glow',9),('dash_rest',0),('cut',0)): g.w(n,v)
        for i in range(8):
            for j,v in enumerate((1,100+i*3,150,1,1)): g.w('beads',v,i*8+j)
        g.hold(); g.step(2); l=g.logic
        for f in range(40): g.hold(*([side] if f in (0,1,4,5) else ['a'] if f==7 or f>20 and f%2 else [])); g.step()
        assert g.r('arm_arc')>=30; drops+=max(0,40-(g.logic-l))
    assert drops==0 and worst[0]<=130,(drops,worst)
    print('   through six in a full room: worst logic ends',worst[0],'of 154 lines, none dropped')

if __name__=='__main__':
    import sys
    for f in (distance,length,held,others,threads,rolls,chain,trail,crowd,full):
        if len(sys.argv)<2 or f.__name__ in sys.argv: f(); print('ok  ',f.__name__,flush=True)
