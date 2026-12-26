"""white.py FLIP: every frame from the last of the four lights to the first blow."""
from fight import *
flip=int(sys.argv[1]); g=B('snuffer',flip,x=100); h=SnufferHero(g); h.clash=True; h.fight=True; g.step(300); g.w('boss_hp',40); g.w('boss_hp',0,1); g.w('boss_low',1); n=0
for i in range(6000):
    h.frame() if g.c('boss_phase')==2 and g.c('snuf_end')<3 else g.hold(); g.step(1); g.shot(); g.shots=g.shots[-5:] if not n else g.shots
    if g.c('snuf_end')==3: n+=1
    if n>34: break
g.sheet(OUT+'/white%d.png'%flip,8,1)
