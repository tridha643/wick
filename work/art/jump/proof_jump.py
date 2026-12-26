"""The jump's poses on the real ROM. WORK=<repo root> python proof_jump.py [OLDROM without .gbc]
With the ROM from before the poses it also plays the same buttons on both and compares every step of the physics."""
import os,sys,random,json,subprocess,tempfile; W=os.environ['WORK']; sys.path.insert(0,W+'/work/engine/tools')
from klib import *
import re
SRC=open(W+'/knight_hero.blood').read(); AN=re.findall(r'Animation \{ name: "(\w+)"',SRC); ID={n:i for i,n in enumerate(AN)}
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
    air=['take_off','drive','rise','tuck','top','over','open','fall','plunge']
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
    g=yard(); play(g,[A]*20+[N]*2+[A]*3); g.w('winged',0); s=runs(play(g,[A]*20+[N]*12)); print('   given back in mid turn',s); assert s==['flip','unfurl','open','fall'][:len(s)] and len(s)>2,s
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
    for name,room,ab,keys in (('double',(13,20,160),4,[R]*20+[RA]*20+[R]*2+[RA]*20+[R]*2+[RA]*22+[R]*70),('drop',(13,140,64),0,[N]*90),('left',(13,200,160),4,[('left',)]*14+[('left','a')]*20+[('left',)]*2+[('left','a')]*20+[('left',)]*2+[('left','a')]*22+[('left',)]*70)):
        for masks in (1,2,None):
            g=yard(room,ab)
            for k in keys:
                g.hold(*k); g.clear(); g.w('masks',masks or g.r('masks_max')); g.step(1); l=[0]*160
                for i in range(40):
                    y,x=g.p.memory[0xFE00+i*4],g.p.memory[0xFE01+i*4]
                    if 0<y<160 and 0<x<168:
                        for q in range(max(0,y-16),min(144,y)): l[q]+=1
                a=AN[g.r('anim_now')]; worst[a]=max(worst.get(a,0),max(l))
    print('   most sprites on a line',dict(sorted(worst.items(),key=lambda t:-t[1])[:8])); assert max(worst.values())<=8,worst
def trace(a):
    "the physics after every frame of 700 on random buttons, played on one ROM in a process of its own"
    seed,out=a; names='px py vy vfrac speed hfrac face ground coyote bounce winged cut roll_time dash_time jump_wait hang stagger seed'.split()
    rnd=random.Random(seed); keys=[]
    while len(keys)<700: keys+=[tuple(k for k,c in (('a',.45),('b',.12),(rnd.choice(('left','right','right')),.8),('down',.1),('up',.06)) if rnd.random()<c)]*rnd.randint(1,18)
    g=yard(*(((26,60,128),7) if seed%2==0 else (FREE,0))); o=[]
    for k in keys: g.hold(*k); g.step(1); o.append([g.r(n) for n in names])
    json.dump(o,open(out,'w'))
def physics_unchanged(old):
    d=tempfile.mkdtemp(); total=0
    for seed in range(0,8):
        t=[]
        for rom in (old,W+'/build/wick-knight'): t.append(f'{d}/{seed}{len(t)}'); subprocess.run([sys.executable,__file__,'--trace',str(seed),t[-1]],env={**os.environ,'ROM':rom},check=True)
        x,y=(json.load(open(f)) for f in t); bad=[i for i,(p,q) in enumerate(zip(x,y)) if p!=q]; assert not bad and len(x)==len(y),(seed,bad[0],x[bad[0]],y[bad[0]]); total+=len(x)
    print('   frames compared',total)
T=[one_line_of_motion,second_jump_turns_from_the_frame_it_starts,the_landing_shows,slash_roll_and_shot_cut_in_at_once,odd_joins,sprites_on_a_line]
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
    with Pool(3) as p:
        for n,r,o in p.imap(go,range(len(T)+(len(sys.argv)>1))): print(r[:4],n,r[5:]); print(o,end=''); bad+=r!='PASS'
    print('failed:',bad); sys.exit(bad>0)
