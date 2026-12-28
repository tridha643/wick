"""The Dawn Bow on the joined ROM: how it's earned, what it does and what it leaves alone. ./py bow.py [names]"""
import itertools, proofs
from proofs import *
T=proofs.T; T.clear()
BOW=16; WOKEN=0x80
WIDE=13 # a long floor at 160 with nothing over it
def armed(room=WIDE,x=112,y=160,d=0):
    g=arena(room=ARENA,x=60,y=80); g.put(0,WEAPON,60,80,BOW); g.q.append((0xDD02,1)); g.step(3); g.press('up',n=2); g.step(4); eq(g.r('ember'),BOW)
    g.goto(room,x,y,exits=(255,)*4)
    g.clear(); g.w('layout',1); g.w('dir',d); g.w('face',d); g.w('glow',0); g.w('embers',0); g.w('masks',6); g.w('waves',0); until(g,lambda:g.r('ground') or y!=160,60); g.step(30); g.w('px',x); g.w('py',y); g.w('glow',0); g.step(1); g.air=colours(g); return g
def arrows(g): return [[g.p.memory[SYM['shots']+i*8+j] for j in range(6)] for i in range(5) if g.p.memory[SYM['shots']+i*8]]
def foe(g,i,x,y,hits=240,k=BRUTE): g.put(i,k,x,y,hits,1 if x>g.r('px') else 0)
def pin(g,spots):
    for i,(x,y) in enumerate(spots):
        for n,v in dict(x=x,y=y,state=0,rest=200,knock=0,vy=0).items(): g.a(i,n,v)
def colours(g):
    m=g.p.memory; was=m[0xFF68]; out=[]
    for i in range(48,56): m[0xFF68]=i; out.append(m[0xFF69])
    m[0xFF68]=was; return out
def wall_is_whole(g,why):
    "what's on the screen is the map in memory again, tiles and colours"
    m=g.p.memory; w,h=g.r('room_w')*2,g.r('room_h')*2
    for bank,at in ((0,0xD000),(1,0xD400)):
        bad=[(x,y) for y in range(min(h,32)) for x in range(min(w,32)) if m[bank,0x9800+y*32+x]!=m[1,at+y*32+x]]
        eq(bad[:6],[],f'{why}, bank {bank}')
    eq(colours(g),g.air,f"{why}, the lanterns' colours")
def hall(lit,ram=None):
    "comes into the Crossing's first room with these lamps lit"
    g=G(boot=150); g.walk(0x80); g.walk(1); g.w('lit',lit); g.walk(0,wait=70); return g
def bows(g): return [i for i in g.find(WEAPON) if g.a(i,'hits')==BOW]
def until(g,what,most=600):
    for n in range(most):
        if what(): return n
        g.step(1)
    raise AssertionError(('never',g.info(),hex(g.r('lit'))))
def moment(g):
    n=until(g,lambda:g.r('lit')&WOKEN); g.step(3); eq(len(bows(g)),1,'it stands there'); return n

@proof
def each_boss_lights_its_own_candle_in_any_order():
    for order in ((1,2,3,4),(4,2,3,1),(3,4,1,2)):
        g=hall(0); g.step(60); eq((g.r('bow_seen'),bows(g)),(0,[])); lit=0
        for n,a in enumerate(order):
            lit|=1<<a; g.walk(1); g.w('lit',lit); g.walk(0,wait=50); g.step(80)
            eq(g.r('bow_seen')&30,lit,(order,a)); eq((bool(bows(g)),g.r('lit')&WOKEN),(False,0),'not yet')
        moment(g)
@proof
def it_wakes_once_and_waits_every_run():
    g=hall(30); n=moment(g); print('   the moment lasts',n,'frames'); assert n<330
    g.walk(1); g.walk(0); eq((g.r('bow_rite'),len(bows(g))),(0,1),'no second moment, one bow')
    g.goto(WAKING+1); die(g); g.walk(0x80); g.walk(0,wait=90); eq((g.r('ember'),len(bows(g)),g.r('bow_rite')),(8,1,0),'the next candle')
    b=bows(g)[0]; g.w('px',g.a(b,'x')); g.w('py',g.a(b,'y')); g.step(6); g.press('select' if g.r('layout') else 'up',n=2)
    g.step(10); eq(g.r('ember'),BOW,'taken as anything is'); g.walk(1); g.walk(0); eq(bows(g),[],'it is in his hand')
