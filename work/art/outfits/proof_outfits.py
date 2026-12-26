"""The six outfits on the real ROM. WORK=<repo root> python proof_outfits.py"""
import os,sys,re,json; W=os.environ['WORK']; DRAW=W+'/work/art/draw'
sys.path[:0]=[W+'/work/engine/tools',W+'/work/art/wall']; from film import *
from collections import Counter
from multiprocessing import Pool
OUT=('black suit','plain wax','beeswax','bell ringer','moth cloak','burnt out'); SRC=open(W+'/knight_hero.blood').read(); FRAMES=re.findall(r'^        frame\("(\w+)"',SRC,re.M); BANKS=int(re.search(r'FRAME_BANKS: u64 = (\d+)',SRC)[1])
ROM=open(ROOT+'.gbc','rb').read(); sg=lambda b: b-256 if b>127 else b; ART=open(W+'/knight_art.blood').read()
FIRST=0x8000+16*int(re.search(r'HERO_TILES: \[u8; \d+\] = \[([\d, ]+)\]',ART)[1].split(',')[4])    # where his pose's tiles go in the picture chip
def rd(bank,at,n): i=bank*0x4000+at%0x4000; return ROM[i:i+n]
def frame(i): r=bytearray(rd(BANK['hero_frames'],SYM['hero_frames']+i*16,16)); r[3]&=15; return r                 # its top half says how many can wait
def pose(g): return g.r('anim_shown') | g.r('anim_shown',1)<<8
def tiles_of(i,o): r=frame(i); return rd(r[0]+o*BANKS,r[1]|r[2]<<8,r[3]*32)
def picture(sprites,tiles):
    "what sprites show, front to back: {(y, x): (palette, colour)}"
    c={}
    for y,x,t,a in sprites:
        for r in range(16):
            b0,b1=tiles[t*16+r*2],tiles[t*16+r*2+1]
            for i in range(8):
                q=i if a&0x20 else 7-i; v=(b0>>q&1)|(b1>>q&1)<<1
                if v: c.setdefault((y+r,x+i),(a&7,v))
    return c
def drawings():
    "every pose in every outfit as it was drawn, front to back, in the same terms"
    os.chdir(DRAW); sys.path.insert(0,DRAW); from wardrobe import F,CX,GY,SHELL,dressed,parts; import fit,numpy as np
    import blade_moves,wardrobe
    wardrobe.AIRBORNE+=tuple(n for n in blade_moves.POSES if '_air_' in n or n.endswith('_down'))
    FIT=json.load(open('hero_fit.json')) | json.load(open('blade_fit.json')); PAL=[int(q) for q in re.search(r'HERO_PALETTES: \[u8; 4\] = \[([\d, ]+)\]',ART)[1].split(',')]; out={}
    for n in FRAMES:
        for o,name in enumerate(OUT):
            room=fit.room_of(FIT[n]['spots'])
            body,(head,hx,hy)=dressed(n,name,FIT[n].get(name,(0,1.)),room); c={}
            if n in blade_moves.POSES: body=np.where(room,body,0)
            for k,a,x,y,_ in parts(n,None):
                if k=='body': a,x,y=body,-CX,-GY
                elif k=='head': a,x,y=head,hx,hy
                elif k!='iron': continue
                for v,u in zip(*np.nonzero(a)): c.setdefault((int(v)+y,int(u)+x),(PAL[{'body':0,'head':1,'iron':3}[k]],int(a[v,u])))
            out[n,o]=c
    return out
def every_picture_is_the_drawing():
    D=drawings(); n=0; differ=Counter()
    for i,name in enumerate(FRAMES):
        r=frame(i); l=rd(BANK['hero_lists'],r[4]|r[5]<<8,r[3]*4); s=[(sg(l[k]),sg(l[k+1]),l[k+2],l[k+3]) for k in range(0,len(l),4)]
        for o in range(6):
            got=picture(s,tiles_of(i,o)); assert got==D[name,o],(OUT[o],name,len(set(got.items())^set(D[name,o].items()))); n+=1; differ[OUT[o]]+=got!=D[name,0]
            turned=picture([(y,-8-x,t,a|0x20) for y,x,t,a in s],tiles_of(i,o)); assert turned=={(y,-1-x):v for (y,x),v in got.items()}
    print('    pictures',n,'both ways round; unlike the black suit in',dict(differ)); assert min(v for k,v in differ.items() if k!='black suit')==len(FRAMES)
SHAFT={y:'#..............#' for y in range(1,12)}; TAP=[R]*3+[N]*3; A,B=('a',),('b',)
PLAY=dict(ground=({},40,176,0,[N]*8+TAP+[R]*30+[N]*30+[B]*3+[N]*9+[B]*3+[N]*9+[B]*3+[N]*40+[('up','b')]*4+[N]*30+[('down','a')]*3+[N]*40+TAP+[N]*50+[L]*30+[R]*6+[N]*250),
    air=({},40,176,7,[R]*16+[RA]*20+[R]*2+[RA]*20+[R]*2+[RA]*24+[N]*50+[A]*14+[L]*3+[N]*3+[L]*24+[A]*12+[B]*4+[N]*8+[('down','b')]*4+[N]*50+[A]*20+[N]*2+[A]*24+[N]*70),
    wall=(SHAFT,196,70,2,[R]*50+[RA]*14+[L]*40+[LA]*14+[L]*22+[N]*60+[R]*20+[RA]*8+[N]*40),
    hurt=({},120,176,0,[N]*10+['hit']+[N]*50+['heal']+[N]*90+['low']+[N]*40+['die']+[N]*160))
