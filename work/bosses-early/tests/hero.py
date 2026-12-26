from bl import *
from klib import G
SND=[x for l in __import__('re').search(r'IDS[^=]*= \[(.*?)\n\]',open(WORK+'/knight_sfx_world.blood').read(),16)[1].split('\n') for x in __import__('re').findall(r'"(.*?)"',l.split('//')[0])]
class Log:
    """What happened on every logic frame of a fight."""
    def __init__(s,g):
        s.g=g; s.rows=[]; s.sight=[]; s.across=[]; s.snd=[]; s.n=0; s.late=[]; s.t0=0; s.miss=0; s.fc=0; s.ran=0
        m=g.p.memory; reg=g.p.register_file
        def cam(_):
            s.n+=1; pt=bytes(m[0xC4C0:0xC500]); th=bytes(m[0xDA80:0xDB00])
            s.sight.append(any(m[0xCE60+k]!=255 and -8<m[0xCE01+k*8]-m[SYM['cam_x']]<168 and m[0xCE03+k*8]<176 for k in range(4)))
            s.across.append([m[0xCE01+k*8]-m[SYM['cam_x']] if m[0xCE60+k]!=255 else 999 for k in range(4)])
            s.rows.append((s.n,m[SYM['boss_state']],[pt[i*8:i*8+5] for i in range(8)],[th[i*16:i*16+10] for i in range(8)],m[SYM['px']],m[SYM['py']],m[SYM['masks']],m[SYM['boss_hp']]|m[SYM['boss_hp']+1]<<8,m[SYM['boss_low']],m[SYM['cam_x']],m[SYM['cam_y']],m[SYM['rig_flags']] if 'rig_flags' in SYM else 0))
        g.p.hook_register(BANK['camera'],SYM['camera'],cam,None)
        g.p.hook_register(0,SYM['sfx_world'],lambda _: s.snd.append((s.n+1,SND[reg.A] if reg.A<len(SND) else reg.A)),None)
        # boss time: from boss_update to throws_update less, by lines
        s.a=0; s.cost=[]
        def st(_): s.a=m[0xFF44]+0; s.ran=1
        def en(_): s.cost.append((m[0xFF44]-s.a)%154)
        g.p.hook_register(BANK['boss_update'],SYM['boss_update'],st,None)
        g.p.hook_register(BANK['throws_update'],SYM['throws_update'],en,None)
        def wf(_):
            f=g.p.frame_count; s.late.append((m[0xFF44]-144)%154); s.miss+=bool(s.fc and f-s.fc>1 and s.ran); s.fc=f; s.ran=0
        g.p.hook_register(0,SYM['wait_frame'],wf,None)
class Hero:
    """Keys for one frame. Presses are edges, so `tap` lets go in between."""
    def __init__(s,g): s.g=g; s.cool=0; s.t=0; s.rolling=0; s.queue=[]; s.held=(); s.stat={}
    def v(s,n,o=0): return s.g.p.memory[SYM[n]+o]
    def x(s): return s.v('px')+8
    def seen(s,r): return True
    def roll(s,d): s.queue=[('down','a',d)]*3+[(d,)]*4
    def go(s,x,near=3):
        d=x-s.x(); return () if abs(d)<=near else ('right',) if d>0 else ('left',)
    def face(s,x): return ('right',) if x>s.x() else ('left',)
    def slash(s,x=None,up=False):
        if s.cool>0: return ()
        s.cool=9; k=('b','up') if up else ('b',)
        need=x is not None and (s.v('face')==0)!=(x>s.x())
        s.queue=[s.face(x)]*2+[k]*2 if need else [k]*2+[()]*1
        return s.queue.pop(0)
    def jump(s,n=14,d=()): s.queue=[('a',*d)]*n+[d]*2
    def steady(s,keys):
        """A quick second step is a dash now. These bots walk and roll, so they wait for the first tap to run out."""
        for side,bit in (('right',1),('left',2)):
            if side in keys and side not in s.held and 'down' not in keys and s.v('tap_wait') and s.v('tap_side')==bit: keys=tuple(k for k in keys if k!=side)
        s.held=keys; return keys
    def frame(s):
        s.t+=1; s.cool-=1
        if s.queue: k=s.queue.pop(0)
        else: k=s.think() or ()
        s.g.hold(*s.steady(k))
    def think(s): return ()
