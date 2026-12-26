"""The jump's poses on the real ROM. WORK="$(git rev-parse --show-toplevel)" python proof_jump.py [OLDROM without .gbc]
With the ROM from before the poses it also plays the same buttons on both and compares every step of the physics."""
import os,sys,random,json,subprocess,tempfile; W=os.environ['WORK']; sys.path.insert(0,W+'/work/engine/tools')
from klib import *
import re
SRC=open(W+'/knight_hero.blood').read(); AN=re.findall(r'Animation \{ name: "(\w+)"',SRC); ID={n:i for i,n in enumerate(AN)}; BOLT=int(re.search(r'name: "bolt", first: (\d+)',SRC)[1])
FREE=(13,130,160)                                                                  # a room with nothing over his head
def yard(room=FREE,ab=0):
    g=G(boot=150); g.goto(*room,exits=(255,255,255,255)); g.clear(); g.w('waves',0); g.w('ambush',0); g.w('abilities',ab); g.w('masks',g.r('masks_max')); g.w('inv',0); g.w('vy',0); g.w('glow',9); g.step(12); return g
def sv(g): return (g.r('vy')^128)-128
def play(g,keys,inv=None):
    "one frame each: (animation, vy, ground, py, speed)"
    out=[]
    for k in keys: g.hold(*k); g.clear(); g.step(1); out.append((AN[g.r('anim_now')],sv(g),g.r('ground'),g.r('py'),g.r('speed')))
    return out
def runs(log):
    o=[]
    for a,*_ in log:
        if not o or o[-1]!=a: o.append(a)
    return o
R,RA,A,N=('right',),('right','a'),('a',),()
def one_line_of_motion():
    air=['take_off','drive','rise','tuck','top','over','open','fall','stream','plunge']
    for name,keys in dict(whole=[A]*24+[N]*50,hop=[A]*3+[N]*60,run=[R]*20+[RA]*24+[R]*50,cut=[A]*8+[N]*60).items():
        g=yard((13,20,160) if name=='run' else FREE); s=[a for a in runs(play(g,keys)) if a in air]; print('  ',name,s); assert s==sorted(set(s),key=air.index) and len(s)>=7,s
    for name,late in (('at the top',2),('early',-8),('falling',12)):
        g=yard(); s=runs(play(g,[A]*(18+min(late,0))+[N]*max(2,late)+[A]*24+[N]*70)); i=s.index('flip'); print('   second jump',name,s[i:]); assert s.count('flip')==1
        rest=[a for a in s[i+1:] if a in air+['unfurl']]; assert rest[0]=='unfurl' and not set(rest)&{'take_off','drive','rise','tuck','top','over'} and len(rest)==len(set(rest)),rest
def second_jump_turns_from_the_frame_it_starts():
    for ab in (0,4):
        g=yard(ab=ab); play(g,[A]*20+[N]*2); was=g.r('winged'); log=[]; fr=[]
        for f in range(22):
            g.hold('a'); g.clear(); g.step(1); log.append((AN[g.r('anim_now')],g.r('winged'),g.r('anim_shown'),g.r('kick_left'),sv(g)))
        i=next(k for k,l in enumerate(log) if l[1]>was); assert log[i][0]=='flip' and log[i][3]>0,log[i]; assert log[i-1][0]!='flip'
        fr=[l[2] for l in log[i:]]; held=[fr.count(x) for x in sorted(set(fr[:16]))]; print('   turns shown, frames each',held); assert held[:4]==[4]*4
    play(g,[N]*2); log=play(g,[A]*3); assert 'wings' in runs(log),log
