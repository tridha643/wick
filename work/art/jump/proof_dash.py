"""The dash on the real ROM: the tap, the hold, everything that comes out of it, and what it runs into.
WORK="$(git rev-parse --show-toplevel)" [JOBS=2] python proof_dash.py [OLDROM without .gbc, from before the long dash]"""
import os,sys,re,json,subprocess; W=os.environ['WORK']; sys.path.insert(0,W+'/work/engine/tools')
from klib import *
import ledge
SRC=open(W+'/knight_hero.blood').read(); AN=re.findall(r'Animation \{ name: "(\w+)"',SRC); LOW={'bolt','blaze','veer','brake','skid'}
SHORT=[6,6,5,4,4,3,3,3,2,2,2,2]; LONG=[6,6,5,4,4,3,3,3]+[4]*8+[3]*8; FRAMES=len(LONG)
LOOK='px py dash_time dash_long speed ground vy leaping dash_n dash_dir cut roll_time anim_now anim_shown flow face leave masks winged dashed wet'.split()
def way(s): return ('left',) if s else ('right',)
def yard(s,x=30,rows=None,**k):
    "flat rock, or `rows`; `s` turns it and him round"
    g=ledge.bench(rows or {},s,abilities=k.pop('abilities',0),**k); g.w('px',ledge.side(x,s)); g.w('py',k.get('py',176)); g.w('dash_rest',0); g.w('vy',0); g.step(3); return g
def play(g,keys,**fix):
    o=[]
    for k in keys:
        g.hold(*k); [g.w(n,v) for n,v in dict(dict(inv=250),**fix).items()]; g.step(1); o.append({n:g.r(n) for n in LOOK}); o[-1]['anim']=AN[o[-1]['anim_now']]
    return o
def went(o,s,x): return [(b-a)*(-1 if s else 1) for a,b in zip([x]+[q['px'] for q in o],[q['px'] for q in o])]
def tap(s): return [way(s)]*3+[()]*3
def dash(s,held,then,x=30,**k):
    "taps twice, holds the second for `held` frames, then `then`: what he did from the first frame of the dash"
    g=yard(s,x,**k); play(g,tap(s)); a=g.r('px'); o=play(g,[way(s)]*held+then); return g,o,went(o,s,a)
def a_tap_is_the_old_dash():
    "42 pixels in 12 frames, however long the second tap is held short of going on"
    for s in (0,1):
        for held in range(1,9):
            _,o,d=dash(s,held,[()]*30); on=[q for q in o if q['dash_time']]; at=next(i for i,q in enumerate(o) if q['dash_time']); assert d[at:at+12]==SHORT and not any(q['dash_long'] for q in o),(s,held,d); assert sum(q['dash_time']>0 for q in o)==11 and not any(o[at+12+i]['speed']>21 for i in range(3)),(s,held)
    print('   ',SHORT,sum(SHORT))
def held_it_goes_on():
    "24 frames and 90 pixels, never slower than the short one, and out into his run without a stop"
    for s in (0,1):
        _,o,d=dash(s,60,[]); at=next(i for i,q in enumerate(o) if q['dash_time']); assert d[at:at+FRAMES]==LONG,d; after=d[at+FRAMES:]; assert min(after[:20])>=1 and after[0]>=2,after
        t=[q['dash_time'] for q in o]; assert t[at:]==sorted(t[at:],reverse=True),t; assert len({q['dash_n'] for q in o[at:]})==1; assert all(q['anim'] in ('bolt','blaze') for q in o[at:at+FRAMES-1]),[q['anim'] for q in o[at:]]
        assert o[-1]['anim']=='run' and 'idle' not in [q['anim'] for q in o[at:]] and o[-1]['speed']<=21
    print('   ',LONG,sum(LONG),'then',after[:12])
def let_go_at_every_frame():
    far=[]
    for s in (0,1):
        got=[]
        for held in range(1,34):
            _,o,d=dash(s,held,[()]*40); i=held; got.append(sum(d)); assert o[-1]['speed']==0 and d[-8:]==[0]*8
            if held>9: assert not o[i+1]['dash_long'] and not o[i+1]['dash_time'],(held,o[i+1]); tail=d[i+1:]; assert all(b<=a+1 for a,b in zip(tail,tail[1:])),(held,tail)
        assert got==sorted(got) and max(b-a for a,b in zip(got,got[1:]))<=8,got; far.append(got)
    assert far[0]==far[1]; print('    held for 1 to 33 frames he goes',far[0])
