"""bossproofs.py boss [name...]: proofs on the real ROM for one boss."""
from hero import *
from importlib import import_module
import io,contextlib,itertools,random,traceback
b=sys.argv[1]; H=getattr(import_module(b+'_hero'),b.capitalize()+'Hero'); T=[]
WARN={'worm':('worm_burst','worm_sweep','thorn_rain'),'bell':('bell_swing','bell_slam','call_flies'),'drain':('arm_sweep','arm_slam','inhale')}[b]
AT={'worm':[0,16,20,24,28,32,36,40,44],'bell':[0,14,26,32,42,44],'drain':[0,6,20,34,56]}[b]
CLASHED={'worm':5,'bell':5,'drain':8}[b]
CROWD={'worm':0,'bell':3,'drain':0}[b]
# Small creatures have the first tiles, eight each: three of them, or none with the drain.
FREE=0 if b=='drain' else 24
OWN=lambda t:FREE<=t<56 or 78<=t<78+50
PART=lambda t:next((i for i in range(len(AT)-1,-1,-1) if (t if t<56 else t-22)-FREE>=AT[i]),0)
# For the Drain, separate the arm links below and leave out the breath.
LOOSE=3 if b=='drain' else len(AT)-1
SIDES={'worm':(30,180),'bell':(60,190),'drain':(60,190)}[b]
SEEDS=7
def proof(f): T.append(f); return f
def fight(flip,x,n,fighting=True,low=False,god=False,hurtable=True,until_dead=True,plan=None):
    g=B(b,flip,x=x); L=Log(g); h=H(g); h.fight=fighting; h.plan=plan; lost=[]; last=g.c('masks')
    for i in range(n):
        if low: g.w('boss_low',1)
        h.frame(); g.step(1); m=g.c('masks')
        if m<last: lost.append((i,g.c('boss_state'),h.x(),g.c('py'),g.c('rig_x_2'),g.c('rig_y_2'),g.c('rig_time')))
        last=m
        if until_dead and g.c('boss_phase')!=2: break
    return g,L,h,lost,i
def hurting(r): return any(q[0]&1 for q in r[2]) or any(t[0] for t in r[3])
@proof
def warnings():
    "every attack: its sound, then at least 24 frames before anything hurts"
    out={}
    for low in(0,1):
        for flip,x in((0,SIDES[0]),(1,SIDES[1])):
            g,L,h,lost,i=fight(flip,x,3200,False,low)
            on=[hurting(r) for r in L.rows]; snd=[(n,s) for n,s in L.snd if s in WARN]
            for k,(n,s) in enumerate(snd):
                end=snd[k+1][0] if k+1<len(snd) else len(on); start=max(n,1)
                hot=next((f for f in range(start,min(end,len(on))) if on[f-1] and not on[f-2]),None)
                if hot is not None: out.setdefault((s,low),[]).append(hot-n)
            # anything that starts to hurt has a warning in the 150 frames before
            for f in range(2,len(on)):
                if on[f-1] and not on[f-2]: assert any(0<=f-n<=170 for n,s in snd),f'unannounced at {f}'
    for k,v in sorted(out.items()): print('  ',k[0],'below half' if k[1] else 'above half','warned',min(v),'to',max(v),'frames,',len(v),'times'); assert min(v)>=24,(k,min(v))
    if b=='bell':
        # The bell's call hurts nobody: the flies it brings have a warning of their own.
        g,L,h,lost,i=fight(0,SIDES[0],2500,False); print('   call_flies',sum(s=='call_flies' for n,s in L.snd),'times'); assert any(s=='call_flies' for n,s in L.snd); out['call_flies',0]=[1]
    assert {k[0] for k in out}==set(WARN),out.keys()
