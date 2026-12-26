from fight import *
flip,a,b,ev=map(int,sys.argv[1:5]); hp=int(sys.argv[5]) if len(sys.argv)>5 else 29
g=B('snuffer',flip,x=100); L=Log(g); h=SnufferHero(g); h.clash=True; g.step(300); g.w('boss_hp',hp); g.w('boss_hp',0,1) if 0 else None
g.p.memory[SYM['boss_hp']+1]=0; g.w('boss_low',1); g0=g.t; s=None
for i in range(b):
    h.frame() if g.c('boss_phase')==2 else g.hold(); g.step(1)
    if g.c('snuf_end') and s is None: s=i; print('finale from',i)
    if s is not None and i-s>=a and (i-s-a)%ev==0: g.shot()
g.sheet('/tmp/late/t/look.png',8,1); print([x for x in L.snd if x[0]>300][-30:], 'phase',g.c('boss_phase'),'end',g.c('snuf_end'),'room',g.c('room'),'masks',g.c('masks'))