def the_landing_shows():
    for name,room,keys,want in (('run',(13,20,160),[R]*20+[RA]*20+[R]*60,'skim'),('stand',FREE,[A]*20+[N]*60,'land')):
        for hold in range(2,24,3):
            k=[q for q in keys]; n=k.index(A if name=='stand' else RA); k=k[:n]+[k[n]]*hold+[k[-1]]*70; g=yard(room); log=play(g,k); on=[i for i,l in enumerate(log) if l[0]==want]; assert on and 13<=len(on)<=15,(name,hold,len(on),runs(log))
            down=next(i for i in range(n+4,len(log)) if log[i][2] and max(l[1] for l in log[i-3:i])>=26); assert abs(on[0]-down)<=1,(on[0],down)
    g=yard((13,140,64)); g.w('py',62); g.w('vy',0); g.w('ground',0); log=play(g,[N]*90); print('   long drop',runs(log)); assert 'plunge' in runs(log) and 'slam' in runs(log)
def the_fall_never_freezes():
    "no picture of him is held longer than four frames from the start of the fall to the floor, and none comes back before the plunge"
    for keys in ([A]*24+[N]*50,[A]*20+[N]*2+[A]*24+[N]*60):
        g=yard(); log=[]
        for k in keys: g.hold(*k); g.clear(); g.step(1); log.append((AN[g.r('anim_now')],g.r('anim_shown')))
        log=[l for l in log if l[0] in ('fall','stream')]; o=[]
        for l in log:
            if o and o[-1][0]==l: o[-1][1]+=1
            else: o.append([l,1])
        print('   ',[(a[0],n) for a,n in o]); assert max(n for _,n in o)<=4 and len(o)==len({a for a,_ in o})>=4,o
def a_small_landing_dips():
    "from a few pixels up, and by jumping onto a ledge with every length of press"
    for up in (1,2,3):
        g=yard(); g.w('py',g.r('py')-up); g.w('ground',0); g.w('vy',0); log=play(g,[N]*20); on=[l[0] for l in log].count('dip'); print('   dropped',up,runs(log)); assert on==8 and runs(log)[-2:]==['dip','idle'] and 'land' not in runs(log),log
    seen=set()
    for run in (0,1):
        for hold in range(8,24,2):
            g=G(boot=150); g.goto(96,40,176,exits=(255,255,0,0)); g.clear(); g.w('waves',0); g.w('ambush',0)
            for y in range(1,12):
                for x in range(16): g.w('cells',0x80 if y in (10,11) and x>=4 else 0,y*16+x)
            g.w('vy',0); g.step(6); floor=g.r('py'); log=play(g,[('right','a')]*hold+[R if run or q<30-hold else N for q in range(60)])
            i=next((i for i in range(hold,len(log)) if log[i][2]),None)
            if i is None or log[i][3]>=floor: continue
            fell=max(l[1] for l in log[i-2:i]); s=runs(log[i:i+4]); seen|=set(s); want=('dip','skip','pull_up') if fell<0 or 6<=fell<23 else ('land','skim','slam') if fell>=26 else None
            assert not want or set(s)&set(want),(run,hold,fell,s)
    print('   on the ledge',sorted(seen)); assert 'pull_up' in seen,seen
def a_wall_does_not_shake_the_landing():
    g=G(boot=150); g.goto(96,40,176,exits=(255,255,0,0)); g.clear(); g.w('waves',0); g.w('ambush',0)
    for y in range(1,12):
        for x in range(16): g.w('cells',0x80 if x>=4 else 0,y*16+x)
    g.w('vy',0); g.step(6); s=runs(play(g,[RA]*18+[R]*60)); print('   ',s); k=[a for a in s if a in ('skim','steady','land','skip','dip')]; assert k and len(k)==len(set(k)),s
TAP=[R]*3+[N]*3
def held_for(g,keys):
    "(animation, picture, dash_time) after every frame of these keys, and each picture with the frames it was held"
    log=[]; o=[]
    for k in keys: g.hold(*k); g.clear(); g.step(1); log.append((AN[g.r('anim_now')],g.r('anim_shown'),g.r('dash_time'),g.r('kick_left'),g.r('kick_x'),g.r('px'),g.r('ground')))
    for l in log:
        if o and o[-1][0]==l[:2]: o[-1][1]+=1
        else: o.append([l[:2],1])
    return log,o