@proof
def an_old_save_gets_its_lights():
    for lit,want in ((0x0F,3),(0x1F,4),(0x3F,4)):
        g=hall(lit); g.w('lit',lit); g.step(2); g.walk(1); g.w('lit',lit); g.step(1); g.p.memory[SYM['lit']]=lit; g.walk(2)
        h=G(ram=ram(g),boot=200)
        if not h.r('lit')&30: h.w('lit',lit)
        h.walk(0,wait=60); h.step(100); eq(bin(h.r('bow_seen')&30).count('1'),want)
        if want==4: moment(h)
        else: h.step(150); eq(bows(h),[])
def as_before(m,cut=2):
    "the same save in the layout before the third byte of the sets"
    m=bytearray(m); size=SYM['run_save_bytes']-3
    for at in (0,0x200):
        body=m[at+1:at+1+size-cut]; body[0]=3; d,e=0xA5,0x5A
        for b in body: d=(d+b)&255; e=((e<<1|e>>7)&255)^b
        m[at+1:at+1+size+2]=body+bytes((d,e))+bytes(cut)
    return bytes(m)
SETS=('run_found','run_pool')
def kept(g): return bytes(g.p.memory[SYM['run_saved']+1:SYM['run_saved_end']])
@proof
def a_save_from_before_still_loads():
    g=G(boot=150); g.walk(0x80); g.walk(2)
    for n in SETS: g.w(n,0,2); g.w(n,0x5A,1)
    g.step(2); g.walk(1); new=ram(g); old=as_before(new); eq((new[1],old[1],len(new)),(4,3,len(old)))
    a,b=G(ram=new,boot=200),G(ram=old,boot=200); eq(kept(a),kept(b)); eq((b.r('masks'),b.r('glow'),b.r('run_version')),(a.r('masks'),a.r('glow'),4)); eq(b.r('run_found',1),0x5A)
    b.walk(2); eq(ram(b)[(b.r('run_count')&1)*0x200+1],4,'it is a new one from the next save on')
@proof
def the_third_byte_is_kept():
    g=G(boot=150); g.walk(0x80); g.w('run_found',0x82,2); g.w('run_pool',0x42,2); g.step(2); g.walk(2); h=G(ram=ram(g),boot=200)
    eq([h.r(n,2) for n in SETS],[0x82,g.r('run_pool',2)])