def everything_comes_out_of_any_frame():
    "a jump, a slash, a roll and the dash back, pressed on each frame of the long dash and just after"
    late={}
    for s in (0,1):
        for held in range(1,30):
            for name,keys,done in (('jump',[way(s)+('a',)]*4,lambda q:not q['ground'] and q['vy']>127),('slash',[way(s)+('b',)]*4,lambda q:q['cut']),('roll',[way(s)+('down','a')]*4,lambda q:q['roll_time'])):
                g,o,d=dash(s,held,keys); n=next((i for i,q in enumerate(o[held:]) if done(q)),99); late[name]=max(late.get(name,0),n); assert n<=1,(s,held,name,n)
                if name=='jump': assert any(q['leaping']==1 and q['speed']>=50 for q in o[held:]),(s,held,o[-1])
                if name=='slash':
                    _,plain,steps=dash(s,held,[way(s)]*4)
                    assert d==steps and [q['dash_time'] for q in o]==[q['dash_time'] for q in plain],(held,d,steps)
            for first in (2,4):
                for gap in (1,3,5):
                    g,o,d=dash(s,held,[way(1-s)]*first+[()]*gap+[way(1-s)]*10); b=o[held:]; n=next((i for i,q in enumerate(b) if q['dash_time'] and q['dash_dir']!=s),99); late['dash back']=max(late.get('dash back',0),n-first-gap)
                    want=[q['anim'] for q in b[1:n+8]]; assert set(want)<=LOW,(s,held,first,gap,want); assert n-first-gap<=1 and min(d[held+n+1:held+n+5])<=-5,(held,first,gap,n,d)
    print('    frames from the press at most',late)
def shooting_he_slides_on():
    for s in (0,1):
        g=yard(s); g.w('glow',9); play(g,tap(s)+[way(s)]*12); x=g.r('px'); o=play(g,[way(s)+('b',)]*30); assert sum(went(o,s,x))>=30,went(o,s,x); assert any(q['anim'].startswith(('fire','run_fire')) for q in o) or g.r('glow')<9
def walls_stop_him():
    for s in (0,1):
        for x in range(20,114,3):
            g,o,d=dash(s,40,[],x,rows={y:'........########' for y in range(6,12)}); assert max(ledge.side(q['px'],s) for q in o)<=128-13 and sum(d)<=128-13-x,(s,x); end=next(i for i,q in enumerate(o) if ledge.side(q['px'],s)==115); assert sum(q['dash_long']>0 for q in o[end+1:])<=1 and not any(q['dash_time'] or q['flow'] for q in o[end+13:]),(s,x)
def edges_end_it():
    "begun on the ground it ends where that does, with or without the gift, and he drops at a run"
    for s in (0,1):
        for ab in (0,1):
            for x in range(10,110,4):
                _,o,d=dash(s,50,[],x,rows={y:'########........' for y in (12,13)},abilities=ab); off=next((i for i,q in enumerate(o) if not q['ground']),None)
                if off is None: continue
                assert not o[off+2]['dash_time'] and not o[off+2]['dash_long'] and max(d[off+2:off+12])<=2 and o[off+4]['py']>176,(s,ab,x,d[off-2:off+12])
def out_through_a_door():
    for s in (0,1):
        for x in (150,170,190,201,208):
            g=ledge.bench({},s); g.w('run_exits',0,1-s); g.w('px',ledge.side(x,s)); g.w('py',176); g.w('dash_rest',0); g.step(3); play(g,tap(s)); hit=[]; g.p.hook_register(BANK['change_room'],SYM['change_room'],lambda _: hit.append(g.p.memory[SYM['px']]),None)
            for f in range(60):
                g.hold(*way(s)); g.step(1)
            assert hit and hit[0]==ledge.side(240,s),(s,x,hit)
def spikes_and_water():
    for s in (0,1):
        g=yard(s,20,rows={12:'#####^^^^#######'}); m=g.r('masks'); play(g,tap(s)+[way(s)]*8); g.w('inv',0); o=play(g,[way(s)]*40,inv=0); assert g.r('masks')<m or o[-1]['masks']<m,'spikes hurt as ever'
        g=yard(s,30)
        for x in range(16): g.w('cells',4,11*16+x); g.w('cells',4,10*16+x)
        g.step(4); play(g,tap(s)); o=play(g,[way(s)]*50); assert o[-1]['wet'] and o[-1]['speed']<=14 and not o[-1]['flow'],o[-1]
