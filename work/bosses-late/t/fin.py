"""fin.py FLIP FROM FRAMES EVERY [FROM_BLACK]: a sheet of the finale and the ending, FROM frames after it begins."""
from fight import *
flip,a,b,ev=map(int,sys.argv[1:5]); g=B('snuffer',flip,x=100); L=Log(g); h=SnufferHero(g); h.clash=True; g.step(300)
g.w('boss_hp',40); g.w('boss_hp',0,1); g.w('boss_low',1); s=None; path=OUT+'/fin%d.png'%flip
since=int(sys.argv[5]) if len(sys.argv)>5 else 1                 # count from this value of snuf_end instead
for i in range(6000):
    h.frame() if g.c('boss_phase')==2 else g.hold(); g.step(1)
    if g.c('snuf_end')>=since and s is None: s=i; print('from frame',i)
    if s is not None and i-s>=a:
        if (i-s-a)%ev==0: g.shot()
        if i-s>=a+b: break
g.sheet(path,8,1); print(path,L.snd[-20:],'phase',g.c('boss_phase'),'end',g.c('snuf_end'),'room',g.c('room'),'masks',g.c('masks'))
