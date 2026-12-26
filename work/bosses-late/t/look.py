from late import *
boss=sys.argv[1]; n=int(sys.argv[2]); every=int(sys.argv[3]); g=B(boss,god=True,x=int(sys.argv[4]) if len(sys.argv)>4 else 100)
low=int(sys.argv[5]) if len(sys.argv)>5 else 0; skip=int(sys.argv[6]) if len(sys.argv)>6 else 0
g.tick(skip)
if low: g.w('boss_low',1)
for i in range(n): 
    g.tick(1); 
    if i%every==0: g.shot()
g.sheet('/tmp/late/t/look.png',8,1); print('busiest',max(g.lines[60:]),'phase',g.c('boss_phase'),'state',g.c('boss_state'),'rig',g.c('rig_x_2'),g.c('rig_y_2'),'px',g.c('px'),'room',g.c('room'),g.num,'hp',g.hp())