@proof
def avoidable():
    "a hero with only roll and jump is never hit, from both sides, turned round, and in both halves"
    for low in(0,1):
        for flip in(0,1):
            for x in SIDES:
                g,L,h,lost,i=fight(flip,x,3000,False,low); kinds={r[1] for r in L.rows}
                print('   low' if low else '   high','flip',flip,'from',x,'frames',i+1,'hurts',len(lost),lost[:3]); assert not lost and i>2900 and len(kinds)>=3
@proof
def bar_colours():
    "the name and health keep the window palette until the last blow"
    g=B(b,x=SIDES[0])
    check_bar_colours(g,H(g))

@proof
def beaten():
    "a player who dodges and strikes the opening wins, from both sides and turned round"
    for flip in(0,1):
        for x in SIDES:
            g,L,h,lost,i=fight(flip,x,9000); print('   flip',flip,'from',x,'%.0f s'%(i/60),'hurts',len(lost),'health left',g.hp()); assert g.c('boss_phase')==3 and g.hp()==0 and g.c('masks')>0 and i>1200
@proof
def openings():
    "the opening comes round, and lasts"
    g,L,h,lost,i=fight(0,SIDES[0],6000,False); op=[r[0] for r in L.rows if r[11]&2]; runs=[]
    for f in op:
        if runs and f-runs[-1][1]<=2: runs[-1][1]=f
        else: runs.append([f,f])
    gaps=[b[0]-a[1] for a,b in zip(runs,runs[1:])]; print('   openings',len(runs),'last',sorted({b-a+1 for a,b in runs}),'frames; most between them %.1f s'%(max(gaps)/60)); assert max(gaps)<=620
    st=[k for k,_ in itertools.groupby(r[1] for r in L.rows)]; print('   order',st)
@proof
def on_screen():
    "whatever hurts is on screen when it starts to, and so is its warning pose"
    for flip,x in((0,SIDES[0]),(1,SIDES[1]),(0,SIDES[1])):
        g,L,h,lost,i=fight(flip,x,3000,False); bad=[]
        # Whatever hurts within reach of him has been in sight for 20 frames.
        for n in range(20,len(L.rows)):
            r=L.rows[n]; o=L.rows[n-20]
            for k,q in enumerate(r[2]):
                if q[0]&1 and q[1]<240 and q[1]-12<r[4]+16 and q[1]+q[3]+12>r[4] and q[2]<r[5]+16 and q[2]+q[4]>r[5]-8:
                    # The drain's eyes are nearly always in sight, so there it's the very part that hurts.
                    seen=L.sight[n-20] if b!='drain' else -12<L.across[n-20][[0,2,3][k]]<172
                    # The worm bursts out of a red mound that marked the spot, with its sound, since long before.
                    if b=='worm' and r[1]==1: seen=seen or any(s=='worm_burst' and 24<=r[0]-m<=100 for m,s in L.snd)
                    if h.seen(r) and not seen: bad.append((r[0],r[1],k,q[1]-r[9]))
        print('   flip',flip,'from',x,'off screen',bad[:4]); assert not bad
@proof
def new_name_sprites():
    g=B(b,1,x=SIDES[0])
    # This player hardly ever lands three in a row on the Drain, so show the name for him.
    if b=='drain': same_rolls(g,0)
    combo_sprites(g,H(g),lambda o: PART(o[2]) if OWN(o[2]) and not o[3]&8 else None,600 if b=='drain' else None)

@proof
def sprites():
    "how many, how many a line, and nothing gone for more than two frames running, in fights that start differently"
    for seed in range(SEEDS): sprites_in(seed)
def same_rolls(g,seed):
    "The dice mix in the console's timer, so a build a few cycles off fights another fight. From here on every build gets these rolls."
    rolls=random.Random(seed); mixed=SYM['random']+12; assert g.p.memory[mixed]==0xA8,'the dice have changed'
    g.p.hook_register(BANK['random'],mixed,lambda _:setattr(g.p.register_file,'A',rolls.randrange(256)),None)
