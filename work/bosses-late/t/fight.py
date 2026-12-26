from late import *; import re, numpy as np
SND=[x for l in re.search(r'IDS[^=]*= \[(.*?)\n\]',open(WORK+'/knight_sfx_world.blood').read(),16)[1].split('\n') for x in re.findall(r'"(.*?)"',l.split('//')[0])]
s8=lambda v:v-256*(v>127)
class Log:
    """What happened on every logic frame of a fight."""
    def __init__(s,g):
        s.g=g; s.rows=[]; s.snd=[]; s.n=0; m=g.p.memory; reg=g.p.register_file; V=lambda n:m[SYM[n]]
        def cam(_):
            s.n+=1; pt=bytes(m[0xC4C0:0xC500]); th=bytes(m[0xDA80:0xDB00])
            s.rows.append(dict(n=s.n,state=V('boss_state'),parts=[pt[i*8:i*8+5] for i in range(8)],throws=[th[i*16:i*16+10] for i in range(8)],px=V('px'),py=V('py'),masks=V('masks'),hp=V('boss_hp')|m[SYM['boss_hp']+1]<<8,low=V('boss_low'),cx=V('cam_x'),cy=V('cam_y'),flags=V('rig_flags'),phase=V('boss_phase'),end=V('snuf_end') if g.boss=='snuffer' else 0,kind=V('snuf_kind') if g.boss=='snuffer' else V('late_kind'),at=[(m[SYM['rig_parts']+k*8+1],m[SYM['rig_parts']+k*8+3],m[SYM['rig_shown']+k]) for k in range(6)]))
        g.p.hook_register(BANK['camera'],SYM['camera'],cam,None)
        g.p.hook_register(0,SYM['sfx_world'],lambda _: s.snd.append((s.n+1,SND[reg.A] if reg.A<len(SND) else reg.A)),None)