def the_dash_never_freezes():
    "a new drawing every two frames on the ground and in the air, three in the skid, from the frame he starts to move"
    for name,ab,first,after,anims,least in (('ground, let go',0,[],[R]*2+[N]*30,('bolt','skid'),9),('ground, held',0,[],[R]*40,('bolt','blaze'),12),('air',1,[A]*14,[R]*30,('dash',),6)):
        g=yard((13,40,160),ab); play(g,first+TAP); x=g.r('px'); log,o=held_for(g,after); mine=[(a,n) for a,n in o if a[0] in anims]; print('   ',name,[(a[0],n) for a,n in mine])
        at=next(i for i,l in enumerate(log) if l[2]); assert log[at][0]==anims[0] and log[at][3],('at once, with its kick',log[at]); assert max(n for _,n in mine)<=3 and len({a for a,_ in mine})==len(mine)>=least,mine
        left=[l[4] for l in log if l[0]==anims[0]]; assert len(set(left))==1,'what he leaves stays where he left it'; names=[a[0] for a,_ in o]
        if name.endswith('held'): assert 'skid' not in names and 'run' in names,names
        if name=='air': assert 'bolt' not in names and 'skid' not in names,names
def anything_cuts_the_dash_and_the_skid():
    "and as soon as they'd cut in on him standing still"
    quick={}
    for keys,want in ((('a',),('take_off','leap')),(('b',),('slash','quick','thrust')),(('right',),('run','bolt','blaze'))): g=yard((13,40,160)); quick[want]=next(i for i,(q,*_) in enumerate(play(g,[keys]*6)) if q.startswith(want))
    print('   frames from the button to the move',list(quick.values()))
    for d in range(1,22,2):
        for keys,want in ((('a',),('take_off','leap')),(('b',),('slash','quick','thrust')),(('right',),('run','bolt','blaze'))):
            g=yard((13,40,160)); play(g,TAP); play(g,([R]*2+[N]*30)[:d]); was=AN[g.r('anim_now')]; s=[a for a,*_ in play(g,[keys]*(3 if keys==('b',) else 2))]
            assert any(a.startswith(want) for a in s),(d,was,keys,s)
            if was=='skid': assert next(i for i,q in enumerate(s) if q.startswith(want))==quick[want],(d,keys,s)
        g=yard((13,40,160)); play(g,TAP); play(g,([R]*2+[N]*30)[:d]); was=AN[g.r('anim_now')]; g.w('roll_wait',0); s=[a for a,*_ in play(g,[('down','a')]*3)]; assert 'roll' in s,(d,was,'roll',s)
def ghosts_only_where_he_has_been():
    "off an edge, into a wall and cut by a jump, nothing he leaves is ahead of him, whichever way he goes"
    for side,(x0,step) in dict(right=(40,1),left=(200,-1)).items():
        for name,cells,then in (('edge',lambda x: x*16>x0+20 if step>0 else x*16+16<x0-20,None),('wall',None,None),('jump',None,(side,'a')),('whole',None,None)):
            g=G(boot=150); g.goto(96,x0,176,exits=(255,255,0,0)); g.clear(); g.w('waves',0); g.w('ambush',0)
            for y in range(1,13):
                for x in range(16):
                    solid=y==12 and not (cells and cells(x)) or name=='wall' and y<12 and (x*16>x0+18 if step>0 else x*16+16<x0-18); g.w('cells',0x80 if solid else 0,y*16+x)
            g.w('px',x0); g.w('vy',0); g.step(6); play(g,[(side,)]*3+[N]*3); seen=0
            for f in range(38):
                g.hold(*(then if then and f>3 else (side,))); g.clear(); g.step(1)
                if g.r('kick_left') and AN[g.r('anim_now')] in ('bolt','blaze','run','over','open','take_off','drive','rise','top','tuck','idle'):
                    row=g.r('kick_row')-BOLT
                    n=row%10 if row<20 else row-10                          # held on, the next kick has twelve more
                    if 0<=row<32: seen=max(seen,n+1); at={3:13,6:29,14:26,18:48}.get(n,0); assert (g.r('px')-g.r('kick_x'))*step>=at-6,(side,name,f,row,g.r('px'),g.r('kick_x'))
            print('   ',side,name,'pictures shown',seen); assert (seen==22)==(name=='whole'),(name,seen)
