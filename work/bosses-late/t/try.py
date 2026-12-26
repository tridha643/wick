from fight import *
import fight
boss=sys.argv[1]; flip=int(sys.argv[2]); x=int(sys.argv[3]); fighting=int(sys.argv[4]); n=int(sys.argv[5]); low=int(sys.argv[6]) if len(sys.argv)>6 else 0
g=B(boss,flip,x=x); L=Log(g); h=getattr(fight,boss.capitalize()+'Hero')(g); h.fight=bool(fighting); h.clash=fighting>1; lost=[]; last=5; t0=0
for i in range(n):
    if low and i==60: g.w('boss_low',1)
    h.frame(); g.step(1); m=g.c('masks')
    if m<last: lost.append((i,'st',g.c('boss_state'),'k',g.c('late_kind') if boss=='moth' else g.c('snuf_last'),'x',h.x(),'rig',g.c('rig_x_2'),g.c('rig_y_2'),'fl',g.c('rig_flags'),'near',[(q[0]//16-h.x(),q[1]//16-g.c('py')) for q in h.things() if abs(q[0]//16+4-h.x())<24]))
    last=m
    if m<3: g.w('masks',5); last=5
    if g.c('boss_phase')!=2: break
print('frames',i+1,'%.0f s'%(i/60),'hurts',len(lost),'hp',g.hp(),'half at',next((r['n'] for r in L.rows if r['low']),None)); [print('  ',*l) for l in lost[:14]]
op=[r['n'] for r in L.rows if r['flags']&2]; runs=[]
for f in op:
    if runs and f-runs[-1][1]<=2: runs[-1][1]=f
    else: runs.append([f,f])
print('openings',[(a,b-a+1) for a,b in runs][:20],'busiest',max(g.lines[60:]))