def a_kill_gives_it_back():
    "on the ground without the rest, and in the air with the gift"
    for s in (0,1):
        for kill in (0,1):
            g=yard(s,40); play(g,tap(s)+[way(s)]*2+[()]*3); g.put(0,CRAWLER,g.r('px')+(-24 if s else 24),176,1,rest=250); play(g,[way(s)+('b',)]*3+[()]*3 if kill else [()]*6); dead=not g.a(0,'kind') or g.a(0,'state')>=8 or g.a(0,'hits')==0; n=g.r('dash_n'); rest=g.r('dash_rest'); assert bool(rest)!=bool(kill),(s,kill,rest,dead)
        g=yard(s,60,abilities=1); play(g,[('a',)]*16+[way(s)]*2+[()]*2+[way(s)]*2); assert g.r('dash_time') and g.r('dashed'); g.put(0,FLY,g.r('px')+(-26 if s else 26),g.r('py'),1,rest=250); play(g,[way(s)+('b',)]*4); assert not g.r('dashed') and not g.r('ground'),(s,g.r('dashed'))
def the_leap():
    "long and low, as fast as he was, and no higher or faster than any jump once it's spent"
    for s in (0,1):
        g,o,d=dash(s,14,[way(s)+('a',)]*30+[way(s)]*24); up=next(i for i,q in enumerate(o) if not q['ground']); down=next(i for i in range(up,len(o)) if o[i]['ground']); high=176-min(q['py'] for q in o); assert 22<=high<=30 and 60<=sum(d[up:down])<=80 and 28<=down-up<=36,(high,sum(d[up:down]),down-up)
        k=[(q['anim'],q['anim_shown']) for q in o[up:down]]; runs=[1]
        for a,b in zip(k,k[1:]): runs=runs+[1] if a!=b else runs[:-1]+[runs[-1]+1]
        assert {a for a,_ in k}=={'leap','glide','swing','reach'} and max(runs)<=4 and len(set(k))>=10,(k,runs)
    print('    pixels far',sum(d[up:down]),'high',high,'frames',down-up,'pictures',len(set(k)))
def a_room_meant_for_the_gift():
    "there the leap spends the jump in the air, for whoever hasn't got it"
    for gated,ab,left in ((0,0,0),(1,0,1),(1,1,0),(0,1,0)):
        g=yard(0,30,abilities=ab); g.w('room_gated',gated); play(g,tap(0)+[way(0)]*12+[way(0)+('a',)]*4,room_gated=gated); assert g.r('leaping')==1 and g.r('winged')==left,(gated,ab,g.r('winged'))
def a_lip_lifts_him():
    "the dash in the air goes up over the last 6 pixels of a step and on, and never over more"
    for s in (0,1):
        for low in range(1,12):
            for held in (0,1):
                g=yard(s,60,rows={y:'........########' for y in (10,11)},abilities=1); g.w('py',144+low); g.w('ground',0); g.w('vy',0); g.w('px',ledge.side(90,s)); g.w('tap_side',s+1); g.w('dash_wait',8); g.w('coyote',0); o=play(g,[way(s) if held else ()]*14)
                over=o[-1]['py']==144 and ledge.side(o[-1]['px'],s)>120; assert over==(low<=6),(s,low,held,[(q['px'],q['py'],q['dash_time']) for q in o])
                if over: up=next(i for i,q in enumerate(o) if q['py']==144); assert o[up]['dash_time'] and o[up+1]['dash_time'] and o[up]['anim']!='pull_up',(low,o[up])