def slash_roll_and_shot_cut_in_at_once():
    JUMPS=[A]*20+[N]*2+[A]*22+[N]*30; shots=0
    for at in range(2,64,4):                                                     # a slash anywhere in both jumps, and the button held on until he shoots
        g=yard(); play(g,JUMPS[:at]); cut=fired=0
        for f in range(40):
            g.hold('b',*JUMPS[at] if at<44 else ()); g.w('glow',9); g.step(1); a=AN[g.r('anim_now')]
            if g.r('cut') and not cut: cut=1; assert a.startswith(('air','quick','thrust','slash')) and not g.r('kick_left') ,(at,f,a); assert f<=2,(at,f)
            if g.r('want_gun') and not g.r('ground') and not 0<g.r('cut')<9: fired=1; assert a.startswith('fire'),(at,f,a)
        assert cut,at; shots+=fired
    print('   jumps with a shot in the air',shots); assert shots>=4
    for d in range(0,13,2):                                                       # out of the landing
        for keys,want in ((('down','a'),'roll'),(('b',),'slash_a'),(('a',),'take_off')):
            g=yard((13,20,160)); play(g,[R]*16+[RA]*3+[R]*20)
            while not g.r('landed'): play(g,[R])
            play(g,[R]*d); seen=[a for a,*_ in play(g,[keys]*5)]; assert want in seen or want=='slash_a' and any(a.startswith(('quick','thrust','slash')) for a in seen),(d,want,seen)
def odd_joins():
    "a pogo, a low ceiling, a ledge caught at the lip, and jumps given back by a kill in mid turn"
    g=yard(); play(g,[A]*20+[N]*2+[A]*3); g.w('winged',0); s=runs(play(g,[A]*20+[N]*12)); print('   given back in mid turn',s); assert s==['flip','unfurl','open','fall','stream'][:len(s)] and len(s)>2,s
    g=yard(); play(g,[A]*20+[N]*2+[A]*5+[N]); g.w('winged',0); log=[]
    for f in range(20): g.hold('a'); g.clear(); g.step(1); log.append((AN[g.r('anim_now')],g.r('winged'),g.r('kick_left'),g.r('anim_count'),g.r('anim_steps')))
    i=next(k for k,l in enumerate(log) if l[1]); print('   and used at once',log[i]); assert log[i][0]=='flip' and log[i][2]>=3 and log[i][4]==4,log[i]
    g=yard(); play(g,[A]*20+[N]*8); g.put(0,BRUTE,130,g.r('py')+18,60,1,rest=250); seen=[]
    for f in range(50):
        g.hold('down','b') if f<4 else g.hold(); g.step(1); seen.append((AN[g.r('anim_now')],sv(g),g.r('ground'),0,0))
    s=runs(seen); print('   off a creature',s); assert 'down' in s and 'flip' not in s and 'unfurl' not in s,s
    g=G(boot=150); g.goto(96,40,176,exits=(255,255,0,0)); g.clear(); g.w('waves',0); g.w('ambush',0)
    for y in range(1,12):
        for x in range(16): g.w('cells',0x80 if y in (8,) and x<8 else 0,y*16+x)
    g.w('vy',0); g.step(6); s=runs(play(g,[A]*20+[N]*40)); print('   under a ceiling',s); assert len(s[1:])==len(set(s[1:])) and 'take_off' in s and s[-1]=='idle',s
    s=runs(play(g,[A]*8+[N]*2+[A]*20+[N]*40)); print('   and a second jump there',s); assert s.count('flip')<=1 and s[-1]=='idle',s
