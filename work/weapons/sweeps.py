"""Boss blades. WORK=<repo> PYTHONPATH=work/engine/tools python work/weapons/sweeps.py"""
from arms_proofs import *

WHIP, HAMMER, CAP = BLADES_HERE = (5, 6, 7)
FIELDS = 'px py dash_time dash_long cut arm_arc hit_on heavy cut_next roll_time dash_n ground stop'.split()

def yard(blade, d, wall=False, edge=False):
    g = equip(blade, d)
    g.goto(GREAT_HALL, ledge.side(60, d), 176, exits=(255,255,0,0))
    g.clear()
    for n,v in dict(layout=1, dir=d, face=d, abilities=1, waves=0, ambush=0, inv=0).items():
        g.w(n,v)
    for y in range(1,14):
        for x in range(16):
            rock = y >= 12 and (not edge or x < 6) or wall and x == 6
            g.w('cells', 128 if rock else 0, y*16+(15-x if d else x))
    g.step(4)
    return g

def tap(d, press=2, hold=2, frames=36):
    side = 'left' if d else 'right'
    return [(side,)]*2 + [()]*2 + [((side,) if f < hold else ()) + (('a',) if f == press else ()) for f in range(frames)]

def play(g, keys):
    log = []
    start = g.logic
    for buttons in keys:
        g.hold(*buttons)
        g.step()
        log.append({k:g.r(k) for k in FIELDS})
    eq(g.logic-start,len(keys),'frames')
    return log

def distance():
    for blade in BLADES_HERE:
        for d in (0,1):
            for case in ('short','held','release','air','air_held','wall','edge'):
                g = yard(blade,d,case=='wall',case=='edge')
                if case.startswith('air'):
                    play(g,[('up',)]*10+[()]*2)
                state = io.BytesIO()
                g.p.save_state(state)
                hold = dict(held=28,air_held=28,release=15,wall=28).get(case,2)
                for press in [None,0,2,6,10] + ([14,21,23] if case=='held' else []):
                    state.seek(0)
                    g.p.load_state(state)
                    o = play(g,tap(d,press,hold))
                    travel = [(r['px'],r['py'],r['dash_time'],r['dash_long']) for r in o]
                    if press is None:
                        plain = travel
                        continue
                    eq(travel,plain,(blade,d,case,press))
                    strikes = [r for r in o if r['cut'] and r['arm_arc']>=200]
                    if case in ('edge','wall') and not plain[4+press][2]:
                        continue
                    assert strikes,(blade,d,case,press)
                    hits = [r for r in strikes if r['hit_on']]
                    assert hits and not hits[-1]['dash_time'] and hits[-1]['cut']==3,(blade,d,case,press,hits)
                    if blade==HAMMER: eq(hits,[r for r in strikes if r["cut"]<=3],"live through the ride and landing")
                    if case.startswith('air'): assert all(not r['ground'] for r in hits)
                g.p.stop(save=False)
    print('   identical position and clock every frame, including walls, drops, early release and late presses')

def cancel():
    for blade in BLADES_HERE:
        for d in (0,1):
            for when in (8,14,16,23):
                g=yard(blade,d)
                keys=tap(d,hold=28 if when==23 else 2)
                keys[when]=('down','b')
                o=play(g,keys)
                r=o[when+1]
                assert r['roll_time'] and not (r['cut'] or r['dash_time'] or r['hit_on']),(blade,when,r)
            g=yard(blade,d)
            o=play(g,tap(d,frames=10)+tap(1-d,frames=12)+tap(d,frames=16)+[('a',),()]*23)
            starts=[r for r in o if r['cut']==1]
            eq([(r['arm_arc']>=200,r['cut_next'],r['heavy']) for r in starts[:4]],
               [(True,1,0),(True,2,0),(True,2,0),(False,0,1)],(blade,d,starts))
    print('   roll on the next update, three alternating dashes, then the reserved last swing')

