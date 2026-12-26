"""Interrupt each frame of an attack cycle, including repeats and special poses.
Inject the engine handoff at wait_frame. The real launch isn't in this engine.
"""
from water import flooded
from lab import *
import collections

air = {'fly':40,'needle_fly':40,'wisp':34,'lit_wisp':34,'diver':72,'dropper':64,'tough_dropper':64}
hover = {'wisp','lit_wisp','fly','needle_fly','diver'}
cases = ['crawler','brute','fly','needle_fly'] + NAMES + ['water','acolyte_roll','tough_acolyte_roll','wisp_slip']
def begin(case):
    if case == 'water': return flooded('the sump',0)
    g = lab(4,110,176)
    g.w('waves',0)
    g.clear()
    for y in range(1,13):
        for x in range(1,g.r('room_w')-1):
            g.q.append((0xC700+16*y+x,0 if y<12 else 128))
    n = case.removesuffix('_roll').removesuffix('_slip')
    gap = 6 if n in ('diver','dropper','tough_dropper') else 26 if n!='wisp' or case.endswith('slip') else 52
    g.put(0,K[n],110+gap,176-air.get(n,0),80,1,rest=20)
    g.w('quiet',0)
    g.w('inv',255)
    g.step(3)
    if case.endswith(('roll','slip')):
        g.press('right','b',n=3)
        assert g.a(0,'state')==7 or g.p.memory[0xDD02], (case,state(g))
    return g

def lift(g):
    if not g.inject: return
    g.inject=False
    m = g.p.memory
    g.before = m[0xC406]
    m[0xC402] = max(16,m[0xC402]-40)
    m[0xC406] = 0
    m[0xC40F] = 44
    m[0xDD0D] = 0

def recover(g, case):
    g.inject = True
    g.w('inv',255)
    kind = g.a(0,'kind')
    landed = False
    for f in range(361):
        if f==220: g.w('inv',255)
        g.p.tick(1,False)
        st,x,y,opened = state(g)
        assert g.a(0,'kind')==kind and x<=g.r('room_right') and y<=g.r('room_bottom'), ('lost',f,state(g))
        if f==0: assert not g.inject and opened==44
        if opened: assert st==0, ('attacked during stun',f,state(g))
        if y%16==0 and g.m(0xC700+(y//16+1)*16+(x+8)//16) in (1,128,129,133): landed=True
        if st==2:
            assert landed or case.removesuffix('_slip') in hover, ('no landing',f,state(g))
            return f
    raise AssertionError(('no rush',state(g),g.info()))

def run(case):
    g=begin(case)
    if not hasattr(g,'inject'):
        g.inject=False
        g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],lift,g)
    worst=0
    seen=collections.Counter()
    bad=[]
    for at in range(400):
        marker=io.BytesIO()
        g.p.save_state(marker)
        try: worst=max(worst,recover(g,case))
        except AssertionError as e: bad.append((at,g.before,str(e)))
        seen[g.before]+=1
        marker.seek(0)
        g.p.load_state(marker)
        g.q=[]
        g.w('inv',255)
        g.step()
        if seen[2] and g.before in (0,7) and (seen[3] or seen[4]): break
    assert seen[1] and seen[2] and at<399,(case,seen)
    print(case,sum(seen.values()),dict(seen),'worst',worst,'failed',len(bad),bad[:2],flush=True)
    return len(bad)

if __name__=='__main__':
    i,n=map(int,sys.argv[1:3])
    failures=[run(case) for case in (sys.argv[3:] or cases)[i::n]]
    sys.exit(any(failures))
