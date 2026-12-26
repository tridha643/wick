from fight import *
import fight
flip,x,a,b=map(int,sys.argv[1:5]); low=int(sys.argv[5]) if len(sys.argv)>5 else 0
g=B('moth',flip,x=x); L=Log(g); h=MothHero(g); h.fight=False
for i in range(b):
    if low and i==60: g.w('boss_low',1)
    h.frame(); g.step(1)
    if g.c('masks')<3: g.w('masks',5)
    if i>=a and i%2==0: print(i,h.last,'x',h.x(),'py',g.c('py'),'sp',g.c('speed'),'roll',g.c('roll_time'),g.c('roll_wait'),'inv',g.c('inv'),'m',g.c('masks'),'T',[(q[0]//16+4-h.x(),q[1]//16-g.c('py')) for q in h.things()])
print({n:g.c(n) for n in 'boss_state late_kind late_side late_goal late_wait rig_x_2 rig_y_2 cam_x px late_beat late_plan rig_done rig_time throws_n boss_phase'.split()})