NAMES=[(SYM[n],n) for n in SYM if 0xC000<=SYM[n]<0xE000]
def run(job):
    "every sprite, and all of the game's memory, after each frame of the same buttons in one outfit"
    m,o=job; rows,x,y,gifts,keys=PLAY[m]; g=G(boot=150); g.w('outfit',o); g.step(1); g=dressed_room(g,rows,x,y,gifts); oam=[]; ram=[]; seen=set(); wrong=0; at=SYM['body']; most=0
    for k in keys:
        if k=='hit': g.w('masks',4); g.w('stagger',12)
        elif k=='heal': g.w('kindle',40)
        elif k=='low': g.w('masks',1)
        elif k=='die': g.w('masks',0); g.w('asleep',1)
        g.hold(*(k if isinstance(k,tuple) else ())); g.step(1); oam.append(bytes(g.p.memory[0xFE00:0xFEA0])); ram.append(bytes(g.p.memory[0xC000:0xCA00])); shown=pose(g); a=AN[g.r('anim_now')]
        r=frame(shown); assert g.r('body')==r[0]+o*BANKS,(m,OUT[o],a); seen.add(shown); most=max(most,most_on_a_line(oam[-1]))
        wrong=0 if shown_right(g,o) else wrong+1
        assert wrong<=2,('his tiles are not in the picture chip',m,OUT[o],FRAMES[shown])
    return m,o,oam,ram,seen,most
def most_on_a_line(oam):
    l=Counter(q for i in range(0,160,4) if 0<oam[i+1]<168 for q in range(max(0,oam[i]-16),min(144,oam[i]))); return max(l.values(),default=0)
def dressed_room(g,rows,x,y,gifts):
    g.goto(96,40,176,exits=(255,255,0,0)); g.clear(); g.w('waves',0); g.w('ambush',0)
    for r in range(1,14):
        line=rows.get(r,'#'*16 if r>=12 else '.'*16)
        for c in range(16): g.w('cells',0x80 if line[c]=='#' else 0,r*16+c)
    for n,v in dict(stagger=0,push=0,abilities=gifts,masks=4,px=x,py=y,vy=0,inv=0,seed=77,outfit=g.r('outfit')).items(): g.w(n,v)
    g.step(2); return g
def the_outfit_changes_nothing_else():
    with Pool(int(os.environ.get("JOBS",3))) as p: runs={(m,o):q for m,o,*q in p.imap_unordered(run,[(m,o) for m in PLAY for o in range(6)])}
    seen=set(); other=Counter()
    for m in PLAY:
        oam,ram,s,most=runs[m,0]; seen|=s
        for o in range(1,6):
            a,b,s2,_=runs[m,o]; bad=next((i for i in range(len(a)) if a[i]!=oam[i]),None); assert bad is None,('sprites',m,OUT[o],bad); assert s2==s
            for x,y in zip(ram,b):
                if x!=y: other.update(0xC000+i for i in range(len(x)) if x[i]!=y[i])
        print('    ',m,len(oam),'frames alike in all six, most sprites on a line',most)
    named={}
    for at,k in other.items(): base,n=max((q for q in NAMES if q[0]<=at),default=(0,'?')); named[f'{n}+{at-base}' if at>base else n]=k
    print('    his poses seen',len(seen),'of',len(FRAMES),'| memory that differs',named)
    allowed={'outfit','body'}|{f'pictures+{4*6+k}' for k in (3,)}; assert set(named)<=allowed,set(named)-allowed
def shown_right(g,o): t=tiles_of(pose(g),o); return bytes(g.p.memory[0,FIRST:FIRST+len(t)])==t
def a_new_outfit_shows_by_itself():
    "changed while he stands or sits, his tiles follow with his next step"
    for pose,rest in (('idle',0),('sit',1)):
        g=dressed_room(G(boot=150),{},40,176,0); late=[]
        for o in (3,5,1,0,4,2):
            g.w('resting',rest); g.w('outfit',o); g.step(2); n=2
            while not shown_right(g,o): g.w('resting',rest); g.step(1); n+=1; assert n<40,(pose,OUT[o])
            assert AN[g.r('anim_now')]==pose,AN[g.r('anim_now')]; late.append(n); g.step(5)
        print('    ',pose,'frames until it shows',late)
if __name__=='__main__':
    bad=0
    for f in (every_picture_is_the_drawing,the_outfit_changes_nothing_else,a_new_outfit_shows_by_itself):
        try: f(); print('PASS',f.__name__)
        except Exception as e: bad+=1; print('FAIL',f.__name__,repr(e)[:600])
    print('failed:',bad); sys.exit(bad>0)
