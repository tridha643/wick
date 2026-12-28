"""Proofs on the real ROM. ./py proofs.py [name...]"""
from klib import *
import io,itertools,re,traceback,ledge,poolview
from collections import Counter
from ledge import LAST
WAKING,LAMP_ROOM,HALL,PIT,GREAT_HALL=range(92,97)
YARD=len(poolview.names()); STANDS=YARD+1; ARENA=YARD+7 # rooms of their own, so no real room has to stay as it is for these
def arena(boot=150,room=ARENA,x=60,y=80,**k):
    "a room with nobody in it. He has 4 flames of 6, and two may attack at once, as after the first run"
    g=G(boot=boot,**k); g.goto(room,x,y); g.clear(); g.w('masks',4); g.w('run_novice',0); g.w('inv',0); g.w('smoulder',0); g.step(2); return g
def eq(a,b,m=''): assert a==b,f'{m}: got {a!r}, wanted {b!r}'
T=[]; Q=4 # health and damage count in quarters of a flame, or of a plain hit
LEDGE=1
def proof(f): T.append(f); return f
@proof
def a_hook_that_throws_fails_its_proof():
    g=arena()
    def bad(_): assert not 'right'
    g.p.hook_register(BANK['camera'],SYM['camera'],bad,None); said=''
    try: g.step(60)
    except HookError as e: said=str(e)
    assert 'bad at proofs.py' in said,said
@proof
def masonry_between_attacker_and_hero():
    for px,py,x,y in [(100,176,100,128),(100,128,100,176),(125,176,96,176),(99,176,128,176)]:
        g=ledge.bench({}); m=g.p.memory
        for row in range(1,12):
            for col in range(16):
                solid=row==9 if x==px else col==7
                g.w('cells',128 if solid else 0,row*16+col)
        def contact(_):
            i=((m[SYM['m_y']]+8)&240)+((m[SYM['m_x']]+8)>>4)
            assert m[SYM['cells']+i]<128,(kind,i)
        g.p.hook_register(BANK['lose_mask'],SYM['lose_mask'],contact,None)
        g.w('inv',0); g.w('arrival',0); g.w('masks',6); g.w('begun',1); g.w('run_novice',0); g.step(3)
        saved=io.BytesIO(); g.p.save_state(saved)
        for kind in range(1,SMOKE+1):
            if kind==K['straw_dummy']: continue
            saved.seek(0); g.p.load_state(saved)
            g.w('px',px); g.w('py',py); g.put(0,kind,x,y,200,int(x>px),0); g.step(140)
            if kind not in (K['wisp'],SMOKE): eq(g.r('masks'),6,(kind,px,py))
@proof
def swing_hits_each_creature_once():
    g=arena(); g.put(0,CRAWLER,84,80,20,1); g.put(1,CRAWLER,86,80,20,1); g.step(1)
    g.hold('b'); g.step(4); g.hold(); g.step(10)
    eq([g.a(0,'hits'),g.a(1,'hits')],[20-2*Q]*2,'each lost 2 once'); eq(g.r('glow'),1,'one glow a swing')
@proof
def first_slash_on_press_frame():
    g=arena(); g.hold('b'); g.step(1)
    if g.r('cut')==0: g.step(1);
    assert g.r('cut') in(1,2)
    # exact: count logic frames from the press being read to the swing
    for d in range(6):
        g=arena(); g.step(d); log=[]
        def h(_): log.append((g.p.memory[SYM['press']]&0x10,g.p.memory[SYM['cut']]))
        g.p.hook_register(BANK['camera'],SYM['camera'],lambda c: log.append((g.p.memory[SYM['keys']]&0x10,g.p.memory[SYM['cut']])),None)
        g.hold('b'); g.step(4); first=[c for k,c in log if k][0]; eq(first,1,'swing on the frame A is read')
@proof
def roll_starts_on_press_and_cancels_slash():
    g=arena(); log=[]
    g.p.hook_register(BANK['camera'],SYM['camera'],lambda c: log.append((g.p.memory[SYM['keys']]&0x20,g.p.memory[SYM['roll_time']],g.p.memory[SYM['cut']])),None)
    g.press('b',n=2); g.step(1); n=g.r('cut_next'); g.hold('down','a','right'); g.step(3)
    eq([ (r,c) for k,r,c in log if k][0],(24-1,0),'rolling, slash gone'); eq(g.r('cut_next'),n,'chain place kept')
@proof
def roll_distance_and_rest():
    g=arena(x=20); x=g.r('px'); g.hold('down','a'); g.step(2); g.hold('down')
    n=0; xs=[]
    while g.r('roll_time') and n<60: g.step(1); n+=1
    print('   roll frames',n+1,'px',g.r('px')-x); g.hold(); r=g.r('roll_wait'); assert 20<=r<=22,r
    g.press('down','a',n=2); eq(g.r('roll_time'),0,'no second roll while resting')
@proof
def slash_straight_out_of_roll_is_critical():
    g=arena(); g.put(0,CRAWLER,130,80,30,1); g.step(1); g.hold('down','a','right'); g.step(3); g.hold(); g.step(9); assert g.r('roll_time')
    g.hold('b'); g.step(2); eq(g.r('roll_time'),0); assert g.r('cut') and g.r('cut_crit')==1; g.hold(); g.step(12); print('   hits',30-g.a(0,'hits'))
    eq(30-g.a(0,'hits'),4*Q,'double damage')
@proof
def roll_goes_through_creatures_unhurt():
    g=arena(); g.put(0,CRAWLER,90,80,30,1); g.put(1,FLY,100,78,30,1); g.step(1); g.hold('down','a','right'); g.step(3); g.hold('right'); g.step(16)
    eq(g.r('masks'),4); assert g.r('px')>100
@proof
def iframes_block_second_hit():
    g=arena(); g.put(0,CRAWLER,62,80,30,1); g.put(1,CRAWLER,64,80,30,1); g.step(25); eq(g.r('masks'),3); g.w('px',60); g.a(0,'x',60); g.step(20); eq(g.r('masks'),3)
@proof
def pogo_off_enemy():
    g=arena(); g.put(0,CRAWLER,60,80,30,1); g.w('py',36); g.w('vy',0); g.w('inv',0); g.step(1); g.hold('down'); hit=0
    for f in range(40):
        if 78-g.r('py')<18 and not hit: g.hold('down','b'); hit=1
        g.step(1)
        if g.r('bounce'): break
    assert g.r('bounce'); y=g.r('py'); g.hold('down'); g.step(16); print('   rose',y-g.r('py')); assert y-g.r('py')>=20; eq(g.r('masks'),4)
@proof
def pogo_off_spikes():
    g=G(boot=150); g.goto(PIT,108,90); g.clear(); g.w('masks',4); g.w('inv',0); g.w('px',108); g.w('py',100); g.w('vy',10); hit=0; n=0; g.hold('down')
    for f in range(160):
        g.step(1)
        if g.r('vy')<128 and g.r('py')>112 and not hit: g.hold('down','b'); hit=1
        elif hit and g.r('bounce'): n+=1; hit=0; g.hold('down'); g.step(8)
    print('   bounces',n); assert n>=2; eq(g.r('masks'),4)
@proof
def three_hits_buy_one_heal():
    g=arena(); g.put(0,BRUTE,82,80,200,1); g.step(1)
    for i in range(3): g.press('b',n=3); g.step(24); g.a(0,'x',82); g.a(0,'rest',200); g.w('px',60); g.w('inv',0); g.step(1)
    eq(g.r('glow'),3); g.clear(); g.w('masks',2); g.w('smoulder',0); g.step(30); g.hold('down','b'); g.step(70); eq((g.r('masks'),g.r('glow')),(3,0))
@proof
def held_input_on_recovery():
    for mode in ('hit','roll','cancel','heal','resume'):
        g=arena(x=42); g.w('glow',9); g.step(2)
        if mode=='resume': g.hold('down','b'); g.step(30); assert g.r('kindle')
        if mode in ('roll','cancel'): g.hold('down','a'); g.step(4); assert g.r('roll_time')
        else:
            g.put(0,CRAWLER,50,80); g.step(4); g.clear(); assert g.r('stagger')
            if mode=='heal': g.step(10) # already airborne
        heal=mode in ('heal','resume')
        g.hold(*(('down','b') if heal else ('left','b') if mode=='cancel' else ('left',)))
        for i in range(45):
            g.step()
            if not (g.r('roll_time') or g.r('stagger') or heal and not g.r('ground')): break
        assert i<44,mode
        if heal: eq(fields(g,'kindle','cut','embers'),(1,0,0),mode)
        else: eq(g.r('face'),1,mode)
        if mode=='cancel': eq(fields(g,'cut','cut_face'),(1,1))
@proof
def hit_cancels_heal():
    g=arena(); g.w('glow',9); g.w('masks',3); g.step(2); g.hold('down','b'); g.step(30); assert g.r('kindle')
    g.put(0,CRAWLER,64,80,30,1); g.step(6); eq(g.r('kindle'),0); g.hold(); g.clear(); g.step(60); eq(g.r('masks'),2,'released during hit'); eq(g.r('embers'),0,'and no shot')
@proof
def tap_never_shoots_hold_never_slashes_twice():
    for n in(1,2,4,8,11):
        g=arena(); g.w('glow',9); g.step(1); i=g.r('cut_id'); g.press('b',n=n); g.step(20); eq((g.r('glow'),g.r('embers')),(9,0),f'tap of {n}'); eq((g.r('cut_id')-i)&255,1,f'tap of {n} slashes')
    g=arena(); g.w('glow',9); g.step(1); i=g.r('cut_id'); log=[]
    g.p.hook_register(BANK['add_shot'],SYM['add_shot'],lambda c: log.append(g.logic),None); s=g.logic; g.hold('b'); g.step(60); g.hold()
    eq((g.r('cut_id')-i)&255,1,'one slash'); print('   shots at',[x-s for x in log]); assert len(log)>=5
@proof
def heal_press_never_shoots():
    g=arena(); g.w('glow',2); g.step(1); g.hold('down','b'); g.step(90); g.hold(); eq((g.r('glow'),g.r('embers')),(2,0))
    g=arena(); g.w('glow',9); g.w('masks',3); g.step(1); g.hold('right','b'); g.step(8); g.hold('right','down','b'); g.step(60); eq(g.r('masks'),3,'a gun press never heals')
@proof
def smoulder_relights_after_three_hits():
    g=arena(); g.put(1,BRUTE,82,80,200,1); g.w('masks',3); g.w('smoulder',120); g.w('relight',3); g.step(1)
    for i in range(3): eq(g.r('masks'),3); g.press('b',n=3); g.step(15); g.w('px',60)
    eq(g.r('masks'),4)
@proof
def air_slash_hangs():
    def fall(hit):
        g=arena()
        if hit: g.put(0,BRUTE,80,36,40,1); g.a(0,'open',90)
        g.w('py',30); g.w('vy',0); g.press('b',n=2); g.step(10); return g.r('py')
    a,b=fall(0),fall(1); print('   fell',a-30,'vs',b-30); assert a-b>=6
@proof
def kill_pays_and_body_hurts():
    g=arena(); g.put(0,CRAWLER,84,80,2,1); g.put(1,CRAWLER,120,80,20*Q,1); g.w('roll_wait',22); g.w('dashed',1); g.step(1); g.press('b',n=3); g.step(8)
    eq(g.r('glow'),2,'hit + kill'); assert g.r('haste')>30; eq(g.r('roll_wait'),0); g.step(16); eq(g.a(0,'kind'),0); eq(g.a(1,'hits'),16*Q)
@proof
def clash_then_execute():
    g=arena(); g.put(0,CRAWLER,88,80,30,1); g.a(0,'state',2); g.a(0,'wait',10); g.step(1); g.press('b',n=3); g.step(8)
    eq((g.a(0,'state'),g.r('masks')),(4,4),'broken, unhurt'); eq(g.a(0,'hits'),30); eq(g.r('glow'),1)
    g.step(8); g.press('b',n=3); g.step(30); eq(g.r('glow'),4,'three more'); assert g.a(0,'kind')==0 or g.a(0,'state') in(5,6)
@proof
def speed():
    g=arena(room=GREAT_HALL,x=100,y=176); g.w('waves',0); worst=[0]; bad=[]
    def end(_):
        ly=g.p.memory[0xFF44]; w=(ly-144)%154; worst[0]=max(worst[0],w)
    def vb(_):
        ly=g.p.memory[0xFF44]
        if ly<144: bad.append(ly)
    g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],end,None)
    g.p.hook_register(BANK['add_wax'],SYM['add_wax'],lambda c:None,None)
    drops=0
    for rnd in range(6):
        for i,(k,x) in enumerate([(CRAWLER,70),(CRAWLER,120),(FLY,80),(NEEDLEFLY,130),(BRUTE,140),(CRAWLER,60)]): g.put(i,k,x,176 if k in(CRAWLER,BRUTE) else 140,30,1,rest=1)
        g.w('masks',4); g.w('inv',100); g.w('glow',9); g.w('px',100); g.w('py',176)
        for i in range(8):
            for j,v in enumerate((1,100+i*3,150,1,1)): g.w('beads',v,i*8+j)
        for i in range(4):
            for j,v in enumerate((40,110,100+i*8,0,0)): g.w('shots',v,i*8+j)
        g.step(1); l=g.logic; t=g.t
        for f in range(40):
            if f%13==0: g.hold('b','right')
            if f%13==5: g.hold('right')
            g.step(1)
            if f==14 and rnd==2: g.shots.append(g.p.screen.image.convert('RGB').copy())
        d=40-(g.logic-l); drops+=max(0,d)
    worst[0]+=20*32/456  # copies PyBoy does for free: the HUD and a full hero frame
    print('   worst logic ends %.0f'%worst[0],'of 154 lines; dropped',drops); assert drops==0; assert worst[0]<150
@proof
def layout_two():
    g=arena(); g.p.button('start'); g.step(8); eq(g.p.memory[SYM['page_up']],1); g.p.button('left'); g.step(6); g.p.button('a'); g.step(6); g.p.button('start'); g.step(8); eq((g.p.memory[SYM['page_up']],g.r('layout')),(0,1))
    i=g.r('cut_id'); g.press('a',n=3); g.step(20); eq((g.r('cut_id')-i)&255,1); eq(g.r('ground'),1,'A slashes, no jump')
    g.press('up',n=12); assert not g.r('ground'); g.step(50); eq(g.r('ground'),1)
    g.w('glow',9); g.step(1); g.hold('b'); g.step(4); eq((g.r('glow'),(g.r('cut_id')-i)&255),(8,1),'B shoots at once'); g.hold(); g.step(20)
    g.press('down','b',n=2); assert g.r('roll_time'); g.hold(); g.step(60); eq(g.r('glow'),8)
    g.w('masks',2); g.w('glow',3); g.step(1); g.hold('down','a'); g.step(70); eq(g.r('masks'),3); g.hold()
    g.press('up',n=3,then=('up',)); g.step(90); eq(g.r('ground'),1,'holding Up jumps once')
    g.hold('up');

def ram(g):
    g.p.memory[0]=0x0A; b=bytes(g.p.memory[0xA000:0xC000]); g.p.memory[0]=0; return b
@proof
def every_exit_leads_back():
    g=G(boot=150)
    for a in range(4):
        g.walk(a); g.clear(); g.w('waves',0); g.w('masks',4); g.w('inv',255); g.step(2); rr=g.r('room_right'); b=g.r('room_bottom'); eq(g.r('room'),WAKING+a)
        # stand in the right doorway, walk out, and walk straight back
        y=next(y for y in range(b,0,-16) if g.p.memory[0xC700+(y&0xF0)+(rr>>4)]<0x80)
        g.w('px',rr-20); g.w('py',y); g.w('vy',0); g.w('inv',255); g.step(4)
        g.hold('right'); n=0
        while g.r('room')==WAKING+a and n<120: g.step(1); n+=1
        eq((g.r('room'),g.r('run_node')),(WAKING+a+1,a+1),'right'); g.hold(); g.step(40); g.clear(); g.w('waves',0); g.w('ambush',0); g.step(4); g.w('inv',255); assert g.r('px')<24,g.r('px')
        g.hold('left'); n=0
        while g.r('room')==WAKING+a+1 and n<120: g.step(1); n+=1
        eq((g.r('room'),g.r('run_node')),(WAKING+a,a),'back'); g.hold(); g.step(40); assert g.r('px')>rr-24; assert g.r('ground')
    # and in a whole area as the run lays it out: each door but one from a rest room leads to one that leads back
    g.crossing(1); area=g.nodes(); print('   Rootwell',[(k,['%02X'%e for e in x]) for k,x in area.values()]); assert len(area)>=10; back={0:1,1:0,2:3,3:2}
    for n,(kind,exits) in area.items():
        for side,to in enumerate(exits):
            if to<0x80 and area[to][0]!=REST: eq(area[to][1][back[side]] in (n,)+tuple(m for m in area if area[m][1][side]==to),True,f'node {n}, side {side}, to {to}')
def die(g):
    g.w('masks',1); g.w('inv',0); g.w('smoulder',0); g.w('px',60); g.step(1); g.put(5,CRAWLER,60,g.r('py'),30,1)
    n=0
    while not g.r('asleep') and n<200: g.step(1); n+=1
    assert g.r('asleep'); n=0
    g.step(32); g.p.button('a')
    while g.r('asleep') and n<600: g.step(1); n+=1
    g.step(40)
def rootwell(node=0,**k):
    "a fresh run in its first area, in a room with nobody in it"
    g=G(boot=150,**k); g.crossing(1); g.walk(node); g.clear(); g.w('waves',0); g.w('ambush',0); g.w('run_novice',0); g.step(2)
    for _ in range(60):
        if g.r('ground'): return g
        g.step(1)
    raise AssertionError('never lands')
def node_of(g,kind): return next(n for n,(k,_) in g.nodes().items() if k==kind)
def beat(g,s):
    "slashes the smoke in slot `s` until it's gone"
    # Space hits beyond the combo window so JUGGLE wax cannot mask a smoke payout error.
    for n in range(40):
        if g.a(s,'kind')!=SMOKE: return
        g.a(s,'x',g.r('px')+20); g.a(s,'y',g.r('py')-2); g.a(s,'state',0); g.a(s,'rest',200); g.w('inv',200); g.w('dir',0); g.press('b',n=3); g.step(55)
    raise AssertionError('the smoke is still there')
@proof
def no_altar_over_a_death():
    g=G(boot=150); g.crossing(); g.walk(0x81,3); calls=[]
    g.p.hook_register(BANK['bow_altar'],SYM['bow_altar'],lambda _:calls.append(g.r('room')),None)
    g.clear(); g.w('masks',1); g.w('inv',0); g.w('smoulder',0); g.w('px',60); g.step(4)
    g.put(5,CRAWLER,60,g.r('py'),30,1); g.step(48)
    assert g.r('asleep') and not calls,calls
@proof
def death_leaves_wax_and_weapon_with_the_smoke():
    g=rootwell(); g.w('wax',3,3); g.w('wax',4,2); g.w('glow',5); g.put(0,WEAPON,g.r('px'),g.r('py'),0,0); g.a(0,'hits',1); g.q+=[(0xDD02,2),(0xDD03,4)]; g.step(3); g.press('up',n=2); g.step(3); eq((g.r('blade'),g.r('run_blade_level'),g.r('run_blade_temper')),(1,2,4))
    die(g); eq((g.wax(),g.r('glow'),g.r('blade'),g.r('run_blade_level'),g.r('masks')),(0,0,0,1,g.r('masks_max')),'the next candle has nothing')
    eq((g.r('run_smoke_area'),g.r('smoke_blade'),g.r('run_smoke_blade_level'),g.r('run_smoke_blade_temper')),(1,1,2,4)); kept=g.wax('smoke_wax'); assert 0<=kept<=43 and g.r('run_met')&2,(kept,'the first death fills the bank')
    # another death's wax, after the first: all but the bank's share stays with the smoke
    g.w('smoke_wax',3,3); g.w('smoke_wax',4,2); g.crossing(1); eq(g.find(SMOKE),[]); g.walk(node_of(g,LAMPS)); s=g.find(SMOKE); eq(len(s),1,'the smoke is there'); s=s[0]; l=g.find(LAMP)[0]; assert g.a(l,'y')-g.a(s,'y')>=30,'above the lamp'
    g.w('px',g.a(l,'x')); g.w('py',g.a(l,'y')); g.w('vy',0); g.step(1); was=g.wax(); beat(g,s)
    eq((g.wax()-was,g.wax('smoke_wax'),g.r('run_smoke_area')),(43,0,0)); w=g.find(WEAPON); eq(len(w),1,'its weapon'); w=w[0]; eq((g.a(w,'hits'),g.p.memory[0xDD02+w*16],g.p.memory[0xDD03+w*16]),(1,2,4),'as it was')
@proof
def dying_twice_loses_it():
    g=rootwell(); g.w('run_met',255); g.w('wax',7,3); g.step(1); die(g); first=g.wax('smoke_wax'); assert 0<first<=7,first
    g.crossing(1); g.clear(); g.w('wax',2,3); g.step(2); die(g); assert g.wax()==0 and 0<g.wax('smoke_wax')<=2,(first,g.wax('smoke_wax'))
@proof
def lamp_rests_saves_and_lights():
    g=rootwell(); g.walk(node_of(g,LAMPS)); room,node=g.r('room'),g.r('run_node')
    def rest(wax):
        l=g.find(LAMP)[0]; g.w('resting',0); g.w('px',g.a(l,'x')-13); g.w('py',g.a(l,'y')); g.w('vy',0); g.w('masks',2); g.w('wax',wax,3); g.step(4); assert g.r('near_lamp'); g.press('up',n=2); g.step(30); eq((g.r('masks'),g.r('resting')),(g.r('masks_max'),1)); return ram(g)
    m=rest(5); warm=g.r('run_state',node); assert warm&16,'the lamp stays lit'
    here=lambda h:(h.r('room'),h.r('run_node'),h.wax(),h.r('resting'))
    h=G(ram=m,boot=200); eq(here(h),(room,node,5,0),'after a restart, at the doorway he came by'); eq(h.r('run_state',node),warm)
    # one copy broken, either way. They lie 0x200 apart, and the third byte counts up
    m=rest(6); newest=1 if (m[2+512]-m[2])&128==0 else 0
    for broken in (0,1):
        k=bytearray(m); k[broken*512+14]^=0x10; h=G(ram=bytes(k),boot=200); eq((h.r('room'),h.wax()),(room,5 if broken==newest else 6),f'copy {broken} broken')
    k=bytearray(m); k[14]^=1; k[512+14]^=1; h=G(ram=bytes(k),boot=200); eq((h.r('room'),h.wax(),h.r('masks')),(WAKING,0,6),'both broken: a fresh start')
@proof
def layout_is_saved():
    g=arena(); g.p.button('start'); g.step(8); g.p.button('left'); g.step(6); g.p.button('a'); g.step(6); g.p.button('start'); g.step(8); h=G(ram=ram(g),boot=200); eq(h.r('layout'),1)