class Hero:
    """Keys for one frame. Presses are edges, so slashes let go in between."""
    def __init__(s,g): s.g=g; s.cool=0; s.t=0; s.queue=[]; s.held=(); s.fight=True
    def v(s,n,o=0): return s.g.p.memory[SYM[n]+o]
    def x(s): return s.v('px')+8
    def ready(s): return s.v('roll_time')==0 and s.v('roll_wait')==0 and s.v('ground')
    def roll(s,d): s.queue=[('down','a',d)]*3+[(d,)]*3; return s.queue.pop(0)
    def go(s,x,near=3):
        d=x-s.x(); return () if abs(d)<=near else ('right',) if d>0 else ('left',)
    def face(s,x): return ('right',) if x>s.x() else ('left',)
    def slash(s,x=None,up=False):
        if s.cool>0: return ()
        s.cool=9; k=('b','up') if up else ('b',)
        need=x is not None and (s.v('face')==0)!=(x>s.x())
        s.queue=[s.face(x)]*2+[k]*2 if need else [k]*2+[()]
        return s.queue.pop(0)
    def ahead(s,bank):
        "The steps left in the move being played: (frames until it starts, flags, hurts, soft, cue). What a player who has seen it once knows."
        m=s.g.p.memory; b=BANK[bank]; v=s.v; low=v('boss_low'); t=v('rig_time'); at=v('rig_at')|v('rig_at',1)<<8; out=[(0,v('rig_flags'),v('rig_hurts'),v('rig_soft'),0)]
        for _ in range(v('rig_left')):
            q=[m[b,at+i] for i in range(17)]; at+=17; out.append((t,q[3],q[10],q[11],q[13])); t+=q[14] if low and q[14] else q[0]
        return out
    def jump(s,n=14,d=()): s.queue=[('a',*d)]*n+[d]*2; return s.queue.pop(0)
    def steady(s,keys):
        """A quick second step is a dash now. These bots walk and roll, so they wait for the first tap to run out."""
        for side,bit in (('right',1),('left',2)):
            if side in keys and side not in s.held and 'down' not in keys and s.v('tap_wait') and s.v('tap_side')==bit: keys=tuple(k for k in keys if k!=side)
        s.held=keys; return keys
    def frame(s):
        s.t+=1; s.cool-=1
        if s.v('stop')==0 or not s.queue: k=s.queue.pop(0) if s.queue else (s.think() or ()); s.last=k
        else: k=s.last
        s.g.hold(*s.steady(k))
    def things(s,only=lambda q:True):
        v=s.v; T=[]
        for i in range(8):
            q=[v('throws',i*16+j) for j in range(10)]
            if q[0] and only(q): T.append([q[1]*16+(q[2]>>4),q[3]*16+(q[4]>>4),s8(q[5]),s8(q[6]),q[7],13 if q[9]&16 else 6,q[0]])
        return T
    def dodge(s,lo,hi,roll_costs=0,n=100):
        """Tries walking to every spot between lo and hi, now or a little later, and rolling, against where every throw will be for
        the next n frames. Takes the way that's hit least, and latest."""
        T=s.things()
        if not T: return ()
        x0=s.x(); v0=s.v('speed')/16*(1 if s.v('dir')==0 else -1); py=s.v('py'); f=np.arange(1,n+1)
        P=[]
        for q in T:                                              # each throw's middle and top, frame by frame
            vy=np.minimum(q[3]+2*f,60) if q[4]&1 else np.full(n,q[3]); P.append((np.floor((q[0]+q[2]*f)/16)+1,(q[1]+np.cumsum(vy))/16+5,q[5],q[6]))
        def walk(x,v,to,wait,k):
            out=[]
            for i in range(k):
                d=to-x
                if i>=wait and abs(d)>2: w=1 if d>0 else -1; v=w*min(1.31,max(.5,abs(v)+.19)) if v*w>=0 else 0
                else: v=max(0,abs(v)-.56)*(1 if v>0 else -1)
                x+=v; out.append(x)
            return out
        opts=[((),x0,0)]+[('w',to,wait) for to in range(lo,hi+1,5) for wait in (0,12,26)]
        if s.ready(): opts+=[('r',d,to) for d in(1,-1) for to in(0,-24,24)]
        best=None
        for k,o in enumerate(opts):
            if o[0]=='r':
                r=[x0+o[1]*(3*i if i<=11 else 33+2*(i-11)) for i in range(1,25)]; X=np.array(r+walk(r[-1],0,r[-1]+o[2],0,n-24)); safe=24; cost=roll_costs
            else: X=np.array(walk(x0,v0,o[1],o[2],n)); safe=0; cost=.01*abs(o[1]-x0)
            if X.min()<lo-2 or X.max()>hi+2: cost+=1000
            for tx,ty,w,life in P:                               # a pixel to spare on each side
                hit=(tx+w>X-5)&(tx<X+5)&(ty+9>py-4)&(ty<py+16)&(f<life); hit[:safe]=False
                if hit.any(): cost+=2*n-int(hit.argmax())+int(hit.sum())
            if best is None or cost<best[0]: best=(cost,k,o)
        o=best[2]
        if o[0]=='r': return s.roll('right' if o[1]>0 else 'left')
        if o[0]=='w' and o[2]==0 and abs(o[1]-x0)>2: return ('right',) if o[1]>x0 else ('left',)
        return ()
class MothHero(Hero):
    LO,HI=88,168                                                 # where he likes to stand; FLOOR is all of it between the thorns
    FLOOR=(80,176)
    def think(s):
        v=s.v; x=s.x(); hx=v('rig_x_2'); hy=v('rig_y_2'); kind=v('late_kind'); state=v('boss_state'); d=hx-x
        if v('boss_phase')!=2: return ()
        if v('rig_flags')&2:                                     # open: get to it and strike
            if not s.fight: return ()
            if abs(d)>26: return s.go(hx,22)
            return s.slash(hx)
        if v('rig_hurts'):
            if s.fight and s.clash and abs(d)<34 and hy>108: return s.slash(hx)
            if s.ready() and abs(d)<44 and hy>92 and not 121<x<135: return s.roll('right' if x<128 else 'left')
            return s.dodge(*s.FLOOR,500)
        if s.things(): return s.dodge(*s.FLOOR,300 if kind in(0,4) else 40)
        if v('late_push_wait'):
            t='right' if d>0 else 'left'
            if s.ready() and (x<s.LO+10 or x>s.HI-10): return s.roll(t)
            return (t,) if abs(d)>12 else ()
        if 116<x<140: return s.go(108 if x<128 else 148)          # a roll from the very middle ends in thorns, either way
        if state and kind in (0,4) and s.LO<x<s.HI: return ()
        return s.go(108 if x<128 else 148,8)
    clash=False