def contacts():
    for d in (0,1):
        for blade in BLADES_HERE:
            g=yard(blade,d)
            xs={WHIP:(52,94,114),HAMMER:(121,133,144),CAP:(102,118,134)}[blade]
            for j,x in enumerate(xs):
                g.put(j,BRUTE if j==2 else CRAWLER,ledge.side(x,d),176,240,1-d)
                g.a(j,'open',17 if blade==HAMMER else 30)
            g.step(2)
            start=[g.a(j,'x') for j in range(3)]
            play(g,tap(d,frames=23))
            damage=[240-g.a(j,'hits') for j in range(3)]
            eq(damage,{WHIP:[24,12,24],HAMMER:[32,32,16],CAP:[12,12,12]}[blade],(blade,d,start))
            eq(g.a(2,'x'),start[2],(blade,'heavy'))
            # The hammer and Spark are medium. After the same 42 px dash they coast two pixels farther.
            end = 105 if blade==HAMMER else 103
            assert g.r('masks')==4 and g.r('px')==ledge.side(end,d),(blade,d,g.info())
            if blade==HAMMER:
                assert min(g.a(j,'open') for j in range(3))>20
                play(g,[('a',),()]*15)
                assert g.a(0,'hits')<=240-damage[0]-32
            g=yard(blade,d,wall=True)
            g.put(0,CRAWLER,ledge.side(112,d),176,24,1-d)
            play(g,tap(d))
            eq(g.a(0,'hits'),24,'behind wall')
        g=yard(CAP,d)
        for j,x in enumerate((106,120,136)):
            g.put(j,CRAWLER,ledge.side(x,d),176,24,1-d)
        play(g,tap(d,hold=30,frames=55))
        assert all(not g.a(j,'kind') or g.a(j,'state') in (5,6) for j in range(3))
        g=yard(CAP,d)
        for j,(kind,y,hp) in enumerate(((CRAWLER,176,25),(FLY,154,24),(BRUTE,176,24))):
            g.put(j,kind,ledge.side(110,d),y,hp,1-d)
            g.a(j,'open',60)
        play(g,tap(d,frames=23))
        eq([g.a(j,'hits') for j in range(3)],[13,24,12],'above threshold, above rim, heavy')
    print('   hits once through a crowd, both whip tips, hammer sets up a critical, cap snuffs three, no wall hits')

def boss():
    for blade in BLADES_HERE:
        for d in (0,1):
            g=equip(blade,d)
            g.goto(YARD,ledge.side(60,d),144)
            g.w('inv',100)
            g.w('layout',1)
            g.w('dir',d)
            g.w('face',d)
            g.w('boss_x',ledge.side(120,d))
            g.w('boss_y',176)
            g.step(2)
            play(g,tap(d))
            lost=60*Q-g.r('boss_hp')
            assert lost in (12,24) if blade==WHIP else lost==(16 if blade==HAMMER else 12),(blade,d,lost,g.info())
    print('   one hit to the husk, no execution')

def air_kills():
    for blade in sorted(BLADES):
        for d in (0,1):
            g=yard(blade,d)
            play(g,[('up',)]*14+[()])
            g.put(0,FLY,ledge.side(95,d),g.r('py'),1,1-d)
            g.a(0,'open',60)
            o=play(g,tap(d,1,hold=28,frames=40))
            last=next(r for r in o if r['dash_n'] and not r['dash_time'])
            eq(last['px'],ledge.side(102,d),(blade,d,last))
            assert not g.r('dashed') and not g.r('hang') and not g.r('ground')
            assert not g.a(0,'kind') or g.a(0,'state') in (5,6)
            play(g,tap(1-d,None,frames=8))
            assert g.r('dash_n') == 2 and g.r('dash_time') and not g.r('ground')
            g.p.stop(False)
    print('   a mid-air kill restores the next dash without shortening this one')