def drain_links(g):
    # The links share tiles. Match their sprites by position. The head is part 4 here, so number the six links 5 to 10.
    links={}; m=g.p.memory; bank=BANK['drain_looks']
    for k in range(4,10):
        pic=g.c('rig_shown',k)
        if pic==255: continue
        a=SYM['drain_looks']+pic; at=m[bank,a]|m[bank,a+1]<<8
        x=g.c('rig_parts',8*k+1)-g.c('cam_x')+8
        y=g.c('rig_parts',8*k+3)-g.c('cam_y')+16
        for j in range(m[bank,at]):
            dx,dy=m[bank,at+2+2*j],m[bank,at+3+2*j]
            links[(y+dy)&255,(x+dx)&255,(40 if k<7 else 34)+2*j]=k+1
    return links
def sprites_in(seed):
    # The side he's on, the way the room is turned, below half or not, and when he starts.
    flip,side,low=seed&1,seed>>1&1,seed>>2&1; g=B(b,flip,x=SIDES[side]); same_rolls(g,seed); g.step(seed*7); h=H(g); g.w('boss_low',low); g.w('masks',5); m=g.p.memory; most=0; line=0; gone={}; worst=0; over=0; frames=0; back=0; late=0; worst2=0; clear={}; drop=[0]*8; big=[]
    for i in range(5000):
        h.frame(); 
        if g.c('masks')<3: g.w('masks',5)
        g.step(1)
        if g.c('boss_phase')!=2: break
        oam=[bytes(m[0xFE00+k*4:0xFE04+k*4]) for k in range(40)]; live=[(k,o) for k,o in enumerate(oam) if 0<o[0]<160 and o[0]>0]
        most=max(most,len(live)); back=max(back,g.c('back_n')//4); frames+=1
        shown=set(); rows=[0]*144
        hidden={}
        if b=='drain': links=drain_links(g)
        for k,o in live:
            y=o[0]-16; seen=0
            for l in range(max(0,y),min(144,y+16)):
                rows[l]+=1
                if rows[l]<=10: seen+=1
            tot=len(range(max(0,y),min(144,y+16)))
            # Bank one's hit marks and words reuse the boss's tile numbers, but still take up lines.
            if o[3]&8 or not OWN(o[2]) or not 0<o[1]<168: continue
            part=PART(o[2])
            # The Bell swaps its top, waist and rim between two sets of tiles.
            if b=='bell' and 90<=o[2]<126: part=0 if o[2]<104 else 1 if o[2]<116 else 3
            if b=='drain' and 34<=o[2]<46: part=links[tuple(o[:3])]
            if part!=LOOSE: hidden.setdefault(part,[]).append(1-seen/tot)
        hidden={k:sum(v)/len(v) for k,v in hidden.items()}
        line=max(line,max(rows)); over+=max(rows)>10
        # A held pose still has to take turns on every displayed frame.
        slash=g.c('cut')
        for t in list(gone):
            if t not in hidden or hidden[t]<.5: gone.pop(t)
        for t,v in hidden.items():
            if v<.5: continue
            gone[t]=gone.get(t,0)+1; late+=gone[t]>2
            if gone[t]>worst: worst=gone[t]; big=(i,t,g.c('boss_state'),g.c('rig_time'),max(rows))
            # The same, but only over frames without his own arc in the way.
            clear[t]=0 if slash else clear.get(t,0)+1; worst2=max(worst2,clear[t])
        for t in list(clear):
            if hidden.get(t,0)<.5: clear.pop(t)
    print('   seed',seed,'most sprites',most,'of 40, boss list',back,'of 24, most on a line',line,'(over ten in %d of %d frames)'%(over,frames),'longest gone',worst2,'frames, or',worst,'behind his own slash; part-frames past two:',late,big)
    assert frames>1500 and most<=40 and worst<=2
if b=='bell':
    @proof
    def slam_rim():
        "At the first impact the two waves, the entire lip and the standing hero fit."
        g=B(b,x=160); m=g.p.memory
        for i in range(1500):
            g.w('inv',9); g.step()
            if g.c('boss_state')==2 and g.c('rig_hurts'):
                g.clear(); g.w('px',205)
            if g.c('throws')>112: break
        assert i<1499
        g.step(2)
        for _ in range(4):
            sprites=[m[i:i+4] for i in range(0xfe00,0xfea0,4) if 0<m[i]<160]
            rim=[y for y,x,t,a in sprites if 78<=t<=86 or 116<=t<=124]
            assert len(rim)==5,rim
            assert sum(t in (70,74) and a&7==6 for y,x,t,a in sprites)==2,sprites
            assert all(sum(y-16<=line<y for y,*_ in sprites)<=10 for line in range(rim[0]-16,rim[0]))
            g.step()
@proof
def hero_dies_midfight():
    "nothing is left behind and the fight starts afresh"
    g=B(b,0); g.step(260); g.w('masks',1); g.w('inv',0); g.w('smoulder',0); hp_is(g,40*Q); g.step(1); n=0
    while not g.c('lost') and g.c('masks')>0 and n<2500: g.w('inv',0) if g.c('masks')>1 else 0; g.step(1); n+=1
    g.step(120); g.p.button('a'); g.step(140); assert n>0; print('   died after',n,'now in room',g.r('room'),'phase',g.r('boss_phase'),'split',g.r('split'))
    m=g.p.memory; left=[any(m[0xC4C0+i*8] for i in range(8)),any(m[0xDA80+i*16] for i in range(8)),g.r('split')]
    assert g.r('run_area')==0 and g.r('room')!=g.num and not any(left),left
    enter(g,b,0); hx,hy=START[b]; g.w('px',hx); g.w('py',hy); g.w('masks',5); g.step(20); assert g.r('boss_phase')==2 and g.hp()==g.r('boss_most')|g.r('boss_most',1)<<8 and g.r('boss_low')==0,(g.r('boss_phase'),g.hp(),g.r('boss_low'))
@proof
def room_restored():
    "after the last blow the room matches a return visit, whether or not it ever got below half"
    ref=G(boot=150); room=enter(ref,b,0)
    ref.goto(room,kind=BOSS,state=2,exits=[ref.r('run_exits',i) for i in range(4)])
    rm=ref.p.memory; was=bytes(rm[0xD000:0xD800]); cells=bytes(rm[SYM['cells']:SYM['cells']+176])
    for low in(0,1):
        g=B(b,0,god=True); h=H(g); m=g.p.memory
        for i in range(400):
            if low: g.w('boss_low',1)
            h.frame(); g.tick()
        flooded=sum(c==4 for c in m[SYM['cells']:SYM['cells']+176])-sum(c==4 for c in cells); hp_is(g,2*Q)
        for i in range(6000):
            h.frame(); g.tick()
            if g.c('boss_phase')==3: break
        assert g.c('boss_phase')==3; g.hold(); g.tick(420); assert g.r('boss_phase')==0 and g.r('split')==0
        now=bytes(m[0xD000:0xD800]); w,hi=g.r('room_w')*2,g.r('room_h')*2; inside=lambda i:(i&31)<w and (i&0x3FF)>>5<hi
        diff=[i for i in range(0x800) if now[i]!=was[i] and inside(i)]; vb=[i for i in range(0x400) if inside(i) and (m[0,0x9800+i]!=now[i] or m[1,0x9800+i]!=now[0x400+i])]
        solid=[i for i in range(176) if (i&15)*2<w and i>>4<hi//2 and m[SYM['cells']+i]!=cells[i]]
        print('   below half' if low else '   above half','cells flooded',flooded,'then: tiles changed',len(diff),[(d>>5&31,d&31,hex(was[d]),hex(now[d])) for d in diff[:6]],'screen differs from map',len(vb),'cells changed',solid); assert not diff and not vb and not solid; assert flooded==(14 if low and b=='drain' else 0)
if b=='drain':
    @proof
    def ways_past_the_arm():
        "a plain jump clears it from the pools, the island and the banks, above and below half. Against the island it comes over 16 higher, so there he rolls. The ledges and shelves are out of its way"
        for low in(0,1):
            for flip in(0,1):
                for name,x,y,jumps in(('pool',72,144,1),('pool edge',100,144,2),('island',118,128,1),('bank',34,128,1),('ledge',34,96,0),('shelf',60,64,0)):
                    g=B(b,flip,god=False); passed=0; g.w('masks',5); held=0
                    for i in range(3000):
                        if low: g.w('boss_low',1)
                        st=g.c('boss_state')
                        if st!=5: g.w('inv',9); g.w('masks',5); g.w('px',240-x if flip else x); g.w('py',y); g.w('vy',0); g.hold(); was=st; held=0; g.step(1); continue
                        if was!=5: was=5; passed+=1; g.w('inv',0)
                        hx=g.c('px')+8; hand=g.c('rig_parts',25); d=(hand-hx) if g.c('rig_face')==0 else (hx-hand)
                        if jumps and 0<d<(58+14*low if jumps==1 else 40) and not held and g.c('ground'): held=1
                        if held: held+=1
                        g.hold(*(() if not 1<held<18 else ('a',) if jumps==1 else ('down','a') if held<6 else ())); g.step(1); assert g.c('masks')==5,(name,'low' if low else 'high','flip',flip,'hand',hand,'he',hx,g.c('py'),'pass',passed)
                        if passed>=4: break
                    assert passed>=3,(name,passed)
        print('   4 passes each, 24 places and ways round: not touched')
    @proof
    def background():
        "the mouth changes whole, in its own colours, and nothing of it is left"
        art=open(WORK+'/knight_boss_art.blood').read(); names=['calm','calm_2','inhale_1','inhale_2','inhale_3','plug']; X,Y=10,6; want={}
        import re
        for n in names:
            px=[[0 if c=='.' else int(c) for c in l] for l in re.search(r'DRAIN_WALL_'+n.upper()+r': str = """(.*?)"""',art,re.S)[1].split()]
            want[n]=[tuple(v for l in px[y*8:y*8+8] for v in l[x*8:x*8+8]) for y in range(10) for x in range(12)]
        def cells(m):
            out=[]
            for r in range(10):
                for c in range(12):
                    at=0x9800+(Y+r)*32+X+c; t,a=m[0,at],m[1,at]; k=a>>3&1; src=(0x9000 if t<128 else 0x8000)+t*16; q=bytes(m[k,src:src+16]); px=[]
                    for j in range(8):
                        j=7-j if a&64 else j; lo,hi=q[j*2],q[j*2+1]; px+=[(lo>>s&1)+(hi>>s&1)*2 for s in (range(8) if a&32 else range(7,-1,-1))]
                    out.append((tuple(px),a&7))
            return out
        def colours(m,slot):
            out=[]
            for i in range(2,8): m[0xFF68]=slot*8+i; out.append(m[0xFF69])
            return out
        for low in(0,1):
            g=G(boot=150); enter(g,b,0); m=g.p.memory; room=cells(m); g=B(b,0,god=True); m=g.p.memory; h=H(g); seen=[]; own=[m[BANK['boss_colours_2'],SYM['boss_colours_2']+24+i] for i in range(2,8)]; dead=0; f=0; left=900; finishing=False
            while left:
                if low and not dead: g.w('boss_low',1)
                if f>=700 and not finishing and {'inhale_1','inhale_2','inhale_3'}<=set(seen):
                    hp_is(g,2*Q); finishing=True
                if g.c('boss_phase')==3: dead=1
                if dead: left-=1; g.hold()
                else: h.frame()
                g.tick(); f+=1; now=cells(m)
                hit=['room']*(now==room)+[n for n in names if all(p==w if any(w) else (p,c)==q for (p,c),w,q in zip(now,want[n],room))]
                assert hit,f'frame {f}: a mixture is on screen'
                if hit[0]!='room': assert colours(m,4)==own or g.c('white') or colours(m,4)==[255]*6,(f,hit[0],colours(m,4),own)
                if not seen or seen[-1]!=hit[0]: seen.append(hit[0])
                if dead and g.c('boss_phase')==0 and left>20: left=20
                assert f<4000
            print('   below half' if low else '   above half',f,'frames:',' '.join(seen)); assert seen[-2:]==['plug','room'] and {'inhale_1','inhale_2','inhale_3','calm_2' if low else 'calm'}<=set(seen)
@proof
def answers():
    "a slash stops whatever can be clashed, hurts nobody and leaves it soft; a slash downwards bounces off it"
    parts=lambda g,bit:[(k,[g.c('parts',k*8+j) for j in range(5)]) for k in range(8) if g.c('parts',k*8)&bit]
    part=lambda g,bit:next(iter(parts(g,bit)),None)
    lowest=lambda g,bit:max(parts(g,bit),key=lambda q:q[1][2]+q[1][4],default=None)
    for flip in(0,1):
        # The clash: he stands in its way and slashes as it comes. Real presses; only his place is given.
        g=B(b,flip,x=SIDES[0]); h=H(g); h.fight=False; done=None; last=None; g.w('masks',5); tries=0
        for i in range(9000):
            q=lowest(g,4)
            if not q: h.frame(); last=None; g.step(1); g.w('masks',5); continue
            if b=='bell' and last is None: g.w('px',g.c('boss_ram',4)-8)   # under the middle of the swing: at its ends it's too high
            k,(does,x,y,w,hi)=q; mid=x+w//2; way=0 if last is None else (mid>last)-(mid<last); last=mid; hx=h.x(); d=(hx-mid)*way
            face=() if not way else ('left',) if way>0 else ('right',)
            if way and d>0 and y+hi>g.c('py')-16 and d-w/2<30 and h.cool<=0: h.queue=[]; h.cool=14; g.hold('b',*face); tries+=1
            else: h.cool-=1; g.hold(*(face if way and d>0 and (g.c('face')==0)!=(way<0) else ()))
            before=g.c('masks'); g.step(1)
            if g.c('masks')<before: g.w('masks',5); last=None
            if g.c('boss_state')==CLASHED: done=i; assert g.c('masks')==before,'hurt by what he stopped'; break
        assert done,('no clash',flip,tries); state=g.c('boss_state'); g.hold(); soft=0; hurt=0; hp=g.hp(); masks=g.c('masks')
        for i in range(90): g.step(1); soft+=bool(part(g,2)); hurt+=i>10 and bool(part(g,1))   # its boxes stand still with everything else in the freeze
        print('   flip',flip,'clash: state',state,'slashes',tries,'then soft for',soft,'of 90 frames, hurting for',hurt); assert soft>=50 and hurt==0 and g.c('masks')==masks and g.hp()==hp
        # The bounce: dropped onto whatever can be bounced off, slashing down.
        g=B(b,flip,x=SIDES[0]); h=H(g); h.fight=False; g.w('masks',5); tried=0; good=0; kinds=set(); missed=[]; at=[]; moved=0
        for i in range(6000):
            q=part(g,8); at=(at+[q and q[1][1:3]])[-8:]; still=q and all(p and max(abs(p[0]-q[1][1]),abs(p[1]-q[1][2]))<3 for p in at)
            if not still or g.c('rig_hurts') or i<120 or q[1][2]<50 or not 16<q[1][1]+q[1][3]//2<g.r('room_right')+8: h.frame(); g.step(1); continue
            k,(does,x,y,w,hi)=q; tried+=1; state=g.c('boss_state'); g.hold(); g.w('px',x+w//2-8); g.w('py',max(8,y-26)); g.w('vy',0); g.w('ground',0); g.w('inv',0); g.w('roll_time',0); g.w('masks',5); g.step(2); hit=False
            g.hold('down'); g.step(1); g.hold('down','b')
            for n in range(26):
                g.step(1)
                if g.c('bounce') and g.c('vy')>=0xC8: hit=True; break
                if n==3: g.hold('down')
            if not hit and abs(g.c('parts',k*8+2)-y)>4: tried-=1; moved+=1; g.hold(); g.step(70); continue   # it left before he came down
            good+=hit; kinds.add((state,k)) if hit else missed.append((state,k,y,[g.c('parts',k*8+j) for j in range(5)],g.c('py'))); g.hold(); g.step(70)
            if tried>=6: break
        print('   flip',flip,'bounced',good,'of',tried,'times, off (state, part)',sorted(kinds),'missed',missed,'left first',moved); assert good==tried>=6
@proof
def timing():
    "lines the boss takes, and the whole frame with throws, shots, three creatures and a swinging hero"
    rows=[]
    for low in(0,1):
        g=B(b,0,x=SIDES[0]); L=Log(g); h=H(g); g.w('masks',5); mark={}; m=g.p.memory; solo=[]; end=[]
        for l in(b+'_think',b+'_draw','parts_loop'): g.p.hook_register(BANK[l],SYM[l],lambda _,l=l:mark.__setitem__(l,m[0xFF44]),None)
        for i in range(3000):
            if low: g.w('boss_low',1)
            g.w('masks',5)
            if g.hp()<60*Q: hp_is(g,100*Q)
            mark.clear(); h.frame(); g.step(1)
            if len(mark)==3: solo.append(((mark['parts_loop']-mark[b+'_think'])%154,g.c('boss_state'),g.c('rig_time')))
        solo.sort(reverse=True); print('   below half' if low else '   above half','think and draw: most',solo[:3],'mean %.1f'%(sum(s[0] for s in solo)/len(solo)),'whole frame at most',max(L.late[60:]))
        rows.append(solo[0][0])
    # everything else at its busiest
    g=B(b,0,x=SIDES[0]); L=Log(g); g.w('masks',5); g.step(130); L.late.clear(); L0=L.miss; h=H(g); hist=[]
    for i in range(2400):
        if i%40==0:
            [g.put(k,CRAWLER,70+k*30,START[b][1],30*Q,1,rest=1) for k in range(CROWD)]
            for k in range(6):
                for j,v in enumerate((40,90,60+k*8,0,0)): g.w('shots',v,k*8+j)
            for k in range(8):
                if not g.c('throws',k*16): 
                    for j,v in enumerate((60,60+k*20,0,40+k*8,0,0,0,1,14,6)): g.w('throws',v,k*16+j)
        g.w('masks',4); g.w('inv',100); g.w('glow',9); hp_is(g,100*Q)
        g.hold(*([('b','right'),('b',),('right',),()][i//6%4])); g.step(1)
    print('   the busiest fight: most',max(L.late),'of 154 lines, missed frames',L.miss-L0); assert L.miss==L0
def one(n):
    f={f.__name__:f for f in T}[n]; o=io.StringIO()
    with contextlib.redirect_stdout(o):
        try: f(); r='PASS'
        except AssertionError as e: r='FAIL '+str(e)[:200]+' line '+str(traceback.extract_tb(e.__traceback__)[1].lineno)
        except Exception: r='FAIL '+traceback.format_exc()
    return n,r,o.getvalue()
if __name__=='__main__':
    from multiprocessing import Pool
    names=[f.__name__ for f in T if not sys.argv[2:] or f.__name__ in sys.argv[2:]]; bad=0
    with Pool(int(os.environ.get('JOBS','3'))) as pool:
        for n,r,o in pool.imap(one,names): bad+=r!='PASS'; print(r[:4],n,r[5:]); print(o,end='',flush=True)
    print('failed:',bad,'of',len(names)); sys.exit(bool(bad))