class SnufferHero(Hero):
    clash=False; run=None
    def out(s,x): return 'right' if x<128 else 'left'            # towards the side with more room
    def think(s):
        v=s.v; x=s.x(); end=v('snuf_end')
        if v('boss_phase')!=2: return ()
        if end==3:
            hx=v('rig_x_2'); return s.go(hx,16) if abs(hx-x)>18 else s.slash(hx)
        if end or v('boss_state')==3: return s.go(max(60,min(196,x)),2)
        fl=v('rig_flags'); kind=v('snuf_kind'); cap=v('rig_parts',9); lh=v('rig_parts',25); rh=v('rig_parts',33); A=s.ahead('snuf_think')
        # A roll ends as soon as he leaves a side ledge. Walk off before the clap.
        if not s.fight and v("py")<144 and v("ground"): return s.go(128)
        for t in s.things():                                     # an echo on its way: send it back, roll through it, or jump it
            d=t[0]//16+8-x; near=(d<0)==(t[2]>0)
            if near and abs(d)<64:
                if s.fight and s.clash: return s.slash(x+d) if abs(d)<38 else s.face(x+d) if (v('face')==0)!=(d>0) else ()
                if s.ready(): return s.roll('right' if d>0 else 'left') if abs(d)<30 else ()
                return s.jump(20) if abs(d)<44 and v('ground') and not v('roll_time') else ()
        if fl&2 and s.fight:                                     # his cap or his hands are stuck
            t=cap if v('rig_soft')&2 else min(lh,rh,key=lambda q:abs(q-x))
            return s.go(t,18) if abs(t-x)>24 else s.slash(t)
        if v('rig_soft')&8 and s.fight: return s.go(lh,16) if abs(lh-x)>22 else s.slash(lh,up=True)
        hot=next((q[0] for q in A if q[2]),None); echo=next((q[0] for q in A if q[0] and q[4]==10),None)
        if s.clash and s.fight and kind in(0,1) and hot is not None: # a slash into the cap as it comes down, or a hand as it closes
            if kind==1: t=min(lh,rh,key=lambda q:abs(q-x)); return s.slash(t) if hot<=1 else s.face(t) if hot<20 and (v('face')==0)!=(t>x) else ()
            return s.slash(cap,up=True) if hot<=2 and abs(cap-x)<20 else s.go(cap,4) if hot>2 else ()
        if kind==0 and hot is not None:                          # the cap follows him, then falls: be on the run by then
            aim=[q[0] for q in A if q[1]&4 and q[0]<=hot]; lock=max(aim) if aim else 0
            if hot==0 or lock<9:
                if s.run is None: s.run=s.out(x)
                if (s.run=='right' and x>216) or (s.run=='left' and x<40): s.run=None; return ()
                return (s.run,)
        else: s.run=None
        if kind==1 and hot is not None:                          # the hands: through one of them as they start
            if hot<=2 and s.ready(): return s.roll(s.out(x))
            return ()
        if kind==2 and echo is not None and abs(rh-x)<44:        # an echo from right beside him: go through the hand it leaves
            if echo<=2 and s.ready(): return s.roll('right' if rh>x else 'left')
            if echo<=12 and not s.ready() and v('ground') and not v('roll_time'): return s.jump(20)
            return ()
        return s.go(max(60,min(196,x)),2)