@proof
def a_power_cut_costs_nothing():
    "the save is cut at every byte it writes from the last candle to the bow's place"
    g=hall(30); until(g,lambda:g.r('bow_rite')>=150); cuts=[]
    g.p.hook_register(BANK['rx_poke'],SYM['rx_poke'],lambda _:cuts.append(bytes(g.p.memory[0xA000:0xA400])+bytes(0x1C00)),None); moment(g); g.step(60); n=len(cuts)
    cuts=list(dict.fromkeys(cuts)); print('  ',n,'writes,',len(cuts),'different saves'); assert len(cuts)>=8; seen=set()
    for m in cuts[::max(1,len(cuts)//16)]+cuts[-2:]:
        h=G(ram=m,boot=200); seen.add(h.r('lit')); eq(h.r('lit')&30,30,'the lamps are kept'); assert h.r('ember') in (8,BOW)
    eq(seen-{30,30|WOKEN},set(),'before or after, never between'); eq(G(ram=ram(g),boot=200).r('lit')&WOKEN,WOKEN)
@proof
def the_waking_shake_shows_no_edge():
    "the Crossing's first room is as wide as the screen, so the columns behind its edge go on from the last"
    g=hall(30); m=g.p.memory; column=lambda x:[m[bank,0x9800+y*32+x] for bank in (0,1) for y in range(18)]
    eq(g.r('room_w'),10); until(g,lambda:g.r('shake')); eq(column(20),column(19))
@proof
def it_never_runs_out():
    g=armed(); n=[0]
    g.p.hook_register(BANK['bow_shoot'],SYM['bow_shoot'],lambda c:n.__setitem__(0,n[0]+1),None)
    for f in range(600): g.w('glow',0); g.hold('b'); g.step(1); eq(g.r('glow'),0)
    print('   shots in ten seconds:',n[0]); assert n[0]>=75; g.hold(); g.step(30); wall_is_whole(g,'after ten seconds')
@proof
def an_arrow_goes_through_everyone_once():
    for d in (0,1):
        g=armed(d=d); s=1-2*d; at=[(112+s*k,160) for k in (24,40,56)]
        for i,(x,y) in enumerate(at): foe(g,i,x,y)
        g.step(1); g.press('b',n=2)
        for _ in range(14): pin(g,at); g.step(1)
        lost=[240-g.a(i,'hits') for i in range(3)]; print('   lost',lost); assert all(12<=v<=30 for v in lost),lost
@proof
def an_arrow_is_aimed_as_it_leaves():
    "up or down at the nearest, straight from there on, and level at what stands on his floor"
    for d in (0,1):
        for up in (-30,0,30):
            x=112+88*d; y=160-max(up,0); at=[(x+(1-2*d)*(72 if up>0 else 48),y+up)]; g=armed(x=x,y=y,d=d); foe(g,0,*at[0]); g.w('py',y); g.step(2); g.press('b',n=2); lean=set(); hit=0
            for _ in range(14): pin(g,at); g.w('py',y); g.w('vy',0); g.step(1); lean|={a[4] for a in arrows(g) if a[3] and a[5]<16}
            lean=lean-{0} or {0}; eq(len(lean),1,(d,up,'one line, but for the floor it runs along')); v=(lean.pop()+128)%256-128; assert (v>0)-(v<0)==(up>0)-(up<0),(d,up,v); assert g.a(0,'hits')<240,(d,up,'missed')
@proof
def every_kind_on_his_floor_is_hit():
    "near and far, from the upper row and the lower"
    for side in (0,1):
        for x in (134,150,170,200):
            for k in (CRAWLER,BRUTE,SPITTER) if 'SPITTER' in globals() else (CRAWLER,BRUTE):
                g=armed(); foe(g,0,x,160,k=k); g.step(2); g.w('bow_side',side); g.press('b',n=2)
                for _ in range(14): pin(g,[(x,160)]); g.step(1)
                assert g.a(0,'hits')<240,(side,x,k)
@proof
def rock_stops_it():
    "at its face, whichever way, and the tail runs in behind it"
    for d in (0,1):
        g=armed(d=d); g.press('b',n=2); ends=[]
        for _ in range(26):
            g.step(1)
            for a in arrows(g):
                if a[5]>=16: ends.append((a[1],a[5]>>4))
        assert ends and len({x for x,_ in ends})==1,ends; x=ends[0][0]; print('   stops at',x); assert x%16==(0 if d else 8) or x>=232,ends
        eq([b-a for (_,a),(_,b) in zip(ends,ends[1:])],[3]*(len(ends)-1),'the tail keeps its pace')
@proof
def every_fifth_is_the_suns():
    g=armed(); beams=0; shots=[]; was=0
    g.p.hook_register(BANK['bow_add'],SYM['bow_add'],lambda c:shots.append('a'),None); g.p.hook_register(BANK['bow_loose_sun'],SYM['bow_loose_sun'],lambda c:shots.append('S'),None)
    g.hold('b'); g.step(200); s=''.join(shots); print('  ',s); assert s.startswith('aaaaSaaaaSaaaaS'),s
@proof
def the_sun_arrow_crosses_the_screen():
    "through every creature, throws them back, burns up what they threw, and the wall is whole after"
    for keys,d,spots in (((),0,[(140,160),(160,160),(180,160)]),((),1,[(92,160),(76,160),(60,160)]),(('up',),0,[(112,110),(112,90)])):
        g=armed(d=d)
        for i,(x,y) in enumerate(spots): foe(g,i,x,y)
        g.step(1); g.w('bow_count',4); g.step(1); x,y=spots[-1]; t=SYM['throws']
        for j,v in enumerate([90,x,0,y,0,0,0,0,56,1]): g.q.append((t+j,v))
        g.w('throws_n',1); g.hold(*keys); g.step(2); g.w('py',160); g.w('vy',0); g.hold('b',*keys); n=until(g,lambda:g.r('bow_sun'),20)
        for _ in range(12): pin(g,spots); g.w('throws_n',1); g.w('py',160); g.w('vy',0); g.step(1)
        lost=[240-g.a(i,'hits') for i in range(len(spots))]; print('   lost',lost); assert all(v>=24 for v in lost),(keys,d,lost); eq(g.p.memory[t],0,'the glob is gone')
        g.hold(); g.step(30); eq(g.r('bow_sun'),0); wall_is_whole(g,(keys,d))
@proof
def down_in_the_air():
    for beam in (0,1):
        g=armed(y=90); g.w('bow_count',4*beam); foe(g,0,112,160); g.step(1); g.hold('down','b')
        for _ in range(16): pin(g,[(112,160)]); g.w('py',90); g.w('vy',0); g.step(1)
        assert g.a(0,'hits')<=240-12,(beam,g.a(0,'hits'),arrows(g)); g.hold(); g.step(40); wall_is_whole(g,'down')
def loose(g,frames,rest=3):
    g.hold('b'); g.step(frames); g.hold(); g.step(rest); r=g.r('bow_sun'); g.step(24); return r
@proof
def let_go_on_the_flash():
    "once a draw, wherever the count stands. Early or late is an ordinary shot"
    g=armed(); good=[n for n in range(2,18) if loose(g,n)]; print('   good releases, in frames held:',good)
    assert 7<=len(good)<=12 and good==list(range(good[0],good[-1]+1)),good; g.hold('b'); flash=until(g,lambda:g.r('bow_flash'),20); assert good[0]<=flash+3<=good[-1],(flash,good); g.hold(); g.step(30)
    g=armed(); t=0; suns=0
    for _ in range(10): suns+=bool(loose(g,good[0]+3)); t+=1
    eq(suns,10,'a player with the beat')
@proof
def five_out_of_a_dash():
    "once for each dash, from any of its frames, a moment after it too. He slides on"
    for wait in (0,1,3,6,9,12):
        g=armed(x=60); g.w('abilities',255); g.step(2); fan=[]
        def dash():
            g.hold('right'); g.step(3); g.hold(); g.step(3); g.hold('right')
            until(g,lambda:g.r('dash_time'),12); g.hold('right'); g.step(wait); x=g.r('px'); g.hold('right','b')
            for _ in range(5):
                g.step(1); a=arrows(g)
                if len(a)==5: return x,sorted((v[4]+128)%256-128 for v in a)
            return x,arrows(g)
        x,five=dash(); eq(five,[-6,-3,0,3,6],f'{wait} frames in'); 
        if wait<6: assert g.r('px')>x,'he slides on'
        g.step(14); assert sum(bool(a[5]&8) for a in arrows(g) if a[0]>12)==0,'the next one is a single shot again'; g.hold(); g.step(30)
@proof
def in_the_air():
    g=armed(); g.hold('up'); g.step(10); g.hold('up','b'); g.step(4); eq(g.r('ground'),0); assert arrows(g)
@proof
def another_gun_gets_its_pictures_back():
    def tiles(g): return bytes(g.p.memory[1,0x8000+82*16+i] for i in range(36*16))
    def needle(g): g.put(0,WEAPON,g.r('px'),160,11); g.q.append((0xDD02,1)); g.step(3); g.press('select',n=2); g.step(30); eq(g.r('ember'),11)
    never=arena(room=WIDE,x=112,y=160); never.w('layout',1); never.step(30); needle(never)
    for beam in (0,1):
        g=armed(); mine=tiles(g); g.w('bow_count',4 if beam else 0); g.hold('b'); g.step(8); g.hold()
        needle(g); assert tiles(g)==tiles(never)!=mine; eq((g.r('bow_sun'),g.r('bow_ray')),(0,0)); wall_is_whole(g,'after the swap')
@proof
def a_door_or_a_page_in_the_middle_of_a_beam():
    for frames in range(1,16,2):
        g=armed(); g.goto(WAKING+1); g.step(10); there=colours(g); g.goto(WIDE,112,160,exits=(255,)*4); g.clear(); g.step(30); g.w('bow_count',4); g.step(1); g.hold('b'); until(g,lambda:g.r('bow_sun'),20); g.step(frames); g.hold()
        g.press('start',n=2); g.step(20); eq(g.p.memory[SYM['page_up']],1); g.press('start',n=2); g.step(40); eq(g.p.memory[SYM['page_up']],0); eq(g.r('bow_sun'),0); wall_is_whole(g,'after a page')
        g.w('bow_count',4); g.step(1); g.hold('b'); until(g,lambda:g.r('bow_sun'),20); g.step(frames); g.hold(); g.goto(WAKING+1); g.step(10); g.air=there; eq((g.r('bow_sun'),g.r('bow_ray')),(0,0)); wall_is_whole(g,'in the next room')
def sprites(g): return [(i,[g.p.memory[0xFE00+i*4+k] for k in range(4)]) for i in range(40) if 0<g.p.memory[0xFE00+i*4]<160]
def cut(g):
    "sprites with something drawn on a line that already has ten"
    o=sprites(g); out=set(); m=g.p.memory
    for y in range(144):
        for i,v in [q for q in o if q[1][0]-16<=y<q[1][0]][10:]:
            r=y-v[0]+16; r=15-r if v[3]&0x40 else r; a=0x8000+(v[2]&254)*16+r*2; b=v[3]>>3&1
            if 0<v[1]<168 and m[b,a]|m[b,a+1]: out.add(i)
    return o,out
def watch(g,keys,frames,alone=False):
    "each frame: how far the picture is off the camera, whether the game stood still, the worst run of a creature with a part missing, and that arrows keep their pace"
    was=None; run={}; worst=0; off=[]; still=[]
    for f in range(frames):
        g.hold(*(keys(f) if callable(keys) else keys)); g.w('masks',6); g.w('inv',1 if g.r('stop') else 2); g.step(1); now=[[g.p.memory[SYM['shots']+i*8+j] for j in range(6)] for i in range(5)]
        off.append((g.p.memory[0xFF43]-g.r('cam_x')+128)%256-128); still.append(g.r('stop'))
        for a,b in zip(was or [],now):
            if a[0] and b[0]==a[0]-1 and b[5]<16:
                pace=(12,0) if not a[5]&6 else (244,0) if a[5]&6==2 else (0,244) if a[5]&6==4 else (0,12); step=((b[1]-a[1])%256,(b[2]-a[2])%256)
                eq(step,((pace[0]+(a[3] if a[5]&4 else 0))%256,(pace[1]+(0 if a[5]&4 else b[4]))%256),(f,'its pace and its line'))
        eq(whole(g) if g.r('oam_i')<160 and not g.r('stop') else set(),set(),(f,'drawn at all'))
        was=now; o,bad=cut(g); hit={v[2]//8 for i,v in o if i in bad and not v[3]&8 and v[2]<96}
        run={s:run.get(s,0)+1 for s in hit}; worst=max([worst]+list(run.values()))
    return off,still,worst
def whole(g):
    "all of the creatures in view are drawn, two sprites or four each"
    seen={v[2]//8 for i,v in sprites(g) if not v[3]&8 and v[2]<96}; return {i for i in range(12) if g.a(i,'kind') in (CRAWLER,BRUTE,FLY) and 0<=(g.a(i,'x')-g.r('cam_x'))%256<150}-seen
def six(g,hits):
    x=g.r('px')
    for i,d in enumerate((60,76,88,104,112,70)): k=(CRAWLER,BRUTE,FLY)[i%3]; g.put(i,k,x+d,160-34*(k==FLY),hits,1,rest=60)
    g.step(8)
def ordinary(g): g.p.hook_register(BANK['bow_shoot'],SYM['bow_shoot'],lambda _:g.w('bow_count',0),None)
@proof
def a_stream_shakes_and_stops_nothing():
    "into six creatures, those that last and those that fall. None has a part missing for two frames on end"
    for hits in (240,24):
        g=armed(x=40); six(g,hits); ordinary(g); off,still,worst=watch(g,('b',),150); eq((set(off),set(still)),({0},{0}),hits); print('   a part missing for',worst); assert worst<=1
@proof
def a_sun_arrow_shakes_once():
    "two pixels, then one, over in eight frames, with one stop of three, however many it hits"
    g=armed(x=40); six(g,72); off,still,worst=watch(g,('b',),200); shakes=[]; n=0
    for i,v in enumerate(off):
        if v and not any(off[max(0,i-6):i]): shakes.append([])
        if v: shakes[-1].append(v)
    print('   shakes',shakes); eq([s for s in shakes if s!=[2,2,1,1]],[]); assert len(shakes)>=4; assert worst<=1
    stops=[i for i in range(1,200) if still[i] and not still[i-1]]; eq({still[i] for i in stops},{3}); eq(len(stops),len(shakes))
@proof
def out_of_a_dash_too():
    "the pace of a fan's arrows, and no shake but the sun's"
    g=armed(x=40); g.w('abilities',255); six(g,240); ordinary(g); off,still,worst=watch(g,lambda f:('right',) if f<3 or 6<=f<10 else () if f<6 else ('right','b') if f<22 else ('b',),50); eq(set(still),{0}); eq(set(off),{0}); print('   a part missing for',worst)
@proof
def a_word_shows_whole_or_not_at_all():
    for word in ('FLUNG','BLAZING'):
        g=armed(x=40); six(g,240); shown=[]; now=[]; g.p.hook_register(BANK['pw_oam'],SYM['pw_oam'],lambda _:now.append(1) if g.r('power_pop')==3 and not now else None,None); g.hold('b'); after=0; late=[]; up=[]
        for f in range(240):
            if f%60==0: late.append(0); up.append(0); [g.w(k,v) for k,v in dict(power_pop=3,pw_badge=100,pw_life=50,pw_wide=len(word),pw_follow=1,pw_front=0,pw_x=40,pw_y=140).items()]
            now.clear(); n=len(word); g.step(1)
            up[-1]+=g.r('power_pop')==3
            if now:
                late[-1]+=1; at=g.r('pw_at')//4; oam=[[g.p.memory[0xC000+i*4+k] for k in range(4)] for i in range(40)]
                for i in range(at,at+g.r('pw_wide')):
                    for y in range(oam[i][0],oam[i][0]+16): assert sum(o[0]<=y<o[0]+16 for o in oam[:i])<10,(word,f,i-at)
        print('   frames shown of each',word,late); assert all(n>=min(12,u) for n,u in zip(late,up)),(late,up)  # A number that pops up takes its place.
@proof
def no_frame_is_late():
    "the game's own count goes on by one a frame, whatever flies"
    for hits in (240,24):
        g=armed(x=40); six(g,hits); n=[0]; g.p.hook_register(0,SYM['main_loop'],lambda _:n.__setitem__(0,n[0]+1),None); a=n[0]; g.hold('b')
        for _ in range(200): g.w('masks',6); g.step(1)
        print('   turns in 200 frames',n[0]); assert n[0]>=200,(hits,n[0])
@proof
def his_side_bow_is_one_sprite_wide():
    for d in (0,1):
        g=armed(d=d); g.hold('b')
        g.step(3)
        for f in range(80): g.step(1); at={v[1] for i,v in sprites(g) if v[2] in (200,202,204,206,208,210)}; assert len(at)<=1,(f,at)
def duel(area):
    "from the doors to the last blow, by one who is never hurt and never lets go. Seconds until he's low, and in all"
    g=G(boot=150); g.crossing(area); g.walk(node_of(g,BOSS)); g.w('layout',1); g.step(20); g.put(0,WEAPON,g.r('px'),g.r('py'),BOW); g.q.append((0xDD02,1)); g.step(3); g.press('select',n=2); g.step(4); eq(g.r('ember'),BOW)
    if area==3:
        # Replay the Drain's hardware timer samples from f1f3195. A few cycles change its attack
        # order and so how long this archer takes. Keep the same fight.
        samples=itertools.cycle(bytes.fromhex(
            "dd9001968596800c812a71bfdea66cdfe04d4e1212333355567b7ba1a2dbdce8e8242530314a4a69"
            "6a8e8fb3b4d8d9fdfe24255bef7d10a235c75aec7f12a436c95bee8214a739cb5df08216a83acd5ff2"))
        mixed=SYM['random']+12
        assert g.p.memory[mixed]==0xA8  # XOR B, just after reading DIV
        g.p.hook_register(BANK['random'],mixed,lambda _:setattr(g.p.register_file,'A',next(samples)),None)
    g.hold('right' if g.r('px')<100 else 'left'); n=0; low=0; air=None
    while g.r('boss_phase')!=2 and n<200: g.w('inv',99); g.step(1); n+=1
    for f in range(60*(120 if area==3 else 70)):  # A level I bow against the Drain's far bigger health.
        parts=[[g.p.memory[0xC4C0+i*8+j] for j in range(5)] for i in range(8)]; x=g.r('px'); y=g.r('py'); mid=lambda p:p[1]+p[3]//2-8
        t=min([p for p in parts if p[0]&2 and p[3]] or [p for p in parts if p[3]] or [[0,128,y,8,8]],key=lambda p:abs(mid(p)-x)); d=mid(t)-x; keys=['b']
        if abs(d)>60 or g.r('dir')!=(d<0) and abs(d)>6: keys.append('right' if d>0 else 'left')
        if t[2]+t[4]//2<y-10 and abs(d)<16 or t[2]+t[4]//2<y-24 and f%50<16: keys.append('up')
        g.hold(*keys); g.w('inv',99); g.w('masks',5); g.w('glow',0); g.step(1); low=low or f*bool(g.r('boss_low'))
        if g.r('boss_phase')!=2: break
    g.hold(); eq(g.r('boss_phase'),3,'beaten'); n=0
    if area==3: g.p.hook_deregister(BANK['random'],mixed)
    while g.r('boss_phase')==3 and n<900 and area<5: g.w('inv',99); g.step(1); n+=1
    if area<5: eq(g.r('boss_phase'),0,'and the doors open'); g.step(60); eq(g.r('bow_sun'),0); wall=colours(g); g.step(60); eq(colours(g),wall)
    print(f'   area {area}: low after {low/60:.1f} s, beaten after {f/60:.1f} s'); return low/60,f/60
@proof
def the_worm_and_the_bell_are_still_fights():
    for area in (1,2): low,all=duel(area); assert low>=5 and all>=8
@proof
def the_drain_is_still_a_fight(): low,all=duel(3); assert low>=5 and all>=18
@proof
def the_moth_is_still_a_fight(): low,all=duel(4); assert low>=5 and all>=10
@proof
def the_snuffer_is_still_a_fight(): low,all=duel(5); assert low>=5 and all>=18
if __name__=='__main__':
    from multiprocessing import Pool
    names=[f.__name__ for f in T if not sys.argv[1:] or f.__name__ in sys.argv[1:]]; bad=0
    with Pool(int(os.environ.get('JOBS',2)),proofs.leave_with_parent) as pool:
        for n,r,o in pool.imap(proofs.one,names): bad+=r!='PASS'; print(r[:4],n,r[5:]); print(o,end='',flush=True)
    print('failed:',bad,'of',len(names)); sys.exit(bool(bad))
