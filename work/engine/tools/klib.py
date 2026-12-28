"""PyBoy wrapper for build/wick-knight.gbc. Reads variables by name through the .sym file."""
import sys,warnings,os,io,shutil,traceback; warnings.filterwarnings('ignore')
import pyboy
from PIL import Image
ROOT=os.environ.get('ROM') or os.environ['WORK']+'/build/wick-knight'
HERE=os.path.dirname(os.path.abspath(__file__))
SYM={}; BANK={}
for l in open(ROOT+'.sym'):
    a,n=l.split(); SYM[n]=int(a[3:],16); BANK[n]=int(a[:2],16)
K={n[5:]:v for n,v in SYM.items() if n.startswith('kind_')}
CRAWLER,FLY,BRUTE,NEEDLEFLY,SMOKE,WEAPON,LAMP,GREAT,FIRE,CACHE,LANTERN=(K[n] for n in 'crawler fly brute needle_fly smoke weapon lamp great_lamp great_lamp_fire wax_cache lantern'.split())
FISTS=17; BLADES={*range(8),FISTS}    # by weapon number; the rest are guns
FIGHT,AMBUSH,FORK,TREASURE,TRIAL,LAMPS,ENTRANCE,SHRINE,BOSS,REST,CHANDLER,CHASE,CROSSING,OPENING=range(14)
F=dict(kind=0,x=1,y=2,dir=3,hits=4,timer=5,state=6,flash=7,knock=8,kdir=9,cut=10,flag=11,vy=12,wait=13,rest=14,open=15)
SWAPPED={'a':'b','b':'a'}
THROWN=[]
def keep(e): THROWN.append(e.exc_value or e.exc_type())
sys.unraisablehook=keep
class HookError(Exception): pass
class PyBoy(pyboy.PyBoy):
    "PyBoy goes on when a hook throws, and only logs it. This one stops at the end of that frame and raises it"
    def tick(s,count=1,render=True,sound=True):
        on=True
        for left in range(count-1,-1,-1):
            on=super().tick(1,render and not left,sound and not left)
            if THROWN:
                e=THROWN[0]; THROWN.clear(); at=traceback.extract_tb(e.__traceback__)[-1]
                raise HookError(f'{type(e).__name__} in a hook: {e}, {at.name} at {os.path.basename(at.filename)}:{at.lineno}') from e
        return on
class G:
    def __init__(s,ram=None,boot=120,rom=None):
        s.p=PyBoy(rom or ROOT+'.gbc',window='null',cgb=True,sound_emulated=False,ram_file=io.BytesIO(ram) if ram else None)
        s.p.set_emulation_speed(0); s.held=set(); s.t=0; s.shots=[]; s.q=[]; s.logic=0
        s.p.hook_register(0,SYM['after_vblank'],G.flush,s)
        if boot>=100 and 'pg_enter' in SYM:
            s.p.tick(90,True)
            s.p.button('start')
            boot-=90
        s.p.tick(boot,True)
    def flush(s):
        "tick() ends while the game may be mid-frame, so writes wait until its logic is done"
        s.logic+=1
        for at,v in s.q: s.p.memory[at]=v
        s.q=[]; s.snap=s.p.memory[0xC000:0xCA00]
    def m(s,at): return s.snap[at-0xC000] if 0xC000<=at<0xCA00 else s.p.memory[at]
    def r(s,n,o=0): return s.m(SYM[n]+o)
    def w(s,n,v,o=0): s.q.append((SYM[n]+o,v&255))
    def hold(s,*k):
        # The proofs were written when A jumped and B slashed: in the first layout 'a' is the jump, 'b' the slash.
        k=set(k)
        if s.r('layout')==0: k={SWAPPED.get(x,x) for x in k}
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
        if 'why' in SYM: s.q.append((SYM['why']+i,0))
        for b,v in ((0,255),(3,255),(4,i*8 if i<7 else 255),(7,1),(8,1),(13,255)): s.q.append((0xDC00+i*16+b,v))
        for f,v in dict(kind=kind,x=x,y=y,hits=hits,dir=dir,rest=rest).items(): s.a(i,f,v)
    def door(s,room,flip=0,side=0,kind=0,reward=0,exits=(0,0,0,0),area=None,state=0,offer=(255,)*4,signs=(0,)*4):
        """steps through a door to any room, in at `side`. The run takes it for the node he is in, whose `run_state` becomes
        `state`. `exits` 255 is shut"""
        s.w('run_room',room); s.w('run_flip',flip); s.w('run_arrive',side); s.w('run_kind',kind); s.w('run_reward',reward); s.w('run_smoke_here',0); s.w('run_state',state,s.r('run_node'))
        for i in range(4): s.w('run_exits',exits[i],i); s.w('run_locks',0,i); s.w('run_offer',offer[i],i); s.w('run_signs',signs[i],i)
        if area is not None: s.w('run_area',area)
        s.w('begun',1); s.w('leave',0x81+side)
    def goto(s,room,x=None,y=None,**k):
        s.door(room,**k); s.step(45); s.w('dir',0); s.w('face',0)
        if x is not None: s.w('px',x); s.w('py',y); s.w('safe_x',x); s.w('safe_y',y); s.w('vy',0)
        s.step(20)
    def walk(s,to,side=1,wait=60):
        "through a door of the run itself, to node `to` or, from the opening or the Crossing, to 0x80 + an area"
        s.w('run_exits',to,side); s.w('run_locks',0,side); s.w('begun',1); s.w('leave',side+1); s.step(wait)
    def crossing(s,area=None):
        "from the opening to the Crossing, and through one of its doors. All but the first open only once a Great Lamp is lit"
        s.walk(0x80)
        if area is not None: node,side={1:(0,3),2:(0,2),3:(2,3),4:(2,1),5:(1,2)}[area]; s.w('lit',s.r('lit') if area==1 else 63); s.walk(node); s.walk(0x80+area,side)
    def nodes(s):
        "every node of this area, by number: its kind, and where its doors lead. Ends in the first"
        # These 30-frame teleports enumerate the planned rooms, never an
        # ambush between them. Hold the meeting count at its cap for the scan.
        visited=s.r('run_visited')
        if 'sh_room' in SYM: s.w('run_visited',(visited&63)|128)
        out={}; todo=[0]
        while todo:
            n=todo.pop(0)
            if n>=0x80 or n in out: continue
            s.w('leave',0); s.w('doors_on',0); s.walk(n,wait=0); i=0
            while (i<30 or s.r('leave') or s.r('shade_to')!=3) and i<90: s.step(1); i+=1
            assert s.r('run_node')==n,(n,s.info()); s.w('masks',s.r('masks_max')); out[n]=(s.r('run_kind'),[s.r('run_exits',i) for i in range(4)]); todo+=out[n][1]
        if 'sh_room' in SYM: s.w('run_visited',visited)
        s.walk(0); return out
    def wax(s,n='wax'): return int(''.join(str(s.r(n,i)) for i in range(4)))
    def info(s): return {n:s.r(n) for n in 'room px py vy ground masks glow resting run_area run_node lit stop inv'.split()}|dict(wax=s.wax())
    def sheet(s,path,cols=4,z=2):
        n=len(s.shots); R=-(-n//cols); im=Image.new('RGB',(cols*(160*z+6),R*(144*z+6)),'white')
        for i,a in enumerate(s.shots): im.paste(a.resize((160*z,144*z),0),((i%cols)*(160*z+6),(i//cols)*(144*z+6)))
        im.save(path if path.startswith('/') else HERE+'/'+path)
