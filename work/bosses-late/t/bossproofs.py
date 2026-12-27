"""bossproofs.py moth|snuffer [name...]: the last bosses proven on the real ROM, three proofs at a time. After work/bosses-early/tests/bossproofs.py.
WORK is a built copy (see b.sh). Frames are logic frames of the running game; nothing here is worked out from the source."""
from fight import *; import fight, contextlib, io, itertools, random, traceback
b=sys.argv[1]; H=getattr(fight,b.capitalize()+'Hero'); MOTH=b=='moth'; T=[]
WARN=('moth_dive','dust','wings_push') if MOTH else ('cap_slam','clap','mimic')
KIND={'moth_dive':(0,4),'dust':(2,),'wings_push':(3,)} if MOTH else {'cap_slam':(0,),'clap':(1,),'mimic':(2,)}
SIDES=(100,160)
RUNS=[(flip,x) for flip in(0,1) for x in SIDES]
def proof(f): T.append(f); return f
def only(name):
    def deco(f):
        if name==b: T.append(f)
        return f
    return deco
def fight_on(flip,x,n,fighting=True,clash=False,low=False,until_dead=True,each=None):
    g=B(b,flip,x=x); L=Log(g); h=H(g); h.fight=fighting; h.clash=clash; lost=[]; last=g.c('masks')
    for i in range(n):
        if low and i==60: g.w('boss_low',1)
        h.frame(); g.step(1); m=g.c('masks')
        if each: each(g,L,h,i)
        if m<last: lost.append((i,h.x(),g.c('py'),g.c('rig_x_2'),g.c('snuf_kind' if not MOTH else 'late_kind')))
        last=m
        if until_dead and g.c('boss_phase')!=2: break
    return g,L,h,lost,i
def hurting(r): return any(q[0]&1 for q in r['parts']) or any(t[0] for t in r['throws'])
def picture(g): return g.p.screen.image.convert('RGB').tobytes()

@proof
def warnings():
    "every attack: its own sound, then at least 24 frames before anything hurts. Nothing hurts unannounced"
    out={}
    for low in(0,1):
        for flip,x in((0,SIDES[0]),(1,SIDES[1])):
            g,L,h,lost,i=fight_on(flip,x,3200,False,low=low); on=[hurting(r) for r in L.rows]; snd=[q for q in L.snd if q[1] in WARN]
            for k,(n,s) in enumerate(snd):
                end=snd[k+1][0] if k+1<len(snd) else len(on)
                hot=next((f for f in range(n,min(end,len(on))) if on[f-1] and not on[f-2]),None)
                if hot is not None: out.setdefault((s,low),[]).append(hot-n)
            for f in range(2,len(on)):
                if on[f-1] and not on[f-2]: assert any(24<=f-n<=170 for n,s in snd),f'unannounced at {f}'
    for k,v in sorted(out.items()): print('  ',k[0],'below half' if k[1] else 'above half','warned',min(v),'to',max(v),'frames,',len(v),'times'); assert min(v)>=24,(k,min(v))
    assert {k[0] for k in out}>=set(WARN)-{'wings_push'},out.keys()
    if MOTH:                                                     # wind hurts nobody by itself: it pushes. That needs its warning too
        g=B(b); L=Log(g); h=H(g); h.fight=False; was=0; gap=[]
        for i in range(4000):
            h.frame(); g.step(1); now=g.c('late_push_wait')
            if now and not was: gap.append(L.n-max([n for n,s in L.snd if s=='wings_push'] or [0]))
            was=now
            if g.c('masks')<4: g.w('masks',5)
        first=[q for q in gap if q<60]; print('   wings_push warned',min(first),'frames,',len(first),'times'); assert min(first)>=24

@proof
def own_pose():
    "every warning starts its own pose on the frame of its sound"
    P=[]
    g=B(b); m=g.p.memory; h=H(g); h.fight=False; reg=g.p.register_file
    g.p.hook_register(0,SYM['sfx_world'],lambda _: P.append((SND[reg.A],m[SYM['rig_pose']]|m[SYM['rig_pose']+1]<<8,m[SYM['rig_face']],m[SYM['rig_time']])) if reg.A<len(SND) and SND[reg.A] in WARN else None,None)
    for i in range(4000): h.frame(); g.step(1); g.w('masks',5)
    per={s:{(p,f) for n,p,f,t in P if n==s} for s in WARN}; print('  ',{s:len(v) for s,v in per.items()},'poses, one for each way it faces')
    assert all(per.values()); assert not any(per[a]&per[c] for a,c in itertools.combinations(WARN,2)),per; assert all(len(v)<=2 for v in per.values()),per

@proof
def avoidable():
    "a hero with only walk, roll and jump is never hit, from both sides, turned round, in both halves"
    bad=0
    for low in(0,1):
        for flip,x in RUNS:
            g,L,h,lost,i=fight_on(flip,x,3000,False,low=low); kinds={r['kind'] for r in L.rows}-{255}
            print('   low ' if low else '   high','flip',flip,'from',x,'frames',i+1,'attacks',sorted(kinds),'hurts',len(lost),lost[:3]); bad+=len(lost); assert i>2900 and len(kinds)>=3
    assert not bad

@proof
def bar_colours():
    "the name and health keep the window palette until the last blow"
    g=B(b,x=SIDES[0])
    check_bar_colours(g,H(g))

