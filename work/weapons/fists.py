"""The wax fists. Run like speeds.py: WORK=<build> PY=python PYTHONPATH=. ./py ../../weapons/fists.py [proof ...]"""
from arms_proofs import *
from multiprocessing import Pool
from lunge import dash,far
import ledge
from bow import as_before
sys.path.insert(0,ledge.os.environ['WORK']+'/work/art/jump')
import proof_throw as throw
throw.AN+=['a blade']*99    # those aren't listed by name
LEFT,RIGHT,BIG,UP,DOWN,ROCKET=range(6)
RACE=34    # a plain room of the second area, with a floor right across it at 224

def hall(xs=(),x=100,d=0,k=BRUTE,hp=240,room=RACE,y=224,layout=1):
    g=equip(FISTS,d); g.goto(room,x,y); g.clear(); g.w('layout',layout); g.w('waves',0); g.step(12); g.clear(); g.step(2)
    for j,a in enumerate(xs): g.put(j,k,x+a*(1-2*d),y,hp,1-d,rest=250)
    for n,v in (('dir',d),('face',d),('inv',100),('glow',9)): g.w(n,v)
    g.step(3); return g
def punch(g,move,d=0,n=60,each=None):
    "One move from the ground, or the string up to it. A row for each frame."
    side='left' if d else 'right'; rows=[]
    if move==DOWN: g.w('layout',0); g.step(1)
    def keys(f):
        if move<=BIG: return ['a'] if f<14*move+2 and f%14<2 else []
        if move==UP: return ['up','a'] if f<2 else []
        if move==DOWN: return ['a'] if f<14 else ['down','b'] if f in (18,19) else ['down'] if f<40 else []
        return [side] if f in (0,1,4,5) else ['a'] if f in (7,8) else []
    for f in range(n):
        g.hold(*keys(f)); g.w('inv',100); g.step()
        rows.append({k:g.r(k) for k in ('cut','fi_move','fi_ring','fi_up','stop','shake','hit_on','px','py')})
        if each: each(g,f)
    return rows
def rises(rows,k): return sum(b[k]>a[k] for a,b in zip([{k:0}]+rows,rows))
def shine(g):
    m=g.p.memory; pal=[]
    for i in range(48,56): m[0xFF68]=i; pal.append(m[0xFF69])
    return pal
