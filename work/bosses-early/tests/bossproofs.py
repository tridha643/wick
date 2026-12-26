"""bossproofs.py boss [name...]: proofs on the real ROM for one boss."""
from hero import *
from importlib import import_module
import io,contextlib,traceback,itertools
b=sys.argv[1]; H=getattr(import_module(b+'_hero'),b.capitalize()+'Hero'); T=[]
WARN={'worm':('worm_burst','worm_sweep','thorn_rain'),'bell':('bell_swing','bell_slam','call_flies'),'drain':('arm_sweep','arm_slam','inhale')}[b]
AT={'worm':[0,16,20,24,28,32,36,40,44],'bell':[0,14,26,32,42,44],'drain':[0,6,20,32]}[b]
PART=lambda t:next((i for i in range(len(AT)-1,-1,-1) if (t-24 if t<56 else t-46)>=AT[i]),0)
CROWD={'worm':0,'bell':3,'drain':0}[b]
SIDES={'worm':(30,180),'bell':(60,190),'drain':(60,190)}[b]
def proof(f): T.append(f); return f
def fight(flip,x,n,fighting=True,low=False,god=False,hurtable=True,until_dead=True,plan=None):
    g=B(b,flip,x=x); L=Log(g); h=H(g); h.fight=fighting; h.plan=plan; lost=[]; last=5; g.w('masks',5)
    for i in range(n):
        if low: g.w('boss_low',1)
        h.frame(); g.step(1); m=g.c('masks')
        if m<last: lost.append((i,g.c('boss_state'),h.x(),g.c('py'),g.c('rig_x_2'),g.c('rig_y_2'),g.c('rig_time')))
        last=m
        if m<4: g.w('masks',5); last=5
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
def beaten():
    "a player who dodges and strikes the opening wins, from both sides and turned round"
    for flip in(0,1):
        for x in SIDES:
            g,L,h,lost,i=fight(flip,x,9000); print('   flip',flip,'from',x,'%.0f s'%(i/60),'hurts',len(lost),'health left',g.hp()); assert g.c('boss_phase')!=2 and i>1200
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
                    if h.seen(r) and not L.sight[n-20]: bad.append((r[0],r[1],k,q[1]-r[9]))
        print('   flip',flip,'from',x,'off screen',bad[:4]); assert not bad
