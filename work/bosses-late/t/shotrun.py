from fight import *
import fight
boss=sys.argv[1]; flip,x,a,b,ev=map(int,sys.argv[2:7]); mode=int(sys.argv[7])
g=B(boss,flip,x=x); h=getattr(fight,boss.capitalize()+'Hero')(g); h.fight=mode>0; h.clash=mode>1
for i in range(b):
    h.frame(); g.step(1)
    if g.c('masks')<3: g.w('masks',5)
    if i>=a and (i-a)%ev==0: g.shot()
g.sheet('/tmp/late/t/look.png',8,1)