def a_corner_lets_him_past():
    "in the leap only, by up to 4 pixels of him, and not when he steers into the block"
    row='......####......'
    for s in (0,1):
        for ahead in (0,1):
            for keys in ((),way(s)):
                for over in range(1,9):
                    for leaping in (1,0) if over>2 else (1,):
                        # he moves two pixels first, and then his edge is `over` pixels under the block's
                        g=yard(0,30,rows={8:row}); x=81+over if ahead else 155-over; [g.w(n,v) for n,v in dict(px=ledge.side(x,s),py=150,ground=0,coyote=0,vy=0xD0,vfrac=0,leaping=leaping,flow=255*leaping,speed=36 if leaping else 32 if keys else 41,hfrac=0,dir=s,face=s).items()]
                        o=play(g,[keys]*14); past=min(q['py'] for q in o)<144; assert past==(over<=1 or over<=4 and leaping and not (ahead and keys)),(s,ahead,keys,over,leaping,[(q['px'],q['py'],q['speed']) for q in o[:4]])
def the_crowd_stays_whole():
    "dashing through six on one line, with the Spark in hand, no creature is cut for more than two frames in a row"
    for s in (0,1):
        for keys in ([way(s)]*40,[way(s)]*2+[()]*30,[way(s)]*12+[way(s)+('a',)]*20+[way(s)]*12,[way(s)]*14+[way(1-s)]*2+[()]*3+[way(1-s)]*24):
            g=yard(s,24,abilities=7); xs=[60+i*16 for i in range(6)]; [g.put(i,CRAWLER,xs[i],176,250,1,rest=250) for i in range(6)]; lost=[0]*6; worst=0
            for k in tap(s)+keys:
                g.hold(*k); g.w('inv',250); [(g.a(i,'x',xs[i]),g.a(i,'hits',250)) for i in range(6)]; g.step(1); line=[0]*160; cut=set()
                for i in range(40):
                    y,x,t,c=g.p.memory[0xFE00+i*4:0xFE04+i*4]
                    if not 0<y<160: continue
                    for q in range(y,y+16):
                        if 16<=q<160:
                            line[q]+=1
                            if line[q]>10 and t<48 and not c&8 and 0<x<168: cut.add(t//8)
                lost=[n+1 if i in cut else 0 for i,n in enumerate(lost)]; worst=max(worst,*lost)
            assert worst<=2,(s,worst)
def as_before(old):
    "a short tap on the old ROM and on this one, on the ground and in the air: the same place and speed on every frame"
    import tempfile
    d=tempfile.mkdtemp(); t=[]
    for rom in (old,W+'/build/wick-knight'): t.append(f'{d}/{len(t)}'); subprocess.run([sys.executable,__file__,'--taps',t[-1]],env={**os.environ,'ROM':rom},check=True)
    a,b=(json.load(open(f)) for f in t); assert a==b,next((i,p,q) for i,(p,q) in enumerate(zip(a,b)) if p!=q); print('    dashes compared',len(a))
def taps(out):
    o=[]
    for s in (0,1):
        for air in (0,1):
            for held in range(1,9):
                g=yard(s,abilities=255); x=[]
                for k in [('a',)]*(18*air)+tap(s)+[way(s)]*held+[()]*40: g.hold(*k); g.w('inv',250); g.step(1); x.append([g.r(n) for n in 'px py vy speed dash_time ground face'.split()])
                o.append(x)
    json.dump(o,open(out,'w'))
T=[a_tap_is_the_old_dash,held_it_goes_on,let_go_at_every_frame,everything_comes_out_of_any_frame,shooting_he_slides_on,walls_stop_him,edges_end_it,out_through_a_door,spikes_and_water,a_kill_gives_it_back,the_leap,a_room_meant_for_the_gift,a_lip_lifts_him,a_corner_lets_him_past,the_crowd_stays_whole]
def go(i):
    import io,contextlib,traceback; o=io.StringIO(); f=T[i] if i<len(T) else (lambda: as_before(sys.argv[1]))
    with contextlib.redirect_stdout(o):
        try: f(); r='PASS'
        except Exception: r='FAIL '+traceback.format_exc()[-900:]
    return T[i].__name__ if i<len(T) else 'as_before',r,o.getvalue()
if __name__=='__main__':
    if sys.argv[1:2]==['--taps']: taps(sys.argv[2]); sys.exit()
    from multiprocessing import Pool
    only=[i for i,t in enumerate(T) if t.__name__ in sys.argv[1:]] or range(len(T)+(len(sys.argv)>1)); bad=0
    with Pool(int(os.environ.get('JOBS',2))) as p:
        for n,r,o in p.imap(go,only): print(r[:4],n,r[5:]); print(o,end='',flush=True); bad+=r!='PASS'
    print('failed:',bad); sys.exit(bad>0)