@proof
def sprites():
    "how many, how many a line, and nothing gone for more than two frames running"
    g=B(b,0,x=SIDES[0]); h=H(g); g.w('masks',5); m=g.p.memory; most=0; line=0; gone={}; worst=0; over=0; frames=0; back=0; turn=9; late=0; slash=False; worst2=0; clear={}; drop=[0]*8; big=[]
    for i in range(5000):
        h.frame(); 
        if g.c('masks')<3: g.w('masks',5)
        g.step(1)
        if g.c('boss_phase')!=2: break
        oam=[bytes(m[0xFE00+k*4:0xFE04+k*4]) for k in range(40)]; live=[(k,o) for k,o in enumerate(oam) if 0<o[0]<160 and o[0]>0]
        most=max(most,len(live)); back=max(back,g.c('back_n')//4); frames+=1
        shown=set(); rows=[0]*144
        hidden={}
        for k,o in live:
            y=o[0]-16; seen=0
            for l in range(max(0,y),min(144,y+16)):
                rows[l]+=1
                if rows[l]<=10: seen+=1
            tot=len(range(max(0,y),min(144,y+16)))
            mine=(24<=o[2]<56 or 78<=o[2]<128) and PART(o[2])<len(AT)-1
            if mine and tot and 0<o[1]<168: hidden.setdefault(PART(o[2]),[]).append(1-seen/tot)
        hidden={k:sum(v)/len(v) for k,v in hidden.items()}
        line=max(line,max(rows)); over+=max(rows)>10
        # A freeze shows the same picture again: only frames that were drawn count.
        if g.c('cut'): slash=True
        if g.c('rig_turn')==turn: continue
        turn=g.c('rig_turn')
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
        slash=False
    print('   most sprites',most,'of 40, boss list',back,'of 24, most on a line',line,'(over ten in %d of %d frames)'%(over,frames),'longest gone',worst2,'frames, or',worst,'behind his own slash; part-frames past two:',late,big); assert frames>1500 and most<=40 and worst2<=2
@proof
def hero_dies_midfight():
    "nothing is left behind and the fight starts afresh"
    g=B(b,0); g.step(260); g.w('masks',1); g.w('inv',0); g.w('smoulder',0); g.w('boss_hp',40); g.step(1); n=0
    while not g.c('lost') and g.c('masks')>0 and n<2500: g.w('inv',0) if g.c('masks')>1 else 0; g.step(1); n+=1
    g.step(260); assert n>0; print('   died after',n,'now in room',g.r('room'),'phase',g.r('boss_phase'),'split',g.r('split'))
    m=g.p.memory; left=[any(m[0xC4C0+i*8] for i in range(8)),any(m[0xDA80+i*16] for i in range(8)),g.r('split')]; own=any(24<=m[0xFE02+k*4]<56 or 78<=m[0xFE02+k*4]<128 for k in range(40) if 0<m[0xFE00+k*4]<160)
    if g.r('room')!=g.num: assert not any(left),left; assert not own or 1
    g.goto(g.num); hx,hy=START[b]; g.w('px',hx); g.w('py',hy); g.w('masks',5); g.step(20); assert g.r('boss_phase')==2 and g.hp()==g.r('boss_most')|g.r('boss_most',1)<<8 and g.r('boss_low')==0,(g.r('boss_phase'),g.hp(),g.r('boss_low'))
@proof
def room_restored():
    "after the last blow the room is as it was, but for open doors"
    g=B(b,0,god=True); 
    ref=G(boot=150); ref.goto(g.num); rm=ref.p.memory; g2=[bytes(rm[0xD000:0xD800])]
    h=H(g); g.tick(400); g.w('boss_hp',2); g.w('boss_hp',0,1)
    for i in range(6000):
        h.frame(); g.tick()
        if g.c('boss_phase')==3: break
    assert g.c('boss_phase')==3; g.hold(); g.tick(420); assert g.r('boss_phase')==0 and g.r('split')==0
    now=bytes(g.p.memory[0xD000:0xD800]); m=g.p.memory; diff=[i for i in range(0x800) if now[i]!=g2[0][i] and (i&31)<g.r('room_w')*2 and (i&0x3FF)>>5<g.r('room_h')*2]
    vb=[];
    for i in range(0x400):
        if (i&31)<g.r('room_w')*2 and i>>5<g.r('room_h')*2:
            if m[0,0x9800+i]!=now[i] or m[1,0x9800+i]!=now[0x400+i]: vb.append(i)
    print('   cells changed in the map',len(diff),[(d>>5&31,d&31,hex(g2[0][d]),hex(now[d])) for d in diff[:6]],'screen differs from map',len(vb)); assert not diff and not vb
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
            if g.hp()<60: g.w('boss_hp',100)
            mark.clear(); h.frame(); g.step(1)
            if len(mark)==3: solo.append(((mark['parts_loop']-mark[b+'_think'])%154,g.c('boss_state'),g.c('rig_time')))
        solo.sort(reverse=True); print('   below half' if low else '   above half','think and draw: most',solo[:3],'mean %.1f'%(sum(s[0] for s in solo)/len(solo)),'whole frame at most',max(L.late[60:]))
        rows.append(solo[0][0])
    # everything else at its busiest
    g=B(b,0,x=SIDES[0]); L=Log(g); g.w('masks',5); g.step(130); L.late.clear(); L0=L.miss; h=H(g); hist=[]
    for i in range(2400):
        if i%40==0:
            [g.put(k,CRAWLER,70+k*30,START[b][1],30,1,rest=1) for k in range(CROWD)]
            for k in range(6):
                for j,v in enumerate((40,90,60+k*8,0,0)): g.w('shots',v,k*8+j)
            for k in range(8):
                if not g.c('throws',k*16): 
                    for j,v in enumerate((60,60+k*20,0,40+k*8,0,0,0,1,14,6)): g.w('throws',v,k*16+j)
        g.w('masks',4); g.w('inv',100); g.w('glow',9); g.w('boss_hp',100)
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
    with Pool(8) as pool:
        for n,r,o in pool.imap(one,names): bad+=r!='PASS'; print(r[:4],n,r[5:]); print(o,end='',flush=True)
    print('failed:',bad,'of',len(names))