def sprites_on_a_line():
    worst={}
    for name,room,ab,keys in (('double',(13,20,160),4,[R]*20+[RA]*20+[R]*2+[RA]*20+[R]*2+[RA]*22+[R]*70),('drop',(13,140,64),0,[N]*90),('dash',(13,40,160),1,TAP+[R]*20+[N]*14+[RA]*14+TAP+[R]*50),('skid',(13,40,160),1,TAP+[N]*40+TAP+[R]*8+[N]*30),('left',(13,200,160),4,[('left',)]*14+[('left','a')]*20+[('left',)]*2+[('left','a')]*20+[('left',)]*2+[('left','a')]*22+[('left',)]*70)):
        for masks in (1,2,None):
            g=yard(room,ab)
            for k in keys:
                g.hold(*k); g.clear(); g.w('masks',masks or g.r('masks_max')); g.step(1); l=[0]*160
                for i in range(40):
                    y,x=g.p.memory[0xFE00+i*4],g.p.memory[0xFE01+i*4]
                    if 0<y<160 and 0<x<168:
                        for q in range(max(0,y-16),min(144,y)): l[q]+=1
                a=AN[g.r('anim_now')]; worst[a]=max(worst.get(a,0),max(l))
    print('   most sprites on a line',dict(sorted(worst.items(),key=lambda t:-t[1])[:12])); assert max(worst.values())<=8,worst
def trace(a):
    "the physics after every frame of 700 on random buttons, played on one ROM in a process of its own"
    seed,out=a; names='px py vy vfrac speed hfrac face ground coyote bounce winged cut roll_time dash_time jump_wait hang stagger seed'.split()
    rnd=random.Random(seed); keys=[]
    while len(keys)<700: keys+=TAP if rnd.random()<.12 else [tuple(k for k,c in (('a',.45),('b',.12),(rnd.choice(('left','right','right')),.8),('down',.1),('up',.06)) if rnd.random()<c)]*rnd.randint(1,18)
    g=yard(*(((26,60,128),7) if seed%2==0 else (FREE,1))); o=[]
    for k in keys: g.hold(*k); g.step(1); o.append([g.r(n) for n in names])
    json.dump(o,open(out,'w'))
def physics_unchanged(old):
    d=tempfile.mkdtemp(); total=0
    for seed in range(0,8):
        t=[]
        for rom in (old,W+'/build/wick-knight'): t.append(f'{d}/{seed}{len(t)}'); subprocess.run([sys.executable,__file__,'--trace',str(seed),t[-1]],env={**os.environ,'ROM':rom},check=True)
        x,y=(json.load(open(f)) for f in t); bad=[i for i,(p,q) in enumerate(zip(x,y)) if p!=q]; assert not bad and len(x)==len(y),(seed,bad[0],x[bad[0]],y[bad[0]]); total+=len(x)
    print('   frames compared',total)
T=[one_line_of_motion,second_jump_turns_from_the_frame_it_starts,the_fall_never_freezes,the_landing_shows,a_small_landing_dips,a_wall_does_not_shake_the_landing,the_dash_never_freezes,anything_cuts_the_dash_and_the_skid,ghosts_only_where_he_has_been,slash_roll_and_shot_cut_in_at_once,odd_joins,sprites_on_a_line]
def go(i):
    import io,contextlib,traceback; o=io.StringIO(); f=T[i] if i<len(T) else (lambda: physics_unchanged(sys.argv[1]))
    with contextlib.redirect_stdout(o):
        try: f(); r='PASS'
        except Exception: r='FAIL '+traceback.format_exc()[-700:]
    return T[i].__name__ if i<len(T) else 'physics_unchanged',r,o.getvalue()
if __name__=='__main__':
    if sys.argv[1:2]==['--trace']: trace((int(sys.argv[2]),sys.argv[3])); sys.exit()
    from multiprocessing import Pool
    bad=0
    with Pool(int(os.environ.get("JOBS",3))) as p:
        for n,r,o in p.imap(go,range(len(T)+(len(sys.argv)>1))): print(r[:4],n,r[5:]); print(o,end=''); bad+=r!='PASS'
    print('failed:',bad); sys.exit(bad>0)