def wall(g):
    "What's on the wall and what should be."
    m=g.p.memory; bad=[]
    for i in range(1024):
        if (m[0,0x9800+i],m[1,0x9800+i])!=(m[1,0xD000+i],m[1,0xD400+i]): bad.append((i%32,i//32))
    return bad

@proof
def once():
    for d in (0,1):
        for move in range(6):
            for xs in ((24,),(16,28,42,58)):
                g=hall([a+(30 if move==ROCKET else 0) for a in xs],d=d); rows=[r for r in punch(g,move,d) if r['cut'] and r['fi_move']==move or r['stop']]
                own=rows if move not in (RIGHT,BIG) else [r for r in rows if r['fi_move']==move]
                assert rises(own,'stop')==1,(d,move,xs,[r['stop'] for r in own]); assert max(r['stop'] for r in own)==(2,2,6,3,4,3)[move]
                eq(rises(own,'shake'),int(move==BIG),f'shakes {move}')
    print('   one freeze a punch and one shake, only from the big one, for one creature and for four')

@proof
def wipes():
    # Every kind of room: beside walls, over water, signs, lamps and doors.
    with Pool(3) as p: seen=p.map(wipe,range(0,92,3),1)
    print('   the wall comes back after',sum(n for n,_ in seen),'rings in',len(seen),'rooms;',sum(not n for n,_ in seen),'of them have none')
def wipe(room):
    rings=0
    for d in (0,1):
        for move in (BIG,DOWN,LEFT):
            g=equip(FISTS,d); g.goto(room,60,100); g.clear(); g.w('waves',0); g.w('layout',1); g.step(30)
            if wall(g): continue             # this room changes its own wall
            glow=[]; up=[0]                  # and some have a glow of their own
            for _ in range(96): g.clear(); g.step(); glow.append(shine(g))
            def each(g,f): g.clear(); up[0]|=g.r('fi_up')
            punch(g,move,d,80,each); g.step(6); rings+=up[0]
            assert not wall(g) and shine(g) in glow,(room,d,move,wall(g),shine(g)); eq(g.r('fi_ring'),0)
    return rings,room

@proof
def leaves():
    # Out of the room with a ring up, and with another blade in hand.
    for stop in range(39,58,3):
        g=hall(); punch(g,BIG,n=stop); g.goto(RACE+3,60,100); g.step(30); assert not g.r('fi_ring') and not g.r('fi_up'); assert not wall(g),(stop,wall(g))
        g=hall(); punch(g,BIG,n=stop); g.w('blade',1); g.hold(); g.step(40); assert not g.r('fi_ring') and not wall(g),stop
    print('   nothing of it is left in the next room, or after a swap')

@proof
def ink():
    for d in (0,1):
        for move in (LEFT,RIGHT,UP):
            g=hall(d=d); m=g.p.memory; got=[]
            def check(_):
                if got or not g.r('hit_on') or not g.r('cut') or g.r('fi_move')!=move: return
                pts=[]
                for j in range(0,g.r('oam_i'),4):
                    y,x,t,c=m[0xC000+j:0xC004+j]
                    if not (200<=t<206 or 218<=t<240) or not y: continue
                    for v in range(16):
                        a=0x8000+t*16+2*v; bits=m[0,a]|m[0,a+1]
                        for u in range(8):
                            if bits&(128>>u): pts.append((x-8+(7-u if c&32 else u)+g.r('cam_x'),y-16+v+g.r('cam_y')))
                if pts:
                    xs,ys=zip(*pts); box=(g.r('hit_x'),g.r('hit_x')+g.r('hit_w')-1,g.r('hit_y'),g.r('hit_y')+g.r('hit_h')-1); got.append((box,(min(xs),max(xs),min(ys),max(ys))))
            g.p.hook_deregister(0,SYM['after_vblank']); register(g,0,SYM['after_vblank'],lambda c:(g.flush(),check(c)),None)
            punch(g,move,d,34); check_hooks(); box,seen=got[0]
            # Behind him there may be an arm. Ahead, above and below the box is what's drawn.
            near=d==0 and move!=UP
            err=[abs(a-b) for a,b in zip(box,seen)]; err[1 if d else 0]=0; assert max(err)<=4,(d,move,box,seen)
    print('   what hits is what shows, within 4 pixels')

@proof
def ring_hits():
    # Everyone inside the great ring is hit once, and nobody outside it.
    for d in (0,1):
        for a in range(-24,100,4):
            g=hall((a,),d=d); g.w('blade',FISTS); hits=[]
            def each(g,f): hits.append(g.a(0,'hits')); g.a(0,'x',100+a*(1-2*d)); g.a(0,'knock',0)
            rows=punch(g,BIG,d,56,each); at=next(f for f,r in enumerate(rows) if r['fi_move']==BIG and r['hit_on']); hit=hits[-1]<hits[at-1]
            if a in (-24,-20) or a>=84: assert not hit,(d,a)
            if 0<=a<=60: assert hit,(d,a)
    print('   the big one hits all of its ring')

@proof
def speeds():
    for d in (0,1):
        plain=far(dash(FISTS,None,d,n=45)[1])
        for press in (1,2,4,7,10):
            g,l=dash(FISTS,press,d,n=45); assert abs(far(l)-plain)<=1,(d,press,far(l),plain); assert any(r['cut'] for r in l)
    print('   the rocket punch goes exactly as far as the dash:',plain)

@proof
def walls():
    # Row 11 is the lowest open one. A weak wall and a weak floor, then a wall, a floor and a neighbour to be punched into.
    for left in (False,True):
        d=int(left)
        for move in (LEFT,RIGHT,BIG,ROCKET):
            g=bench({},left); at=112+(56 if move==ROCKET else 24)*(1-2*d); c=at//16
            for y in (10,11): g.w('cells',0x81,y*16+c)
            g.step(2); punch(g,move,d,60); assert not g.p.memory[SYM['cells']+11*16+c],(left,move,'the wall stands')
        g=bench({},left)
        for c in range(5,10): g.w('cells',0x81,12*16+c)
        g.step(2); punch(g,DOWN,d,60); assert not all(g.p.memory[SYM['cells']+12*16+c] for c in range(5,10)),(left,'the floor stands')
    print('   weak walls and floors give way to every punch')
def bench(rows,left=False):
    g=ledge.bench(rows,left); g.clear()
    for n,v in (('blade',FISTS),('px',112),('py',176),('dir',int(left)),('face',int(left)),('layout',1),('glow',9)): g.w(n,v)
    g.step(4); eq(g.r('blade'),FISTS); return g

@proof
def rule():
    for left in (False,True):
        d=int(left); s=1-2*d
        def hurt(rows,move,xs,down=None):
            g=bench(rows,left);
            for j,a in enumerate(xs): g.put(j,BRUTE,112+a*s,176,240,1-d,rest=250)
            g.step(2); log=hit_log(g); punch(g,move,d,20 if move!=DOWN else 40); return [bool(b&128) for _,b,_ in calls(log,'power_hit') if b&127<4]
        wall={y:'.........#......' for y in range(1,12)}     # nine cells in, two from him
        if left: wall={y:'..........#.....' for y in range(1,12)}
        for move in (LEFT,):
            eq(hurt({},move,(24,)),[False],'nothing behind it'); assert hurt(wall,move,(18,))[0],(left,'into a wall'); assert any(hurt({},move,(20,44))),(left,'into another')
        assert any(hurt({},DOWN,(6,))),(left,'into the floor')
    print('   twice as much into a wall, the floor or somebody else, and only then')

@proof
def flies():
    for d in (0,1):
        s=1-2*d; g=hall((20,),d=d,k=CRAWLER,x=60 if not d else 150); a=g.a(0,'x'); low=[255]
        punch(g,BIG,d,90,lambda g,f:low.__setitem__(0,min(low[0],g.a(0,'y')))); light=(g.a(0,'x')-a)*s
        g=hall((20,),d=d,x=60 if not d else 150); a=g.a(0,'x'); punch(g,BIG,d,90); heavy=(g.a(0,'x')-a)*s
        assert light>=48 and low[0]<=216 and 8<=heavy<light,(d,light,low,heavy)
        g=hall((16,),d=d,k=CRAWLER); low=[255]; punch(g,UP,d,40,lambda g,f:low.__setitem__(0,min(low[0],g.a(0,'y')))); assert low[0]<=200,(d,low)
    print('   a light one flies',light,'pixels and a heavy one slides',heavy,'; the uppercut takes it up',224-low[0])

@proof
def lines_kept():
    # How many frames in a row the console leaves out any part of a creature.
    worst=0
    for d in (0,1):
        for move in range(6):
            for xs in ((22,60),(22,44,66)):
                g=hall([a+30*(move==ROCKET) for a in xs],d=d); g.step(2); run=[0]*3
                def each(g,f):
                    nonlocal worst
                    o=g.p.memory[0xFE00:0xFEA0]; cut=set()
                    for y in range(16,160):
                        on=[k for k in range(0,160,4) if o[k]<=y<o[k]+16]; cut|={o[k+2]//8 for k in on[10:] if o[k+2]<16 and not o[k+3]&8}
                    for j in range(3): run[j]=run[j]+1 if j in cut else 0
                    worst=max(worst,*run); assert worst<=2,(d,move,xs,f,run)
                punch(g,move,d,70,each)
    print('   no part of two or three creatures is gone for more than',worst,'frames')

def armed(s,at=26,hits=24,kind=CRAWLER,y=176,crowd=(),stars=45,gun=FISTS):
    "on flat rock with them, somebody dazed in front of him and `crowd` behind that"
    g=equip(gun,s); g.goto(LAST,40,176,exits=(255,255,0,0)); g.clear()
    for n,v in dict(waves=0,ambush=0,abilities=255,layout=0,glow=9,px=ledge.side(60,s),py=176,dir=s,face=s,dash_rest=0).items(): g.w(n,v)
    for q in range(1,14):
        for x in range(16): g.w('cells',0x80 if q>=12 else 0,q*16+x)
    g.s=s; g.calm=set(); g.step(4); throw.foe(g,0,kind,60+at,hits,y)
    for i,x in enumerate(crowd): throw.foe(g,i+1,CRAWLER,x,200)
    if stars: g.w('dazed',stars,0); g.a(0,'open',stars)
    g.step(1); return g
def _throw(a):
    "a catch and a throw. The fist in front stays on the creature, nobody is cut for long, and nothing is late"
    s,how,crowd=a; g=armed(s,crowd=(130,146,162)[:crowd]); w=throw.way(s); worst=[0]; run={}; cut=0; gaps=set(); shown=set(); ids=set(); swung=g.r('cut_id')
    g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],lambda _:worst.__setitem__(0,max(worst[0],(g.p.memory[0xFF44]-144)%154)),None)
    keys=throw.tap(s)+[w]*3+dict(stand=[()]*24+[('b',)]*2,run=[w]*4+[w+('b',)]*2,air=[()]*4+[('a',)]*14+[('b',)]*2,up=[()]*12+[('up','b')]*2,dunk=[()]*12+[('down','b')]*2,spike=[()]*4+[('a',)]*14+[('down','b')]*2)[how]+[()]*36
    l,t=g.logic,g.t; caught=False; most=0
    for k in keys:
        q=throw.play(g,[k])[0]; ids.add(q['anim']); most=max(most,q['hurl_n'])
        if q['carry']:
            caught=True; assert not q['cut'],q
            if q['anim'].startswith(('carry','aloft','afloat')):
                # The front fist is the first three in the list.
                o=g.p.memory[0xFE00:0xFE0C]; x,y=sum(o[1::4])/3+4-g.r('feet_x'),min(o[0::4])+8-g.r('feet_y'); him=q['foes'][0]
                gaps.add((round(abs(x-him[0]+q['px'])),round(abs(y-him[1]+q['py']+8))))
        mine=throw._lines(g); run={i:run.get(i,0)+1 for i in mine}; cut=max(cut,*run.values(),0) if q['carry'] or q['throw_time'] else cut
    late=(g.t-t)-(g.logic-l); assert caught and not g.r('carry'),(a,'not caught'); eq(g.r('cut_id'),swung,'a press while he carries is a throw, no punch')
    assert not late and worst[0]<150 and cut<=2,(a,late,worst,cut); assert most==crowd or how not in ('stand','run'),(a,most)
    assert all(x<=16 and y<=10 for x,y in gaps),(a,'the fist is off him',sorted(gaps))
    # And his hands are his own again.
    c=g.r('cut_id'); throw.play(g,[('b',)]*2+[()]*12); assert g.r('cut_id')!=c,(a,'no punch after it'); return cut,worst[0]
@proof
def throws():
    with Pool(3) as p: got=p.map(_throw,[(s,h,n) for s in (0,1) for h in ('stand','run','air','up','dunk','spike') for n in (0,3)])
    print('   he throws with them every way there is: nobody gone for more than',max(c for c,_ in got),'frames, done by line',max(l for _,l in got))
    # His own punches daze: with ordinary health, who can be caught after how many. One he has just sent up, too, stays in his fist.
    for n in ('crawler','hopper','charger'):
        after=[throw._blade((FISTS,n,s,d))[1] for s in (0,1) for d in (18,26)]; assert all(after),(n,after); print('   a',n,'after',sorted(set(after)))
    for s in (0,1):
        g=armed(s,at=20,hits=200,stars=0); throw.play(g,[('up','b')]*2+[()]*8); assert g.r('fi_any') and g.a(0,'y')<170,'sent up'
        g.w('dazed',45,0); g.a(0,'open',45); g.w('cut',0); throw.play(g,[('a',)]*6); y=g.a(0,'y'); g.w('py',y); g.a(0,'x',g.r('px')+(1-2*s)*14); g.w('dash_rest',0); o=throw.play(g,throw.tap(s)+[throw.way(s)]*14)
        held=[(q['foes'][0][0]-q['px'],q['foes'][0][1]-q['py']) for q in o if q['carry']>8]; assert held and all(abs(x)<=8 and -34<=y<=-18 for x,y in held),(s,held,o[-1])

@proof
def icons():
    "the bow and the fists on the floor look like themselves, and the blade he holds keeps its flames or its marks"
    B,I=16,18; sheet=lambda t: BANK['arc_data']*0x4000+SYM['arc_data']-0x4000+16*t; rom=open(ROOT+'.gbc','rb').read()
    def shown(g,x):
        "the picture of what lies at `x`: the tiles its two sprites show, as they are now"
        m=g.p.memory; o=[(m[0xFE00+4*i],m[0xFE01+4*i],m[0xFE02+4*i],m[0xFE03+4*i]) for i in range(40)]; at=x-g.r('cam_x')
        t=sorted((a[1],a[2]) for a in o if a[3]&8 and at<=a[1]-8<at+16 and a[2]>=I and 0<a[0]<160)
        return b''.join(bytes(m[1,0x8000+16*n:0x8020+16*n]) for _,n in t)
    def art(i): t=I+4*i if i<16 else 118+4*(i-16); return rom[sheet(t):sheet(t+4)]
    def own(g,b): m=BANK['weapon_marks']*0x4000+SYM['weapon_marks']-0x4000+160*b; return bytes(g.p.memory[1,0x8000+16*118:0x8000+16*128])==rom[m:m+160]
    def lie(g,*ids):
        for j in range(2): g.a(j,'kind',0)
        for j,i in enumerate(ids): g.put(j,WEAPON,(130,150)[j],224,i,rest=0)
        g.step(6)
        for j,i in enumerate(ids): eq(shown(g,(130,150)[j]),art(i),(ids,'floor',i))
    for b in (0,2,3,7):
        g=equip(b); g.goto(RACE,60,224); g.clear(); g.w('waves',0); g.w('layout',1); g.w('glow',9); g.step(12); g.clear(); g.step(4); assert own(g,b),(b,'before')
        lie(g,(b+1)%8,8); lie(g,B,FISTS); assert own(g,b),(b,'with both on the floor')
        g.press('start',n=3); g.step(40); g.press('right',n=3); g.step(40)
        eq([bytes(g.p.memory[1,0x8000+16*(118+4*k):0x8000+16*(122+4*k)]) for k in (0,1)],[art(B),art(FISTS)],'on their page')
        g.press('start',n=3); g.step(40); assert own(g,b),(b,'after the page')
        for j,i in enumerate((B,FISTS)): eq(shown(g,(130,150)[j]),art(i),('after the page',i))
        lie(g,8,(b+2)%8); lie(g,FISTS); assert own(g,b)
        # He takes them, and what he held lies there as itself. Then the other way round.
        for take,left in ((FISTS,b),(b,FISTS)):
            g.w('layout',0); g.w('px',130); g.step(3); g.press('up',n=2); g.step(8); eq(g.r('blade'),take); x=next(g.a(j,'x') for j in g.find(WEAPON)); eq(shown(g,x),art(left),('left there',left))
            g.w('px',60); g.a(g.find(WEAPON)[0],'x',130); g.step(4)
        assert own(g,b),(b,'taken back')
    print('   Pin, Match, Scissors and hammer keep theirs beside the bow and the fists, through the pages and a swap')

@proof
def patience():
    print('   in a crowd of six nobody is gone for more than',max(crowd(FISTS,s) for s in ((0,1,3,6,9,11),range(6))),'frames')

@proof
def found():
    f=rootwell(1); f.w('run_found',0,2); f.step(1); f.clear(); f.w('inv',255); f.put(0,K['tough_hopper'],120,80,0,0); f.step(30)
    eq([(f.a(j,'hits'),f.p.memory[0xDD02+j*16]) for j in f.find(WEAPON)],[(FISTS,f.r('run_level'))],'the first tough hopper leaves them'); eq(f.r('run_found',2)&2,2)
    # A treasure room is what it is by the seed: go on until one holds a weapon.
    for seed in range(40):
        g=G(boot=150); g.w('run_seed',seed); g.crossing(1); at=[i for i in range(16) if g.r('run_nodes',8*i)==TREASURE]
        if not at: continue
        g.walk(at[0])
        if g.r('run_reward')==1: break
    else: raise AssertionError('no treasure is a weapon')
    def offer(*ids,combo=0):
        g.w('run_found',sum(1<<i for i in ids if i<8)); g.w('run_found',sum(1<<i-8 for i in ids if 8<=i<16),1); g.w('run_found',2*(FISTS in ids)|combo,2); g.step(1); g.walk(0); g.walk(at[0]); return g.r('run_offer')
    eq([offer(0,8),offer(0,8,FISTS),offer(0,8,11,FISTS)],[FISTS,11,12],'treasure gives what he has never had, these first'); eq(offer(0,8),FISTS); look=g.find(WEAPON); eq([g.a(i,'hits') for i in look],[FISTS])
    # Their combo is a bit of the same three bytes, and no weapon.
    for ids in ((0,8),(0,8,FISTS),(0,8,11,FISTS)): eq(offer(*ids,combo=128),offer(*ids),ids); eq(g.r('run_pool',2)&128,0)
    print('   a tough hopper leaves them, and the first weapon among the treasure is them')

BIT=1<<29    # their combo in the book
def book(g): return sum(g.r('power_book',i)<<8*i for i in range(3))&0x7FFFFF|(g.r('run_version')>>4)<<23|(g.r('power_book',2)>>7)<<27|(g.r('run_version')>>3&1)<<28|(g.r('run_found',2)>>7)<<29
def signed(d=0):
    "hook, hook, uppercut, and down on it out of the air, as a player presses it"
    g=hall((22,),d=d,layout=0); side='left' if d else 'right'
    for f in range(90):
        g.hold(*(['b'] if f in (2,3,16,17) else ['up','b'] if 32<=f<34 else ['a',side] if 46<=f<56 else ['down','b'] if 60<=f<62 else [side] if 56<=f<60 else [])); g.step()
        if book(g)&BIT: return g,f
    return g,None
@proof
def signature():
    for d in (0,1):
        g,f=signed(d); assert f,(d,'no combo',[g.r('pw_kind',0)],book(g)); eq(g.r('pw_match'),29); eq(book(g)&~BIT&~0x7FFFFF,0,'nobody else\'s place'); assert g.wax()>=10,g.wax()
    # Nobody else's hands know it, and theirs know no other blade's.
    print('   hook, hook, uppercut and dive is theirs, by frame',f)

@proof
def kept():
    names=('blade','run_blade_level','run_blade_temper')
    def of(m): h=G(ram=m,boot=200); return tuple(h.r(n) for n in names)+(book(h)&BIT>0,h.r('run_found',2)&127,h.r('run_version')&15)
    g,_=signed(); g.w('run_blade_level',3); g.w('run_blade_temper',5); g.w('run_found',g.r('run_found',2)|2,2); g.step(1)
    cuts=[]; g.p.hook_register(BANK['rx_poke'],SYM['rx_poke'],lambda _:cuts.append(bytes(g.p.memory[0xA000:0xA400])+bytes(0x1C00)),None)
    was=of(ram(g)); g.walk(1); now=of(ram(g))
    eq(was,(FISTS,1,0,False,2,4)); eq(now,(FISTS,3,5,True,2,4))
    cuts=list(dict.fromkeys(cuts)); assert len(cuts)>8,len(cuts)
    for m in cuts: assert of(m) in (was,now),of(m)
    # Every kind there has been: from before the third byte, before the throw, before the fists, and one with all of it.
    names=names+('run_oils','masks','glow'); rest=lambda h:[h.r(n) for n in names]+[h.r('run_found',i) for i in (0,1)]
    for third,top,want in ((0,0xF0,0),(1,0xF0,1),(1,0xF8,1),(0x83,0xF8,0x83)):
        g.w('run_found',0xA5); g.w('run_found',0x5A,1); g.w('run_found',third,2); g.w('run_version',top|4)
        for i in range(3): g.w('power_book',127 if i==2 and top==0xF0 else 255,i)
        g.step(1); g.walk(2); g.walk(1); m=ram(g); all29=book(g); eq(all29.bit_count(),27+2*(top==0xF8)+(third>127))
        h=G(ram=m,boot=200); eq((book(h),h.r('run_found',2),rest(h)),(all29,want,rest(g)),(hex(third),hex(top)))
        h=G(ram=as_before(m),boot=200); eq((book(h),h.r('run_found',2),h.r('run_pool',2),h.r('run_version')&7,rest(h)),(all29&0x87FFFFF,0,0,4,rest(g)),('older',hex(third),hex(top)))
    print('  ',len(cuts),'moments to cut the power, each with the save before or the one after, whole')

if __name__=='__main__':
    T=[once,throws,icons,wipes,leaves,ink,ring_hits,speeds,walls,rule,flies,lines_kept,patience,found,signature,kept]
    for f in T:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f(); print('ok  ',f.__name__,flush=True)