def living(g): return [i for i in range(12) if 0<g.a(i,'kind')<SMOKE and g.a(i,'state') not in(5,6)]
def fight_it_out(g):
    "kills everyone, wave after wave. How many waves there were, and the most alive at once"
    # g.m and g.r read the same end-of-frame snapshot, even while the next frame is opening doors.
    seen=set(); most=0; shut=[a for a in range(0xC700,0xC7E0) if g.m(a)==0x85]
    for f in range(4000):
        g.w('inv',50); live=living(g); most=max(most,len(live))
        if g.r('ambush'): seen.add(g.r('waves')); shut=shut or [a for a in range(0xC700,0xC7E0) if g.m(a)==0x85]; assert shut and all(g.m(a)==0x85 for a in shut),'doors shut'
        if g.r('rain') and not g.r('ambush'): break
        if f%40==39:
            for i in live: g.a(i,'hits',0)
        g.step(1)
    print('   waves seen',sorted(seen),'most alive',most); assert g.r('rain'),'nothing fell'; g.step(8); eq([a for a in shut if g.p.memory[a]==0x85],[],'doors open'); return seen
@proof
def ambush_runs_and_pays():
    # the opening's: three waves and some wax
    g=G(boot=150); g.walk(4); g.w('px',60); g.w('py',176); eq(fight_it_out(g)>={1,2,3},True,'three waves'); g.step(90); assert g.wax()>=14,g.wax()
    g.walk(3); g.walk(4); g.step(80); eq(g.r('ambush'),0,'stays clear')
    # the run's own: wax for coming out unhurt, and a choice of two that waits until one is taken
    g=G(boot=150); g.crossing(1); at=node_of(g,AMBUSH); g.walk(at); g.w('px',(g.r('room_right')+16)//2); eq((g.r('run_reward'),len(g.find(WEAPON))),(2,0),'nothing before the fight'); offer=[g.r('run_offer',i) for i in (0,1)]; was=g.wax(); fight_it_out(g); eq(g.r('rain')>0,True)
    g.step(200); assert g.wax()-was>=15,(was,g.wax()); here=lambda:[(g.a(i,'x'),g.a(i,'y'),g.a(i,'hits')) for i in g.find(WEAPON)]; two=here(); eq([k for _,_,k in two],offer,'both offers'); assert abs(two[0][0]-two[1][0])>=32 or two[0][1]!=two[1][1],two
    g.walk(0); g.walk(at); g.step(30); eq((g.r('ambush'),here()),(0,two),'still there after a walk')
    # taking one: the other goes, and the old weapon lies in its place
    x,y,k=two[1]; slot='blade' if k in BLADES else 'ember'; old=g.r(slot); g.w('px',x); g.w('py',y); g.w('vy',0); g.step(4); g.press('up',n=2); g.step(6); eq((g.r(slot),g.r('run_'+slot+'_level'),here(),g.r('run_reward')),(k,g.r('run_level'),[(x,y,old)],0))
    g.walk(0); g.walk(at); eq(here(),[],'paid once')
@proof
def tough_ones_drop_weapons_once():
    drops=0; f=rootwell(1)
    def kill(g,kind,want):
        g.clear(); g.w('inv',255); g.put(0,kind,120,80,0,0); g.step(30); got=[(g.a(j,'hits'),g.p.memory[0xDD02+j*16]) for j in g.find(WEAPON)]; assert got in ([],[(want,g.r('run_level'))]),got; return len(got)
    f.w('run_found',0); f.w('run_found',0,1); f.step(1)
    for k,w in ((BRUTE,2),(NEEDLEFLY,1)): eq(kill(f,k,w),1,'the first of its kind drops it')
    # `kill` is the power file's to call, and the dice go by it
    for i in range(40): f.w('run_kills',i,2); f.w('run_kills',i); drops+=kill(f,BRUTE,2)
    print('   after that',drops,'of 40'); assert 3<=drops<=18,drops
    # never one he's holding, and none in the opening
    f.w('blade',2); f.w('run_found',0); f.step(1); eq(kill(f,BRUTE,2),0,'he has it')
    g=arena(room=HALL); g.w('run_found',0); g.step(1); eq(kill(g,BRUTE,2),0,'not in the opening')
@proof
def cleared_room_stays_clear_for_the_run():
    g=G(boot=150); there=lambda:len([i for i in g.find(CRAWLER) if g.a(i,'state') not in (5,6)]); eq(there(),3); g.a(g.find(CRAWLER)[-1],'hits',0); g.step(60); assert 0<there()<3; g.walk(1); g.walk(0); eq(there(),3,'half a fight is none')
    for i in g.find(CRAWLER): g.a(i,'hits',0)
    g.step(60); g.walk(1); g.walk(0); eq(there(),0); g.walk(1); l=g.find(LAMP)[0]; g.w('px',g.a(l,'x')); g.w('py',g.a(l,'y')); g.step(3); g.press('up',n=2); g.step(20); eq(g.r('resting'),1); g.walk(0); eq(there(),0,'a rest brings nobody back')
    h=G(ram=ram(g),boot=200); h.walk(0); eq(len(h.find(CRAWLER)),0,'nor does the power switch')
def light_the_great_lamp(g):
    g.walk(4); g.clear(); g.w('waves',0); g.step(2); g.w('run_state',2,4); g.w('ambush',0); g.walk(3); g.walk(4); i=g.find(GREAT)[0]; g.a(i,'hits',1); g.w('px',100); g.w('py',80); g.w('vy',0); g.w('inv',255); g.step(4); g.press('b',n=3); g.step(300)
@proof
def great_lamp_lights_the_area():
    g=G(boot=150); light_the_great_lamp(g); eq(g.r('lit'),1); eq(g.p.memory[0xC7AD],0,'gate open'); eq(len(g.find(FIRE)),1); g.shot(); g.shots[0].save(HERE+'/lit.png')
    h=G(ram=ram(g),boot=200); eq((h.r('room'),h.r('lit'),h.p.memory[0xC7AD],len(h.find(FIRE))),(GREAT_HALL,1,0,1),'after a restart')
@proof
def walls_break():
    g=G(boot=150); g.w('px',50); g.w('dir',1); g.step(2); g.press('left',n=2); g.press('b',n=3); g.step(20); eq((g.p.memory[0xC762],g.p.memory[0xC752]),(0,0),'slash breaks both cells')
    g=G(boot=150); g.clear(); g.w('px',60); g.step(2); g.hold('down','a','left'); g.step(3); g.hold(); g.step(40); print('   rolled to',g.r('px')); eq(g.p.memory[0xC762],0); assert g.r('px')<34; eq(g.r('ground'),1)
@proof
def roll_fits_one_cell_gap_and_never_sticks():
    g=arena(x=60);
    for x in range(6,9): g.w('cells',0x80,0x40+x)
    g.step(2); g.hold('right'); g.step(60); wall=g.r('px'); assert wall<96,wall; g.hold('down','a','right'); g.step(3); g.hold('right'); g.step(40); print('   walk stops at',wall,'roll reaches',g.r('px')); assert g.r('px')>=144 or g.r('room')!=LAMP_ROOM
    g=arena(x=60)
    for x in range(6,9): g.w('cells',0x80,0x40+x)
    g.w('cells',0x80,0x59); g.step(2); g.hold('right'); g.step(20); g.hold('down','a','right'); g.step(3); g.hold(); g.step(150); eq(g.r('roll_time'),0,'rolled back out of a dead end'); assert g.r('px')<96-10
@proof
def needle_pit_can_be_crossed_by_pogo():
    g=G(boot=150); g.goto(PIT,16,112); g.clear(); g.w('masks',4); best=0; held=0
    for f in range(900):
        x,y,vy,gr=g.r('px'),g.r('py'),g.r('vy'),g.r('ground'); best=max(best,x)
        k={'right'}
        if g.r('room')!=PIT or x>=224 and gr: break
        if gr and (66<=x<=80 or 162<=x<=176): k.add('a')
        if not gr:
            k.add('down')
            if vy<128 and y>=116 and not held: k.add('b'); held=8
            elif vy>=128 and not g.r('bounce'): k.add('a')
        held=max(0,held-1); g.hold(*k); g.step(1)
    print('   frames',f,'reached',best,'masks',g.r('masks')); assert best>=224; eq(g.r('masks'),4)
@proof
def video_memory_only_in_vblank():
    g=G(boot=1); seen=[0,0,0,0]; kind=[0]; bad=[]; at=[0]; blocks=[0]; most=[0]; smoke=[0]
    def start(_):
        m=g.p.memory
        if not m[0xFF40]&128: at[0]=None; return
        at[0]=m[0xFF44]
        # PyBoy copies blocks in no time at all. The console takes 8 microseconds each, 32 of a line's 456 dots.
        v=lambda n:m[SYM[n]]
        area=v('send_map') or v('send_tiles'); sent=sum(m[SYM['sends']+i*5+4]+1 for i in range(v('send_n'))); most[0]=max(most[0],sent); blocks[0]=(2 if v('split') else 4 if v('page_up') else 0)+(0 if area else sent+sum(m[SYM['pictures']+i*6+2] for i in range(5))+v('bgq_n'))+(v('send_rows')*4 if v('send_rows') and not v('palette_dirty') and not area else 0)+(32 if v('send_page') else 0 if v('palette_dirty') else 64 if v('send_map') or v('send_tiles') else 0)
        if v('pw_dirty'): blocks[0]+=2*v('pw_wide')  # two tiles per power sprite
        kind[0]=[n for n in ('split','pw_dirty','send_map','send_tiles','palette_dirty','send_page','bgq_n','send_rows','send_n','worn_bg') if v(n)]
        smoke[0]=v('smoke_due')
        if at[0]<144: bad.append(('start',at[0]))
    def end(_):
        if at[0] is None: return
        m=g.p.memory; ly=m[0xFF44]; seen[3]+=1; blocks[0]+=9*(smoke[0]>m[SYM['smoke_due']])
        late=(ly or 154)+1+blocks[0]*32/456
        if late>seen[0]: seen[0]=late; seen[2]=(ly,blocks[0],m[SYM['room']],kind[0]); seen[1]=max(seen[1],blocks[0])
        # Our own work leaves the last line free. Copies may reach into it: on the console they also hold up the look at the
        # line that puts big work off, which here they don't.
        if (ly or 154)+1>153 or late>=154: bad.append(('late',late,blocks[0]))
        if ly<144: bad.append(('end',ly,m[SYM['room']],m[SYM['send_tiles']],m[SYM['send_map']]))
    g.p.hook_register(BANK['vblank'],SYM['vblank'],start,None); g.p.hook_deregister(0,SYM['after_vblank'])
    g.p.hook_register(BANK['after_vblank'],SYM['after_vblank'],lambda c:(end(c),g.flush()),None)
    g.step(90); g.p.button("start"); g.step(110)
    for rnd in range(2):
        for a in (*range(WAKING,GREAT_HALL+1),YARD):
            g.door(a)
            for f in range(60):
                # the most it can ever be asked to do at once: a full 16-tile hero frame with every copy
                for i in range(5): g.w('pictures',0,i*6)
                g.step(1)
            g.w('masks',4); g.w('inv',200)
            for k in (['b'],['right','a'],['down','a'],['down','b'],['up','b']): g.press(*k,n=3); g.step(14)
            g.p.button('start'); g.step(10); g.p.button('start'); g.step(10)
    g.goto(YARD+6,60,144)
    for f in range(200):
        g.w('masks',4); g.w('inv',200); g.hold(*[('b','right'),('b',),('a','left'),('down','a')][f//9%4]); g.step(1)
    chase(CHASES[0],g=g)
    for f in range(400): g.w('masks',4); g.w('px',min(g.r('px'),150)); g.hold(*[('b','right'),('right',),('a','right'),('b',)][f//9%4]); g.step(1)
    g.hold(); g.goto(LAMP_ROOM,60,112); g.w('masks',1); g.w('inv',0); g.w('smoulder',0); g.step(1); g.put(5,CRAWLER,g.r('px'),g.r('py'),30,1); g.step(500)
    print('   copies checked',seen[3],'most blocks in a frame',seen[1],'latest finish: line %.1f of 144-153, copy time included'%seen[0],seen[2],'most for creatures',most[0]); eq(bad[:5],[],'outside')
@proof
def hero_pixels_match_the_frame():
    g=arena(); seen=set(); last={}; bad=[]; rom=open(ROOT+'.gbc','rb').read(); T5=[200,206,218,212,240]
    # Read each row while its bank is mapped. The two hands and the stroke
    # can all come from different banks, even at the same row address.
    rows={}
    def picture(_):
        f=g.p.register_file
        i=(f.B*256+f.C-SYM['pictures'])//6
        rows[i,f.HL]=g.p.memory[f.HL:f.HL+4]
    g.p.hook_register(BANK['read_picture'],SYM['read_picture'],picture,None)
    g.step(2)  # observe the starting pose before the first comparison
    def check(c):
        m=g.p.memory
        for i in range(5):
            r=[m[SYM['pictures']+i*6+k] for k in range(6)]; at=r[0]+r[1]*256
            if r[2] or not at: continue
            if not r[1]: at=last[i]  # it will be sent again, from another bank. Until then the last one is on the screen
            last[i]=at
            row=rows[i,at]; src=row[0]*0x4000+row[1]+row[2]*256-0x4000; n=(row[3]&15)*32; to=0x8000+T5[i]*16
            if bytes(m[0,to:to+n])!=rom[src:src+n]: bad.append((i,hex(at)))
            seen.add((i,at))
    g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],check,None)
    g.put(0,BRUTE,120,80,200,1,rest=200); g.w('glow',9)
    for k in (['right'],['right','a'],['b'],['b'],['b'],['down','a'],['up','b'],['a'],['down','b'],['b','right']):
        g.w('px',60); g.w('masks',4); g.hold(*k); g.step(10); g.hold(); g.step(3) if k==['b'] else g.step(16)
    print('   pictures seen',len(seen)); eq(bad[:4],[]); assert len(seen)>=30 and {i for i,_ in seen}>={0,2,3,4},seen  # 1 is his other hand. No pose that shows it is played
@proof
def strike_pose_on_the_first_frame():
    for warm in (['right'],['a'],[]):
        g=arena(); g.hold(*warm); g.step(8); log=[]
        g.p.hook_register(BANK['draw_cut'],SYM['draw_cut'],lambda c: log.append((g.p.memory[SYM['cut']],g.p.memory[SYM['anim_now']])),None)
        g.hold(*(warm+['b'])); g.step(4); first=[a for c,a in log if c==1]; assert first; before=[a for c,a in log if c==0]
        assert not before or first[0]!=before[-1],(warm,log)
def ledge_drop(two):
    g=arena(); g.w('layout',two)
    for x in range(1,8): g.w('cells',LEDGE,0x40+x)
    g.w('px',60); g.w('py',40); g.w('vy',0); g.step(16); eq((g.r('ground'),g.r('py')),(1,48),'stands on the ledge'); g.hold('down','b' if two else 'a'); g.step(4); g.hold(); g.step(30); eq(g.r('py'),80,'dropped through'); eq(g.r('roll_time'),0)
@proof
def drops_through_ledges_in_both_layouts(): ledge_drop(0); ledge_drop(1)
@proof
def every_move_in_layout_two():
    def new(**k): g=arena(**k); g.w('layout',1); g.step(2); return g
    # up slash, in the air
    g=new(); g.w('inv',200); g.hold('up'); g.step(8); g.put(0,BRUTE,60,g.r('py')-26,40,1,rest=250); g.hold('up','a'); g.step(5); eq(g.r('cut_aim'),1,'aims up'); g.hold(); g.step(8); assert g.a(0,'hits')<40,'hit above'
    # pogo off a creature
    g=new(); g.put(0,CRAWLER,60,80,30,1); g.w('py',36); g.w('vy',0); g.w('inv',0); g.step(1); g.hold('down'); hit=0
    for f in range(40):
        if 78-g.r('py')<18 and not hit: g.hold('down','a'); hit=1
        g.step(1)
        if g.r('bounce'): break
    assert g.r('bounce'); eq(g.r('masks'),4)
    # shoot up, down and level
    for keys,air,want in ((['up','b'],1,1),(['down','b'],1,2),(['b'],0,0)):
        g=new(); g.w('glow',9); g.step(1)
        if air: g.hold('up'); g.step(8); g.hold(); g.step(1)
        g.hold(*keys); g.step(3); eq((g.r('gun_aim'),g.r('glow')),(want,8),str(keys)); eq(g.r('cut'),0,'and no slash')
    # roll with a direction, then slash out of it for a critical
    g=new(); g.put(0,CRAWLER,130,80,30,1); g.step(1); g.hold('down','b','right'); g.step(3); assert g.r('roll_time'); g.hold(); g.step(9); g.hold('a'); g.step(2); eq((g.r('roll_time'),g.r('cut_crit')),(0,1))
    # three slashes chain, holding shoots nothing
    g=new(); g.w('glow',9); g.step(1); g.hold('a'); g.step(50); eq((g.r('glow'),g.r('embers')),(9,0),'A never shoots')
    # Select takes a weapon and rests, Up does not
    g=new(); g.put(0,WEAPON,60,80,0,0); g.a(0,'hits',1); g.step(3); g.press('up',n=2); g.step(50); eq(g.r('blade'),0,'Up only jumps'); g.w('px',60); g.step(2); g.press('select',n=2); g.step(3); eq(g.r('blade'),1)
    g.goto(LAMP_ROOM,70,112); g.step(4); assert g.r('near_lamp'); g.press('select',n=2); g.step(20); eq(g.r('resting'),1)
@proof
def effects_leave_the_music_alone():
    names=['mu_wait','mu_rows','mu_order','mu_notes','mu_age','mu_decay','mu_env','mu_bar','mu_chord','mu_step']; runs=[]
    for noisy in(0,1):
        g=arena(); log=[]; hits=[0]
        def tick(c): log.append(tuple(g.p.memory[SYM[n]] for n in names))
        g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],tick,None); g.p.hook_register(BANK['say_attack'],SYM['say_attack'],lambda c: hits.__setitem__(0,hits[0]+1),None); l=g.logic
        g.put(0,BRUTE,82,80,250,1,rest=250)
        for i in range(30):
            if noisy: g.hold('b')
            g.step(5); g.hold(); g.step(11); g.w('px',60); g.w('masks',4); g.w('inv',100)
        runs.append(log)
    n=min(map(len,runs)); assert n>400; eq(sum(a!=b for a,b in zip(runs[0][:n],runs[1][:n])),0,'the tune steps the same with and without effects'); print('   frames compared',n,'effects',hits[0]); assert hits[0]>=20
@proof
def boss_fight_from_door_to_door():
    # in Rootwell, with every weapon ready, so its boss has one to leave
    g=G(boot=150); g.crossing(1); [g.p.memory.__setitem__((BANK['run_ready'],SYM['run_ready']+i),255) for i in (0,1)]; g.goto(YARD,20,144); g.w('run_novice',0); g.w('masks',4); g.w('glow',0); st=lambda:g.r('boss_state')
    eq((g.r('boss_phase'),g.r('cells',9*16)),(1,0),'waits with the door open'); g.w('px',60); g.w('py',144); g.step(4)
    eq((g.r('boss_phase'),g.r('cells',9*16),g.r('split'),g.r('boss_hp')),(2,0x85,1,60*Q),'doors shut, bar up')
    bar=lambda:sum(min(8,g.p.memory[SYM['boss_bar']+i]-64) for i in range(20)); notch=lambda:g.p.memory[SYM['boss_bar']+15]==73
    eq((bar(),notch()),(160,True),'a full bar')
    # body: a clink and no damage
    def at(x,*k):
        g.w('px',x); g.w('py',144); g.w('inv',100); g.w('face',0); g.step(1); g.press(*k,n=3); g.w('inv',100); g.step(9)
    # Lift the head clear of the Pin's higher sweep so the cut only meets straw.
    g.w('boss_y',138); at(186,'b'); eq(g.r('boss_cut'),g.r('cut_id'),'the body took the cut')
    eq(g.r('boss_hp'),60*Q,'its body is hard'); g.w('boss_y',144); g.step(20)
    at(200,'up','b'); eq((g.r('boss_hp'),g.r('glow')),(58*Q,1),'its head is soft'); eq(153<=bar()<=155,True,'the bar follows'); g.step(14)
    # its warning lasts 32 frames and comes before anything hurts
    while st()!=1: g.step(1)
    n=0; g.w('px',100)
    while st()==1: g.step(1); n+=1; eq(g.p.memory[0xC4D0],0,'no fist yet')
    assert 31<=n<=33,n; g.w('inv',0); g.w('masks',4); g.step(2); eq([g.p.memory[0xDA80+i*16]>0 for i in range(3)],[True,True,False],'a wave each way')
    g.step(60); eq(g.r('masks'),3,'the wave hurt'); g.step(40)
    # half health
    g.w('boss_hp',34*Q); g.w('smoulder',0); g.step(1); g.w('masks',4); at(200,'up','b'); eq(g.r('boss_low'),0); g.step(16); at(200,'up','b'); eq((g.r('boss_hp'),g.r('boss_low')),(30*Q,1),'half or less')
    # the last blow
    g.w('boss_hp',2*Q); g.step(20); at(200,'up','b'); eq((g.r('boss_phase'),g.r('boss_hp')),(3,0)); assert g.r('slow')>=50
    f0=g.logic; n0=g.r('boss_wait'); g.step(24); n1=g.r('boss_wait'); g.step(30); eq(8<=n1-g.r('boss_wait')<=12,True,'slow motion runs one frame in three'); eq(g.r('masks'),4)
    for _ in range(300):
        g.step(1)
        if g.r('boss_phase')==0: break
    g.step(2); eq((g.r('boss_phase'),g.r('split'),g.r('cells',9*16),len(g.find(WEAPON))),(0,0,0,1),'open doors and its weapon'); g.step(400); eq(g.r('rain'),0); eq(g.wax(),60)
    # it stays dead
    won=g.r('run_state',g.r('run_node')); g.goto(LAMP_ROOM); g.goto(YARD,60,144,state=won); g.step(30); eq(g.r('boss_phase'),0,'stays dead')
@proof
def boss_slam_can_be_clashed():
    g=G(boot=150); g.goto(YARD,60,144); g.w('masks',4)
    while g.r('boss_state')!=1: g.step(1)
    g.w('px',164); g.w('py',144); g.w('face',0)   # reach the fist but not the head
    while g.r('boss_ram')>3 or g.r('boss_state')!=1: g.step(1)
    glow=g.r('glow'); g.hold('b'); g.step(12); g.hold(); eq((g.r('boss_state'),g.r('masks'),g.r('boss_hp')),(3,4,60*Q),'broken off, nobody hurt'); assert g.r('boss_ram')>45 and g.r('inv')>0; eq(g.r('glow'),glow+1)
@proof
def throws_hurt_burst_and_come_back():
    def fire(kind,x,y,vx,vy,**k):
        g=arena(x=60,y=80)
        g.q+= [(0xDA80+i,v&255) for i,v in enumerate([120,x,0,y,0,vx,vy]+[g.p.memory[SYM['throw_kinds']+kind*4+j] for j in range(3)])]; g.step(1); return g
    life=lambda g:g.p.memory[0xDA80]
    g=fire(1,120,84,-32,0); g.step(40); eq((g.r('masks'),life(g)),(3,0),'a bolt hurts once and is gone')
    g=fire(1,120,84,-32,0); n=0
    while abs(g.p.memory[0xDA81]-84)>6 and n<60: g.step(1); n+=1
    foe=g.put(0,BRUTE,130,80,50,1); g.w('face',0); g.hold('b'); g.step(4); g.hold(); eq((life(g),g.r('masks')),(0,4),'slashed away'); g.step(20); assert g.a(0,'hits')<50,'and it flew back into its owner'
    g=fire(0,100,60,0,0); g.step(12); assert g.p.memory[0xDA83]>62,'a glob falls'; g.step(60); eq(life(g),0,'and bursts on the floor')
    g=fire(1,100,84,-32,0); g.w('roll_time',20); g.step(12); eq(g.r('masks'),4,'a roll goes through')
@proof
def only_the_game_is_on_the_screen():
    g=G(boot=150); on=lambda:g.p.memory[0xFF40]>>5&1
    for room in (WAKING,LAMP_ROOM,HALL,YARD):
        g.goto(room)
        for _ in range(20): g.step(1); eq(on(),0,'no window in play')
    # the view is 144 lines, and every room's picture fills it
    low=0
    for n in range(YARD+7):
        g.door(n); g.step(45); eq(g.r('room'),n); w,h=g.r('room_w'),g.r('room_h'); eq(g.r('cam_bottom'),max(0,h*16-144)); low+=h<9; m=g.p.memory
        for y in range(h*2,18): assert not any(m[0,0x9800+y*32+x]==1 and m[1,0x9800+y*32+x]==8 for x in range(w*2) if m[SYM['cells']+(h-1)*16+x//2]==0x80),('nothing drawn under room',n)
    print('   rooms lower than the view',low); assert low>0
    # sprites live on its last lines too
    g.goto(YARD,20,40); g.w('inv',0); g.w('py',40); g.put(0,CRAWLER,90,136,8,0); seen=0
    for _ in range(12): g.w('py',40); g.w('vy',0); g.w('px',20); g.step(1); seen=max([seen]+[g.p.memory[0xFE00+i*4]-16 for i in range(40) if g.p.memory[0xFE00+i*4]<160]);
    assert seen>=128-g.r('cam_y'),seen
@proof
def a_crowd_is_drawn_once_each_and_takes_turns():
    g=G(boot=150); g.goto(HALL,100,144); g.clear(); g.step(1)
    for n,(i,x) in enumerate(((0,40),(1,58),(3,76),(6,126),(9,144),(11,162))): g.put(i,CRAWLER,x,144,50,1,rest=250); g.a(i,'open',250); g.q.append((0xDC00+i*16+4,n*8))
    g.step(20); shown={}; frames=48
    for f in range(frames):
        g.w('inv',255); g.step(1); o=[tuple(g.p.memory[0xFE00+i*4+k] for k in range(4)) for i in range(40)]; o=[s for s in o if 0<s[0]<160 and 0<s[1]<168 and s[2]<56 and not s[3]&8]  # actor tiles are in OBJ bank zero
        eq(len(o),len(set(o)),f'nobody twice, frame {f}'); line=[tuple(g.p.memory[0xFE00+i*4+k] for k in range(4)) for i in range(40)]; line=[s for s in line if s[0]-16<=108<s[0]][:10]
        for s in o:
            shown.setdefault(s[1],[0,0]); shown[s[1]][0]+=1; shown[s[1]][1]+=s in line
    n=len(shown); print('   halves of creatures',n,'in every frame\'s list',min(a for a,b in shown.values()),'of',frames,'really seen, at worst',min(b for a,b in shown.values())); assert n>=8 and min(a for a,b in shown.values())==frames and min(b for a,b in shown.values())>=frames//3
@proof
def a_boss_has_one_thin_line():
    g=G(boot=150); g.goto(YARD,20,144); g.step(20); g.w('inv',251); g.step(1); a=g.p.screen.image.convert('RGB').copy(); cut=[]
    g.p.hook_register(0,SYM['split_screen'],lambda _:cut.append(g.p.memory[0xFF44]),None)
    g.w('px',60); g.step(6); g.w('px',20); g.w('boss_ram',200); g.step(40); g.w('px',20); g.w('dir',0); g.w('look',0); g.step(30); g.w('px',20); g.w('shake',0); g.step(2); eq(g.r('split'),1); b=g.p.screen.image.convert('RGB'); row=lambda im,y:[im.getpixel((x,y)) for x in range(160)]
    assert row(a,0)!=row(b,0) and row(a,2)!=row(b,2); eq([y for y in range(3,60) if row(a,y)!=row(b,y)],[],'the room right below it'); eq(set(cut),{2},'cut on its third line')
    assert len(set(row(b,0)))==2 and row(b,0)[120]!=row(b,0)[119],'full, but for the mark'
    g.p.button('start'); g.step(12); eq((g.p.memory[SYM['split']],g.p.memory[SYM['page_up']]),(0,1),'pause takes the whole window'); g.p.button('start'); g.step(12); eq((g.p.memory[SYM['split']],g.p.memory[SYM['page_up']]),(1,0),'and gives it back')
def fields(g,*n): return tuple(g.r(x) for x in n)
@proof
def every_step_of_the_ladder_starts_at_once():
    # freeze, flash, stars, sparks and shake all set by the frame the blow lands on, and longer for bigger events
    rows=[]
    def go(name,setup,press=('b',),n=1):
        g=arena(); setup(g); log=[]
        def h(c):
            m=g.p.memory; log.append((m[SYM['stop']],m[SYM['shake']],max(m[SYM['fx%d'%i]] for i in range(6)),max(m[SYM['sparks']+i*5+4] for i in range(8)),m[SYM['slow']]))
        g.p.hook_register(BANK['draw_sprites'],SYM['draw_sprites'],h,None); g.step(3); log.clear(); g.press(*press,n=3); g.step(26)
        i=next(i for i,r in enumerate(log) if r[0]); rows.append((name,)+log[i]); assert log[i][2] and log[i][3],(name,'picture and sparks on the freeze frame',log[i])
    go('hit',lambda g:(g.put(0,CRAWLER,84,80,20,1),g.put(1,CRAWLER,150,80,20,1)))
    go('critical',lambda g:(g.put(0,CRAWLER,84,80,20,1),g.put(1,CRAWLER,150,80,20,1),g.w('after_roll',30)))
    go('kill',lambda g:(g.put(0,CRAWLER,84,80,1,1),g.put(1,CRAWLER,150,80,20,1)))
    go('tough kill',lambda g:(g.put(0,BRUTE,84,80,1,1),g.put(1,CRAWLER,150,80,20,1)))
    go('finisher',lambda g:(g.put(0,CRAWLER,84,80,20,1),g.a(0,'state',4),g.a(0,'open',40),g.put(1,CRAWLER,150,80,20,1)))
    go('last kill',lambda g:(g.put(0,CRAWLER,84,80,1,1)))
    for r in rows: print('   %-11s freeze %2d shake %2d slow %2d'%(r[0],r[1],r[2],r[5]))
    eq([r[1] for r in rows],[2,4,4,7,9,10],'freezes')
@proof
def blows_stagger_and_tough_ones_shrug():
    g=arena(); g.put(0,CRAWLER,84,80,30,1); g.a(0,'state',1); g.a(0,'wait',20); g.step(1); g.press('b',n=3); g.step(3); eq(g.a(0,'state'),0,'its wind-up is broken off'); assert 8<=g.a(0,'open')<=14 and g.a(0,'x')>84,(g.a(0,'open'),g.a(0,'x'))
    g=arena(); g.put(0,BRUTE,84,80,200,1); seen=[]
    for i in range(20):
        if len(seen)==8: break
        g.w('masks',4); n=g.p.memory[0xDC09]
        g.w('px',60); g.w('cut_next',0); g.a(0,'x',84); g.a(0,'state',1); g.a(0,'wait',30); g.a(0,'open',0); g.step(1); g.w('chain_wait',0); g.press('b',n=2); g.step(8); (g.p.memory[0xDC09]!=n and seen.append(g.a(0,'open')>0)); g.step(60)
    eq(seen,[False,False,False,True]*2,'every fourth')
    # a shot staggers too
    g=arena(); g.put(0,CRAWLER,130,80,30,1); g.a(0,'state',1); g.a(0,'wait',60); g.w('glow',9); g.w('embers',3); g.step(1); g.press('b','up',n=2); g.step(1)
@proof
def turns_and_nobody_waits():
    g=arena(room=GREAT_HALL,x=120,y=176); g.w('waves',0); starts=[]; was={}
    for i in range(6): g.put(i,CRAWLER if i%2 else FLY,30+i*34,176-(0 if i%2 else 60),200,0,rest=0)
    quiet=0; worst=0; frames={}
    for t in range(900):
        g.w('inv',99); g.w('masks',4); g.step(1)
        for i in range(6):
            s=g.a(i,'state')
            if s==1 and was.get(i)!=1: starts.append((g.logic,i))
            was[i]=s
        quiet=0 if starts and starts[-1][0]==g.logic else quiet+1; worst=max(worst,quiet)
    ts=[a for a,_ in starts]; eq(len(ts),len(set(ts)),'never two on one frame'); assert all(sum(1 for b in ts if a<=b<a+30)<=2 for a in ts); assert worst<=100,worst; print('   attacks',len(ts),'longest quiet',worst)
@proof
def bodies_fly_at_the_next_one():
    for dx,dy,meets in((60,-24,True),(80,36,True),(40,-40,False)):
        g=arena(room=GREAT_HALL,x=60,y=100); g.w('waves',0); g.w('hang',250); g.put(0,FLY,84,100,1,1); g.put(1,FLY,84+dx,100+dy,30,1,rest=250); g.a(1,'open',120); g.step(1); y=g.r('py'); g.a(0,'y',y); g.a(1,'y',y+dy); g.press('b',n=3); g.step(60)
        eq(g.a(1,'hits')<30,meets,(dx,dy,g.a(1,'hits')))
@proof
def hopper_arcs_over_and_lands():
    HOP=K['hopper']; g=arena(room=GREAT_HALL,x=90,y=176); g.w('waves',0); g.w('px',60); g.w('py',176); g.put(0,HOP,110,176,30,1,rest=0); path=[]; warned=0
    for i in range(140):
        g.w('inv',99); g.step(1); s=g.a(0,'state'); warned+=s==1; path.append((s,g.a(0,'x'),g.a(0,'y')))
        if s==3: break
    ups=[176-y for s,x,y in path if s==2]; assert warned>=18; assert max(ups)>=32,max(ups); y=g.a(0,'y'); eq(y%16,0,'lands level'); g.step(3); eq(g.a(0,'y'),y,'and stays there'); assert g.a(0,'x')<90; print('   rears',warned,'rises',max(ups),'lands at',g.a(0,'x'))
    # hit out of the air, it falls by itself
    g.put(0,HOP,110,176,30,1,rest=0); g.step(1)
    while g.a(0,'state')!=2 or g.a(0,'y')>150: g.w('inv',99); g.step(1)
    x,y=g.a(0,'x'),g.a(0,'y'); g.w('px',x-24); g.w('py',y); g.w('face',0); g.w('dir',0); g.w('inv',0); g.a(0,'state',0); g.a(0,'open',14); g.a(0,'rest',200); g.q.append((0xDD0D,0)); g.step(60); y=g.a(0,'y'); eq((y%16,y>=144),(0,True),'falls when knocked out of it')
@proof
def a_creature_may_refuse_a_blow():
    # its own `struck` routine, put into the ROM by hand: refuse from the front, take from behind
    for front,want in((1,30),(0,30-2*Q)):
        g=arena(); row=SYM['creature_table']+CRAWLER*32; b=BANK['creature_table']; at=0x7F00
        kb=g.p.memory[b,row+29]
        # ld a,(m_dir) / xor d / ld a,1 / ret z / xor a / ret : facing the way the blow goes means from behind
        code=[0xFA,SYM['m_dir']&255,SYM['m_dir']>>8,0xAA,0x3E,1,0xC8,0xAF,0xC9]
        for i,v in enumerate(code): g.p.memory[kb,at+i]=v
        g.p.memory[b,row+11]=at&255; g.p.memory[b,row+12]=at>>8
        g.put(0,CRAWLER,78,80,30,front); g.a(0,'open',0); g.step(1); g.press('b',n=3); g.step(2); eq(g.a(0,'hits'),want,'front' if front else 'behind')
def room_state(g):
    w,h=g.r('room_w'),g.r('room_h'); m=g.p.memory
    cells=[list(m[0xC700+y*16:0xC700+y*16+w]) for y in range(h)]
    tiles,cols=[[list(m[at+y*32:at+y*32+2*w]) for y in range(2*h)] for at in (0xD000,0xD400)]
    return cells,tiles,cols
MOUND=(191,193,194,195)   # a wax cache on the wall, which is the same both ways round
def turned(s):
    tiles,cols=[[r[::-1] for r in z] for z in s[1:]]
    for t,c in zip(tiles,cols):
        for x in range(len(t)):
            if t[x] not in MOUND or c[x]!=14: c[x]^=0x20
            elif x%2==0: t[x],t[x+1]=t[x+1],t[x]
    return [r[::-1] for r in s[0]],tiles,cols
@proof
def rooms_turn_round_and_so_does_what_changes_in_them():
    for room in (*range(WAKING,GREAT_HALL+1),YARD):
        a,b=G(boot=150),G(boot=150)
        for flip,g in enumerate((a,b)): g.door(room,flip=flip,side=flip); g.step(30)
        eq((a.r('room_flip'),b.r('room_flip')),(0,1)); x,y=room_state(a),room_state(b)
        for n,p,q in zip(('cells','tiles','colours'),turned(x),y): eq(q,p,f'room {room} {n}')
        rr=a.r('room_right'); m=a.p.memory; k=b.p.memory
        for at,step,n in((0xDA00,4,8),(0xDA20,3,18)):
            for i in range(n):
                p,q=[list(z[at+i*step:at+i*step+step]) for z in(m,k)]
                if p[0]: p[1]=rr-p[1]; eq(q,p,f'room {room} spawn {i}')
        if room==YARD: eq(b.r('boss_x'),rr-a.r('boss_x'),'boss')
        if room==GREAT_HALL:
            # the doors shut, then open again: a drawn cell and an emptied one
            for want in(1,0):
                for g in(a,b):
                    if want: g.w('px',100); g.w('py',176); g.w('inv',255); g.step(30); eq(g.r('ambush'),1)
                    else: g.w('waves',1); g.clear(); g.w('wave_wait',1); g.step(30); eq(g.r('ambush'),0)
                x,y=room_state(a),room_state(b); eq(any(0x85 in r for r in x[0]),bool(want),'doors')
                for n,p,q in zip(('cells','tiles','colours'),turned(x),y): eq(q,p,f'doors {want} {n}')
def taps(g,side,gap=4,keep=True,then=()):
    "the same side twice: three frames down, `gap` up, and down again"
    g.hold(side,*then); g.step(3); g.hold(*then); g.step(gap); g.hold(side,*then); g.step(2)
    if not keep: g.hold(*then)
@proof
def two_taps_dash_from_the_start():
    for layout in (0,1):
        for side,sign in (('right',1),('left',-1)):
            g=arena(x=80); g.w('layout',layout); g.w('abilities',0); g.step(2); taps(g,side,keep=False); assert g.r('dash_time'),(layout,side); t=g.r('dash_time'); n=0; went=[]
            while g.r('dash_time'): x=g.r('px'); g.step(1); n+=1; went.append((g.r('px')-x)*sign)
            eq(n,t); eq(went,[6,6,5,4,4,3,3,3,2,2,2,2][12-t:],'a burst that eases into the run'); eq(g.r('face'),side=='left')
    # slow taps, one tap, and one each way are only steps
    for name,keys in dict(slow=[('right',3),('',14),('right',6)],one=[('right',12)],both=[('right',3),('',3),('left',6)]).items():
        g=arena(x=80); g.w('abilities',0)
        for k,n in keys: g.hold(*([k] if k else [])); g.step(n); eq(g.r('dash_time'),0,name)
    # one after the other needs a rest between. Holding on is in work/art/jump/proof_dash.py
    g=arena(x=20); taps(g,'right',keep=False); g.step(14); eq(g.r('dash_time'),0); g.hold(); g.step(2); taps(g,'right',3); eq(g.r('dash_time'),0,'too soon'); g.step(8); assert g.r('dash_time'),'kept until he has rested'
    # A jump cuts it short. The Pin runs with it, unless aimed up.
    g=arena(x=40); taps(g,'right'); g.hold('right','a'); g.step(3); eq((g.r('dash_time'),g.r('ground')),(0,0)); assert g.r('py')<80
    g=arena(x=40); taps(g,'right'); g.hold('right','b'); g.step(3); assert g.r('dash_time') and g.r('cut') and g.r('hit_on')
    g=arena(x=40); taps(g,'right'); g.hold('right','up','b'); g.step(3); eq(g.r('dash_time'),0); assert g.r('cut')
@proof
def only_the_ability_dashes_in_the_air():
    for ab in (0,1):
        g=arena(x=60); g.w('abilities',ab); g.hold('a'); g.step(14); g.hold(); g.step(1); taps(g,'right',3); eq(g.r('dash_time')>0,bool(ab),f'abilities {ab}')
        if ab: g.step(12); taps(g,'right',3); eq(g.r('dash_time'),0,'one until he lands')
    # Down, a side and the jump button in the air go the way he holds, whatever was tapped before
    for layout,jump in ((0,'a'),(1,'b')):
        for side in ('left','right'):
            for stale in (0,1,2,3):
                g=arena(x=80); g.w('layout',layout); g.w('abilities',1); g.w('vy',0xC3); g.w('ground',0); g.hold(side); g.step(16); g.hold(side,'down'); g.step(2); g.w('tap_side',stale); g.w('tap_wait',0); g.hold(side,'down',jump); g.step(2); assert g.r('dash_time'),(layout,side); eq(g.r('dir'),side=='left',(layout,side,stale))
    # asked for just above the floor, it starts as he lands
    g=arena(x=60); g.w('abilities',0); g.w('py',74); g.w('vy',10); g.w('ground',0); g.step(1); taps(g,'right',1); g.step(4); assert g.r('dash_time'),'kept for the floor'
    # begun on the ground, it ends at the edge, whoever does it, and he falls at once
    for ab in (0,1):
        g=ledge.bench({12:'########........',13:'########........'}); g.w('abilities',ab); g.w('px',84); g.w('py',176); g.w('dash_rest',0); g.step(3); taps(g,'right'); assert g.r('dash_time'); far=0
        for _ in range(14):
            g.step(1)
            if not g.r('ground'): far+=1
            if far==3: break
        eq((far,g.r('dash_time')),(3,0),f'over the edge, abilities {ab}'); g.step(4); assert g.r('py')>176
@proof
def never_stuck_in_a_shut_doorway():
    # every room with a doorway at the side, both ways round, come into with nowhere to go back to
    g=G(boot=150); bad=[]; n=0
    for i,r in enumerate(poolview.rooms()):
        name=r.name
        for way in (r.enter,r.alternate,r.leave):
            if way not in (0,1): continue
            for flip in (0,1):
                side=way^flip; g.w('inv',255); g.w('masks',20); g.door(i,flip=flip,side=side,exits=(255,)*4); g.step(45); g.clear(); g.w('waves',0); g.w('ambush',0); g.step(2); x=g.r('px'); g.hold('left' if side else 'right'); g.step(16); g.hold(); g.step(2); n+=1; assert g.r('masks')>8,(name,way,flip,'died, so the next rooms mean nothing')
                if abs(g.r('px')-x)<2: bad.append((name,way,flip,x,g.r('px'),g.r('py')))
    print('   doorways',n); eq(bad,[])
@proof
def nobody_jumps_over_the_shrines_gift():
    # he needs the dash after the boss, so he can't leave without it, however he jumps
    h=rootwell(); h.walk(node_of(h,SHRINE)); here=h.r('run_node')
    for i in living(h): h.a(i,'hits',0)
    h.step(90); i=h.find(K['gift'])[0]; x,y=h.a(i,'x'),h.a(i,'y'); side=1 if x*2>h.r('room_right') else -1; go='right' if side==1 else 'left'; h.step(1); save=io.BytesIO(); h.p.save_state(save); missed=[]
    for start in range(40,120,8):
        for second in (12,18,24,30):
            save.seek(0); h.p.load_state(save); h.q.clear(); h.w('px',x-side*start); h.w('py',y); h.w('vy',0); h.w('inv',255); h.hold(); h.step(3); n=0
            while h.r('run_node')==here and n<240: h.hold(go,*(() if n in (second-2,second-1) else ('a',))); h.step(1); n+=1
            assert n<240,(start,second); missed+=[(start,second)] if not h.r('abilities') else []
    eq(missed,[],'left without the dash')
@proof
def doors_go_where_the_run_says():
    # A missing exit keeps its arrival marker and continues the wall above it.
    g=G(boot=150); g.goto(STANDS,120,144,exits=(255,255,0,0)); c=lambda x,y: g.p.memory[0xC700+y*16+x]
    eq((c(0,8),c(0,9),c(9,0),c(5,11)),(0x85,0x85,0,0))
    for page in (0xD000,0xD400):
        for dy in (0,32):
            i=page+dy
            for y in (8,9): eq(g.p.memory[i+y*64:i+y*64+2],g.p.memory[i+(y-3)*64:i+(y-3)*64+2],'continuous rock')
    g.goto(LAMP_ROOM,60,112); eq((c(0,6),c(9,6)),(0,0))
    # Only the guardian closes the shrine. Touch the gift without pressing a button.
    g=rootwell(); g.walk(node_of(g,SHRINE)); shut=lambda:[a for a in range(0xC700,0xC7E0) if g.p.memory[a]==0x85]; assert shut()
    for i in living(g): g.a(i,'hits',0)
    g.step(90); i=g.find(K['gift']); eq(len(i),1); eq((g.r('abilities'),shut()),(0,[]))
    g.w('px',g.a(i[0],'x')); g.w('py',g.a(i[0],'y')); g.w('vy',0); g.step(12)
    eq((g.r('abilities'),g.find(K['gift'])),(1,[]),'touch grants the dash')
    # down one hole and out of the one in the next ceiling, wherever it is, and up through it again
    area=g.nodes(); top=next(n for n,(k,x) in area.items() if x[3]<0x80 and area[x[3]][1][2]==n); low=area[top][1][3]; g.walk(top); g.clear(); g.w('inv',255)
    def hole(row):
        w=[x for x in range(g.r('room_w')) if g.p.memory[0xC700+row*16+x]<0x80]; assert w; return (w[0]+w[-1])*8
    def through(node,side):
        n=0
        while g.r('run_node')!=node and n<60: g.step(1); n+=1
        while g.r('shade_to')!=3 and n<160: g.step(1); n+=1
        eq((g.r('run_node'),g.r('run_arrive')),(node,side))
    g.w('px',hole(g.r('room_h')-1)); g.w('py',g.r('room_bottom')-8); g.w('vy',16); through(low,2); eq(g.r('px'),hole(0),'under the middle of the hole'); g.w('inv',255); y=g.r('py'); g.step(90); assert g.r('py')>y+20 and g.r('ground'),'down'
    g.clear(); g.w('px',hole(0)); g.w('py',10); g.w('vy',0xC0); through(top,3); eq(g.r('px'),hole(g.r('room_h')-1)); y=g.r('py'); g.step(12); assert g.r('py')<y-20,(y,g.r('py'))
@proof
def every_door_of_every_area_puts_him_where_it_is():
    "never in rock, though an area's first door has shut behind him"
    for area in range(1,6):
        g=G(boot=150); g.w('run_met',255); bad=[]
        def check(_):
            m=g.p.memory; x,y=m[SYM['px']]+8,m[SYM['py']]+8; c=m[0xC700+(y&0xF0)+(x>>4)]
            if c>=0x80 and c!=0x85 or m[SYM['px']]>m[SYM['room_right']]: bad.append((m[SYM['room']],m[SYM['run_arrive']],x,y,hex(c)))
        g.p.hook_register(BANK['remember_door'],SYM['remember_door'],check,None); g.crossing(area); eq(g.r('run_area'),area); g.step(60); eq(g.r('ground'),1); y=g.r('py'); x=g.r('px'); cell=g.p.memory[0xC700+(y&0xF0)+(x+8>>4)]
        assert cell<0x80 or (cell==0x85 and min(x,g.r('room_right')-x)<16); n=len(g.nodes()); eq(bad,[],f'area {area}'); print('   area',area,'nodes',n)
@proof
def heights_carry_through_a_doorway():
    for lift in(0,4,10,30):
        g=G(boot=150); g.walk(2); g.clear(); g.w('inv',255); rr=g.r('room_right'); y=next(y for y in range(g.r('room_bottom'),0,-16) if g.p.memory[0xC700+(y&0xF0)+(rr>>4)]<0x80)
        g.w('px',rr-1); g.w('py',y-lift); g.w('vy',0); g.hold('right'); n=0
        while g.r('room')==HALL and n<60: g.step(1); n+=1
        while g.r('shade_to')!=3 and n<120: g.step(1); n+=1
        floor=next(y for y in range(g.r('room_bottom'),0,-16) if g.p.memory[0xC700+(y&0xF0)]<0x80)
        d=floor-g.r('py'); assert 0<=d<=10 and d<=lift,(lift,d); eq(g.r('room'),PIT)
@proof
def rewards_stand_where_the_room_says():
    for flip in(0,1):
        g=G(boot=150); g.goto(STANDS,120,140,flip=flip,reward=2,offer=(1,9,255,255)); at=g.find(WEAPON)
        eq([(g.a(i,'x'),g.a(i,'hits')) for i in at],[(x if not flip else 224-x,h) for x,h in((32,1),(128,9))],'two weapons, in the order drawn')
        old=g.r('ember'); g.w('px',g.a(at[1],'x')); g.w('py',144); g.step(6); eq((g.r('near_weapon'),g.r('near_level')),(10,g.r('run_level'))); g.press('up',n=2); g.step(4)
        eq((g.r('ember'),g.r('run_reward')),(9,0)); at=g.find(WEAPON); eq([g.a(i,'hits') for i in at],[old],'the other went, the old one lies there')
@proof
def down_and_b_waits_only_when_it_could_heal():
    def go(masks,glow,hold):
        g=arena(); g.w('masks',masks); g.w('glow',glow); g.step(2); log=[]
        g.p.hook_register(BANK['camera'],SYM['camera'],lambda c: log.append((g.p.memory[SYM['keys']]&0x10,g.p.memory[SYM['cut']],g.p.memory[SYM['kindle']])),None)
        g.hold('down','b'); g.step(hold); g.hold(); g.step(12); i=next(i for i,l in enumerate(log) if l[0]); return log[i:]
    l=go(3,9,3); eq([x[1] for x in l[:4]],[0,0,0,1],'a tap cuts on the frame it ends'); eq(max(x[2] for x in l),0)
    l=go(3,9,40); eq(max(x[1] for x in l),0,'a hold never cuts'); print('   heal starts on frame',next(i for i,x in enumerate(l) if x[2])+1)
    for m,gl in((6,9),(3,2)): eq(go(m,gl,3)[0][1],1,'nothing to wait for')
@proof
def a_bell_stuns_everyone_near():
    for how in('slash','shot'):
        g=G(boot=150); g.goto(STANDS,40 if how=='slash' else 20,144); b=g.find(K['bell'])[0]; eq((g.a(b,'x'),g.a(b,'y')),(64,128)); g.w('inv',255); g.w('glow',9)
        g.put(8,FLY,96,100,30,1); g.put(9,FLY,64,90,30,1); g.put(10,CRAWLER,160,144,30,1); g.step(2); g.a(8,'state',1); g.a(8,'wait',100)
        g.hold('b'); n=0
        while not g.a(9,'open') and n<60:
            g.step(1); n+=1
        g.hold()
        o=[g.a(i,'open') for i in(8,9,10)]; assert o[0]>50 and o[1]>50 and o[2]==0,(how,o); eq(g.a(8,'state'),0,'its wind-up is off'); eq(g.a(b,'kind'),K['bell'])
def pool_room(n): return poolview.number(n)
def cell(g,x,y): return g.p.memory[0xC700+y*16+x]
def cells(g): return [g.p.memory[0xC700+i] for i in range(256)]
WATER,HOLD,LEVERGATE=4,5,0x86
@proof
def every_pool_room_loads_both_ways_round():
    g=G(boot=150); names=poolview.names(); eq(len(names),100); looks=[]
    for i,n in enumerate(names):
        at=poolview.FIRST+i
        for flip in (0,1):
            g.door(at,flip=flip,side=flip)
            for _ in range(60):
                g.step(1)
                if g.r('room')==at and not g.r('leave') and g.r('shade_bg')==3: break
            g.w('inv',255); g.w('masks',4); g.step(1); eq((g.r('room'),g.r('room_flip')),(at,flip),n)
            now=room_state(g); mound=[bytes(g.p.memory[1,0x8000+t*16+i] for i in range(16)) for t in MOUND]
            if g.find(CACHE): looks.append((n,mound))
            for c in g.find(CACHE):
                x,y=g.a(c,'x')//8,g.a(c,'y')//8; eq(now[1][y][x:x+2]+now[1][y+1][x:x+2],list(MOUND),n+' hides a wax cache')
            if flip: eq([list(map(list,x)) for x in now],[list(map(list,x)) for x in turned(before)],n+' turned')
            before=now
    eq([n for n,x in looks if x!=looks[0][1]],[],'their wax caches look like something else'); print('   caches in',len(looks)//2,'rooms')
@proof
def entry_and_victory_keep_the_hero_colours():
    g=G(boot=150); g.crossing(); g.walk(0x81,3,wait=33)
    eq(fields(g,'pin_flash','stagger','ground'),(0,0,0))
    g.goto(pool_room('the bell chamber'),100,144,kind=BOSS,area=2)
    g.w('boss_phase',3); g.w('boss_wait',65); g.step(20)
    eq(fields(g,'boss_phase','p_paint'),(3,0))
@proof
def white_heat_fades_with_the_room():
    g=G(boot=150); g.goto(pool_room('the last drain'),72,144,kind=BOSS,area=3)
    g.w('boss_phase',3); g.w('boss_wait',5); g.step(27)
    eq(fields(g,'wet','power_active'),(1,255))
    g.w('run_flare',1); g.w('run_flare_time',90); g.step(8)
    g.door(YARD,kind=REST,area=3); g.step(10)
    for _ in range(8):
        eq(g.r('shade_obj'),0); eq(g.p.screen.image.convert('RGB').getbbox(),None); g.step()
    g.step(20); eq(fields(g,'wet','power_active'),(0,1))
    g.step(380); eq(g.r('power_active'),255)
@proof
def interrupted_guns_leave_no_muzzle():
    from arms import equip
    for gun in range(8,17):
        g=equip(gun); g.step(50); g.hold('b'); g.step(3); eq(g.r('gun_age'),1,gun)
        if gun==16: g.hold(); g.step(2)
        g.put(0,CRAWLER,72,80); g.step(3); g.hold(); g.clear(); g.step(38)
        assert g.r('masks')==3 and g.r('gun_age')>20 and not g.r('gun_busy')&1,gun
@proof
def black_water_slows_and_stops_shots():
    g=G(boot=150); g.goto(LAMP_ROOM,24,112); g.clear(); g.hold('right'); g.step(20); eq(g.r('speed'),21)
    g.goto(pool_room('the sump'),32,192); g.clear(); g.w('glow',5); g.step(3); eq(g.r('wet'),1); x=g.r('px'); g.hold('right'); g.step(32); eq(g.r('speed'),9); assert 14<=g.r('px')-x<=19,g.r('px')-x
    g.hold('b'); g.step(60); eq((g.r('glow'),g.r('embers'),g.r('shots_n')),(5,0,0),'no shot under water, and none paid for'); g.hold(); g.step(30)
    # a shot fired down into it from the ledge above
    g.w('px',60); g.w('py',100); g.w('vy',0); g.step(2); g.clear(); s=SYM['shots']
    for i,v in enumerate((60,40,125,0,4)): g.q.append((s+i,v))
    y=0
    for _ in range(40):
        g.step(1)
        if g.m(s): y=g.m(s+2)
    assert 184<=y+7<=200,y; eq(g.m(s),0,'burst at the surface')
@proof
def a_web_holds_then_lets_go():
    def start(**k):
        g=G(boot=150); g.goto(pool_room('garden gate')); g.clear(); [g.w(n,v) for n,v in k.items()]; g.w('px',44); g.w('py',92); g.w('vy',0); g.w('inv',0); g.step(1); n=0
        while not g.r('held') and any(c==HOLD for c in (cell(g,3,7),cell(g,4,7))) and n<40: g.step(1); n+=1
        return g
    g=start(); assert g.r('held'); y=g.r('py'); g.hold('right','a'); n=0
    while g.r('held'): eq(g.r('py'),y,'held still'); g.step(1); n+=1
    print('   held',n,'frames'); assert 22<=n<=27; g.step(1); eq([cell(g,x,yy) for x in (3,4) for yy in (7,8)],[0]*4,'torn'); eq(cell(g,11,7),HOLD,'the other one stays')
    g=start(); g.step(3); g.press('b',n=2); n=0
    while g.r('held'): g.step(1); n+=1
    assert n<=8,n; eq(cell(g,3,7),0,'cut free')
    g=start(abilities=8); eq(g.r('held'),0,'burnt'); eq(cell(g,3,7),0)
@proof
def a_web_stops_a_rush_and_turns_a_walk():
    g=G(boot=150); g.goto(pool_room('garden gate'),200,80); g.clear(); g.w('inv',255); g.w('px',150); g.w('py',80)
    # A floor for the test: rock under the web's top row
    for x in range(1,7): g.q.append((0xC700+8*16+x,0x80))
    for x in (1,2): g.q.append((0xC700+7*16+x,0))
    g.put(0,CRAWLER,18,112,8,0); g.step(1); g.a(0,'state',2); g.a(0,'wait',30); n=0
    while cell(g,3,7)==HOLD and n<40: g.step(1); n+=1
    assert n<40; o=g.a(0,'open'); assert 55<=o<=60,o; eq(g.a(0,'state'),0); x=g.a(0,'x'); g.step(40); eq(g.a(0,'x'),x,'caught'); g.step(25); eq(g.a(0,'open'),0,'loose')
    g.goto(pool_room('garden gate')); g.clear(); g.w('inv',255)
    for x in range(1,7): g.q.append((0xC700+8*16+x,0x80))
    for x in (1,2): g.q.append((0xC700+7*16+x,0))
    g.w('px',240); g.w('py',80); g.put(0,CRAWLER,20,112,8,0); xs=[]
    for _ in range(60): g.step(1); xs.append(g.a(0,'x')); g.w('px',240); g.w('py',80); g.w('vy',0)
    assert 28<=max(xs)<=34,xs; eq(cell(g,3,7),HOLD,'the web is whole')
@proof
def shallow_water_and_open_shelves():
    g=G(boot=150)
    for name in ('stepping stones','the sump','two banks','the tank','flooded cellar','strongroom','the landing','the long sill'):
        for flip in (0,1):
            g.goto(pool_room(name),flip=flip)
            have=cells(g)
            eq(g.find(K['lever']),[],name)
            eq(have.count(LEVERGATE),0,name)
            if name not in ('the landing','the long sill'):
                assert WATER in have,name
                assert not any(a==b==WATER for a,b in zip(have,have[16:])),name
@proof
def opening_waves_give_room():
    for node,x,y in [(2,96,144),(4,144,176)]:
        g=G(boot=150); g.walk(node); g.w('px',x); g.w('py',y); g.w('vy',0)
        for i in range(90):
            g.step()
            if living(g): break
        assert living(g)
        for j in living(g):
            assert max(abs(g.a(j,'x')-g.r('px')),abs(g.a(j,'y')-g.r('py')))>=48
            assert g.a(j,'open')>=22
    for name in ('rotten floor','clock teeth'):
        for flip in (0,1):
            g=G(boot=150); g.door(pool_room(name),kind=FIGHT,flip=flip,side=flip); g.step(32)
            assert living(g)
            for i in living(g):
                assert g.a(i,'rest')>0,(name,i)
                assert max(abs(g.a(i,'x')-g.r('px')),abs(g.a(i,'y')-g.r('py')))>=48,(name,i)
                if name=='rotten floor' and g.a(i,'y')>=144:
                    assert (176-g.a(i,'x') if flip else g.a(i,'x'))<=48
@proof
def the_opening_has_a_way_on():
    # nothing to light or find: he walks from the last room's door to its other side and out
    g=G(boot=150); g.walk(4); g.clear(); g.w('waves',0); g.w('ambush',0); eq((g.r('room'),g.r('run_area')),(GREAT_HALL,6)); g.w('px',206); g.w('py',176); g.w('masks',2); g.hold('right'); n=0
    while g.r('run_area')==6 and n<90: g.step(1); n+=1
    g.hold(); g.step(40); eq((g.r('run_area'),g.r('run_node'),g.r('room'),g.r('masks')),(0,0,84,6),'out into the Crossing, and whole again')
@proof
def dying_in_the_opening_starts_the_room_again():
    g=G(boot=150); g.walk(3); eq(g.r('room'),PIT); x,y=g.r('came_x'),g.r('came_y'); g.w('wax',4,3); g.w('blade',1); g.w('masks',1); g.w('inv',0); g.w('smoulder',0); g.clear(); g.w('px',108); g.w('py',100); n=0
    while not g.r('asleep') and n<200: g.step(1); n+=1
    assert g.r('asleep') and n<200; n=0
    while not(g.r('masks')==g.r('masks_max') and g.r('shade_bg')==3 and not g.r('asleep')) and n<300: g.step(1); n+=1
    print('   from the last flame to moving again',n,'frames'); assert n<=80; eq((g.r('room'),g.r('px'),g.wax(),g.r('blade'),g.r('run_smoke_area')),(PIT,x,4,1,0)); assert 0<=g.r('py')-y<=2
    g.hold('right'); g.step(12); assert g.r('px')>x+5
ART=open(os.path.dirname(ROOT)+'/../knight_boss_art.blood').read()
def wall_px(who,name):
    import re
    s=re.search(r'const '+who+'_WALL_'+name.upper()+r': str = """(.*?)"""',ART,re.S)[1].split(); return [[0 if c=='.' else int(c) for c in r] for r in s]
def screen_cells(g,x,y,w,h):
    "each cell's 64 colour numbers and its palette, as the console holds them"
    m=g.p.memory; out=[]
    for r in range(h):
        for c in range(w):
            at=0x9800+(y+r)*32+x+c; t,a=m[0,at],m[1,at]; b=a>>3&1; src=(0x9000 if t<128 else 0x8000)+t*16; px=[]
            for j in range(8):
                sy=7-j if a&64 else j; lo,hi=m[b,src+sy*2],m[b,src+sy*2+1]
                px+=[(lo>>s&1)+(hi>>s&1)*2 for s in ((range(8)) if a&32 else range(7,-1,-1))]
            out.append((tuple(px),a&7))
    return out
def colours_worn(g,port,slot):
    m=g.p.memory; out=[]
    for i in range(8): m[port]=slot*8+i; out.append(m[port+1])
    return out
# A boss's background and its streamed pictures: `cloak_is_whole` and `pictures_are_whole` in work/bosses-late/t/bossproofs.py.
@proof
def a_boss_gets_dimmed_with_the_room():
    g=G(boot=150); g.door(YARD+6); steps=[]
    for _ in range(60):
        g.step(1); v=colours_worn(g,0xFF6A,5); c=v[6]|v[7]<<8
        if g.r('room')==YARD+6 and (not steps or steps[-1]!=c): steps.append(c)
    full=[g.p.memory[BANK['boss_colours_4'],SYM['boss_colours_4']+6+i] for i in (0,1)]; full=full[0]|full[1]<<8; f=lambda c:[c>>s&31 for s in (0,5,10)]
    eq(steps[-1],full); eq([f(c) for c in steps[-4:-1]],[[0]*3,[v//2//2 for v in f(full)],[v//2+v//2//2 for v in f(full)]],'four steps')
@proof
def stack_stays_clear_of_the_vblank_flag():
    g=G(boot=150)
    for a in range(0xFF8C,0xFFD0): g.p.memory[a]=0xA5
    g.goto(YARD,100,144)
    for i in range(500):
        if i%40==0: [g.put(k,(CRAWLER,FLY,K['hopper'])[k],70+k*30,120,8,1,rest=1) for k in range(3)]; g.w('masks',4); g.w('glow',9)
        g.hold(*[('b','right'),('b',),('a','left'),('down','a')][i//7%4]); g.step(1)
    g.goto(GREAT_HALL,60,176); g.w('inv',255)
    for i in range(400):
        if i%30==0: g.w('masks',4)
        g.hold(*[('b','right'),('b',),('a','left'),()][i//5%4]); g.step(1)
    deep=next(a for a in range(0xFF8C,0xFFFE) if g.p.memory[a]!=0xA5); print('   deepest 0x%X, %d bytes to spare'%(deep,deep-0xFF8C)); assert deep>0xFF8C+16
@proof
def his_flame_is_his_health():
    rom=open(ROOT+'.gbc','rb').read(); at=BANK['hero_frames']*0x4000+SYM['hero_flames']-0x4000
    for most in(5,6,9):
        for n in range(1,most+1):
            g=arena(); g.w('masks_max',most); g.w('masks',n); g.step(20); size=(g.r('pictures',3*6)+g.r('pictures',3*6+1)*256-SYM['hero_flames'])//8-3*(g.r('mood_first')+g.r('mood_step'))
            eq(size,0 if n==1 else 2 if n==most else 1,f'{n} of {most}')
HOOKS='power_reset power_hit power_kill power_move power_hurt power_wax page_open arm_look arm_start arm_active arm_shot'.split()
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
    eq(calls(log,'power_hit'),[(2*Q,0,0x20)],'a slash'); eq(calls(log,'arm_start',2),[(0,0)]); assert 3<=len(calls(log,'arm_active'))<=12,len(calls(log,'arm_active'))
    g=arena(); log=listen(g); g.put(0,CRAWLER,84,80,2*Q,1); g.put(1,CRAWLER,120,80,4*Q,1,rest=250); g.a(1,'open',200); g.step(1); g.press('b',n=3); g.step(40)
    eq(calls(log,'power_hit'),[(2*Q,0,0),(4*Q,4,0x10)],'a slash, then the body'); eq(calls(log,'power_kill'),[(0,0,0),(4,4,0x10)],'killed by a slash, then by a body, the last one'); eq(calls(log,'power_move',1),[(2,),(2,)],'both thrown'); g.step(60); assert calls(log,'power_wax',1)==[(1,)]*len(calls(log,'power_wax'))!=[]
    g=arena(); log=listen(g); g.put(0,CRAWLER,88,80,30,1); g.a(0,'state',2); g.a(0,'wait',10); g.step(1); g.press('b',n=3); g.step(16); g.press('b',n=3); g.step(20)
    eq(calls(log,'power_hit',2),[(0,10),(30,7)],'a clash and a finisher'); eq(calls(log,'power_kill',2),[(4,7)]); eq(calls(log,'arm_shot',2),[(g.r('ember'),0)],'its shot')
    g=arena(); log=listen(g); g.w('glow',9); g.put(0,BRUTE,110,80,90,1); g.step(1); g.hold('b'); g.step(40); g.hold(); s=[c for c in calls(log,'power_hit') if c[1]==3]; assert len(s)>1 and s[0][2]==0; assert len(calls(log,'arm_shot'))>=len(s)
    g=arena(); log=listen(g); g.put(0,CRAWLER,90,80,30,1); g.step(1); g.hold('down','a','right'); g.step(3); g.hold('right'); g.step(16); eq(calls(log,'power_move',1),[(0,)],'through it, once'); g.step(8); g.clear(); g.press('left',n=2); g.step(3); g.press('a',n=2); g.step(3); eq(calls(log,'power_move',1),[(0,),(3,),(4,)],'a turn and a jump')
    g=arena(); log=listen(g); g.put(0,CRAWLER,62,80,30,1); g.step(25); eq(calls(log,'power_hurt',1),[(1,)])
    g=arena(); log=listen(g); g.press('start',n=2); g.step(10); eq(calls(log,'page_open',1),[(0,)]); g.press('start',n=2); g.step(4); g.goto(HALL); assert (0,) in calls(log,'power_reset',1)
@proof
def other_files_may_change_a_blow():
    "a stand-in for the power file: every blow becomes 5 and critical"
    def with_hook(name,code):
        g=arena()
        for i,b in enumerate(code): g.p.memory[0,SYM[name]+i]=b
        return g
    g=with_hook('power_hit',(0x3E,5,0x37,0xC9)); g.put(0,CRAWLER,84,80,40,1); g.step(1); g.press('b',n=2); g.step(12); eq(g.a(0,'hits'),30,'5, doubled')
    g=with_hook('power_hit',(0x3E,200,0x37,0xC9)); g.put(0,CRAWLER,84,80,250,1); g.step(1); g.press('b',n=2); g.step(2); assert g.a(0,'state')==5 or g.a(0,'hits')==0,'doubling stops at 255'
@proof
def every_spawn_pays_once():
    "crowds thrown into each other: one kill for each creature, whatever flies into its body afterwards"
    import random; rnd=random.Random(7); g=arena(room=LAST,x=100,y=176); g.w('waves',0); g.step(1); paid={}; wax=[0]; f=g.p.register_file; spawned=0; hits=[0]
    g.p.hook_register(BANK['power_kill'],SYM['power_kill'],lambda _: paid.__setitem__(f.E>>4,paid.get(f.E>>4,0)+1),None)
    g.p.hook_register(BANK['body_hits'],SYM['body_hits'],lambda _: (hits.__setitem__(0,hits[0]+1),bad.append(g.p.memory[f.HL]) if g.p.memory[f.HL] in(5,6) else None),None); bad=[]
    for wave in range(12):
        g.clear(); g.w('inv',255); g.w('glow',9); g.w('px',100); g.w('py',176); g.step(2); paid.clear()
        for i in range(5): g.put(i,(CRAWLER,FLY)[i%2],116+rnd.randrange(0,34),176-(0 if i%2==0 else rnd.randrange(4,14)),rnd.choice((1,2,4)),1,rest=250); g.a(i,'open',200)
        if wave%3==2:
            for j,v in enumerate((40,112,170,1,0)): g.w('shots',v,j)
        g.step(1); spawned+=5
        for t in range(160):
            g.w('inv',255); g.w('px',100); g.w('dir',0); g.w('face',0); g.hold(*(['b'] if t%14<3 else [])); g.step(1)
            for i in range(5):
                if g.a(i,'state')==0 and g.a(i,'kind') and t%14==13: g.a(i,'x',116+i*5)
        eq({k:v for k,v in paid.items() if v!=1},{},f'wave {wave}'); eq(len(paid),5-len([i for i in range(5) if g.a(i,'kind')]),f'wave {wave}: as many kills as dead')
    eq(bad,[],'a body never meets a body'); print('   creatures',spawned,'bodies that hit someone',hits[0]); assert hits[0]>=10
    # a slash and a shot on the same frame
    g=arena(); log=listen(g); g.put(0,CRAWLER,84,80,1,1); g.step(1); g.w('shots',40); g.w('shots',84,1); g.w('shots',78,2); g.w('shots',0,3); g.w('shots',0,4); g.hold('b'); g.step(4); g.hold(); g.step(30); eq(len(calls(log,'power_kill')),1,'killed twice at once')
    # one that hides (SPECIAL) is alive: aimed at, hit, and counted
    g=arena(room=LAST,x=60,y=100); g.w('waves',0); g.w('hang',250); g.put(0,FLY,84,100,1,1); g.put(1,FLY,144,76,30,1,rest=250); g.a(1,'open',120); g.a(1,'state',7); log=listen(g); g.step(1); y=g.r('py'); g.a(0,'y',y); g.a(1,'y',y-24); g.press('b',n=3); g.step(4); eq(calls(log,'power_kill',1),[(0,)],'not the last one'); g.step(56); assert g.a(1,'hits')<30,'the body found it'
def music(g):
    "every song started and every stop from here on"
    log=[]; f=g.p.register_file
    for n in ('music_start','music_stop','music_lit'): g.p.hook_register(BANK[n],SYM[n],lambda n: log.append(f.A if n=='music_start' else n[6:]),n)
    return log
def playing(log):
    "the last song started, unless it was stopped since. Starting one stops the last by itself"
    now=None
    for i,e in enumerate(log):
        if e=='stop' and not (i and isinstance(log[i-1],int)): now=None
        elif e=='lit': now=now if now is None else (now,'lit')
        elif e!='stop': now=e
    return now
@proof
def boss_rooms_play_only_their_bosss_song():
    # the husk moves into Rootwell's own boss room, so doors, saves and death are the run's
    import tempfile
    rom=bytearray(open(ROOT+'.gbc','rb').read()); g=rootwell(); at=node_of(g,BOSS); g.walk(at); room=g.r('room'); rom[BANK['room_table']*0x4000+SYM['room_table']-0x4000+room*16+7]=1
    husk=BANK['boss_table']*0x4000+SYM['boss_table']-0x4000
    with tempfile.NamedTemporaryFile(suffix='.gbc') as file:
        file.write(rom); file.flush(); area,song=1,rom[husk+6]; assert song!=area; print('   the husk sings',song)
        def start(**k): g=rootwell(rom=file.name,**k); return g,music(g)
        def quiet(g,log,n,why):
            seen=len(log)
            for _ in range(n): g.w('inv',99); g.step(1); eq(playing(log),None,why)
            eq([e for e in log[seen:] if e!='stop'],[],why)
        def shut_in(g,log):
            eq(g.r('boss_phase'),1,'it waits'); g.w('inv',255); g.w('px',60); n=0
            while g.r('boss_phase')!=2 and n<20: eq(playing(log),None,'before the doors shut'); g.step(1); n+=1
            g.step(4); eq((g.r('boss_phase'),playing(log)),(2,song),'its own song as they do')
        g,log=start(); g.walk(at-1); log.clear(); g.w('song_area',99); g.walk(at-1); eq(playing(log),area,'outside it is the area\'s'); before=len(log); g.walk(at); eq((g.r('room'),g.r('room_boss')),(room,1)); assert 'stop' in log[before:]; quiet(g,log,120,'as he comes in'); unwon=ram(g)
        shut_in(g,log); g.step(120); eq(playing(log),song)
        g.w('boss_hp',1); g.w('inv',255); n=0
        while g.r('boss_phase')!=3 and n<200: g.w('px',g.r('boss_x')-8); g.w('py',g.r('boss_y')); g.w('dir',0); g.w('face',0); g.press('up','b',n=3); g.step(10); n+=1
        while g.r('boss_phase') and n<900: g.w('inv',99); g.step(1); n+=1
        eq((g.r('boss_phase'),n<900),(0,True),'won'); g.step(2); eq(playing(log),8,'the lamp catches'); n=0
        while g.p.memory[SYM['mu_wait']] and n<200: g.w('inv',99); g.step(1); n+=1
        assert 90<n<140,n; log+=['stop','stop']; quiet(g,log,300,'after the win'); assert g.wax()>=20
        won=ram(g)
        eq((len(g.find(GREAT)),len(g.find(FIRE)),g.r('lit')&2),(0,1,2),'the boss lights the lamp')
        g.walk(at-1); eq(playing(log),(area,'lit'),'once he has left'); g.walk(at); quiet(g,log,120,'back in the empty room'); eq(g.r('boss_phase'),0)
        # the same from the battery, before and after the fight
        for m,phase in ((unwon,1),(won,0)):
            h=G(ram=m,boot=1,rom=file.name); h.step(90); log=music(h); h.p.button("start"); h.step(160); eq((h.r('room'),h.r('boss_phase')),(room,phase)); quiet(h,log,60,'loaded'); assert log==['stop']*len(log),log
        h=G(ram=unwon,boot=1,rom=file.name); h.step(90); log=music(h); h.p.button("start"); h.step(160); shut_in(h,log)
        # he dies in there: no song but the one for dying, and the next candle finds the room quiet again
        h.w('masks',1); h.w('inv',0); h.w('smoulder',0); h.step(1); h.put(5,CRAWLER,h.r('px'),h.r('py'),30,1); before=len(log); n=0
        while not h.r('asleep') and n<200: h.step(1); n+=1
        h.step(32); h.p.button('a')
        while h.r('asleep') and n<900: h.step(1); n+=1
        h.step(60); eq([e for e in log[before:] if e!='stop'],[10,h.r('song_area')&127],'death, then where he wakes'); h.crossing(1); eq(playing(log),area); h.walk(node_of(h,BOSS)); eq(h.r('room_boss'),1); quiet(h,log,120,'the next time'); shut_in(h,log)
@proof
def bosses_wait_in_the_runs_own_rooms():
    import re
    rows=''.join(open(os.path.dirname(ROOT)+'/../'+f).read() for f in ('knight_bosses.blood','knight_bosses_late.blood'))
    for area,(name,song) in enumerate((('WORM',5),('BELL',13),('DRAIN',14),('MOTH',15),('SNUFFER',6)),1):
        hits=int(re.search(name+r'_HITS: u64 = (\d+)',rows)[1])
        g=G(boot=150); g.crossing(area); g.walk(node_of(g,BOSS)); eq(g.r('boss_phase'),1,name); assert g.r('room')<92
        g.hold('right' if g.r('px')<100 else 'left'); n=0
        while g.r('boss_phase')!=2 and n<90: g.w('inv',99); g.step(1); n+=1
        g.hold(); g.step(4); hp=g.r('boss_most')+g.r('boss_most',1)*256; eq(hp,hits*g.r('run_hits'),name+' health, scaled once'); eq(g.r('mu_song'),song,name+' has a song of its own'); l=g.logic
        for f in range(600): g.w('masks',5); g.w('inv',99); g.step(1)
        eq((g.r('boss_phase'),g.r('run_area')),(2,area)); slow=600-(g.logic-l); print('   ',name,'health',hp,'frames late',slow); assert slow<=6,slow
@proof
def every_place_has_its_song():
    now=lambda g:(g.r('mu_song'),g.r('mu_light'),g.r('mu_lamps')); on=lambda g:g.p.memory[SYM['mu_wait']]>0
    # the Crossing's grows with every lamp, and the Hall has its own
    for lit,lamps in ((0,0),(2,1),(2|8,2),(2|8|16,3),(2|4|8|16,4),(63,4)):
        g=G(boot=150); g.walk(0x80); g.w('lit',lit); g.w('song_area',99); g.walk(1); eq(now(g),(0,lamps==4,lamps),f'lamps {lit:b}')
    for area,song in enumerate((1,2,3,4,12),1):
        g=G(boot=150); g.crossing(area); g.w('lit',0); g.w('song_area',99); g.walk(1); eq(now(g)[:2],(song,0),area)
        if area<5: g.w('lit',1<<area); g.walk(0); eq(now(g)[:2],(song,1),'lit')
    # a rest room greets him, and then the region goes on. Leaving sooner brings its song at once
    for soon in (0,1):
        g=rootwell(); at=node_of(g,REST); g.walk(at,wait=0); n=0
        while g.r('mu_song')!=7 and n<90: g.step(1); n+=1
        eq((g.r('mu_song'),on(g)),(7,True)); n=0
        if soon: g.step(60); g.walk(0); eq(g.r('mu_song'),1); continue
        while g.r('mu_song')==7 and n<300: g.step(1); n+=1
        eq(g.r('mu_song'),1); assert 150<n<200,n
    # the shrine's gift
    g=rootwell(); g.walk(node_of(g,SHRINE))
    for i in living(g): g.a(i,'hits',0)
    g.step(90); i=g.find(K['gift'])[0]; g.w('px',g.a(i,'x')); g.w('py',g.a(i,'y')); g.step(8); eq((g.r('abilities'),g.r('mu_song'),on(g)),(1,9,True)); g.step(80); eq(g.r('mu_song'),1)
    # how hot the fight is
    g=arena(); heat=lambda:(g.step(34),g.r('mu_heat'))[1]; eq(heat(),0,'calm'); g.put(0,BRUTE,150,80,200,1,rest=250); g.w('inv',255); eq(heat(),1,'a fight')
    for chain,want in ((3,1),(4,2),(8,2),(9,3)):
        g.w('power_chain',chain); g.w('frame',15); g.step(2); eq(g.r('mu_heat'),want,f'chain {chain}')
@proof
def hits_on_one_frame_share_one_sound():
    "three shots reach three brutes at once: each is hurt and flashes, and one sound and one burst go with it. The next ones have their own"
    g=arena(x=40); n={'burst':0,'say_hit':0}
    # Just outside the Lightning fork's reach. Spread their slots so all three settle on the same tick.
    targets=[(0,6),(4,72),(8,138)]
    for i,x in targets: g.put(i,BRUTE,x,80,200,1,rest=250)
    g.step(2); hp=[g.a(i,'hits') for i,_ in targets]
    for name in n: g.p.hook_register(BANK[name],SYM[name],lambda _,k=name:n.__setitem__(k,n[k]+1),None)
    def shoot():
        for k,(_,x) in enumerate(targets):
            for j,v in enumerate((9,x+4,86,0,0,0,0,0)): g.w('shots',v,k*8+j)
        g.step(2); return [g.a(i,'flash') for i,_ in targets]
    flash=shoot()
    lost=[a-g.a(i,'hits') for (i,_),a in zip(targets,hp)]; assert all(lost) and all(flash),(lost,flash)
    eq(n,{'burst':1,'say_hit':1}); g.step(8); shoot(); eq(n,{'burst':2,'say_hit':2})
@proof
def every_boss_exit_is_safe():
    g=G(boot=150)
    for area,name in enumerate(('thorn bed','the bell chamber','the last drain',"the moth's bed",'his room'),1):
        for flip in (0,1):
            room=pool_room(name)
            g.goto(room,kind=BOSS,area=area,flip=flip,side=flip)
            traps=[i for i in range(256) if g.r('cells',i) in (2,3)]
            assert bool(traps)==(area in (1,4)),(name,traps)
            g.goto(room,kind=BOSS,area=area,flip=flip,side=flip,state=2)
            assert not any(g.r('cells',i) in (2,3) for i in range(256)),(name,flip)
            for i in traps:
                hp=g.r('masks'); g.w('arrival',0); g.w('inv',0); g.w('px',16*(i%16)); g.w('py',i&240); g.w('vy',0); g.step(8)
                eq(g.r('masks'),hp,(name,flip,i))
@proof
def the_last_blow_wins_the_run():
    g=G(boot=150); g.crossing(5); g.walk(node_of(g,BOSS)); g.hold('right' if g.r('px')<100 else 'left'); n=0
    while g.r('boss_phase')!=2 and n<90: g.w('inv',99); g.step(1); n+=1
    altar=[]
    g.p.hook_register(BANK['bow_altar'],SYM['bow_altar'],lambda _:altar.append(g.t),None)
    # his last tenth, with the lights answered: the next blow ends it
    g.hold(); g.step(200); log=music(g); g.w('wax',5,3); wins=g.r('run_wins'); g.w('snuf_end',3); g.w('boss_hp',1); g.w('boss_hp',0,1); g.w('boss_low',1); g.step(3); n=0
    while g.r('boss_phase')==2 and n<60: g.w('px',g.r('rig_x_2')-14); g.w('dir',0); g.w('face',0); g.w('inv',99); g.press('b',n=3); g.step(12); n+=1
    n=0
    while g.r('run_wins')==wins and n<900: g.step(1); n+=1
    eq((g.r('run_wins'),g.wax()),(wins+1,0),'won as the lamp catches, and the wax is in the bank'); h=G(ram=ram(g),boot=200); eq((h.r('run_wins'),h.r('run_area'),h.r('masks')),(wins+1,0,h.r('masks_max')),'whatever happens to the power')
    while not g.p.memory[SYM['page_up']] and n<3000: g.step(1); n+=1
    eq(altar,[],'no altar over the ending')
    assert g.p.memory[SYM['page_up']],'no ending'; g.step(60); g.p.button('a'); g.step(19); eq(g.r('pg_id'),17,'credits'); g.press('start',n=4); g.step(120); eq((g.r('run_area'),g.r('boss_phase'),g.r('masks'),g.r('room')),(0,0,g.r('masks_max'),h.r('room')),'the next candle'); eq([e for e in log if e!='stop'],[8,16,17,0],'the lamp, dawn, the credits, then the Crossing'); x=g.r('px'); g.hold('left'); g.step(14); assert g.r('px')<x-10
@proof
def the_first_run_sends_them_one_at_a_time():
    for novice in (1,0):
        g=rootwell(1); g.w('run_novice',novice); starts=[]; was={}
        for i in range(4): g.put(i,FLY,60+i*30,g.r('room_bottom')-66,200,0,rest=0)
        for t in range(600):
            g.w('inv',99); g.w('masks',4); g.w('px',120); g.w('py',g.r('room_bottom')-16); g.w('vy',0); g.step(1)
            for i in range(4):
                if g.a(i,'state')==1!=was.get(i): starts.append(g.logic)
                was[i]=g.a(i,'state')
        close=sum(b-a<30 for a,b in zip(starts,starts[1:])); print('   novice',novice,'attacks',len(starts),'closer than 30 frames',close); assert len(starts)>5; eq(close>0,not novice)
def stand_at(g,i): g.w('px',g.a(i,'x')); g.w('py',g.a(i,'y')); g.w('vy',0); g.step(6); eq(g.r('near_gift'),i*16+1,'marked with an arrow'); g.press('up',n=2); g.step(8); g.p.button('a'); g.step(10)
@proof
def a_rest_room_gives_an_oil_and_a_shop_sells():
    g=rootwell(); g.w('masks',2); g.w('wax',7,3); g.walk(node_of(g,REST)); eq((g.r('masks'),g.wax()),(g.r('masks_max'),0),'whole again, and the wax is in the bank'); oils=g.find(K['gift']); offer=[g.r('run_offer',i) for i in range(3)]; eq(len(oils),3); eq([g.p.memory[0xDD01+i*16] for i in oils],[g.p.memory[0xDD01+oils[0]*16]-offer[0]+o for o in offer],'an icon each')
    stand_at(g,oils[1]); assert g.r('run_oil_mask',offer[1]//8)>>offer[1]%8&1,'the one he took'; eq([i for i in oils if g.a(i,'kind')==K['gift']],[],'and the others go')
    # a stall: too dear, then sold, and the old weapon at his feet
    g=G(boot=150); g.w('run_met',255); g.crossing(2); g.walk(node_of(g,CHANDLER)); goods=g.find(K['gift']); print('   goods',[(g.p.memory[0xDD01+i*16]) for i in goods],'offers',[g.r('run_offer',i) for i in range(4)]); assert len(goods)>=3
    new=g.r('run_offer'); slot='blade' if new in BLADES else 'ember'; old=g.r(slot); g.w('masks',2); stand_at(g,goods[0]); eq((g.r(slot),g.r('run_sold')),(old,0),'too dear'); g.p.button('b'); g.step(8); g.w('wax',1); g.step(1); stand_at(g,goods[0]); eq((g.r(slot),g.r('run_sold'),g.a(goods[0],'kind')),(new,1,K['stand'])); eq([g.a(i,'hits') for i in g.find(WEAPON)],[old]); left=g.wax(); assert 0<left<1000,left
    heart=next(i for i in goods if g.p.memory[0xDD01+i*16]==65); stand_at(g,heart); eq((g.r('masks'),g.a(heart,'kind')),(3,K['stand'])); assert g.wax()<left
@proof
def a_short_press_gets_onto_a_ledge_two_up():
    missed=[(d,'left' if l else 'right') for l in (False,True) for d in range(0,25,2) if not ledge.go((6,d,l))[3]]; eq(missed,[],'6 frames held, from')
def open_air(wings=0,**k):
    g=ledge.bench({},abilities=wings,**k); g.w('px',80); g.w('py',176); g.w('masks',4); g.step(3); return g
def speed_up(g): return (g.r('vy')^128)-128
def air_presses(g,n=5,*keys):
    "A pressed up to `n` times in the air, each at the top of the jump before. How many did something?"
    did=0
    for i in range(n):
        while speed_up(g)<0: g.step(1)
        g.hold(*keys); g.step(1)
        if g.r('py')>150: break
        g.hold('a',*keys); g.step(3); did+=speed_up(g)<-30
    g.hold(*keys); return did
@proof
def two_jumps_or_three_with_the_wings():
    for wings,air in ((0,1),(4,2)):
        def fresh(*keys):
            g=open_air(wings); g.w('inv',250); g.hold('a'); g.step(3); assert speed_up(g)<-50; eq(air_presses(g,4,*keys),air,f'jumps in the air, abilities {wings}, held {keys}'); return g
        fresh('down'); g=fresh(); eq(g.r('winged'),air)
        g.hold(); g.step(90); eq((g.r('ground')>0,g.r('winged')),(True,0),'landing gives them back'); g.hold('a'); g.step(3); eq(air_presses(g,4),air,'after landing')
        # a pogo, with all of them spent
        g=fresh(); g.hold('down'); g.put(0,BRUTE,g.r('px'),174,60,1,rest=250); hit=0
        for f in range(90):
            if 174-g.r('py')<20 and not hit: g.hold('down','b'); hit=1
            g.step(1)
            if g.r('bounce'): break
        assert g.r('bounce'),'no pogo'; eq(g.r('winged'),0,'a pogo gives them back'); g.clear(); eq(air_presses(g,4),air,'after a pogo')
        # a clash, the same
        g=fresh(); g.w('inv',0); g.w('face',0); g.w('vy',0); g.put(0,CRAWLER,g.r('px')+26,g.r('py'),60,1); g.a(0,'state',2); g.a(0,'wait',10); g.step(1); g.hold('b')
        for f in range(12):
            g.step(1)
            if g.a(0,'state')==4: break
        eq((g.a(0,'state'),g.r('masks'),g.r('ground')),(4,4,0),'no clash in the air'); eq(g.r('winged'),0,'a clash gives them back')
@proof
def late_and_early_presses_count():
    # off the edge of a floor, pressed so the game sees it on the n-th frame in the air. A press shows two steps later
    def edge(at=None):
        g=ledge.bench({12:'########........',13:'########........'}); g.w('px',100); g.w('py',176); g.step(3); g.hold('right')
        for f in range(1,60):
            if f==at: g.hold('right','a')
            g.step(1)
            if at is None and not g.r('ground'): return f
            if at is not None and f==at+1: return speed_up(g)<-50,g.r('winged')
    e=edge(); got=[edge(e+n-2) for n in range(1,12)]; print('   late',got); eq(got[:7],[(True,0)]*7,'seven frames late'); eq(got[8:],[(True,1)]*3,'later than that')
    # falling with floor close below it waits and is a whole jump. Higher up it's the one in the air
    def fall(px,vy,used=0,wait=0):
        "his height when the game sees the press, whether a whole jump came of it, and how many in the air it cost"
        g=open_air(); g.w('winged',used); g.w('py',176-px); g.w('vy',vy); g.w('coyote',0); g.w('ground',0); g.step(1+wait); g.hold('a'); g.step(1); y=g.r('py'); g.step(1); g.hold('a'); low=speed_up(g)
        for f in range(20): g.step(1); low=min(low,speed_up(g))
        return 176-y,low<-50,g.r('winged')
    for vy in (0,16,40):
        near=[r for r in (fall(px,vy) for px in range(4,14)) if 0<r[0]<=8]; assert len(near)>3; print('   near the floor at speed',vy,near); eq([r[1:] for r in near],[(True,0)]*len(near),f'near the floor at speed {vy}')
        eq(fall(30,vy)[1:],(True,1),f'far from it at speed {vy}')
    # with none left in the air, a press is kept until the floor comes, but not for long
    got=[fall(40,40,1,w) for w in range(14)]; print('   early (height, whole jump, spent)',got); eq({r[1] for r in got if 0<r[0]<=17},{True}); eq({r[1] for r in got if r[0]>28},{False})
@proof
def standing_jump_onto_the_tall_hurdle():
    for flip in (0,1):
        g=G(boot=150); g.goto(pool_room('the hurdles'),93 if flip else 147,128,kind=CHASE,area=5,flip=flip,side=flip)
        g.clear(); g.w('smoke',0); side=ways(flip)[0]; g.hold(side); g.step(12); eq(g.r('py'),128)
        g.hold(side,'a'); g.step(12); g.hold(side)
        for i in range(28):
            g.step()
            if g.r('ground'): break
        eq(fields(g,'py','ground','pulled'),(80,1,1))
@proof
def the_lift_goes_only_where_he_can_stand():
    wall={10:'........########',11:'........########'}
    def lift(rows,left,vy,below=5,**k):
        g=ledge.bench({**wall,**rows},left); g.w('masks',4); g.w('inv',0); g.w('px',ledge.side(114,left)); g.w('py',144+below); g.w('vy',vy); g.w('winged',1); g.w('coyote',0)
        for n,v in k.items(): g.w(n,v)
        g.hold('left' if left else 'right'); up=False
        for f in range(16): g.step(1); up|=g.r('ground')>0 and g.r('py')==144
        return up,g.r('masks')
    for left in (False,True):
        for vy,below in ((0,3),(20,-6),(-20,9)): eq(lift({},left,vy,below),(True,4),f'clear, left {left}, speed {vy}')
        eq(lift({},left,20,12)[0],False,'too far below')
        for rows,why in (({9:'........^^^^^^^^'},'spikes'),({9:'........vvvvvvvv'},'hot wax'),({8:'........########'},'too low to stand'),({10:'........--------',11:'.'*16},"a one-way ledge's side")):
            for vy,below in ((0,3),(-20,9)): eq(lift(rows,left,vy,below),(False,4),f'{why}, left {left}, speed {vy}')
        eq(lift({},left,20,3,stagger=16)[0],False,'staggered')
        # in a dash too, over a little less, and nowhere else
        dash=dict(dash_time=12,dashed=1,dash_air=1,**dict.fromkeys(('dir','face','dash_dir'),int(left))); eq([lift({},left,0,below,**dash)[0] for below in (3,6)],[True,True],'in a dash')
        for rows in ({9:'........^^^^^^^^'},{8:'........########'}): eq(lift(rows,left,0,3,**dash),(False,4),'nor there in a dash')
@proof
def nothing_moves_until_he_does():
    g=G(boot=150); at=lambda:[(g.a(i,'x'),g.a(i,'state')) for i in g.find(CRAWLER)]; was=at(); eq(len(was),3); assert min(x for x,_ in was)-g.r('px')>=90,'they start far off'
    g.step(600); eq((g.r('masks'),at()),(g.r('masks_max'),was),'ten seconds of reading'); g.press('up',n=4); g.step(60); assert at()!=was,'then they come'
    # the same after he dies there
    g.w('masks',1); g.w('smoulder',0); g.put(5,CRAWLER,g.r('px'),g.r('py'),30,1); n=0
    while not g.r('asleep') and n<200: g.step(1); n+=1
    while g.r('asleep') or g.r('shade_bg')!=3: g.step(1)
    was=at(); g.step(300); eq((g.r('masks'),at()),(g.r('masks_max'),was),'and after a death')
@proof
def the_prompt_shows_the_button_of_his_layout():
    from collections import Counter
    art=open(os.path.dirname(ROOT)+'/../knight_art.blood').read(); at=128
    for n,c in re.findall(r'\("(\w+)", (\w+)\)',art.split('fn common_sheet')[1].split(']\n')[0]):
        if n=='arrow': ARROW=at
        if n=='select': SELECT=at
        at+=len(''.join(art.split('const '+c+': str = """')[1].split('"""')[0].split()))//64
    def shown(g): return Counter(g.p.memory[0xFE00+i*4+2] for i in range(40) if 0<g.p.memory[0xFE00+i*4]<160)
    for two in (0,1):
        g=arena(room=LAMP_ROOM); g.goto(LAMP_ROOM,50,112); g.w('layout',two); l=g.find(LAMP)[0]; g.w('px',g.a(l,'x')); g.w('py',g.a(l,'y')); g.step(6); eq(g.r('near_lamp'),1); s=shown(g); eq((s[ARROW],s[SELECT],s[SELECT+2]),(0,1,1) if two else (1,0,0),f'at a lamp, layout {two+1}')
        g.press('up',n=2); g.step(16); eq(g.r('resting'),1-two,'up');
        if two: g.step(30); g.press('select',n=2); g.step(16); eq(g.r('resting'),1,'select rests')
        g=arena(); g.w('layout',two); g.put(0,WEAPON,60,80,0,0); g.a(0,'hits',1); g.step(6); s=shown(g); eq((s[ARROW],s[SELECT],s[SELECT+2]),(0,1,1) if two else (1,0,0),f'over a weapon, layout {two+1}')
@proof
def heal_starts_once_he_stands_still():
    for two in (0,1):
        for d in (3,6,7,9,15,40):
            g=arena(x=20); g.w('layout',two); g.w('glow',3); g.w('masks',2); g.w('smoulder',0); g.step(2); b='a' if two else 'b'; g.hold('right','down',b); g.step(d); eq(g.r('kindle'),0); g.hold('down',b); g.step(70); eq((g.r('masks'),g.r('glow')),(3,0),f'layout {two+1}, walked {d} frames into it')
    g=arena(x=20); g.w('glow',9); g.w('masks',2); g.w('smoulder',0); g.step(2); g.hold('down','b'); g.step(30); assert g.r('kindle'); g.hold('right','down','b'); g.step(3); eq(g.r('kindle'),0,'walking off puts it out'); eq(g.r('masks'),2)
@proof
def presses_in_a_scene_are_forgotten():
    def after(go,done,*k,at=20):
        g=arena(room=PIT,x=16,y=112); go(g); n=0; ends=[]; g.p.hook_register(0,SYM['after_scene'],lambda _: ends.append(g.t),None)
        while not g.r(done) and n<200: g.step(1); n+=1
        assert g.r(done) and n<200; g.step(at); g.press(*k,n=5); eq(ends,[],'still in the scene'); n=0
        while (g.r(done) or g.r('shade_bg')!=3) and n<300: g.step(1); n+=1
        g.step(4); eq((g.p.memory[SYM['page_up']],g.r('vy')&128,g.r('cut'),g.r('roll_time')),(0,0,0,0),f'{k} at {at}'); g.step(12)
        g.press('a',n=3); assert g.r('vy')&128,'and the next one counts'
    def dies(g): g.w('masks',1); g.w('smoulder',0); g.put(0,CRAWLER,16,112,30,1)
    for at in (3,12,22):
        for k in ('a','b','start'): after(dies,'asleep',k,at=at-3)
@proof
def a_shot_ends_at_the_edge_of_a_whole_room():
    for two in range(2):
        for x,d,step in ((9,1,4),(1,1,4),(236,0,4),(240,0,4)):
            g=arena(room=GREAT_HALL,x=120,y=176); g.w('waves',0); g.w('doors_on',0); cell(g,0,0)
            for y in (10,11): g.p.memory[0xC700+y*16]=0; g.p.memory[0xC700+y*16+15]=0
            g.w('px',x); g.w('py',176); g.w('dir',d); g.w('face',d); g.w('glow',9); g.w('ember',8); xs=[]; g.step(1); g.hold('b')
            for _ in range(40):
                g.w('leave',0); g.w('px',x); g.step(1); xs+=[g.r('shots',i*8+1) for i in range(6) if g.r('shots',i*8)]
            far=[v for v in xs if (v>128)==(x<128)]; eq(far,[],f'from {x} facing {"left" if d else "right"}')
@proof
def a_gate_stops_the_blade():
    for face in (0,1):
        g=arena(room=GREAT_HALL,x=100,y=176); g.w('waves',0); c=8 if face==0 else 4; at=lambda y:0xC700+y*16+c
        def swing(kind,wall):
            for y in (10,11): g.p.memory[at(y)]=wall
            g.clear(); g.w('px',c*16+(-13 if face==0 else 13)); g.w('py',176); g.w('dir',face); g.w('face',face); g.put(0,kind,c*16+(14 if face==0 else -14),176,30,1-face); g.w('inv',99); g.step(2); g.press('b',n=3); g.step(14); return 30-g.a(0,'hits')
        assert swing(BRUTE,0)>0,'nothing between'; eq(swing(BRUTE,0x83),0,'a gate'); eq(swing(BRUTE,0x85),0,'a door')
        g.p.memory[at(10)]=0; g.p.memory[at(11)]=0x80; g.clear(); g.w('px',c*16+(-13 if face==0 else 13)); g.put(0,BRUTE,c*16,160,30,1-face); g.step(2); g.press('b',n=3); g.step(14); assert g.a(0,'hits')<30,'up on a step he is still in reach'
@proof
def falling_again_and_again_costs_again():
    g=G(boot=150); g.walk(3); g.clear(); g.w('masks',6); g.step(40); g.hold('right'); n=0; seen=[]
    while g.r('masks')>2 and n<1500:
        g.step(1); n+=1
        if not seen or g.r('masks')!=seen[-1]: seen.append(g.r('masks'))
    print('   masks',seen,'in',n,'frames'); assert g.r('masks')<=2
def shaft(left=0,cell='#',x=None,y=30,layout=0,rows=None,**k):
    "beside a tall wall on his right, or on his left, made of `cell`"
    g=ledge.bench(rows or {n:'...............#' for n in range(1,12)},left,**k); g.w('masks',4); g.w('layout',layout)
    if cell!='#':
        for n in range(1,12): g.w('cells',cell,n*16+(0 if left else 15))
    g.w('px',ledge.side(227 if x is None else x,left)); g.w('py',y); g.w('vy',0); g.w('coyote',0); g.step(1); return g
WALLS=[(left,layout) for left in (0,1) for layout in (0,1)]
def jump_key(layout): return 'up' if layout else 'a'
def ways(left): return ('left','right') if left else ('right','left')
@proof
def he_grips_a_wall_and_slides():
    for left,layout in WALLS:
        to,off=ways(left); g=shaft(left,layout=layout,y=24); g.step(12); assert speed_up(g)>30; g.hold(to); g.step(2); eq((g.r('grip')>0,g.r('vy')),(True,5),'a third of a pixel a frame')
        v=[]; y=[]
        for _ in range(75): g.step(1); v.append(g.r('vy')); y.append(g.r('py'))
        eq(v,sorted(v)); eq(v[-1],16,'a pixel a frame at most'); assert 45<=v.index(16)<=65,v.index(16); assert max(b-a for a,b in zip(y,y[1:]))==1
        # letting go, or pushing away
        for keys in ((),(off,)): g.w('py',40); g.hold(to); g.step(3); assert g.r('grip'); g.hold(*keys); g.step(2); eq(g.r('grip'),0); g.step(6); assert g.r('vy')>16,'he falls again'
    # onto the floor, without a stumble, and off the end of a wall
    g=shaft(y=100); g.hold('right'); g.step(110); eq((g.r('ground'),g.r('grip'),g.r('py')),(1,0,176))
    g=shaft(rows={n:'...............#' for n in range(1,6)},y=40); g.hold('right'); g.step(6); assert g.r('grip'); low=0
    while g.r('grip') and low<200: g.step(1); low+=1
    assert 5<=(g.r('py')+15)//16<=6,g.r('py'); g.step(8); assert g.r('vy')>20
    # hurt
    g=shaft(y=60); g.hold('right'); g.step(10); assert g.r('grip'); g.w('inv',0); g.put(0,CRAWLER,g.r('px')-4,g.r('py'),30,0); g.step(2)
    while g.r('stop'): g.step(1)
    g.step(2); assert g.r('stagger'); eq((g.r('grip'),g.r('wall_grace')),(0,0))
@proof
def he_kicks_off_a_wall():
    for left,layout in WALLS:
        to,off=ways(left); J=jump_key(layout); out=lambda g:(g.r('px')-was)*(1 if left else -1)
        # what is held doesn't matter for eight frames, and it goes as high as the jump in the air
        for keys in ((to,),(),(off,)):
            g=shaft(left,layout=layout,y=130); g.hold(to); g.step(6); assert g.r('grip'); was=g.r('px'); y=g.r('py'); g.hold(*keys,J); g.step(2); eq((g.r('vy')>128,g.r('kick_time'),g.r('winged'),g.r('grip')),(True,8,1,0)); g.step(8); eq(g.r('kick_time'),0); assert out(g) in (16,17),(keys,out(g)); top=y
            for _ in range(20): g.step(1); top=min(top,g.r('py'))
            assert 35<=y-top<=36,('as high as any jump',y-top)
            if keys==(to,): assert out(g)<10,'then he steers again'
        # once: after that he only slides
        g=shaft(left,layout=layout,y=130); g.w('winged',1); g.hold(to); g.step(8); assert g.r('grip'); g.hold(to,J); g.step(4); assert g.r('grip') and not g.r('kick_time') and g.r('vy')<=16
        # six frames after letting go it still counts, and later it's the jump in the air
        for late in range(1,9):
            g=shaft(left,layout=layout,y=60); g.hold(to); g.step(8); g.hold(off if late%2 else None) if late%2 else g.hold(); g.step(late); g.hold(J); g.step(2); eq((g.r('kick_time')>0,g.r('winged')),(late<=6,1),f'{late} frames late')
        # as he comes to it, a jump from three pixels off already kicks
        for gap in (1,3,4,8):
            g=shaft(left,layout=layout,x=227-gap,y=60); g.w('speed',0); g.hold(to,J); g.step(2); eq((g.r('kick_time')>0,g.r('winged')),(gap<=3,1),f'{gap} px off')
        # held towards it, but no jump: rising fast past it he is let alone
        g=shaft(left,layout=layout,y=130); g.w('vy',0xC3); g.hold(to,J); g.step(8); eq((g.r('grip'),g.r('kick_time')),(0,0))
@proof
def the_belfrys_gift_makes_a_wall_give_everything_back():
    for left,layout in WALLS:
        to,off=ways(left); J=jump_key(layout); g=shaft(left,layout=layout,y=160,abilities=2); g.w('winged',1); g.w('dashed',1); g.hold(to); g.step(3); assert g.r('grip'); eq((g.r('winged'),g.r('dashed')),(0,0)); high=g.r('py'); kicks=0
        for _ in range(3):
            n=0
            while not g.r('grip') and n<60: g.step(1); n+=1
            assert g.r('grip'),'back on it'; g.hold(to,J); g.step(3); kicks+=g.r('kick_time')>0; g.hold(to); g.step(6)
        eq(kicks,3); assert g.r('py')<high-45,(high,g.r('py'))
        # pressed up to eight frames before he touches it, with no jump left
        for early in (*range(1,9),14):
            g=shaft(left,layout=layout,x=211,y=30,abilities=2); g.w('winged',1); g.w('speed',21); g.hold(to); n=0
            s=shaft(left,layout=layout,x=211,y=30,abilities=2); s.w('winged',1); s.w('speed',21); s.hold(to)
            while not s.r('grip'): s.step(1); n+=1
            g.step(n-early); g.hold(to,J); g.step(2); g.hold(to); g.step(early+1); eq(g.r('kick_time')>0 or g.r('vy')>128,early<=8,f'{early} early')
@proof
def some_walls_are_no_hold():
    def touch(y=60,n=10,**k): g=shaft(y=y,**k); g.hold('right'); g.step(n); return g
    assert touch().r('grip') and touch(cell=0x81).r('grip')
    for c in (0x82,0x83,0x84,0x85,0x86,1,2,3): eq(touch(cell=c,n=6).r('grip'),0,f'cell {c:#x}')
    for y in (170,): eq(touch(y=y,n=4).r('grip'),0,'about to land')
    # his chest or his feet alone aren't enough
    g=touch(rows={6:'...............#'},y=100,n=1); eq(g.r('grip'),0)
    g=touch(rows={n:'...............#' for n in range(1,6)},y=76,n=1); eq(g.r('grip'),0)
    # a creature is no wall
    g=shaft(x=100,y=60); g.w('inv',250); g.put(0,BRUTE,112,60,200,1,rest=250); g.hold('right'); g.step(3); eq(g.r('grip'),0)
    # and where the ledge takes him, it does
    g=shaft(rows={n:'............####' for n in range(8,12)},x=179,y=119); g.w('vy',0); g.hold('right'); g.step(6); eq((g.r('py'),g.r('ground'),g.r('grip')),(112,1,0)); assert g.r('px')>179
@proof
def on_a_wall_he_fights_facing_away():
    for left,layout in WALLS:
        to,off=ways(left); g=shaft(left,layout=layout,y=50); slash='a' if layout else 'b'; g.hold(to); g.step(8); g.put(0,BRUTE,ledge.side(205,left),g.r('py')+6,200,1,rest=250); g.hold(to,slash); g.step(3); g.hold(to); g.step(8)
        eq((g.r('cut_face'),g.r('grip')>0),(1-left,True)); assert g.a(0,'hits')<200,'it lands'
        g=shaft(left,layout=layout,y=50); g.w('glow',9); g.w('ember',8); g.hold(to); g.step(8); xs=[]; g.hold(to,'b');
        for _ in range(30): g.step(1); xs+=[g.p.memory[SYM['shots']+i*8+1] for i in range(6) if g.p.memory[SYM['shots']+i*8]]
        assert xs and g.r('grip'); assert all((x<g.r('px'))!=bool(left) for x in xs),xs
        # down is still a pogo, and with the first shrine's gift he dashes off
        g=shaft(left,layout=layout,y=50); g.hold(to); g.step(8); g.put(0,BRUTE,g.r('px'),g.r('py')+26,200,1,rest=250); g.hold(to,'down',slash); g.step(6); assert g.r('vy')>128 and not g.r('grip')
        g=shaft(left,layout=layout,y=50,abilities=1); g.hold(to); g.step(20); taps(g,off,3); assert g.r('dash_time'); g.step(4); assert abs(g.r('px')-ledge.side(227,left))>8
@proof
def a_wall_never_slows_a_jump_onto_a_ledge():
    # the same presses beside slick rock, which he can't grip: just as many get up, and never later
    for left in (0,1):
        for cells in (2,3,4):
            start={}
            for slick in (0,1):
                g=ledge.bench({r:'........########' for r in range(12-cells,12)},left)
                if slick:
                    for r in range(12-cells,12): g.w('cells',0x82,r*16+(7 if left else 8))
                start[slick]=(g,io.BytesIO()); g.p.save_state(start[slick][1])
            for gap in (0,3,8,16,28):
                for first,second in ((3,0),(8,0),(24,0),(24,18),(24,22),(24,27),(24,32)):
                    if cells>2 and not second: continue
                    n={}
                    for slick in (0,1):
                        g,state=start[slick]; state.seek(0); g.p.load_state(state); g.hold(); g.w('px',ledge.side(115-gap,left)); g.w('py',176); g.step(2); to=ways(left)[0]; n[slick]=None
                        for f in range(85):
                            g.hold(to,*(['a'] if f<first and f!=second-1 or second and second<=f else [])); g.step(1)
                            if g.r('ground') and g.r('py')==176-cells*16: n[slick]=f; break
                    assert n[1] is None or n[0] is not None and n[0]<=n[1],(left,cells,gap,first,second,n)
@proof
def a_big_swing_ends_in_the_freeze():
    "six under one swing: the first is hurt on the same frame as one alone, with the same freeze, and the rest before the world moves on"
    def swing(n,hits):
        g=arena(); [g.put(i,CRAWLER,80+i*4,80,hits,1,rest=250) for i in range(n)]
        g.w('blade',6); g.w('face',0); g.w('dir',0); g.w('inv',250); g.step(2); by=[]; g.p.hook_register(BANK['pw_kill'],SYM['pw_kill'],lambda _:by.append(g.p.memory[SYM['blow']]),None); l,t=g.logic,g.t; film=[]; g.hold('b')
        for f in range(40): g.step(1); g.hold(); film.append(([g.a(i,'hits') if g.a(i,'state')!=5 else 0 for i in range(n)],g.r('stop'),[g.a(i,'x') for i in range(n)],g.r('owing')))
        eq(g.logic-l,g.t-t,'no frame lost'); first=next(f for f,(h,*_) in enumerate(film) if h[0]!=hits); return film,first,by
    for hits in (200,1):
        one,at,_=swing(1,hits); six,first,kills=swing(6,hits); freeze=lambda film,f:next(i for i in range(f+1,40) if not film[i][1] and not film[i][3])
        eq(first,at,'on the same frame'); eq(six[first][0].count(hits)>0,True,'some wait'); late=max(f for f in range(1,40) if six[f][0]!=six[f-1][0]); end=freeze(six,first)
        print('   first on',first,'last on',late,'the freeze ends',end,'alone',freeze(one,at)); assert six[first][1] and late<=end==freeze(one,at),(late,end)
        eq(six[late][0],[one[-1][0][0]]*6,'each once'); eq(six[late][2] if hits>1 else 0,six[first][2] if hits>1 else 0,'nobody moved'); eq(kills,[] if hits>1 else [0]*6,'six kills, each by the slash')
@proof
def every_kill_is_paid_for_what_did_it():
    "a tall creature and a short one, killed in each of the ten ways: `power_kill` hears which"
    def kill(kind,how):
        g=arena(x=60); m=g.p.memory; paid=[]; g.p.hook_register(BANK['pw_kill'],SYM['pw_kill'],lambda _:paid.append(g.p.register_file.B),None)
        g.w('layout',1); g.w('face',0); g.w('dir',0); g.w('inv',255); g.w('glow',9); x,y=dict(up=(62,50),down=(62,80),shot=(110,80),body=(120,80)).get(how,(80,80))
        if how=='wall': g.w('px',122); x=142
        g.put(0,kind,x,y,200,1,rest=250); keep=lambda:(g.a(0,'x',x),g.a(0,'y',y),g.a(0,'rest',250),g.w('inv',255),g.w('px',122 if how=='wall' else 60)); [(keep(),g.step(1)) for _ in range(12)]; last=lambda:g.a(0,'hits',1)
        if how=='bell': g.put(5,K['bell'],78,64,1,0); g.step(2); g.press('a',n=3); g.step(24); assert g.a(0,'open') and m[SYM['why']]==5,'it rang'
        if how=='wall':
            g.press('a',n=3); g.step(8); assert g.a(0,'open') and m[SYM['why']]==6,'knocked against the wall'; g.a(0,'open',60)
        if how=='finish': g.a(0,'state',4); g.a(0,'open',60)
        if how=='body': g.put(1,CRAWLER,80,80,1,1,rest=250)
        if how=='burn': g.q.append((0xDC0E,2))
        if how=='back': g.q+=[(SYM['shots']+o,v) for o,v in enumerate((20,x+8,y+4,252,0,1,0,0))]
        keep(); last()
        if how=='down': g.w('py',57); g.w('vy',0); g.w('ground',0); g.hold('down','a')
        elif how=='up': g.hold('up','a')
        elif how=='shot': g.hold('b')
        elif how not in('burn','back'): g.hold('a')
        for f in range(70):
            g.step(1); f==3 and g.hold()
            if paid and (how!='body' or len(paid)>1): break
            if how not in('wall','bell','body') and g.a(0,'state')<5: keep()
        g.p.stop(False); return paid
    names='slash up down shot body bell wall finish burn back'.split()
    for kind in (K['needle_fly'],K['fly']):
        got={how:kill(kind,how) for how in names}; print('  ',got); eq({h:(v or [None])[-1] for h,v in got.items()},{h:i for i,h in enumerate(names)})
    # any two, or all, on the same frame, on one creature or a full frame of six where most have to wait: counted, paid and scored once each
    once=('pw_kill','pw_run_kill','pw_drop'); waited=0; row=0
    for some in [c for n in (2,3,4) for c in itertools.combinations(('slash','shot','body','burn'),n)]:
        for n in (1,6):
            for thrower in (0,7):
                g=arena(x=60); m=g.p.memory; got=Counter(); [g.p.hook_register(BANK[l],SYM[l],lambda l:m[SYM['m_i']]<192 and got.update([l]),l) for l in once] # a combo's wax falls later, from no slot
                [g.w(k,v) for k,v in dict(layout=1,face=0,dir=0,inv=255,glow=9,blade=6,ember=11,power_pierce=1).items()]; who=range(1,n+1); kills=g.r('run_kills')+256*g.r('run_kills',1)
                for i in who: g.put(i,(K['needle_fly'],K['fly'])[i%2],78+i*2,80,200,1,rest=250)
                g.step(12); g.hold(*(['a'] if 'slash' in some else [])); t=0
                while t<12 and 'slash' in some and not any(g.a(i,'hits')<200 for i in who): g.step(1); t+=1
                # that swing has begun, and has yet to meet these
                g.w('cut_id',g.r('cut_id')+1); g.hold()
                for i in who: g.a(i,'hits',1); g.a(i,'x',78+i*2); g.a(i,'y',80); g.a(i,'open',30); g.a(i,'knock',0); g.a(i,'state',0); g.a(i,'timer',(30-4*i)&31 if 'burn' in some else 1); g.q.append((0xDC0E+i*16,2 if 'burn' in some else 0))
                if 'shot' in some: g.q+=[(SYM['shots']+j*8+o,v) for j in range(6) for o,v in enumerate((20,80+j,84,4,0,0,0,0))]
                if 'body' in some: g.put(thrower,CRAWLER,72,80,1,0,rest=255); g.a(thrower,'state',5); g.a(thrower,'wait',1)
                for f in range(80): g.step(1); g.w('inv',255); waited+=bool(g.r('owing'))
                dead=sum(not g.a(i,'kind') or g.a(i,'state') in(5,6) for i in who); eq([got[l] for l in once]+[g.r('run_kills')+256*g.r('run_kills',1)-kills],[dead]*4,(some,n,thrower)); assert dead or n>1,(some,n,'nobody died'); row+=dead; g.p.stop(False)
    print('   two or more at once: dead',row,'frames on which some waited',waited); assert row>60 and waited>20
@proof
def many_shots_end_in_the_freeze():
    "six shots that go through six at once: the first is hurt on the same frame as one alone, everyone by as much as one alone, and no frame is lost"
    def volley(who,hits):
        g=arena(); g.w('ember',13); g.w('power_pierce',1); g.w('inv',250); [g.put(i,CRAWLER,80+i*2,80,hits,1,rest=250) for i in who]; g.step(2); kills=[]; g.p.hook_register(BANK['pw_kill'],SYM['pw_kill'],lambda _:kills.append(g.p.memory[SYM['blow']]),None)
        for i in range(6): g.q+=[(SYM['shots']+i*8+o,v) for o,v in enumerate((20,84+i,84,32,0,0,0,0))]
        l,t=g.logic,g.t; film=[]
        for f in range(40): g.step(1); film.append(([g.a(i,'hits') if g.a(i,'state')!=5 else 0 for i in who],g.r('owing')))
        eq(g.logic-l,g.t-t,'no frame lost'); return film,next(f for f,(h,*_) in enumerate(film) if h[0]!=hits),kills
    for hits in (200,1):
        alone=[volley([i],hits) for i in range(6)]; at=alone[0][1]; six,first,kills=volley(range(6),hits); waits=[f for f in range(40) if six[f][1]]
        print('   first on',first,'alone',at,'some wait on',waits,'left',six[-1][0]); eq(first,at,'on the same frame'); assert waits,'some wait'
        eq(six[-1][0],[film[-1][0][0] for film,*_ in alone],'each by as much as alone'); eq(len(kills),0 if hits>1 else 6)
@proof
def six_on_one_line_take_turns():
    "a line shows ten sprites. Two creatures go first each frame, so none of six is gone for more than two"
    g=arena(); [g.put(i,CRAWLER,70+i*10,80,200,1,rest=250) for i in range(6)]; g.put(7,WEAPON,72,80); g.w('blade',6); g.w('inv',250); g.step(8); gone=[0]*6; worst=0
    for f in range(120):
        g.hold(*(['b'] if f%30<3 else [])); g.w('inv',250); [g.a(i,'x',70+i*10) for i in range(6)]; g.step(1); oam=[bytes(g.p.memory[0xFE00+i*4:0xFE04+i*4]) for i in range(40)]
        turns=[]; [turns.append(t//8) for y,x,t,c in oam if 0<y<160 and t<48 and not c&8 and t//8 not in turns]
        gone=[0 if i in turns[:2] else n+1 for i,n in enumerate(gone)]; worst=max(worst,*gone)
    eq(worst,2)
@proof
def a_crowd_at_the_wall_keeps_time():
    g=shaft(y=60); worst=[0]; bad=0
    g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],lambda _: worst.__setitem__(0,max(worst[0],(g.p.memory[0xFF44]-144)%154)),None)
    for rnd in range(4):
        for i,(k,x,y) in enumerate(((CRAWLER,150,176),(CRAWLER,190,176),(FLY,190,60),(NEEDLEFLY,170,80),(BRUTE,210,176),(CRAWLER,130,176))): g.put(i,k,x,y,30,1,rest=1)
        g.w('inv',100); g.w('glow',9); g.w('py',50); g.w('grip',56); g.w('winged',0); g.step(1); l=g.logic
        for f in range(40): g.hold('right',*(['b'] if f%14<4 else []),*(['a'] if f==33 else [])); g.step(1)
        bad+=max(0,40-(g.logic-l)-6)
    print('   worst logic ends',worst[0],'of 154 lines'); assert worst[0]<150 and not bad
@proof
def select_opens_the_map():
    up=lambda g:g.p.memory[SYM['page_up']]
    for shut in ('select','start','b'):
        g=arena(); g.step(4); g.press('select',n=2); g.step(10); eq((up(g),g.p.memory[SYM['pg_id']]),(1,0),'the map'); g.press('right',n=2); g.step(10); assert g.p.memory[SYM['pg_id']],'the other pages are there too'
        g.p.button(shut,4); g.step(16); eq(up(g),0,f'{shut} shuts it'); n=g.logic; g.step(20); assert up(g)==0 and g.logic-n>=19,'and he plays on'
    # beside a weapon Start shows its card, and Select still the map
    for key,page in (('start',5),('select',0)):
        g=arena(); g.put(0,WEAPON,g.r('px'),g.r('py'),0,0); g.a(0,'hits',1); g.step(6); assert g.r('near_weapon'); g.press(key,n=2); g.step(10); eq((up(g),g.p.memory[SYM['pg_id']]),(1,page),key)
    g=arena(); g.w('layout',1); g.step(4); g.press('select',n=2); g.step(10); eq(up(g),0,'the second layout takes with it')
@proof
def a_fork_shows_what_is_behind_its_doors():
    ui=open(os.path.join(os.environ['WORK'],'knight_ui.blood')).read(); names=re.search(r'const SIGNS: str = "(.*?)"',ui)[1].split(); art=lambda n:bytes.fromhex(''.join(re.search(n+r'_HEX: str = """(.*?)"""',ui,re.S)[1].split()))
    frame,pictures,board=art('SIGN_FRAMES'),art('SIGNS'),art('SIGN_MAP')
    def drawn(rows,flips): return [[(rows[7-y if flips&64 else y][0]>>(x if flips&32 else 7-x)&1)|(rows[7-y if flips&64 else y][1]>>(x if flips&32 else 7-x)&1)*2 for x in range(8)] for y in range(8)]
    pairs=lambda b:[b[i*2:i*2+2] for i in range(8)]
    def picture(name):
        k=names.index(name)*64; out=[]
        for i in range(16): t,f=board[i*2],board[i*2+1]; from_,at=(frame,t*16) if t<4 else (pictures,k+(t-4)*16); out.append(drawn(pairs(from_[at:at+16]),f))
        return [sum((out[r*4+c][y] for c in range(4)),[]) for r in range(4) for y in range(8)]
    WANT={n:picture(p) for n,p in {1:'weapon',3:'shop',4:'bottle',9:'anvil',10:'pile'}.items()}
    def boards(g):
        "what hangs in the room, read from video memory: the pay of each and its corner in tiles"
        m=g.p.memory; w,h=g.r('room_w')*2,g.r('room_h')*2; seen=[]
        for y in range(h-3):
            for x in range(w-3):
                if m[1,0x9800+y*32+x]&15!=14 or m[0,0x9800+y*32+x]<236: continue
                rows=[[] for _ in range(32)]
                for r in range(4):
                    for c in range(4):
                        at=0x9800+(y+r)*32+x+c; t=m[0,at]; f=m[1,at]
                        for j,line in enumerate(drawn(pairs(bytes(m[1,0x8000+t*16+i] for i in range(16))),f)): rows[r*8+j]+=line
                turn=[l[::-1] for l in rows] if g.r('room_flip') else rows
                seen+=[(pay,x,y) for pay,p in WANT.items() if p==turn]
        return seen
    # every fork, both ways round, with every pair of pictures
    pool=open(os.path.join(os.environ['WORK'],'knight_pool.blood')).read(); rooms=poolview.names(); SIDE=dict(LEFT=0,RIGHT=1,UP=2,DOWN=3); n=0
    forks=re.findall(r'room\((\w+), FORK, "([^"]+)", \w+, (\w+), """[^"]*"""\)\.door\((\w+)',pool); assert forks
    for area,name,leave,beside in forks:
        g=G(boot=150); i=rooms.index(name); area=['ROOTWELL','BELFRY','CISTERN','MOTHWOOD','HALL'].index(area)+1
        for flip in (0,1):
            one,two=(s^flip if s<2 else s for s in (SIDE[leave],SIDE[beside]))
            for pays in ((1,10),(4,9),(3,1)):
                exits=[255]*4; signs=[0]*4
                for s,pay in zip((one,two),pays): exits[s]=1; signs[s]=pay
                g.goto(i,flip=flip,kind=FORK,area=area,exits=exits,signs=signs); got=boards(g); eq(sorted(b[0] for b in got),sorted(pays),f'{name} {flip}')
                for s,pay in zip((one,two),pays):
                    x,y=next(b[1:] for b in got if b[0]==pay); off=(x,g.r('room_w')*2-4-x,y,g.r('room_h')*2-4-y)[s]; assert off<=8,(name,flip,s,x,y); n+=1
        # one that's been taken shows nothing, and no other room has any
        g.goto(i,kind=FORK,exits=(1,1,1,1)); eq(boards(g),[]); g.goto(i,kind=FIGHT,exits=(1,1,1,1),signs=(1,1,1,1)); eq(boards(g),[])
    # and in the run itself, by its own doors
    g=rootwell(); g.walk(g.r('run_fork')); want=sorted(g.r('run_signs',s) for s in range(4) if g.r('run_exits',s)<0x80 and g.r('run_signs',s)); eq((len(want),sorted(p for p,_,_ in boards(g))),(2,want)); print('   boards',n,'and in the run',want)
@proof
def pushing_at_a_wall_he_stands_still():
    "held into a wall on the ground he keeps one drawing, and still runs at once with the way clear"
    g=arena(x=120); g.hold('right'); g.step(60); seen=set()
    for _ in range(40): g.step(1); seen.add(g.r('anim_now'))
    eq(len(seen),1); still=seen.pop(); x=g.r('px'); g.hold('left')
    while g.r("px")==x: g.step(1)
    assert g.r('anim_now')!=still
CHASES=("gallery of plinths","two guillotines","falling steps","the hurdles")
def chase(name,flip=0,g=None,**k):
    "in by the door on the left, or on the right when the room is turned round"
    rooms=poolview.names()
    g=g or G(boot=150); g.goto(rooms.index(name),flip=flip,side=flip,kind=CHASE,area=5,exits=(1,1,255,255),**k); return g
def smoked(g):
    "columns of the picture that aren't the room's own"
    m=g.p.memory; return [x for x in range(32) if any(m[b,0x9800+y*32+x]!=m[1,(0xD000,0xD400)[b]+y*32+x] for y in range(26) for b in (0,1))]
def in_from(g): return g.r('room_right')-g.r('px') if g.r('room_flip') else g.r('px')
def still(g,x=120):
    "nobody but one creature far off that does nothing, so the room isn't won"
    g.clear(); g.put(0,CRAWLER,240-x if g.r('room_flip') else x,8,40); g.w('masks',4); g.w('inv',0); g.step(1)
@proof
def the_smoke_waits_at_the_door_then_bites_once():
    "all four chase rooms, both ways round. A flame and a push onward, and it falls back"
    for name in CHASES:
        for flip in (0,1):
            g=chase(name,flip); still(g); edge=[31-x if flip else x for x in smoked(g)]; eq(sorted(edge),[0,1,2],f'{name} {flip}: seen at the door'); eq(g.r('masks'),4)
            n=0
            while g.r('masks')==4 and n<90: eq(g.r('smoke_x') in (12,14),True); g.step(1); n+=1
            assert n<90,name; eq((g.r('masks'),g.r('push_dir')),(3,flip),name); at=in_from(g); g.step(60); eq(g.r('masks'),3,'and only one'); assert in_from(g)>at,(name,flip)
            g.w('inv',0); g.w('px',200 if flip else 40); g.w('smoke_wait',0); g.w('smoke_x',38); g.step(12); eq(g.r('masks'),2); g.step(14); assert g.r('smoke_x')<=14,'sent back'
@proof
def a_kill_sends_the_smoke_back():
    g=chase(CHASES[1]); still(g); g.put(1,CRAWLER,122,96,1); g.w('px',100); g.w('py',96); g.w('smoke_wait',0); g.w('smoke_x',70); g.w('dir',0); g.step(1); x=g.r('smoke_x'); g.press('b',n=2); g.step(18)
    print('   from',x,'to',g.r('smoke_x')); assert x-50<=g.r('smoke_x')<=x-40; eq(g.r('masks'),4)
@proof
def the_smoke_draws_off_and_leaves_the_room_as_it_was():
    for name in CHASES:
        for flip in (0,1):
            # as far as it goes
            g=chase(name,flip); still(g); g.w('px',10 if flip else 230); most=0; n=0
            while g.r('smoke') and n<900: g.w('inv',9); g.w('px',10 if flip else 230); g.w('py',90); g.step(1); n+=1; most=max(most,g.r('smoke_x'))
            g.step(3); eq((g.r('smoke'),smoked(g)),(0,[]),name); assert most<=g.r('room_right')-38 and 400<n<620,(most,n)
            assert g.r('run_state',g.r('run_node'))&0x80
            # and as soon as nobody is left
            g=chase(name,flip); still(g); g.w('smoke_x',90); g.w('px',10 if flip else 230); g.w('smoke_wait',0); g.w('inv',99); g.step(9); assert smoked(g); g.clear(); g.step(60); eq((g.r('smoke'),smoked(g)),(0,[]),name+' won')
@proof
def the_smoke_comes_again_only_by_the_same_door():
    g=G(); g.crossing(5); node=node_of(g,CHASE); g.walk(node); assert g.r('smoke')
    side=g.r('smoke_side'); back=g.r('run_exits',side); on=next(s for s in range(4) if g.r('run_exits',s)<0x80 and s!=side)
    g.step(90); g.walk(back,side); eq(g.r('smoke'),0,'not in the next room'); g.walk(node,side^1); assert g.r('smoke'),'he went back the way he came'
    m=ram(g); h=G(ram=m,boot=200); eq((h.r('run_node'),h.r('smoke'),h.r('smoke_side')),(node,1,side),'after a restart it stands at the door'); n=h.r('masks'); h.step(200); eq((h.r('smoke'),h.r('masks')),(1,n),'and waits for him to begin')
    g.walk(g.r('run_exits',on),on); eq(g.r('smoke'),0); g.walk(node,on^1); eq((g.r('smoke'),smoked(g)),(0,[]),'he got through')
@proof
def the_smoke_and_the_pages():
    "a page over it takes the tiles it uses, and gives them back"
    g=chase(CHASES[3]); still(g); g.w('px',220); g.w('inv',99); g.w('smoke_wait',0); g.w('smoke_x',60); g.step(12); m=g.p.memory
    tiles=lambda: bytes(m[0,0x9000+93*16+i] for i in range(144)); rom=lambda: bytes(m[BANK['smoke_tiles'],SYM['smoke_tiles']+g.r('smoke_step')*144+i] for i in range(144)); eq(tiles(),rom())
    for key in ('start','select'):
        g.p.button(key,4); g.step(40); g.w('inv',99); x=g.r('smoke_x'); g.step(30); eq(g.r('smoke_x'),x,'it stands still behind the page'); g.p.button(key,4); g.step(30); eq(tiles(),rom(),key); assert smoked(g)
@proof
def the_smoke_can_end_a_run():
    g=chase(CHASES[0]); still(g); g.w('masks',1); g.w('mercy',0) if 'mercy' in SYM else 0; g.step(100); eq((g.r('masks'),g.r('killer')),(0,0x40|6),'by the Snuffer')
@proof
def the_smoke_drops_no_frame():
    "every chase room as it is, both ways round, with him fighting on at its edge"
    most=0
    for name in CHASES:
        for flip in (0,1):
            g=chase(name,flip); f='left' if flip else 'right'; g.step(30); l=g.logic; t=g.t; late=[]
            for i in range(600):
                g.w('masks',6); b=g.logic; g.hold(f,*(('b',) if i%24<3 else ()),*(('a',) if i%50>40 else ())); g.step(1)
                if in_from(g)>150: g.w('px',150 if not flip else g.r('room_right')-150)
                if g.logic==b: late.append((i,g.r('smoke_x')))
            print('   ',name,flip,'late',len(late),late[:4]); most=max(most,len(late))
    eq(most,0)
def words(g):
    "what's written on the wall over the old candle, read off the screen's own tiles"
    m=g.p.memory; rom=open(ROOT+'.gbc','rb').read(); base=BANK['ui_base']*0x4000+SYM['ui_base']-0x4000; out=[]
    font={bytes(rom[base+(i+1)*16+b*2+1] for b in range(8)):c for i,c in enumerate("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ,.'!?")}
    for y in (2,3):
        row=''
        for x in range(2,18):
            t=m[0,0x9800+y*32+x]
            if m[1,0x9800+y*32+x]&8 or not 93<=t<127: row+=' '; continue
            ink=bytes(m[0,0x9000+t*16+b*2+1] for b in range(8)); row+=font[ink if y==2 else ink[1:]+ink[:1]]
        out.append(row.strip())
    return tuple(out)
def old_candle(g):
    "to where he stands in the Crossing, past the door that opens with the third lamp or the fourth"
    g.w('lit',63); g.walk(0); g.walk(1,wait=40); assert g.find(K['old_candle']); g.w('px',24)
@proof
def the_old_candle_says_how_it_ended():
    "a line for each way a run can end, and he picks the right one"
    src=open(os.path.join(os.environ['WORK'],'knight_rooms.blood')).read(); lines=re.findall(r'\("([^"]*)", "([^"]*)"\)',src[src.index('pub const ELDER_LINES'):src.index('pub const ELDER_LETTERS')]); eq(len(set(lines)),14)
    g=G(); g.walk(0x80); g.step(30)
    ends=[(0,0,0)]+[(a,1,a) for a in range(1,6)]+[(6,1,0)]+[(max(1,b),0x41+b,6+b) for b in range(6)]+[(2,0x47,12),(5,0xFE,13)]
    for area,killer,n in ends:
        g.w('run_shelf',area*16+3); g.w('run_shelf',killer,1); old_candle(g); g.step(90); eq(words(g),lines[n],f'{area} {killer:x}')
@proof
def the_old_candle_and_a_real_end():
    "after a real death, and after the power went"
    g=rootwell(); die(g); g.step(30); old_candle(g); g.step(90); said=words(g); m=ram(g); print('   ',said); assert said[0] in ('LOST TO ROOTS?','THAT WORM IS'),said
    h=G(ram=m,boot=200); old_candle(h); h.step(90); eq(words(h),said)
@proof
def the_old_candles_words_come_and_go():
    "nothing to press, no frame lost, and the wall is as it was"
    g=G(); g.walk(0x80); old_candle(g); g.w('px',130); g.step(60); m=g.p.memory; wall=lambda:bytes(m[b,0x9800+i] for b in (0,1) for i in range(18*32)); plain=wall(); eq(words(g),('',''),'far off he says nothing')
    l=g.logic; t=g.t; seen=[]
    for _ in range(3):
        g.w('px',24); g.step(5); assert words(g)!=('',''); g.step(80); seen.append(words(g)); g.w('px',130); g.step(90); eq(wall()==plain,True,'the wall is as it was')
        g.w('px',24); g.step(20); g.w('px',130); g.step(50); eq(wall()==plain,True,'cut short')
    eq(len(set(seen)),1); eq(g.logic-l,g.t-t,'no frame lost'); oam=[g.p.memory[0xFE00+i*4] for i in range(40)]; assert max(sum(y-16<=l<y for y in oam) for l in range(144))<=10
    # a page takes the tiles, and gives them back
    g.w('px',24); g.step(90); said=words(g); art=lambda:bytes(m[0,0x8000+i] for i in range(192)); rom=lambda n:bytes(m[BANK['elder_tiles'],SYM['elder_tiles']+n*192+i] for i in range(192))
    for key in ('start','select'):
        g.p.button(key,4); g.step(40); g.p.button(key,4); g.step(30); eq(words(g),said,key); assert art() in (rom(0),rom(1)),key
def on_lines(m,ours):
    "how many of the lines that sprites `ours(tile, flags)` draw something on are lost to the ten on a line, of how many"
    lines=[0]*144; lost=asked=0
    for i in range(40):
        y,x,t,f=m[0xFE00+i*4:0xFE04+i*4]
        for j in range(max(0,y-16),min(144,y)) if y<160 else ():
            at=0x8000+16*(t&254)+2*(j-y+16); b=f>>3&1
            if ours(t,f) and 0<x<168 and m[b,at]|m[b,at+1]: asked+=1; lost+=lines[j]>=10
            lines[j]+=1
    return lost,asked
@proof
def wax_treasure_bursts_once():
    g=rootwell(); node=node_of(g,TREASURE); g.w('run_pays',10,2); g.walk(node)
    i=g.find(K['gift'])[0]; g.w('px',g.a(i,'x')); g.w('py',g.a(i,'y')); g.w('vy',0); g.step(6)
    was=g.wax(); g.press('up',n=2); g.step()
    eq((g.wax()-was,g.r('pw_coins'),g.find(K['gift'])),(30,30,[]))
    g.step(8); assert g.r('power_pop'); g.press('up',n=2); g.step(8); eq(g.wax()-was,30)
    g.walk(0); g.walk(node); eq(g.find(K['gift']),[])
@proof
def a_wax_cache_is_on_the_wall():
    # No crowd can take sprites from it. Broken, it leaves the wall that is there when he comes back.
    def wall(g,x,y): return [g.p.memory[b,0x9800+(y//16*2+j)%32*32+(x//16*2+i)%32] for b in (0,1) for j in (0,1) for i in (0,1)]
    for flip in (0,1):
        g=G(boot=150); g.door(WAKING,flip=flip,side=flip); g.step(60); c=g.find(CACHE)[0]; x,y=g.a(c,'x'),g.a(c,'y')
        eq(room_state(g)[1][y//16*2][x//16*2:x//16*2+2]+room_state(g)[1][y//16*2+1][x//16*2:x//16*2+2],list(MOUND),'in the room')
        for i in range(12): g.a(i,'kind',0) if i!=c else g.a(c,'hits',1)
        g.w('px',x-24+48*flip); g.w('py',y); g.w('face',flip); g.step(3); drawn=wall(g,x,y); eq(drawn[:4],list(MOUND),'on the screen')
        g.press('b',n=3); g.step(30); eq(g.find(CACHE),[]); bare=room_state(g); shown=wall(g,x,y); assert not set(shown[:4])&set(MOUND)
        g.door(WAKING,flip=flip,side=flip,state=g.r('run_state',g.r('run_node'))); g.step(60); eq(len(g.find(CACHE)),1,'the other one'); eq(room_state(g)[1:],bare[1:],'the same wall'); eq(wall(g,x,y),shown)
@proof
def a_new_name_never_loses_a_letter():
    row=lambda n:[ROM[BANK['pw_words'],SYM['pw_words']+n*4+i] for i in range(4)]
    g=arena(); ROM=g.p.memory; crowd=((FLY,-14,-38),(FLY,14,-38),(FLY,0,-30),(CRAWLER,20,0),(CRAWLER,-22,0),(FLY,26,-44)); wide=0
    for n in range(30):
        w,src,hi,upper=row(n); wide=max(wide,w)
        for i,(k,dx,dy) in enumerate(crowd): g.put(i,k,80+dx,80+dy,120,1); g.a(i,'open',200)
        # Start at the maximum chain so a rank announcement cannot replace the name under test.
        for k,v in dict(power_chain=9,pw_badge=n,pw_wide=w,pw_src=src,pw_src_hi=hi,pw_split=upper,pw_follow=1,pw_life=60,power_pop=3,pw_ink=15,pw_draw_at=g.r('frame'),pw_dirty=BANK['pw_text0'],inv=129).items(): g.w(k,v)
        seen=0
        for f in range(24):
            g.w('px',80); g.hold(*(['b'] if f%8<3 else [])); g.step(1); lost,asked=on_lines(g.p.memory,lambda t,b:b&8 and t<18); eq(lost,0,(n,f)); seen+=asked>0
        if upper:
            # Two lines now share a strip of 8x16 sprites. Both halves need ink.
            for half in (0,16):
                assert any(ROM[1,0x8001+half+32*t+2*r] for t in range(w) for r in range(8)),(n,half)
        assert seen>18,(n,seen); g.w('pw_life',0); g.step(2)
    print('   30 names, at most',wide,'sprites in a row')
@proof
def a_pop_never_shows_the_last_ones_sprites():
    g=arena(); m=g.p.memory; tiles=lambda:bytes(m[1,0x8000:0x8120]); sprites=lambda:sum(0<m[0xFE00+i*4]<160 and m[0xFE03+i*4]&8 and m[0xFE02+i*4]<18 for i in range(40))
    for old in (2,3):
        for new in (dict(power_chain=5,pw_hold=1),dict(pw_coins=11,pw_settle=1)):
            for k,v in dict(pw_wide=old,pw_ink=15,power_pop=1,pw_follow=1,pw_life=30,pw_dirty=1,pw_draw_at=g.r('frame')).items(): g.w(k,v)
            for i in range(3): g.w('pw_tiles',(0xA5,0x11,0x33)[i],i)
            g.step(8); was=tiles(); eq(sprites(),old)
            for k,v in new.items(): g.w(k,v)
            changed=0
            for f in range(6):
                g.step(1); n=sprites()
                if tiles()!=was: changed+=1; assert n in (0,g.r('pw_wide')),(old,new,f,n)
            assert changed>3; g.w('pw_life',0); g.w('power_pop',0); g.step(4)
@proof
def no_prompt_touches_a_sign():
    # A sign's letters are 160 to 195 in the room's picture, less the mounds. A prompt is three sprites at most, over the thing he stands at.
    for room in range(WAKING,GREAT_HALL+1):
        for two in (0,1):
            g=G(boot=150); g.w('layout',two); g.goto(room); m=g.p.memory
            for kind in (LAMP,GREAT):
                for l in g.find(kind):
                    g.w('px',g.a(l,'x')); g.w('py',g.a(l,'y')); g.w('inv',200); g.step(8); t=room_state(g)[1]; cx,cy=g.r('cam_x'),g.r('cam_y'); hits=[]
                    for i in range(40):
                        y,x,tile,f=m[0xFE00+i*4:0xFE04+i*4]
                        if not 0<y<160 or y-16+cy>g.r('py')-24: continue
                        for px in (x-8,x-1):
                            for py in range(y-16,y,4):
                                r,c=(py+cy)//8,(px+cx)//8
                                if 0<=r<len(t) and 0<=c<len(t[0]) and 160<=t[r][c]<196 and t[r][c] not in MOUND: hits.append((tile,r,c))
                    eq(hits,[],(room,two))
@proof
def the_lantern_is_the_way_over_its_pit():
    # Nothing flies there. A jump, the bounce off the lantern and the jump it gives back carry him over, either way round.
    for flip in (0,1):
        g=G(boot=150); g.door(PIT,flip=flip,side=flip,kind=OPENING); g.step(45); on,back=('right','left')[::1-2*flip]; far=lambda:g.r('px') if not flip else g.r('room_right')-g.r('px')
        eq([g.a(i,'kind') for i in range(12) if g.a(i,'kind') in (CRAWLER,FLY,BRUTE,NEEDLEFLY)],[]); flames=g.r('masks'); start=cut=jump=0
        for f in range(260):
            keys={on}
            if not start and far()>=70: start=f+1
            if start and f-start<20: keys.add('a')
            if start and not cut and f-start>10 and g.r('vy')<128 and far()>=106: cut=f+1
            if cut and f-cut<6: keys|={'down','b'}
            if cut and not jump and g.r('bounce'): jump=f+14
            if jump and jump<=f<jump+20: keys.add('a')
            g.hold(*keys); g.step(1)
            if far()>=196 and g.r('ground'): break
        assert jump and far()>=192 and g.r('masks')==flames,(flip,start,cut,jump,far(),g.info())
def bare():
    "the level floor of a room that sends nobody"
    g=arena(room=LAST,x=96,y=176); g.w('waves',0); g.w('ambush',0); g.clear(); return g
@proof
def a_press_in_a_freeze_keeps_its_direction():
    "Each case is tapped inside a freeze or slow frames and let go before he can act"
    def new(two,ground=1,**k):
        g=bare(); g.w('layout',two); g.w('inv',250); g.w('abilities',1)
        if not ground: g.w('py',96); g.w('vy',0); g.w('coyote',0)
        for n,v in k.items(): g.w(n,v)
        g.step(1); return g
    def tap(g,*taps,how='stop',after=()):
        g.w(how,12)
        if how=='slow': g.w('slow_by',3)
        g.step(1)
        for keys in taps: g.hold(*keys); g.step(1); g.hold(*after); g.step(1)
        n=0
        while g.r(how) and n<40: g.step(1); n+=1
        g.step(2)
    for two in (0,1):
        jump,slash,down=('up','a','b') if two else ('a','b','a')
        for how in ('stop','slow'):
            for side,d in ((None,0),('right',0),('left',1)):
                keys=['down',down]+([side] if side else [])
                g=new(two); tap(g,keys,how=how); assert g.r('roll_time'),(two,how,side,'rolls'); eq((g.r('dir'),g.r('vy')),(d,0),str(keys))
            for aim,want in (('up',1),('down',2)):
                if two and aim=='up': continue # Up is his jump there
                g=new(two,0); tap(g,[aim,slash],how=how); eq((g.r('cut')>0,g.r('cut_aim')),(True,want),f'{how}, {aim} and slash, layout {two+1}')
            g=new(two); tap(g,['left',slash],how=how); eq((g.r('cut')>0,g.r('cut_face')),(True,1),'slashes the way he pressed')
        # The latest press of a button is the one that counts, and a plain press stays plain whatever is held after it.
        if not two:
            g=new(two); tap(g,['down',down],[jump]); eq(g.r('roll_time'),0); assert g.r('vy')&128
            g=new(two); tap(g,[jump],['down',down]); assert g.r('roll_time')
            g=new(two); tap(g,[jump],after=['down']); eq(g.r('roll_time'),0); assert g.r('vy')&128
        # Once only: nothing more comes of it, and the next plain press is plain.
        g=new(two); tap(g,['down',down]); g.step(60); eq((g.r('roll_time'),g.r('vy'),g.r('cut')),(0,0,0)); x=g.r('px'); g.step(20); eq(g.r('px'),x); g.press(slash,n=2); eq((g.r('cut')>0,g.r('cut_aim'),g.r('cut_face')),(True,0,g.r('dir')))
        if not two: g.step(40); g.press(jump,n=2); eq(g.r('roll_time'),0); assert g.r('vy')&128
        # What he still holds decides how high and whether he shoots.
        rise=[]
        for held in ((),(jump,)):
            g=new(two); tap(g,[jump],after=held); top=176
            for _ in range(40): top=min(top,g.r('py')); g.step(1)
            rise.append(176-top)
        assert rise[0]<rise[1]-6,rise
        g=new(two,glow=9); tap(g,['b']); g.step(30); eq(g.r('embers'),0,'a tap in a freeze never shoots')
        # The pause page, a death and a door swallow it.
        g=new(two); tap(g,['down',down,'start']); g.step(8); eq(g.p.memory[SYM['page_up']],1); g.hold(); g.press('start',n=2); g.step(40); eq((g.p.memory[SYM['page_up']],g.r('roll_time'),g.r('vy'),g.r('cut'),g.r('jump_wait'),g.r('roll_want')),(0,)*6)
        for event in ('lost','burned','leave'):
            g=arena(room=PIT,x=16,y=112); g.w('layout',two)
            if event=='leave': g.door(PIT)
            else: g.w(event,1)
            g.step(2)
            for _ in range(2): g.hold('down','left',down,slash); g.step(2); g.hold(); g.step(1)
            log=[]; g.p.hook_register(BANK['camera'],SYM['camera'],lambda _: log.append([g.p.memory[SYM[n]] for n in ('roll_time','cut','jump_wait','roll_want','cut_wait','winged')]),None)
            g.step(150)
            if g.p.memory[SYM['page_up']]: g.press('b' if two else 'a',n=2); g.step(120)
            assert log,event; eq([r for r in log if any(r)],[],f'{event}, layout {two+1}')
@proof
def needles_hold_the_world_lightly():
    "A stab stops nothing. The burst stops the world 4 frames, once, and hurts everyone it hits the same. The first kill of a stroke stops it 3, the last one in a room keeps its own, and all that waits is paid"
    def new(blade=1,**k):
        g=bare()
        if blade: g.put(0,WEAPON,96,176,blade); g.q.append((0xDD02,1)); g.step(3); g.press('up',n=2); g.step(12); eq(g.r('blade'),blade); g.clear()
        g.w('inv',250); g.w('glow',0); [g.w(n,v) for n,v in k.items()]; g.step(2); return g
    # Three strings of four stabs, the cross and the burst, and some stabs of a fourth. A burst is a blow like the cross, twice
    # that with gold threads, after eight hits in a row. Four at most hang on threads, and each after the first adds 5 quarters.
    for n,golden,stabs in ((1,1,4),(6,3,1)):
        g=new(); [g.put(i,CRAWLER,116+i*3,176,250,1,rest=250) for i in range(n)]; g.step(2); l,t=g.logic,g.t; log=[]
        for f in range(150):
            g.w('inv',250); [g.a(i,'x',116+i*3) for i in range(n)]
            g.hold(*(['b'] if f%4==0 else [])); g.step(1); log.append((g.r('stop'),g.r('burst_age')))
        g.hold(); g.step(20); eq(g.logic-l,g.t-t,'no late frame'); eq(g.r('owing'),0)
        lost=[250-g.a(i,'hits') for i in range(n)]; eq(lost,[3*(4*Q+2*Q)+(3+golden)*2*Q+3*5*(min(n,4)-1)+stabs*Q]*n,f'{n} met')
        starts=[(s,b) for f,(s,b) in enumerate(log) if s and not log[f-1][0]]; eq([s for s,b in starts],[4]*3,f'{n} met'); assert all(b for s,b in starts),starts
        held=sum(s>0 for s,b in log); print('  ',n,'met, held',held,'of',len(log),'frames')
    # A kill stops the same whoever it is, on the frame of a stab or later. Only the last one in a room weighs more.
    for kind,after,want in ((CRAWLER,0,3),(BRUTE,0,3),('last',0,10),('finish',0,3),(CRAWLER,3,3)):
        g=new(); k=kind if isinstance(kind,int) else CRAWLER
        if kind!='last': g.put(5,CRAWLER,30,176,250,0,rest=250)
        if after: g.put(1,CRAWLER,116,176,250,1,rest=250)
        g.put(0,k,116,176,1 if not after else 5,1,rest=250)
        if kind=='finish': g.a(0,'hits',250); g.a(0,'state',4); g.a(0,'open',40)
        g.step(1); top=0
        for f in range(24): g.hold(*(['b'] if f%4==0 else [])); g.step(1); top=max(top,g.r('stop'))
        eq(top,want,f'{kind} {after}')
    # Six fall to one stab: one stop for them all, and they're counted, paid and glowing just as from the Pin.
    paid=[]
    for blade in (0,1):
        g=new(blade); [g.put(i,CRAWLER,116+i*3,176,1,1,rest=250) for i in range(6)]; g.step(2); k,w=g.r('run_kills'),g.wax(); l,t=g.logic,g.t; g.hold('b'); stops=[]
        for f in range(152):
            if f==2: g.hold()
            g.step(1); stops.append(g.r('stop'))
        # The first to fall stops it for 3, and the last in the room, a frame later, for its own 10.
        if blade: eq([sum(s>0 for s in stops),sum(b>a for a,b in zip([0]+stops,stops))],[10,2],'one stop')
        eq(g.logic-l,g.t-t,'no late frame'); eq(g.r('owing'),0); paid.append((g.r('run_kills')-k,g.wax()-w,g.r('glow')))
    eq(paid[0],paid[1],'the same pay'); eq(paid[1][0],6)
@proof
def a_thrown_body_stops_nothing_where_it_lands():
    for blade in (0,1,2,6):
        g=bare()
        if blade: g.put(0,WEAPON,96,176,blade); g.q.append((0xDD02,1)); g.step(3); g.press('up',n=2); g.step(12); g.clear()
        g.w('inv',250); g.put(0,CRAWLER,118,176,1,1,rest=250); g.put(1,CRAWLER,170,176,200,1,rest=250); g.step(2); g.press('b',n=2); log=[]
        for _ in range(60): g.step(1); log.append((g.a(1,'hits'),g.r('stop')))
        hit=[i for i,(h,s) in enumerate(log) if h<200]; assert hit,blade; eq(200-log[-1][0],16,'its whole damage'); eq([s for h,s in log[hit[0]:]],[0]*len(hit),f'blade {blade}')
@proof
def the_view_looks_ahead_and_never_jumps():
    import random
    def view(g): return g.r('px')-g.r('cam_x')
    # 16 px towards where he runs, from the middle, and it stays when he stops.
    for way,x,want in (('right',76,56),('left',164,88)):
        g=bare(); g.w('px',x); g.w('inv',250); g.step(3); eq(view(g),72,'before'); g.hold(way); g.step(45); eq(view(g),want,way); g.hold(); g.step(60); eq(view(g),want,'at rest')
    # Short turns and fighting on the spot leave the picture alone, and a freeze or a shake holds the look still.
    for n in (3,7,12,18):
        g=bare(); g.w('px',120); g.w('inv',250); g.step(3); seen=set()
        for f in range(n*10): g.hold(*(['right','left'][f//n%2],)+(('b',) if f%16==0 else ())); g.step(1); seen.add(g.r('cam_look'))
        eq(seen,{16},f'turns every {n}')
    g=bare(); g.w('px',80); g.hold('right'); g.step(24); a=g.r('cam_look')
    for f in range(12): g.w('shake',9); g.step(1); (f==1) and (a:=g.r('cam_look'))
    eq(g.r('cam_look'),a,'still while it shakes')
    # Whatever he does, the view moves with him and at most one pixel more, never past the room, and the whole room is there already.
    for seed in range(4):
        rnd=random.Random(seed); g=bare(); g.w('abilities',5); g.w('px',120); g.step(3); was=None; keys=(); look=lambda: bytes(g.p.memory[0x9800:0x9C00]); tiles=look()
        for f in range(500):
            if f%rnd.choice((3,6,11,25,40))==0: keys=rnd.choice(((),('right',),('left',),('right','a'),('left','a'),('down','a','left'),('right','b'),('left','b')))
            if f%50 in (0,2,4): keys=() if f%50==2 else (('right','left')[f//50%2],)
            g.w('inv',250); g.hold(*keys); g.step(1); x,c,l=g.r('px'),g.r('cam_x'),g.r('cam_look'); assert 0<=c<=96,c
            if was and abs(x-was[0])<=8: assert abs(l-was[2])<=1 and abs(c-was[1])<=abs(x-was[0])+1,(seed,f,was,(x,c,l))
            was=x,c,l
        eq(look(),tiles,'nothing of the room is sent while he runs')
@proof
def an_early_slash_waits_its_turn():
    "The Pin remembers a press for 8 frames, the hammer for 10, the needles for 6: one at most, and never sooner than the swing before allows"
    def new(blade,two=0,**k):
        g=bare()
        if blade: g.put(0,WEAPON,96,176,blade); g.q.append((0xDD02,1)); g.step(3); g.press('up',n=2); g.step(12); eq(g.r('blade'),blade); g.clear()
        g.w('layout',two); g.w('inv',250); g.w('glow',9); [g.w(n,v) for n,v in k.items()]; g.step(2); return g
    def swings(g,keys,frames=60):
        "the frame each swing starts on, for {frame: buttons}, held till the next entry"
        out=[]; was=g.r('cut_id')
        for f in range(frames):
            if f in keys: g.hold(*keys[f])
            g.step(1)
            if g.r('cut_id')!=was: was=g.r('cut_id'); out.append(f)
        return out
    for blade,every,keeps in ((0,12,8),(6,22,10),(1,5,6)):
        for two in (0,1):
            a='a' if two else 'b'; first=swings(new(blade,two),{0:(a,),2:()})[0]; soonest=max(3,every-keeps+1)
            for t in range(3,every+3):
                got=swings(new(blade,two),{0:(a,),2:(),t:(a,),t+2:()}); want=[first]+([first+max(t,every)] if t>=soonest else [])
                eq(got,want,f'blade {blade}, second press at {t}')
        # However often he taps, one waits. Held down, a press is one swing, and then he shoots.
        t=soonest; taps={0:('b',)}; taps.update({t+i:(('b',) if i%2 else ()) for i in range(-1,5)}); taps[t+5]=(); got=swings(new(blade),taps); assert len(got)<=2+(blade==1),(blade,got)
        g=new(blade); got=swings(g,{0:('b',),2:(),t:('b',)},70); eq(len(got),2,f'blade {blade} held'); assert g.r('glow')<9,'and it shoots'
        # A roll, a jump or a dash asked for after it takes its place. A slash pressed after the move, or with it, stays.
        t=every-4 if blade!=1 else 3
        for what,keys in (('jump',('a',)),('roll',('down','a')),('dash',None)):
            g=new(blade)
            if keys: got=swings(g,{0:('b',),1:(),t-1:('b',),t:(),t+1:keys,t+3:()})
            else: got=swings(g,{0:('b',),1:(),t-2:('right',),t-1:('b',),t:(),t+1:('right',),t+3:()})
            eq(len(got),1,f'blade {blade}, {what} clears it'); eq(g.r('cut_wait'),0)
        got=swings(new(blade),{0:('b',),1:(),t-1:('a',),t:(),t+1:('b',),t+2:()}); eq(len(got),2,f'blade {blade}, jump and then slash')
        got=swings(new(blade),{0:('b',),1:(),t:('a','b'),t+2:()}); eq(len(got),2,f'blade {blade}, both at once')
@proof
def nobody_shoots_from_off_screen():
    "Each shot asks again. One that's left out is gone, the rest of the attack runs on, and the next one warns in full"
    def new(kind,x,cam=48):
        # The view is held where the case wants it, by standing him where it looks from there.
        g=bare(); g.w('px',cam+72); g.w('inv',250); g.step(3); g.put(0,K[kind],x,176,200,0 if x<cam+72 else 1,rest=0); g.step(1); return g
    def attack(g,moves,gone=None,frames=75):
        "its next attack, how long it warns and where it shoots from. `gone` puts it there while it warns, `moves` so many frames into the attack, both from the view's left edge"
        shots=[]; n=0
        while g.a(0,'state')!=1 and n<240: g.w('inv',250); g.step(1); n+=1
        eq(g.a(0,'state'),1,'warns'); warned=0
        while g.a(0,'state')==1:
            if gone is not None: g.a(0,'x',g.r('cam_x')+gone)
            g.step(1); warned+=1
        g.p.hook_register(BANK['throw'],SYM['throw'],lambda _: shots.append(g.p.memory[SYM['m_x']]-g.p.memory[SYM['cam_x']]),None)
        for f in range(frames):
            if f in moves: g.a(0,'x',g.r('cam_x')+moves[f])
            g.w('inv',250); g.step(1)
            if g.a(0,'state')!=2: break
        g.p.hook_deregister(BANK['throw'],SYM['throw']); return warned,shots
    for kind,at,most in (('gunner',20,3),('spitter',20,1),('ringer',40,2)):
        g=new(kind,48+at); warned,shots=attack(g,{}); eq(len(shots),most,f'{kind} in view'); assert all(0<=x<=152 for x in shots),shots
        # Off either side as the attack starts: nothing at all.
        for x in (-16,-1,153,170):
            g=new(kind,48+at); w,shots=attack(g,{},x); eq(shots,[],f'{kind} at {x}')
            # Its rest runs, and the next attack warns for as long as the first.
            g.a(0,'x',48+at); g.a(0,'dir',0); again,shots=attack(g,{}); eq((again,len(shots)),(warned,most),f'{kind}, the next')
    # Out of view for the middle shot, then back: two of three, and none to make up for it.
    g=new('gunner',68); w,shots=attack(g,{8:-9,18:20}); eq(len(shots),2,'the middle one is gone')
    # He runs away from a gunner on the left of the view: only what he could see.
    g=new('gunner',68); far=[]; g.p.hook_register(BANK['throw'],SYM['throw'],lambda _: far.append(g.p.memory[SYM['m_x']]-g.p.memory[SYM['cam_x']]),None); g.step(6); g.hold('right')
    for _ in range(80): g.w('inv',250); g.step(1)
    assert all(0<=x<=152 for x in far),far
def one(n):
    import contextlib,signal
    # 25 seconds of its own work, as the machine may be busy. The clock on the wall is for one that hangs without working.
    def late(s,_): raise AssertionError('worked longer than 25 seconds' if s==signal.SIGPROF else 'not done after 3 minutes')
    for s in (signal.SIGPROF,signal.SIGALRM): signal.signal(s,late)
    signal.setitimer(signal.ITIMER_PROF,25); signal.alarm(180); THROWN.clear()
    f=dict((f.__name__,f) for f in T)[n]; o=io.StringIO()
    with contextlib.redirect_stdout(o):
        try: f(); r='PASS'
        except AssertionError as e: r='FAIL '+str(e)+' line '+str(traceback.extract_tb(e.__traceback__)[1].lineno)
        except Exception: r='FAIL '+traceback.format_exc()
        finally: signal.setitimer(signal.ITIMER_PROF,0); signal.alarm(0)
    return n,r,o.getvalue()
def leave_with_parent():
    "a worker whose parent was stopped stops too"
    import threading,time
    mine=os.getppid()
    def watch():
        while os.getppid()==mine: time.sleep(1)
        os._exit(1)
    threading.Thread(target=watch,daemon=True).start()
if __name__=='__main__':
    from multiprocessing import Pool
    names=[f.__name__ for f in T if not sys.argv[1:] or f.__name__ in sys.argv[1:]]; bad=0
    with Pool(int(os.environ.get("JOBS", 4)),leave_with_parent) as pool:
        for n,r,o in pool.imap(one,names): bad+=r!='PASS'; print(r[:4],n,r[5:]); print(o,end='',flush=True)
    print('failed:',bad,'of',len(names))
