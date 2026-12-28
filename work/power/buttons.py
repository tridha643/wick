"""Power proofs against the joined cart. Positions, loadouts and HP are fixtures.
After the first input the combo scripts only press/release buttons and observe."""
from proofs import (G, arena, ram, eq, ARENA, FIGHT, AMBUSH, REST,
                    BRUTE, FLY, CRAWLER, WEAPON)
import sys

# Each slot is x, y, kind, HP in quarters, facing, state. +8 leaves the AI awake.
def game(blade=0, actors=None, y=80, inv=240, **flags):
    g=arena(x=60)
    if blade:
        g.put(0,WEAPON,60,80,blade)
        g.q.append((0xdd02,1))
        g.step(3)
        g.press('up',n=2)
        g.step(6)
        eq(g.r('blade' if blade<8 else 'ember'),blade)
    g.clear()
    for n,v in dict(layout=1,px=60,py=y,vy=0,ground=int(y==80),inv=inv,glow=9,**flags).items():
        g.w(n,v)
    for i,a in enumerate(actors if actors is not None else [(82,)]):
        x,ay,k,h,d,state=tuple(a)+(0,80,BRUTE,240,1,0)[len(a):]
        g.put(i,k,x,ay,h,d)
        g.a(i,'open',0 if state>=8 else 200)
        g.a(i,'state',state%8)
        g.a(i,'wait',180)
    g.step(2)
    return g

def press(g,seq):
    keys=dict(r='right',l='left',d='down',u='up',a='a',b='b',s='select')
    for word in seq.split():
        n=int(word.lstrip('rlduabs') or 2)
        g.hold(*(keys[k] for k in word if k.isalpha()))
        g.step(n)
    g.hold()

def book(g):
    return sum(g.r('power_book',i)<<(8*i) for i in range(3))|(g.r('run_version')>>4)<<23

def score(g):
    return int(''.join('%02x'%g.r('run_points',i) for i in range(3)))

roll=(89,80,BRUTE,240,1,8)
air=(80,51,FLY)
ball=(84,80,CRAWLER,2)
# Split at the decisive button, so the prefix is a negative control.
cases=[
    ('Triple',{},'a 13 a 13','a 15'),
    ('Behind you',dict(actors=[(89,80,BRUTE,240,1,9)]),'dbr3 22 l5','la 15'),
    ('Uppercut',dict(actors=[(82,),(56,51,FLY)]),'a 13 a 13','au 20'),
    ('Juggle',dict(actors=[air],y=40),'a 13','a 10'),
    ('Hangtime',dict(actors=[air],y=40),'a 13 a 13','a 10'),
    ('Pinball',dict(actors=[(60,)],y=54),'ad 32 ad 32','ad 25'),
    ('Drive-by',dict(actors=[(120,)]),'r6 rb12','rb16 5'),
    ('Skeet',dict(actors=[(60,40,FLY)]),'ua 11','ub 10'),
    ('No look',dict(actors=[(82,),(35,)]),'a 9 l4','lb 12'),
    ('Rain',dict(actors=[(60,80)],y=30),'db12','db12 5'),
    ('One two bang',{},'a 13 a 9','b 10'),
    ('Double tap',{},'b11 2','a 10'),
    ('Dance',dict(actors=[roll]),'dbr3 22 l5 la 12 lb 14','dbl3 30'),
    ('Bowling',dict(actors=[ball,(116,),(140,)]),'a 6','39'),
    ('Curtain call',dict(actors=[roll,(113,40,FLY),(137,80,BRUTE,200,1,4)],run_met=255),
        'dbr3 22 l5 la 12 lb 8 ua 30 r4','ra 20'),
    ('Pin',dict(actors=[roll]),'dbr3 22 l5 la 15 la 15','la 15'),
    ('Twin needles',dict(blade=1,actors=[(76,),(50,56,FLY)]),'a 6 a 6 a 6 a 6 a 24','au 4'),
    ('Match spear',dict(blade=2,actors=[(105,80,BRUTE,240,1,8)]),'a 12 a 12 dbr3 22 l5','la 12'),
    ('Scissors',dict(blade=3,actors=[(89,80,CRAWLER,240,1,8)]),'dbr3 22 l5 la 15','la 15'),
    ('Fishhook',dict(blade=4,actors=[(85,80,CRAWLER),(60,40,FLY)]),'a 19 au 11','ub 10'),
    ('Thorn whip',dict(blade=5,actors=[(85,80,CRAWLER),(60,51,FLY),(60,)]),'a 17 au 16','ad 20'),
    ('Bell hammer',dict(blade=6,actors=[(105,)],y=52),'ad 34 r6','a 20'),
    ("Snuffer's cap",dict(blade=7,actors=[(80,),(56,)]),'a 18 a 18 u5 3','ad 20'),
    ('Skewer',dict(actors=[(112,),(122,)]),'r3 3 r8','ra 10'),
    ('Wildfire',dict(actors=[(112,80,CRAWLER,4),(44,80,CRAWLER,4)]),'r3 3 r8 ra 8 l3 3 l8','la 12'),
    ('Leapfrog',dict(actors=[(126,62,FLY)]),'r3 3 r8 ur 6','ra 10'),
    ('Parting shot',dict(actors=[(35,)]),'r3 3 r2 16 l3','lb 12'),
]

