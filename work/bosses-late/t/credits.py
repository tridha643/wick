"""credits.py [flip]: the last blow, the ending, Start on the credits, and the room the next candle wakes in."""
from fight import *
def to_credits(flip=0,x=100):
    "A fight taken to its last tenth, then to the credits page."
    g=B('snuffer',flip,x=x); h=SnufferHero(g); h.clash=True; g.step(300)
    g.w('boss_hp',40); g.w('boss_hp',0,1); g.w('boss_low',1)
    for i in range(6000):
        if g.c('page_up'): return g,h
        h.frame() if g.c('boss_phase')==2 else g.hold(); g.step(1)
        if g.c('masks')<3: g.w('masks',5)
    raise AssertionError('no credits: phase %d end %d hp %d'%(g.c('boss_phase'),g.c('snuf_end'),g.hp()))
if __name__=='__main__':
    flip=int(sys.argv[1]) if len(sys.argv)>1 else 0; g,h=to_credits(flip); g.hold(); g.step(80); g.shot()
    g.press('start',n=4)
    for i in range(14): g.step(10); g.shot()
    g.press('right',n=60); g.shot(); g.hold('b'); g.step(4); g.shot(); g.sheet(OUT+'/credits%d.png'%flip,6,2)
    print({n:g.c(n) for n in 'room boss boss_phase boss_state boss_low split page_up worn_bg worn_obj white speed px py cam_x cam_y room_flip bg_on bg_busy bg_wiped send_rows masks glow resting snuf_end inv stop slow leave lost burned'.split()}, 'LCDC',bin(g.p.memory[0xFF40]),'WY',g.p.memory[0xFF4A])
