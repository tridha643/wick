from late import *; import re
SND=[s.strip() for s in re.search(r'IDS[^=]*= \[(.*?)\]',open('/tmp/late/knight_sfx_world.blood').read(),16)[1].replace('"','').replace('\n',' ').split(',') if s.strip()]
s8=lambda v:v-256*(v>127)
class Log:
    """What happened on every logic frame of a fight."""
    def __init__(s,g):
        s.g=g; s.rows=[]; s.snd=[]; s.n=0; m=g.p.memory; reg=g.p.register_file; V=lambda n:m[SYM[n]]
        def cam(_):
            s.n+=1; pt=bytes(m[0xC4C0:0xC500]); th=bytes(m[0xDA80:0xDB00])
            s.rows.append(dict(n=s.n,state=V('boss_state'),parts=[pt[i*8:i*8+5] for i in range(8)],throws=[th[i*16:i*16+10] for i in range(8)],px=V('px'),py=V('py'),masks=V('masks'),hp=V('boss_hp')|m[SYM['boss_hp']+1]<<8,low=V('boss_low'),cx=V('cam_x'),cy=V('cam_y'),flags=V('rig_flags'),phase=V('boss_phase')))
        g.p.hook_register(BANK['camera'],SYM['camera'],cam,None)
        g.p.hook_register(0,SYM['sfx_world'],lambda _: s.snd.append((s.n+1,SND[reg.A] if reg.A<len(SND) else reg.A)),None)
class Hero:
    """Keys for one frame. Presses are edges, so slashes let go in between."""
    def __init__(s,g): s.g=g; s.cool=0; s.t=0; s.queue=[]; s.fight=True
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
    def jump(s,n=14,d=()): s.queue=[('a',*d)]*n+[d]*2; return s.queue.pop(0)
    def frame(s):
        s.t+=1; s.cool-=1
        if s.v('stop')==0 or not s.queue: k=s.queue.pop(0) if s.queue else (s.think() or ()); s.last=k
        else: k=s.last
        s.g.hold(*k)
    def things(s,only=lambda q:True):
        v=s.v; T=[]
        for i in range(8):
            q=[v('throws',i*16+j) for j in range(9)]
            if q[0] and only(q): T.append([q[1]*16+(q[2]>>4),q[3]*16+(q[4]>>4),s8(q[5]),s8(q[6]),q[7]])
        return T
    def dodge(s,lo,hi,extra=()):
        """Plays the next 60 frames of standing, walking or rolling, and takes the one that's hit least."""
        T=s.things()+list(extra); x0=s.x(); sp=s.v('speed'); way=1 if s.v('dir')==0 else -1; py=s.v('py')
        P=[]
        for t in T:
            q=list(t); path=[]
            for f in range(60):
                if q[4]&1 and q[3]<60: q[3]+=2
                q[0]+=q[2]; q[1]+=q[3]; path.append((q[0]/16+4,q[1]/16))
            P.append(path)
        def risk(kind,d,n):
            x=x0; v=sp if d==way else 0; bad=0
            for f in range(60):
                if kind=='roll' and f<24: x+=d*(3 if f<11 else 2); safe=True
                else:
                    v=min(21,max(8,v+3)) if kind=='walk' and d and f<n else max(0,v-9); x+=d*v/16; safe=False
                if x<lo or x>hi: bad+=30; x=max(lo,min(hi,x))
                if not safe:
                    for p in P:
                        if py-4<p[f][1]+15 and p[f][1]+4<py+17 and abs(p[f][0]-x)<9: bad+=60-f
            return bad
        opt=[('stand',0,0)]+[('walk',d,n) for n in(5,10,16,24,34,46) for d in(1,-1)]
        if s.ready(): opt+=[('roll',1,0),('roll',-1,0)]
        r=[(risk(*o),k,o) for k,o in enumerate(opt)]; b=min(r)[2]
        if b[0]=='stand': return ()
        w='right' if b[1]>0 else 'left'
        return s.roll(w) if b[0]=='roll' else (w,)
class MothHero(Hero):
    LO,HI=88,168
    def think(s):
        v=s.v; x=s.x(); hx=v('rig_x_2'); hy=v('rig_y_2'); kind=v('late_kind'); state=v('boss_state'); d=hx-x
        if v('boss_phase')!=2: return ()
        if v('rig_flags')&2:                                     # open: get to it and strike
            if not s.fight: return ()
            if abs(d)>26: return s.go(hx,22)
            return s.slash(hx)
        if v('rig_hurts'):
            if s.fight and s.clash and abs(d)<34 and hy>108: return s.slash(hx)
            if s.ready() and abs(d)<44 and hy>92: return s.roll('right' if x<128 else 'left')
            return ()
        if s.things(): return s.dodge(s.LO-3,s.HI+3)
        if v('late_push_wait'):
            t='right' if d>0 else 'left'
            if s.ready() and (x<s.LO+10 or x>s.HI-10): return s.roll(t)
            return (t,) if abs(d)>12 else ()
        if state and kind in (0,4) and s.LO<x<s.HI: return ()
        return s.go(108 if x<128 else 148,8)
    clash=False
class SnufferHero(Hero):
    LO,HI=30,226; clash=False
    def away(s,x): return 'left' if (s.x()<x and s.x()>s.LO+30) or s.x()>s.HI-30 else 'right'
    def think(s):
        v=s.v; x=s.x(); end=v('snuf_end')
        if v('boss_phase')!=2: return ()
        if end==3:
            hx=v('rig_x_2'); return s.go(hx,16) if abs(hx-x)>18 else s.slash(hx)
        for t in s.things():                                     # an echo
            d=t[0]//16+8-x; near=(d<0)==(t[2]>0)
            if near and abs(d)<60:
                if s.fight and s.clash: return s.slash(x+d) if abs(d)<38 else s.face(x+d) if (v('face')==0)!=(d>0) else ()
                if abs(d)<34 and s.ready(): return s.roll('right' if d>0 else 'left')
                return ()
        fl=v('rig_flags'); hurts=v('rig_hurts'); kind=v('snuf_last'); cap=v('rig_parts',9); lh=v('rig_parts',25); rh=v('rig_parts',33)
        if fl&2:
            if not s.fight: return ()
            t=cap if v('rig_soft')&2 else min(lh,rh,key=lambda q:abs(q-x))
            return s.go(t,18) if abs(t-x)>24 else s.slash(t)
        if hurts&24:
            n=min(lh,rh,key=lambda q:abs(q-x))
            if s.fight and s.clash and abs(n-x)<34: return s.slash(n)
            if abs(n-x)<46 and s.ready(): return s.roll('right' if n>x and x<200 or x<56 else 'left')
            return ()
        if hurts&6: return s.roll(s.away(cap)) if abs(cap-x)<30 and s.ready() else (s.away(cap),) if abs(cap-x)<34 else ()
        if v('rig_soft')&8 and s.fight: 
            return s.go(lh,16) if abs(lh-x)>22 else s.slash(lh)
        if v('snuf_kind')==0 and v('boss_state')==0 and abs(cap-x)<40 and v('rig_parts',11)<130 and not fl&4 and v('rig_time')<10:   # it's about to fall
            return (s.away(v('rig_spot')),)
        if v('snuf_kind')==0 and abs(v('rig_spot')-x)<34 and not fl&4 and v('rig_parts',8+3)<150 and v('rig_left')>5 and v('boss_state')==0: return (s.away(v('rig_spot')),)
        return s.go(max(60,min(196,x)),2)
