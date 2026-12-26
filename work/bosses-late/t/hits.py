"""hits.py BOSS FLIP X LOW [frames] [every] [back]: a dodging hero, and the frames before each hit he took."""
from fight import *; import fight
boss=sys.argv[1]; flip,x,low=map(int,sys.argv[2:5]); n=int(sys.argv[5]) if len(sys.argv)>5 else 3000; ev=int(sys.argv[6]) if len(sys.argv)>6 else 6; back=int(sys.argv[7]) if len(sys.argv)>7 else 60
g=B(boss,flip,x=x); L=Log(g); h=getattr(fight,boss.capitalize()+'Hero')(g); h.fight=False; last=5; K=[]
for i in range(n):
    if low and i==60: g.w('boss_low',1)
    h.frame(); k=h.last; g.step(1); m=g.c('masks')
    K.append((i,h.x(),g.c('py'),'/'.join(k),g.c('roll_time'),g.c('roll_wait'),g.c('stop'),g.c('rig_x_2'),g.c('rig_time'),g.c('rig_flags'),bin(g.c('rig_hurts'))[2:],[(p,q[1],q[2],q[3],q[4]) for p,q in enumerate(L.rows[-1]['parts']) if q[0]&1],[(t[1]-h.x()+8,t[3],s8(t[5])) for t in L.rows[-1]['throws'] if t[0]]))
    if m<last:
        print('--- hit at',i,'kind',g.c('snuf_last') if boss=='snuffer' else g.c('late_kind')); [print('  ',*r) for r in K[-back::ev]+K[-3:]]
    last=m
    if m<3: g.w('masks',5); last=5
print([s for s in L.snd][-20:])