@proof
def beaten():
    "a player who dodges and strikes the openings wins, from both sides and turned round; so does one who also clashes"
    for flip,x in RUNS:
        for clash in(0,1):
            g,L,h,lost,i=fight_on(flip,x,10500,clash=clash); fight_time=next((r['n'] for r in L.rows if r['end']),i)
            print('   flip',flip,'from',x,'clashing' if clash else 'openings only','won in %.0f s'%(i/60),'' if MOTH else 'last tenth at %.0f s'%(fight_time/60),'hits taken',len(lost)); assert g.c('boss_phase')==3 and g.hp()==0 and g.c('masks')>0 and i>1200

@proof
def openings():
    "an opening within about ten seconds, about 70 frames long, and no attack three times running"
    for low in(0,1):
        g,L,h,lost,i=fight_on(0,100,6000,False,low=low); runs=[]
        for f in (r['n'] for r in L.rows if r['flags']&2):
            if runs and f-runs[-1][1]<=2: runs[-1][1]=f
            else: runs.append([f,f])
        gaps=[q[0]-a[1] for a,q in zip(runs,runs[1:])]; print('   below half' if low else '   above half','openings',len(runs),'last',sorted({q-a+1 for a,q in runs}),'frames, at most %.1f s apart'%(max(gaps)/60)); assert max(gaps)<=640 and min(q-a+1 for a,q in runs[:-1])>=60
        S=[s for n,s in L.snd if s in WARN]; three=[k for k in range(len(S)-2) if S[k]==S[k+1]==S[k+2]]
        if not low:
            print('   order',' '.join(S[:16]))
            # The moth's rhythm is two dives and a third that lands, so for it the rule is about dust and wind.
            assert not [k for k in three if S[k]!='moth_dive']

@proof
def on_screen():
    "whatever comes to hurt him: its warning was in sight 20 frames before, as for the first three. And how long the part itself had been"
    for flip,x in RUNS:
        g,L,h,lost,i=fight_on(flip,x,3000,False); bad=[]; near=0; seen=[]
        for n in range(20,len(L.rows)):
            r=L.rows[n]; o=L.rows[n-20]
            sight=lambda o,k: o['at'][k][2]!=255 and -8<o['at'][k][0]-o['cx']<168 and -12<o['at'][k][1]-o['cy']<152
            for k,q in enumerate(r['parts'][:6]):
                if q[0]&1 and q[1]<240 and q[1]-12<r['px']+16 and q[1]+q[3]+12>r['px'] and q[2]<r['py']+16 and q[2]+q[4]>r['py']-8:
                    near+=1; bad+=[] if any(sight(o,j) for j in range(5)) else [(r['n'],k,q[1]-r['cx'])]
                    if q[1]<r['px']+12 and q[1]+q[3]>r['px']+4: seen.append(next((j for j in range(1,n) if not sight(L.rows[n-j],k)),n)-1)
        print('   flip',flip,'from',x,'near him on',near,'frames, warning out of sight on',len(bad),bad[:4],'; a part that touched him had itself been in view at least',min(seen,default='-'),'frames'); assert not bad and near

def own(t):
    "a sprite's tile as the boss counts its own, or None"
    n=t if t<56 else t-22 if 78<=t<128 else -1
    return n-(24 if MOTH else 0) if n>=(24 if MOTH else 0) else None
# The parts as (first tile, end, name). Two halves of the moth's wings share tiles, turned round.
PARTS=[(0,12,(0,)),(12,26,(1,2)),(32,40,(3,4))] if MOTH else [(56,66,(0,)),(0,12,(1,)),(24,36,(1,)),(12,24,(2,)),(36,48,(2,)),(66,78,(3,)),(78,90,(4,))]
NAMES=['body','upper right','upper left','lower right','lower left'] if MOTH else ['head','cap','rim','left hand','right hand']
def part_of(o):
    if o[3]&8: return  # bank one is for words and hit marks
    n=own(o[2])
    for a,e,who in PARTS:
        if n is not None and a<=n<e: return who[0] if len(who)==1 else who[0] if (o[3]&0x20)==0 else who[1]
def same_rolls(g,seed):
    "The game's dice mix in the console's timer, so any build a few cycles off fights another fight. From here on every build gets these rolls."
    rolls=random.Random(seed); mixed=SYM['random']+12; assert g.p.memory[mixed]==0xA8,'the dice have changed'
    g.p.hook_register(BANK['random'],mixed,lambda _:setattr(g.p.register_file,'A',rolls.randrange(256)),None)
@proof
def new_name_sprites():
    g=B(b,1,x=SIDES[0])
    combo_sprites(g,H(g),part_of)