def combos():
    prices=[10,20,20,30,30,40,20,30,40,30,20,20,50,40,100]+[50]*8+[30,50,20,30]
    for row,(name,fixture,prefix,last) in enumerate(cases):
        g=game(**fixture)
        press(g,prefix)
        assert not book(g)&(1<<row), name
        press(g,last)
        assert book(g)&(1<<row), (name,hex(book(g)))
        # Discovery and first-in-room coins for every unlocked row.
        # Bowling's initial crawler has also paid its one bead by this frame.
        due=sum(10+price//20 for i,price in enumerate(prices) if book(g)&(1<<i))
        eq(g.wax(),due+int(row==13),name)
        if row==13:
            eq([g.a(i,'hits') for i in (1,2)],[224,224])
            eq(g.r('run_kills'),1)
        if 15<=row<23:
            eq(g.r('pw_crit'),1,name)
        print(name,hex(book(g)),g.wax(),score(g))
        g.p.stop(False)

def fight(oil=0,blade=0,gun=0,flare=255,hp=240,y=80,slots=(82,),**flags):
    g=arena()
    for n,v in dict(run_blade_temper=blade,run_ember_temper=gun,run_flare=flare,run_flare_time=150 if flare<5 else 0).items():g.w(n,v)
    g.w("run_oil_mask",oil);g.w('run_oil_mask',oil>>8,1)
    g.goto(ARENA,60,y,kind=FIGHT,area=1)
    g.clear()
    for n,v in (dict(layout=1,inv=240,glow=5,run_novice=0,run_met=0)|flags).items():g.w(n,v)
    for i,x in enumerate(slots):
        g.put(i,CRAWLER,x,y,hp,1)
        g.a(i,'open',200)
    g.w('run_state',1,g.r('run_node'))
    g.step(2)
    return g

def battle(mix,count,tough):
    g=G(boot=150)
    g.crossing(1)
    g.walk(1)
    rest=next(i for i in range(16) if g.r('run_nodes',8*i)==REST)
    g.goto(ARENA,60,80,kind=FIGHT,area=1)
    g.clear()
    g.w('layout',1)
    g.w('glow',9)
    for i in range(3):
        g.w('power_book',255 if i<2 else 127,i)
    g.w('run_state',1,g.r('run_node'))
    g.w('run_hurt_here',0)
    # Keep the last crawler out of chain range until its own turn.
    g.put(11,CRAWLER,225,80,24,0)
    for i in range(count):
        slot=11 if i==count-1 else i
        g.put(slot,BRUTE if i<tough else CRAWLER,g.r("px")+20,80,24,1)
        g.a(slot,"open",100)
        g.a(11,"open",200)
        g.step(2)
        seq='a 13 a 13 a 25'
        if mix:
            seq='a 13 a 11 b 23' if i%2==0 else 'b11 2 a 24'
        press(g,seq)
        eq(g.r('run_kills'),i+1)
    g.step(300)
    eq(g.r('run_hurt_here'),0)
    assert g.r('run_state',1)&2
    purse,points,peak=g.wax(),score(g),g.r('run_peak')
    was=g.wax('run_bank')
    g.walk(rest)
    banked=g.wax('run_bank')-was
    g.p.stop(False)
    return purse,points,peak,banked

def balance():
    # Same 24-quarter targets and no discovery bonuses. Measure *after* the rest.
    totals=[0,0]
    for count in (6,8,10):
        for tough in (0,1):
            pair=[battle(m,count,tough) for m in (0,1)]
            print(count,'targets,',tough,'tough. Purse, points, peak, banked',pair)
            for i,(_,points,peak,paid) in enumerate(pair):
                assert points and peak>=4
                totals[i]+=paid
    print('banked',totals,'ratio',totals[1]/totals[0])
    assert 1.8 < totals[1]/totals[0] < 2.2

def grades():
    for kind in (FIGHT,AMBUSH):
        for peak,bonus in [(3,0),(4,3),(6,6),(8,10),(9,15)]:
            for hurt in (0,1):
                g=fight(hp=4,run_peak=peak,had_life=1,run_kind=kind,run_hurt_here=hurt)
                press(g,'a 410')
                expected=1+bonus*(2-hurt)+15*kind*(1-hurt)
                eq((g.wax(),g.r('run_kills'),score(g)),(expected,1,10),(kind,peak,hurt))
                assert g.r('run_state',0)&2
                g.w('had_life',1)
                g.step(60)
                eq((g.wax(),g.r('rain')),(expected,0))
                g.p.stop(False)
    print('20 room awards, including repeat clears')

def book_save():
    g=game(actors=[(76,80,BRUTE,250)])
    press(g,'a 13 a 13 a 20 a 13 a 13 a 20 a 13 a 13 a 20')
    eq((score(g),g.wax(),book(g),g.r('power_chain')),(35,10,1,3))
    g.step(140)
    eq(g.r('power_chain'),1)
    g.w('power_book',0x80,1)
    g.w('power_book',0x40,2)
    g.walk(1)
    data=ram(g)
    g.p.stop(False)
    h=G(ram=data,boot=200)
    eq((book(h),h.wax(),h.r('power_best')),(0x408001,10,3))
    h.clear()
    h.w('px',60)
    h.w('py',112)
    h.w('layout',1)
    h.put(0,BRUTE,82,112,240,1)
    h.a(0,'open',200)
    h.step(2)
    press(h,'a 13 a 13 a 20')
    eq((score(h),h.wax(),h.r('pw_new')),(55,10,0))
    h.p.stop(False)
    print('repeats, expiry, save and rediscovery')

def old_save(path):
    data=open(path,'rb').read()
    assert data[:2]==data[512:514]==b'W\x02'
    g=G(ram=data,boot=200)
    eq((g.r('room'),g.wax(),book(g),g.r('masks')),(92,0,0,6))
    g.p.stop(False)
    print('both v2 slots refused')

def modifiers():
    # Equipped before the room change. The game refreshes the modifiers itself.
    for opts,seq,expect in [
        (dict(flare=0),'b22',dict(glow=5,pw_trigger=6)),
        (dict(flare=1),'a 10',dict(hits=224)),
        (dict(flare=3),'dbr3 24',dict(roll_wait=0,haste=2)),
        (dict(flare=4,oil=128,hp=4),'a 80',dict(wax=4,glow=8,run_kills=1)),
        (dict(hp=4,run_met=4,run_flare_due=1),'a 40 r12 10',dict(power_active=1,pw_drop_left=0)),
        (dict(blade=1,after_roll=10),'a 40',dict(hits=220)),
        (dict(blade=6,hp=4,run_blade_kills=9,oil=3,run_fifth=4),'a 46',
            dict(glow=9,masks=5,run_fifth=0,run_blade_kills=0,wax=2,run_kills=1,power_rush=90)),
        (dict(blade=8),'a 9',dict(x=90)),
        (dict(blade=16),'a 13 a 10',dict(glow=8)),
        (dict(gun=16),'b22',dict(embers=1,pw_trigger=3)),
        (dict(blade=32,after_roll=3),'5 a 10',dict(hits=224,pw_crit=1)),
        (dict(blade=64,after_roll=10),'a 30',dict(hits=216)),
        (dict(blade=128),'a 10',dict(hits=224)),
    ]:
        g=fight(**opts)
        press(g,seq)
        for key,value in expect.items():
            got=g.wax() if key=='wax' else g.a(0,key) if key in ('hits','x') else g.r(key)
            eq(got,value,(opts,key))
        if 'run_flare_due' in opts:
            g.step(610)
            eq(g.r('power_active'),255)
        g.p.stop(False)
    for opts,key,value,hp in [(dict(flare=2),'run_flare_hits',1,4),(dict(oil=4),'run_warded',1,4),
                             (dict(oil=64),'smoulder',240,3),(dict(oil=128),'run_hurt_here',1,2),
                             (dict(oil=256,masks=1),'run_spent',1,1)]:
        g=fight(**opts)
        g.w('inv',0)
        g.a(0,'x',60)
        g.a(0,'open',0)
        g.step(6)
        eq((g.r(key),g.r('masks')),(value,hp),opts)
        g.p.stop(False)
    g=fight(oil=32,slots=(89,))
    g.a(0,'open',0)
    g.step(2)
    press(g,'dbr3 22')
    eq(g.a(0,'hits'),236)
    g.p.stop(False)
    g=fight(oil=8)
    g.a(0,'state',4)
    g.a(0,'wait',100)
    g.step(2)
    press(g,'a 16')
    eq((g.r('masks'),g.r('run_kills')),(5,1))
    g.p.stop(False)
    for oil in (0,16):
        # The fork already jumps twice. Oil buys one more half-damage hit.
        g=fight(oil=oil,slots=(82,96,110,124,138))
        press(g,'b 22')
        eq([g.a(i,'hits') for i in range(5)],[228,234,234,234 if oil else 240,240])
        eq(g.r('pw_len'),1)
        g.p.stop(False)
    print('5 flares, 8 tempers, 9 oils')

def bodies():
    # Catch a body twice more before it lands. No second kill or second drop.
    g=game(actors=[(76,80,CRAWLER,4)])
    press(g,'a 16 r10 ra 13 ra 16')
    eq((g.r('pw_juggle'),g.r('run_kills'),book(g)),(2,1,1))
    g.step(90)
    eq((g.a(0,'kind'),g.wax(),g.r('run_kills')),(0,11,1))
    g.p.stop(False)
    # One contact, even with the same target in reach for several ticks.
    g=game(actors=[ball,(116,),(25,)])
    press(g,'a 70')
    eq((g.a(1,'hits'),book(g),g.r('run_kills')),(224,0,1))
    g.p.stop(False)
    print('two extra body strikes and a one-contact Bowling miss')

def quiet():
    g=game(actors=[],inv=0)
    g.step(62)  # let the fixture change from six masks to four finish
    def tiles():
        return [g.m(0xfe02+i*4) for i in range(40)
                if 0<g.m(0xfe00+i*4)<160 and g.m(0xfe03+i*4)&8 and g.m(0xfe02+i*4)<18]
    for _ in range(90):
        g.step()
        assert not tiles() and not g.r('power_pop')
        assert not g.m(0xff40)&32
    g.put(0,WEAPON,68,80,1)
    g.q.append((0xdd02,1))
    # The first approach adds START TO COMPARE after the name has gone.
    # Both words fill the nine slots. Count the two transfers separately.
    seen=hint=0
    for _ in range(140):
        g.step()
        line=tiles()
        if line:
            if g.r('pw_badge')==128+21:
                hint+=1
            else:
                assert not hint
                seen+=1
            # NEW TWIN NEEDLES takes all nine pop slots. Even with the
            # layout prompt up, the LCD must be able to show the whole name.
            eq(line,list(range(0,18,2)))
            rows=[g.m(0xfe00+i*4) for i in range(40)]
            y=next(rows[i] for i in range(40) if rows[i] and
                   g.m(0xfe03+i*4)&8 and g.m(0xfe02+i*4)<18)
            assert all(sum(top<=scan<top+16 for top in rows)<=10 for scan in range(y,y+16))
    assert 0<seen<=60 and 0<hint<=60 and not g.r('power_pop'),(seen,hint)
    g.p.stop(False)
    g=game(inv=0)
    press(g,'a 13 a 13 a')
    seen=0
    for _ in range(90):
        g.step()
        line=tiles()
        if line:
            seen+=1
            eq(line,list(range(0,2*len(line),2)))
    assert 0<seen<=60 and not g.r('power_pop'),seen
    g.p.stop(False)
    print('quiet for 90 frames, one row and at most 60 frames per notice')

def windows():
    for gap in (45,46):
        g=game(actors=[(79,)])
        press(g,f'a 13 a {gap} a 8')
        head=g.r('pw_head')
        eq(g.r('pw_frames',head)-g.r('pw_frames',head+1),gap)
        eq(book(g),int(gap==45))
        g.p.stop(False)
    for gap in (20,21):
        g=game(actors=[(82,),(35,)])
        press(g,f'a {gap-4} l4 lb 12')
        head=g.r('pw_head')
        eq(g.r('pw_frames',head)-g.r('pw_frames',head+1),gap)
        eq(book(g),256 if gap==20 else 0)
        g.p.stop(False)
    print('45/46 landed ticks and 20/21 for No look')

def buttons_one():
    # Bypass klib's compatibility mapping. These are physical CGB buttons.
    def physical(*keys,n):
        for key in keys:
            g.p.button_press(key)
        g.step(n)
        for key in keys:
            g.p.button_release(key)
    g=game()
    g.w('layout',0)
    g.step(2)
    for _ in range(3):
        physical('a',n=2)
        g.step(13)
    eq(book(g),1)
    g.step(30)
    physical('a',n=38)
    assert g.r('pw_trigger')
    g.step(35)
    physical('b',n=5)
    assert not g.r('ground')
    g.step(70)
    physical('down','b',n=4)
    assert g.r('roll_time')
    g.p.stop(False)
    g=game(actors=[])
    g.w('layout',0)
    g.step(2)
    physical('down','a',n=74)
    eq(g.r('masks'),5)
    g.p.stop(False)
    print('physical layout one, A triple, held A shoots, B jumps, Down+B rolls, Down+A heals')

def volleys():
    for weapon,hits in [(9,[208,208,208]),(11,[204,168,168])]:
        g=game(weapon,actors=[(83,),(97,),(116,)])
        press(g,'b 12')
        eq([g.a(i,'hits') for i in range(3)],hits)
        eq((g.r('pw_trigger'),g.r('pw_len')),(1,1))
        g.p.stop(False)
    print('one move per trigger for Scatter and Long needle')

def homing():
    # Beads in opposite corners, one worth five. Holding still is enough.
    g=game(actors=[])
    for slot,(x,y,value) in enumerate([(8,16,1),(225,210,5)]):
        for j,v in enumerate([1,x,y,0,0,value-1]):
            g.w('beads',v,slot*8+j)
    g.step(15)
    eq(g.wax(),0)
    for frame in range(16,51):
        g.step()
        if g.wax()==6:
            break
    eq(g.wax(),6)
    g.step(40)
    eq(g.wax(),6)
    print('two pickups, six wax by tick',frame)
    g.p.stop(False)

if __name__=='__main__':
    tests={test.__name__:test for test in (combos,buttons_one,windows,bodies,volleys,quiet,homing,book_save,modifiers,grades,balance)}
    for name in sys.argv[1:] or tests:
        tests[name]()
