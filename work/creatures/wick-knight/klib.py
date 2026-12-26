"""PyBoy wrapper for build/wick-knight.gbc. Reads variables by name through the .sym file."""
import sys,warnings,os,io,shutil; warnings.filterwarnings('ignore')
from pyboy import PyBoy
from PIL import Image
ROOT=os.environ.get('ROM','./build/wick-knight')
HERE=os.path.dirname(os.path.abspath(__file__))
SYM={}; BANK={}
for l in open(ROOT+'.sym'):
    a,n=l.split(); SYM[n]=int(a[3:],16); BANK[n]=int(a[:2],16)
K={n[5:]:v for n,v in SYM.items() if n.startswith('kind_')}
CRAWLER,FLY,BRUTE,NEEDLEFLY,SMOKE,WEAPON,LAMP,GREAT,FIRE,CACHE,LANTERN=(K[n] for n in 'crawler fly brute needle_fly smoke weapon lamp great_lamp great_lamp_fire wax_cache lantern'.split())
F=dict(kind=0,x=1,y=2,dir=3,hits=4,timer=5,state=6,flash=7,knock=8,kdir=9,cut=10,flag=11,vy=12,wait=13,rest=14,open=15)
class G:
    def __init__(s,ram=None,boot=120,rom=None):
        s.p=PyBoy(rom or ROOT+'.gbc',window='null',cgb=True,sound_emulated=os.environ.get('WICK_AUDIO')=='1',ram_file=io.BytesIO(ram) if ram else None)
        s.p.set_emulation_speed(0); s.held=set(); s.t=0; s.shots=[]; s.q=[]; s.logic=0
        s.p.hook_register(0,SYM['after_vblank'],G.flush,s)
        s.p.tick(boot,True)
    def flush(s):
        "tick() ends while the game may be mid-frame, so writes wait until its logic is done"
        s.logic+=1
        for at,v in s.q: s.p.memory[at]=v
        s.q=[]; s.snap=s.p.memory[0xC000:0xC800]
    def m(s,at): return s.snap[at-0xC000] if 0xC000<=at<0xC800 else s.p.memory[at]
    def r(s,n,o=0): return s.m(SYM[n]+o)
    def w(s,n,v,o=0): s.q.append((SYM[n]+o,v&255))
    def hold(s,*k):
        k=set(k)
        for x in s.held-k: s.p.button_release(x)
        for x in k-s.held: s.p.button_press(x)
        s.held=k
    def step(s,n=1): s.p.tick(n,True); s.t+=n
    def press(s,*k,n=1,then=()): s.hold(*(set(k)|set(then))); s.step(n); s.hold(*then)
    def shot(s): s.shots.append(s.p.screen.image.convert('RGB').copy())
    def a(s,i,f,v=None):
        at=0xC400+i*16+F[f]
        if v is None: return s.m(at)
        s.q.append((at,v&255))
    def find(s,kind): return [i for i in range(12) if s.a(i,'kind')==kind]
    def clear(s):
        for i in range(192): s.q.append((0xC400+i,0))
    def put(s,i,kind,x,y,hits=4,dir=0,rest=200):
        for f in F: s.a(i,f,0)
        for b in range(32): s.q.append((0xDC00+(b&16)*16+i*16+(b&15),0))
        for b,v in ((0,255),(3,255),(4,i*8 if i<7 else 255),(7,1),(8,1),(13,255)): s.q.append((0xDC00+i*16+b,v))
        for f,v in dict(kind=kind,x=x,y=y,hits=hits,dir=dir,rest=rest).items(): s.a(i,f,v)
    def goto(s,room,x=None,y=None):
        "jump to a room through the engine's own door code"
        s.w('exit_left',room); s.w('leave',1); s.step(45); s.w('dir',0); s.w('face',0)
        if x is not None: s.w('px',x); s.w('py',y); s.w('safe_x',x); s.w('safe_y',y); s.w('vy',0)
        s.step(20)
    def wax(s,n='wax'): return int(''.join(str(s.r(n,i)) for i in range(4)))
    def info(s): return {n:s.r(n) for n in 'room px py vy ground masks glow resting smoke_room lit stop inv'.split()}|dict(wax=s.wax())
    def sheet(s,path,cols=4,z=2):
        n=len(s.shots); R=-(-n//cols); im=Image.new('RGB',(cols*(160*z+6),R*(144*z+6)),'white')
        for i,a in enumerate(s.shots): im.paste(a.resize((160*z,144*z),0),((i%cols)*(160*z+6),(i//cols)*(144*z+6)))
        im.save(path if path.startswith('/') else HERE+'/'+path)