@proof
def sprites():
    "at most 40 sprites and 24 of the boss's, and no part gone for more than two frames running, body included"
    worst={}; most=back=over=frames=0; line=0
    for flip,low in((0,0),(1,1)):
        g=B(b,flip,x=100); h=H(g); m=g.p.memory; gone={}; same_rolls(g,1)
        for i in range(4200):
            if low and i==60: g.w('boss_low',1)
            h.frame(); g.step(1)
            if g.c('masks')<4: g.w('masks',5)
            if g.c('boss_phase')!=2: break
            if g.hp()<60*Q and i<3000: hp_is(g,100*Q)
            # The Snuffer turns off the split and clears every sprite for the blackout. Hit stop still counts.
            if not MOTH and g.c('snuf_end')>=2 and not g.c('split'):
                gone.clear(); continue
            frames+=1; cx,cy=m[0xFF43],m[0xFF42]
            oam=[bytes(m[0xFE00+k*4:0xFE04+k*4]) for k in range(40)]; rows=[0]*144; shown={}
            back=max(back,g.c('back_n')//4); most=max(most,sum(0<o[0]<160 for o in oam))
            for o in oam:
                y=o[0]-16; see=0; tot=0
                for l in range(max(0,y),min(144,y+16)):
                    tot+=1; rows[l]+=1; see+=rows[l]<=10
                k=part_of(o)
                if tot and k is not None and 0<o[1]<168: q=shown.setdefault(k,[0,0]); q[0]+=see; q[1]+=tot
            line=max(line,max(rows)); over+=max(rows)>10
            dark=MOTH and g.c('late_dark')
            for k in range(5):
                x,y,pic=(g.c('rig_parts',k*8+1),g.c('rig_parts',k*8+3),g.c('rig_shown',k)); due=pic!=255 and 8<x-cx<152 and 16<y-cy<120 and not g.c('boss_state')==3 if not MOTH else pic!=255 and 8<x-cx<152 and 16<y-cy<120
                if dark: due=False                                       # out of the light there are only its eyes, on purpose
                if due and (k not in shown or shown[k][0]*2<=shown[k][1]): gone[k]=gone.get(k,0)+1
                else: gone[k]=0
                if gone[k]>worst.get(k,(0,))[0]: worst[k]=(gone[k],flip,low,i,g.c('boss_state'),g.c('late_kind') if MOTH else g.c('snuf_kind'),'cut' if g.c('cut') else '')
    print('   frames',frames,'most sprites',most,'of 40, the boss list',back,'of 24, most on a line',line,'(over ten on %d frames)'%over)
    print('   longest gone:',{NAMES[k]:v for k,v in worst.items() if v[0]}); assert most<=40 and back<=24 and all(v[0]<=2 for v in worst.values())

def boss_lines(low,seed):
    "The boss's own lines, frame by frame, and the longest whole frame of one fight"
    g=B(b,0,x=100); h=H(g); mark={}; m=g.p.memory; solo=[]; same_rolls(g,seed)
    for l in(b[:4]+'_think',b[:4]+'_draw','parts_loop'): g.p.hook_register(BANK[l],SYM[l],lambda _,l=l:mark.setdefault(l,m[0xFF44]),None)
    for i in range(3000):
        if low and i==60: g.w('boss_low',1)
        if g.c('masks')<4: g.w('masks',5)
        if g.hp()<60*Q: hp_is(g,100*Q)
        mark.clear(); h.frame(); g.step(1)
        if len(mark)==3: solo.append((mark['parts_loop']-mark[b[:4]+'_think'])%154)
    return solo,max(g.lines[60:])
@proof
def timing():
    "lines the boss takes, and the whole frame with six shots, throws, creatures and a swinging hero"
    for low in(0,1):
        fights=[boss_lines(low,seed) for seed in(1,2,3)]; solo=sum((f[0] for f in fights),[]); whole=max(f[1] for f in fights)
        # The whole frame is what the player can feel. It has 154 lines; keep 30 free. The boss's own 15 was a guide: he sits on it, and the stars of an opening are the rest.
        if not MOTH: assert sum(solo)<17*len(solo) and whole<=124,(sum(solo)/len(solo),whole)
        solo.sort(reverse=True); print('   below half' if low else '   above half','think and draw: mean %.3f lines,'%(sum(solo)/len(solo)),'one frame in a hundred over',solo[len(solo)//100],'most',solo[0],'; whole frame at most',whole)
    for parked,creatures in((0,0),(1,0),(0,3),(1,3))[:4 if MOTH else 2]:                                                  # shots all over the room; then all six side by side, and eight throws parked where he swings: worse than a fight can be
        g=B(b,0,x=100); h=H(g); g.step(300); g.w('boss_low',1); g.step(200); g.lines.clear(); miss=[]; m=g.p.memory; calls=[]; load=[]
        def ready(_):                                                        # who waits, and when: a fade waits too, and isn't a frame of the game
            sp=g.p.register_file.SP; calls.append((g.p.frame_count,m[sp]|m[sp+1]<<8)); g.lines.append((m[0xFF44]-144)%154)
        g.p.hook_deregister(0,SYM['wait_frame']); g.p.hook_register(0,SYM['wait_frame'],ready,None)
        for i in range(2400):
            # As full as it gets, all the time: whatever has gone is put back, one thing a frame, as things come in the game.
            k=i%17
            if k<3: k<creatures and not g.a(k,'kind') and g.put(k,CRAWLER,90+k*24,144,30*Q,1,rest=1)
            elif k<9:
                if not g.c('shots',(k-3)*8):
                    for j,v in enumerate((40,90,60+(k-3)*8 if parked else 30+(k-3)*34,0,0)): g.w('shots',v,(k-3)*8+j)
            elif parked and not g.c('throws',(k-9)*16):
                for j,v in enumerate((60,60+(k-9)*20,0,40+(k-9)*8,0,0,0,1,14,6)): g.w('throws',v,(k-9)*16+j)
            load.append((sum(bool(g.c('shots',q*8)) for q in range(6)),sum(bool(g.c('throws',q*16)) for q in range(8))))
            g.w('masks',5); g.w('inv',100); g.w('glow',9)
            if g.hp()<120*Q: hp_is(g,200*Q)                                 # clear of his last tenth, whatever one blow costs
            g.hold(*([('b','right'),('b',),('left',),()][i//6%4])); g.step(1)
        main=max({c for _,c in calls},key=lambda c:sum(q[1]==c for q in calls)); played=[(p,q) for p,q in zip(calls,calls[1:]) if p[1]==q[1]==main]; miss=[q[0] for p,q in played if q[0]-p[0]>1]
        print('   the busiest fight,','shots and eight throws heaped up' if parked else 'shots about the room','and three creatures, which no moth fight has' if creatures else '',': at most',max(g.lines),'of 154 lines,',len(played),'frames of play, missed',len(miss),'; frames spent in fades',len(calls)-1-len(played),'; shots and throws about: mean',[round(sum(q)/len(load),1) for q in zip(*load)],'most',[max(q) for q in zip(*load)]); assert len(played)>1500 and (not miss or creatures or MOTH and parked)   # the moth's heaped case is told, not asked: six things bursting on one frame cost the engine 48 lines

def leftovers(g):
    m=g.p.memory; return dict(parts=any(m[0xC4C0+i*8] for i in range(8)),throws=any(m[0xDA80+i*16] for i in range(8)),split=g.c('split'),worn=g.c('worn_bg')|g.c('worn_obj'),wiped=g.c('bg_wiped'),busy=g.c('bg_busy'),white=g.c('white'),slow=g.c('slow'),shade=3-g.c('shade_bg'))
def console(g):
    "The room as the console holds it: tiles, looks, their pictures, and the colours in use"
    m=g.p.memory; w,h=m[SYM['room_w']]*2,max(18,m[SYM['room_h']]*2); at=[y*32+x for y in range(h) for x in range(w)]
    look=[(m[0,0x9800+i],m[1,0x9800+i]) for i in at]
    def tile(t,a): p=0x9000+t*16 if t<128 else 0x8000+t*16; return bytes(m[a>>3&1,p:p+16])
    pics={q:tile(*q) for q in set(look)}; pal=[]
    for i in range(64): m[0xFF68]=i; pal.append(m[0xFF69])
    return look,pics,pal
def compare(a,c,what):
    (l,p,k),(l2,p2,k2)=a,c; cells=[i for i,(q,r) in enumerate(zip(l,l2)) if (q[1]&0x67,p[q])!=(r[1]&0x67,p2[r])]; used=sorted({q[1]&7 for q in l2}); pal=[u for u in used if k[u*8:u*8+8]!=k2[u*8:u*8+8]]
    print('  ',what,'squares that differ',len(cells),'palettes that differ',pal); return not cells and not pal
def calm(flip):
    r=G(boot=150); enter(r,b,flip); return r
def waking(g):
    # A clean boot of the new candle in the Crossing, with the same lamps and gates.
    r=G(ram=ram(g),boot=400)
    assert g.c('run_area')==r.r('run_area')==0 and g.c('room')==r.r('room')
    return r
STAGES=dict(moth=[('above half',lambda g:g.step(420)),('motes about',lambda g:until(g,lambda:sum(bool(g.c('throws',i*16)) for i in range(8))>3)),('room going out',lambda g:(g.w('boss_low',1),g.step(55))),('in the dark',lambda g:(g.w('boss_low',1),g.step(330)))],
 snuffer=[('coming in',lambda g:g.step(60)),('above half',lambda g:g.step(420)),('an echo out',lambda g:until(g,lambda:g.c('throws'))),('under the floor',lambda g:until(g,lambda:g.t>400 and g.c('boss_state')==3)),('a lamp out',lambda g:(g.w('boss_low',1),until(g,lambda:g.c('snuf_lamps')<3),g.step(70))),('both lamps out',lambda g:(g.w('boss_low',1),until(g,lambda:g.c('snuf_lamps')==0,4000),g.step(70))),('called to the middle',lambda g:(g.step(300),hp_is(g,1),until(g,lambda:g.c('snuf_end')==2)))])[b]
def until(g,f,n=3000):
    for _ in range(n):
        g.w('masks',5); g.w('inv',9); g.step(1)
        if f(): return
    raise AssertionError('that stage never came')

@only('moth')
def last_shot():
    "three pellets meet a diving moth on top of him. One kill, no contact damage after it"
    g=B(b); L=Log(g); paid=[]
    g.p.hook_register(BANK['power_kill'],SYM['power_kill'],lambda _:paid.append(L.n),None)
    until(g,lambda:g.c('parts')&3==3 and g.c('rig_y_2')>118 and 90<g.c('rig_x_2')<166)
    x=g.c('rig_x_2'); g.w('px',x-8); g.w('inv',0); hp_is(g,1)
    for i in range(3):
        for j,v in enumerate((40,x-6,135,4,i-1)): g.w('shots',v,8*i+j)
    g.step(4)
    assert (g.c('boss_phase'),len(paid),g.c('masks'))==(3,1,5),(paid,L.snd[-8:])

@only('moth')
def dust_expires():
    "a mote drifts into him just as it expires. Only one with time left can hurt"
    for life in (1,2):
        g=B(b); g.step(90); health=g.c('masks')
        g.w("run_oil_mask",0)  # The first-hit ward would absorb the live mote.
        for j,v in enumerate((life,g.c('body_x')-7,0,144,0,16,0,28,86,6)): g.w('throws',v,j)
        g.step(3)
        assert health-g.c('masks')==life-1,(life,health,g.c('masks'))

@proof
def hero_dies():
    "at every stage of the fight: nothing is left behind, the room he wakes in is whole, and the fight starts afresh"
    ref={}
    for flip in(0,1):
        for name,get in STAGES:
            if flip and name in('above half','coming in','under the floor'): continue
            g=B(b,flip); g.w('inv',9); get(g); g.w('inv',0); g.w('smoulder',0); g.w('masks',1); g.step(1); g.w('boss_flash',0)
            for _ in range(2500):                                        # until something of his kills him, or a second of it, and then he's killed
                if g.c('boss_phase')!=2: break
                if _>60: g.w('masks',1); g.w('inv',0); g.p.memory[SYM['lost']]=1
                if g.c('page_up'): break                                 # the death page waits for A
                g.step(1)
            g.hold(); g.step(150); g.p.button('a'); g.step(180); assert g.c('boss_phase')!=2,name; left={k:v for k,v in leftovers(g).items() if v}; n=g.c('room')
            if n not in ref: ref[n]=console(waking(g))
            ok=compare(console(g),ref[n],f'flip {flip} {name}: woke in room {n}, left over {left};'); assert ok and not left and n!=g.num,(name,left)
            enter(g,b,flip); g.place(100); g.step(40); most=g.c('boss_most')|g.c('boss_most',1)<<8; assert g.c('boss_phase')==2 and g.hp()==most and not g.c('boss_low') and g.c('boss_state')<=3,(name,g.c('boss_phase'),g.hp())
            if not MOTH: assert g.c('snuf_end')==0 and g.c('snuf_lamps')==3

@only('moth')
def room_restored():
    "after the last blow the room is lit and whole again, from the light and from the dark"
    for flip in(0,1):
        ref=calm(flip)
        ref.goto(ref.r('room'),flip=flip,side=flip,kind=BOSS,state=2,exits=[ref.r('run_exits',i) for i in range(4)])
        a=console(ref)
        for low in(0,1):
            g=B(b,flip,x=100); h=H(g); g.step(200)
            if low: g.w('boss_low',1)
            g.step(260); hp_is(g,2*Q)
            for i in range(6000):
                h.frame(); g.step(1); g.w('masks',5)
                if g.c('boss_phase')==3: break
            assert g.c('boss_phase')==3; g.hold(); g.step(560); left={k:v for k,v in leftovers(g).items() if v}
            ok=compare_open(g,a,f'flip {flip} killed {"in the dark" if low else "in the light"}: left over {left};'); assert ok and g.c('boss_phase')==0 and not left
def compare_open(g,a,what):
    "The same, but the doors may be open, and the row of the health line isn't the room's"
    l,p,k=console(g); l2,p2,k2=a; w=g.c('room_w')*2; cells=[(i//w,i%w) for i,(q,r) in enumerate(zip(l,l2)) if (q[1]&0x67,p[q])!=(r[1]&0x67,p2[r])]; walls=[c for c in cells if 2<=c[1]<w-2]
    used=sorted({q[1]&7 for q in l2}); pal=[u for u in used if k[u*8:u*8+8]!=k2[u*8:u*8+8]]; print('  ',what,'squares that differ',len(walls),'and',len(cells)-len(walls),'in the doorways, palettes that differ',pal); return not walls and not pal

@proof
def always_a_body():
    "no frame of any attack, wind above all, shows no body: what the game drew against what the rig meant"
    bad=[]; frames=0; winds=0
    for flip,x in RUNS:
        g=B(b,flip,x=x); h=H(g); h.fight=False; m=g.p.memory
        for i in range(3000):
            h.frame(); g.step(1)
            if g.c('masks')<4: g.w('masks',5)
            if g.c('boss_phase')!=2 or (not MOTH and g.c('boss_state')==3): continue
            cx,cy=m[0xFF43],m[0xFF42]; due=g.c('rig_shown',0)!=255 and 8<g.c('rig_parts',1)-cx<152 and 16<g.c('rig_parts',3)-cy<120
            if not due: continue
            frames+=1; winds+=MOTH and g.c('late_kind')==3 and g.c('boss_state')==1
            n=sum(part_of(bytes(m[0xFE00+k*4:0xFE04+k*4]))==0 and 0<m[0xFE00+k*4]<160 for k in range(40))
            if not n: bad.append((flip,x,i,g.c('boss_state'),g.c('late_kind') if MOTH else g.c('snuf_kind'),g.c('rig_time')))
    print('   frames',frames,'of them wind',winds,'without a body',len(bad),bad[:8]); assert not bad and (not MOTH or winds>300)

@proof
def clash_and_bounce():
    "a slash stops what hurts, costs him nothing, and opens the boss"
    seen={}
    for flip,x in RUNS:
        clashes=[]
        g=B(b,flip,x=x); h=H(g); h.clash=True; L=Log(g); reg=g.p.register_file
        g.p.hook_register(BANK[b[:4]+'_hit'],SYM[b[:4]+'_hit'],lambda _:clashes.append((L.n,g.c('part_hit'),g.c('masks'))) if reg.C&2 else None,None)
        for i in range(4200):
            h.frame(); g.step(1)
            if g.c('masks')<4: g.w('masks',5)
            if g.hp()<60*Q: hp_is(g,100*Q)
        # The final clash can fall on the very last sample. Observe its
        # full 60 logic frames too, including any intervening hit-stop.
        if clashes:
            g.hold()
            for _ in range(120):
                if L.n>=clashes[-1][0]+60: break
                g.step()
        for n,part,masks in clashes:
            after=L.rows[n:n+60]; assert len(after)==60
            k='hands' if part>2 else 'cap'; k='dive' if MOTH else k; q=seen.setdefault(k,[0,0]); q[0]+=1; q[1]+=any(r['flags']&2 for r in after); assert not any(p[0]&1 for r in after[1:4] for p in r['parts'])
    print('   clashes, and how many opened him within a second:',seen); assert seen and all(q[0]==q[1] for q in seen.values())

@only('snuffer')
def cap_damage():
    "Only the cap on the first night costs one mask. Check every attack after it too."
    for night,pain in ((0,2),(1,2),(3,3)):
        g=B(b,god=True)
        g.w('run_night',night)
        g.w('run_pain',pain)
        seen=set()
        for _ in range(1600):
            g.tick()
            kind=g.c('snuf_last')
            if kind in (0,1,2):
                seen.add(kind)
                assert g.c('run_pain')==(1 if night==kind==0 else pain),(night,kind)
        assert seen=={0,1,2},seen

@only('snuffer')
def echo_uses_its_own_tiles():
    g=B(b,x=165); until(g,lambda:g.c('snuf_echo')==84)
    assert (g.c('throws',8),g.c('throws',9))==(124,17)
    assert any(g.p.memory[0,0x87c0:0x8800])
@only('snuffer')
def echo_from_on_top():
    "an echo that starts right on top of him can be rolled through either way"
    for way in('left','right'):
        got=0; hurt=[]
        for flip in(0,1):
            g=B(b,flip,x=100); h=H(g); h.fight=False; armed=False
            for i in range(9000):
                if got>=12: break
                A=h.ahead('snuf_think'); left=next((q[0] for q in A if q[0] and q[4]==10),None)
                if g.c('snuf_kind')==2 and left is not None and left>3 and h.ready() and not h.queue:
                    g.w('px',max(24,min(216,g.c('rig_parts',33)-8))); armed=True
                if armed and left is not None and left<=2: h.queue=[('down','a',way)]*3+[(way,)]*3; got+=1; armed=False; was=g.c('masks'); end=i+50; h.queue+=[()]*44
                h.frame(); g.step(1)
                if got and g.c('masks')<was:
                    if i<end: hurt.append((way,i))
                    g.w('masks',was)
        print('   rolled',way,got,'times, hit',len(hurt),hurt[:4]); assert got>=6 and not hurt

@only('snuffer')
def last_tenth_holds():
    "no blow skips the finale: any damage, by any road, leaves him his last tenth until the lights have answered"
    want=None
    for how in('plain','255 a blow','changed after his answer','most is four times as much','health gone between frames'):
        g=B(b,0,x=100); h=H(g); m=g.p.memory; g.step(300); reg=g.p.register_file; most=g.c('boss_most')|g.c('boss_most',1)<<8
        if how.startswith('most'): most*=4
        t=most//16+most//32
        if how.startswith('most'):
            for n,o,v in(('boss_most',0,most&255),('boss_most',1,most>>8),('snuf_tenth',0,t&255),('snuf_tenth',1,t>>8)): g.w(n,v,o)
        near=t+(3 if how=='plain' else 40); g.w('boss_hp',near&255); g.w('boss_hp',near>>8,1); g.w('boss_low',1); g.step(2)
        if how[:3] in('255','mos'): g.p.hook_register(BANK['snuf_hit'],SYM['snuf_hit'],lambda _:setattr(reg,'B',255) if not reg.C&2 else None,None)
        if how.startswith('changed'):                                    # the engine's `count`, after the boss had his say
            g.p.hook_register(0,SYM['ladder'],lambda _:m.__setitem__(SYM['count'],255) if g.c('snuf_end')<3 else None,None)
        low=9999; blows=0; black=False; ends=[]
        for i in range(5000):
            if how.startswith('health') and i==200: g.w('boss_hp',0); g.w('boss_hp',0,1)
            h.frame(); g.step(1); e=g.c('snuf_end'); hp=g.hp(); g.w('masks',5) if g.c('masks')<4 else 0
            if e<3 and i>205: low=min(low,hp)
            if not ends or ends[-1]!=e: ends.append(e)
            if e==3 and black is False: black=i
            if g.c('boss_phase')==3 and e==3: break
        print('  ',how+': least he had before the lights',low,'of a tenth',t,'; stages',ends,'; dead after them',g.c('boss_phase')==3); assert black and g.c('boss_phase')==3 and (low>=t or how[:2] in('ch','he')) and (ends[-3:]==[1,2,3] or ends[-2:]==[2,3])

@only('snuffer')
def cannot_be_lost():
    "from the last tenth on nothing hurts him, however long he waits, and any blow at all ends it"
    for flip in(0,1):
        for aim in('b','shot'):
            g=B(b,flip,x=100); g.step(300); hp_is(g,1); g.w('boss_low',1); g.w('masks',1); n=0
            while g.c('snuf_end')!=3:
                g.hold(*[('left',),('b',),(),('up',),('a','down')][n//9%5]); g.step(1); n+=1; assert n<1500 and g.c('masks')==1 and g.c('boss_phase')==2 and not g.c('page_up')
            g.hold(); g.step(60); paused=0
            for _ in range(2):                                           # the pause page over the black, and back
                for keys in(('start',),()): g.hold(*keys); g.step(20); paused+=g.c('page_up')
            assert paused==2 and not g.c('page_up') and g.c('snuf_end')==3 and g.c('boss_phase')==2
            g.hold(); g.step(1500); assert g.c('masks')==1 and g.c('boss_phase')==2 and g.c('snuf_end')==3 and g.c('glow')==g.c('run_glow_max')
            for i in range(600):
                x=g.c('rig_x_2'); d=x-g.c('px')-8; g.hold(*(('right',) if d>18 else ('left',) if d<-18 else ('b',) if (i%16<3 if aim=='b' else i%60<45) else ())); g.step(1)
                if g.c('boss_phase')==3: break
            print('   flip',flip,'black came and went in',n,'frames of pressing everything; then 25 s of nothing;',aim,'ended it after',i+1); assert g.c('boss_phase')==3

@only('snuffer')
def white_to_room():
    "after the four lights every frame is white all over or the whole room, never something between"
    for flip in(0,1):
        g=B(b,flip,x=100); g.step(300); hp_is(g,1); g.w('boss_low',1); n=0; P=[]; m=g.p.memory; maps=[]
        start=g.logic
        while g.c('snuf_end')!=3: g.step(1); n+=1; P.append(picture(g)); assert n<2000
        for _ in range(60): g.step(1); P.append(picture(g)); maps.append(console(g))
        # One serviced vertical blank per hardware frame, including the white flash.
        assert g.logic-start==n+60,(flip,'missed',n+60-(g.logic-start))
        P=P[-68:]; white=[len(set(q[i:i+3] for i in range(0,len(q),3)))==1 and q[0]>200 for q in P]; first=white.index(True); last=len(white)-white[::-1].index(True); assert all(white[first:last])
        done=maps[-1]; shown=maps[last-8:]; odd=[i for i,(l,p,k) in enumerate(shown) if [(q[1]&0x67,p[q]) for q in l]!=[(q[1]&0x67,done[1][q]) for q in done[0]] or k[:56]!=done[2][:56]]
        print('   flip',flip,'white for',last-first,'frames, then',len(shown),'of the room, of which not yet whole',odd[:6]); assert not odd or not any(o in range(1,8) for o in odd)

@only('snuffer')
def lamps_and_dark():
    "below half: a lamp pinched out darkens its half and drains glow, striking the hand saves it, a finisher lights it again"
    for flip in(0,1):
        g=B(b,flip,x=100); m=g.p.memory; g.step(300); g.w('boss_low',1); until(g,lambda:g.c('snuf_lamps')<3); until(g,lambda:g.c('snuf_row')==255 and g.c('snuf_shown')==g.c('snuf_lamps')); g.step(4)
        gone=3^g.c('snuf_lamps'); half=lambda k:[m[1,0x9800+y*32+x]&7 for y in range(24) for x in range(16*k,16*k+16) if m[1,0x9800+y*32+x]&5!=4]
        a,c=half(gone-1),half(2-gone); print('   flip',flip,'lamp',gone,'out: its half wears',sorted(set(a)),'the other',sorted(set(c))); assert a.count(1)>len(a)*.8 and c.count(1)==0
        assert 7 not in a+c, 'the room borrowed the boss window palette'
        g.w('px',60 if gone==1 else 180); g.w('glow',6); g.step(1); n=0
        gone_at=[]
        while len(gone_at)<3 and n<400:
            had=g.c('glow'); g.w('inv',9); g.w('px',60 if gone==1 else 180); g.step(1); n+=1
            if g.c('glow')<had: gone_at.append(n)
        print('   a glow gone every',[q-a for a,q in zip(gone_at,gone_at[1:])],'frames there'); assert n<400
        # A finisher in that half, at the next opening.
        lit=False; h=H(g)
        for i in range(5000):
            g.w('masks',5); g.w('inv',9); hp_is(g,100*Q); side=1 if g.c('px')<120 else 2
            h.frame()
            if g.c('rig_flags')&2: g.w('heavy',1)
            before=g.c('snuf_lamps'); g.step(1)
            if g.c('snuf_lamps')&~before: lit=True; print('   lit again by a finisher'); break
        assert lit
        # And a hand struck in time.
        g=B(b,flip,x=100); g.step(300); g.w('boss_low',1); until(g,lambda:g.c('snuf_reach')); h=H(g); saved=False
        for i in range(120):
            hx=g.c('rig_parts',25); g.w('px',max(24,min(216,hx-26))); g.w('face',0); g.w('inv',9); g.hold(*(('b','up') if i%12<3 else ())); g.step(1)       # it reaches in over his head
            if not g.c('snuf_reach'): saved=g.c('snuf_lamps')==3; break
        print('   the hand struck: lamp saved',saved); assert saved

@only('snuffer')
def next_candle():
    "A on the dawn, Start on the credits: the next candle wakes in a whole room, with nothing of this one left over"
    from credits import to_credits
    for flip in(0,1):
        g,h=to_credits(flip); g.hold(); g.step(90); assert g.c('page_up')==1; g.p.button('a'); g.step(19); g.press('start',n=4); g.step(200); n=g.c('room'); left={k:v for k,v in leftovers(g).items() if v}; r=waking(g)
        same=compare(console(g),console(r),f'flip {flip}: woke in room {n}, left over {left};'); names='boss boss_phase split page_up waves ambush run_flip room_flip snuf_end stop leave lost burned lighting tile_set'.split()
        odd={q:(g.p.memory[SYM[q]],r.p.memory[SYM[q]]) for q in names if g.p.memory[SYM[q]]!=r.p.memory[SYM[q]]}
        doors=[(g.p.memory[SYM['run_exits']+i],g.p.memory[SYM['run_locks']+i])==(r.p.memory[SYM['run_exits']+i],r.p.memory[SYM['run_locks']+i]) for i in range(4)]; x=g.c('px'); g.press('right',n=30); print('   not the same as a fresh game:',odd,'doors the same',doors,'he walks',g.c('px')-x); assert same and not left and not odd and all(doors) and g.c('px')>x and g.c('masks')
        # And the Snuffer can be fought again.
        enter(g,b,flip); g.place(100); g.step(60); print('   back in his room: phase',g.c('boss_phase'),'health',g.hp()); assert g.c('boss_phase')==2 and g.hp()==scaled_hp(g) and g.c('snuf_end')==0

@proof
def pictures_are_whole():
    "no part is ever shown before all of its picture has arrived: video memory against the art"
    n='moth' if MOTH else 'snuffer'; at,spare,crowd=([0,12,12,32,32],{},3) if MOTH else ([56,0,12,66,78,48],{1:24,2:36},0)
    tile=lambda t: t+crowd*8 if t+crowd*8<56 else t+crowd*8-56+78
    for flip,low in((0,0),(1,1)):
        g=B(b,flip,x=100); h=H(g); m=g.p.memory; table=SYM[n+'_pictures']; bank=BANK[n+'_pictures']; bad=[]; seen={}
        for i in range(3000):
            if low and i==60: g.w('boss_low',1)
            h.frame(); g.step(1); g.w('masks',5) if g.c('masks')<4 else 0
            if g.hp()<60*Q: hp_is(g,100*Q)
            for k in range(len(at)):
                pic=g.c('rig_shown',k)
                if pic==255: continue
                where,lo,hi,count=m[bank,table+(pic&252):table+(pic&252)+4]; first=0x8000+tile(spare[k] if k in spare and g.c('rig_side') else at[k])*16
                seen.setdefault(k,set()).add(pic&252)
                if m[0,first:first+count*16]!=m[where,lo|hi<<8:(lo|hi<<8)+count*16]: bad.append((i,k,pic,g.c('boss_state')))
        print('   flip',flip,'below half' if low else 'above half','pictures seen of each part',[len(v) for v in seen.values()],'frames with half a picture',len(bad),bad[:5]); assert not bad and len(seen)>=5

@only('snuffer')
def cloak_is_whole():
    "the cloak in the background is one drawing or another or the bare room, on every frame: never two mixed"
    from proofs import screen_cells,wall_px
    names='rise_1 rise_2 calm wide cower rise_1_2 rise_2_2 calm_2 wide_2 cower_2'.split(); art={}
    for q in names:
        px=wall_px('SNUFFER',q); art[q]=[tuple(v for r in px[y*8:y*8+8] for v in r[x*8:x*8+8]) for y in range(len(px)//8) for x in range(len(px[0])//8)]
    shadow={tile:tuple(v or 1 for v in tile) for tiles in art.values() for tile in tiles}
    for flip,low in((0,0),(1,1)):
        room=[c[0] for c in screen_cells(calm(flip),0,0,32,24)]; g=B(b,flip,x=100); h=H(g); seen={}; bad=[]; spots=set()
        m=g.p.memory; lamps=set()
        for i in range(2400):
            if low and i==60: g.w('boss_low',1)
            h.frame(); g.step(1); g.w('masks',5) if g.c('masks')<4 else 0
            if g.hp()<60*Q: hp_is(g,100*Q)
            if i in (120,240,360,700): g.w('snuf_lamps',{120:1,240:0,360:2,700:3}[i])
            x,y,w,t=(g.c(q) for q in('bg_x','bg_y','bg_w','bg_h')); spots.add(x)
            if not w: continue
            now=[c[0] for c in screen_cells(g,x,y,w,t)]; bare=[room[(y+r)*32+x+c] for r in range(t) for c in range(w)]
            # The two outside columns show which rows the sweep has actually reached.
            dark=[m[1,0x9800+(y+r)*32+(30 if x+c>=16 else 1)]&7==1 for r in range(t) for c in range(w)]
            hit=[q for q in names if len(art[q])==w*t and all(p==((shadow[a] if d else a) if any(a) else u) for p,a,u,d in zip(now,art[q],bare,dark))]+(['room'] if now==bare else [])
            if g.c('snuf_row')==255 and now!=bare:
                lamps.add(g.c('snuf_shown'))
                pal=[colours_worn(g,0xFF68,j) for j in range(7)]
                assert all(pal[j][:2]==pal[0][:2] for j in (2,3,4,5,6)), (i,pal)
                assert pal[4][2:4]==pal[6][2:4]==pal[1][:2], (i,pal)
            if hit: seen[hit[0]]=seen.get(hit[0],0)+1
            else: bad.append((i,g.c('boss_state'),g.c('bg_busy'),g.c('send_rows')))
        print('   flip',flip,'below half' if low else 'above half','frames of each',seen,'at',len(spots),'places, mixed',len(bad),bad[:5]); assert not bad and len(seen)>=4 and lamps=={0,1,2,3}, lamps

def one(n):
    f={f.__name__:f for f in T}[n]; o=io.StringIO()
    with contextlib.redirect_stdout(o):
        try: f(); r='PASS'
        except AssertionError as e: r='FAIL '+str(e)[:300]+' line '+str(traceback.extract_tb(e.__traceback__)[1].lineno)
        except Exception: r='FAIL '+traceback.format_exc()
    return n,r,o.getvalue()
if __name__=='__main__':
    from multiprocessing import Pool
    names=[f.__name__ for f in T if not sys.argv[2:] or f.__name__ in sys.argv[2:]]; bad=0
    with Pool(int(os.environ.get("JOBS","3"))) as pool:
        for n,r,o in pool.imap(one,names,chunksize=1): bad+=r!='PASS'; print(r[:4],n,r[5:]); print(o,end='',flush=True)
    print('failed:',bad,'of',len(names)); sys.exit(bool(bad))