def crowded():
    worst=[0]
    peak=0
    for blade in BLADES_HERE:
        for d in (0,1):
            g=yard(blade,d)
            g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],lambda _:worst.__setitem__(0,max(worst[0],(g.p.memory[0xFF44]-144)%154)),None)
            for j in range(6):
                g.put(j,CRAWLER,ledge.side(84+j*9,d),176,240,1-d)
                g.a(j,'open',100)
            for i in range(8):
                for j,v in enumerate((1,100+i*3,150,1,1)): g.w('beads',v,i*8+j)
            g.step(10)
            missing=[0]*6
            start=g.logic
            for keys in tap(d,frames=36):
                g.hold(*keys)
                g.step()
                o=g.p.memory[0xfe00:0xfea0]
                y=176+9-g.r('cam_y')
                line=[o[k:k+4] for k in range(0,160,4) if o[k]-16<=y<o[k]]
                for j in range(6):
                    seen=any(0<x<168 and tile//8==j and not attr&8 for _,x,tile,attr in line[:10])
                    missing[j]=0 if seen else missing[j]+1
                    peak=max(peak,missing[j])
                    assert peak<=2,(blade,d,j,missing,line)
            eq(g.logic-start,40,'updates')
            assert all(g.a(j,'hits')<240 for j in range(6)),(blade,d,[g.a(j,'hits') for j in range(6)])
    assert worst[0]<154
    print('   through six, eight wax drops, worst logic line',worst[0],'longest hidden',peak)

def drawings():
    seen=set()
    for blade in BLADES_HERE:
        for d in (0,1):
            g=yard(blade,d)
            for keys in tap(d,hold=26):
                g.hold(*keys)
                g.step()
                if 0<g.r('cut')<6:
                    arc=g.r('arm_arc')
                    seen.add(arc)
                    o=g.p.memory[0xc000:0xc000+g.r('oam_i')]
                    assert any(218<=t<240 for t in o[2::4])
                    rows=[y for y in o[::4] if y]
                    assert max(sum(y<=t<y+16 for y in rows) for t in rows)<=10,(blade,d,arc,rows)
    eq(seen,set(range(200,223)))
    print('   23 pictures, all fit beside him and his flame')

def ring():
    # On every frame of the spin, including hit stop, the entire compact
    # arc must be among the first ten sprites on each of its scanlines.
    for d in (0,1):
        for count in (2,3,6):
            g=yard(WHIP,d)
            for j,x in enumerate((46,105,132,85,95,120)[:count]):
                g.put(j,CRAWLER,ledge.side(x,d),176,24,1-d,rest=250)
                if count==6: g.a(j,"open",60)
            g.step(6)
            seen=set()
            for keys in tap(d):
                g.hold(*keys)
                g.step()
                arc=g.r('arm_arc')
                if not g.r('cut') or not 201<=arc<=204: continue
                seen.add((arc,bool(g.r('stop'))))
                o=g.p.memory[0xc000:0xc000+g.r('oam_i')]
                ring=[k for k in range(0,len(o),4) if o[k] and 218<=o[k+2]<240]
                eq([o[k+2] for k in ring],[218,220,222],(arc,d,count))
                for k in ring:
                    for y in range(o[k]-16,o[k]):
                        assert sum(t-16<=y<t for t in o[:k:4])<10,(arc,d,count,y)
            assert any(frozen for _,frozen in seen)
            eq({arc for arc,_ in seen},set(range(201,205)))
            g.p.stop(save=False)
    print('   both ways through two, three and six, the whole half-ring stays in front')

def damage():
    dash_damage((1,2,FISTS,*BLADES_HERE))

if __name__=='__main__':
    for f in (distance,cancel,contacts,boss,air_kills,drawings,crowded,ring,damage):
        if len(sys.argv)<2 or f.__name__ in sys.argv:
            f()
            print('ok ',f.__name__,flush=True)
