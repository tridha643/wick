"""gif.py boss OUT.gif [flip] [x] [seed]: a fight as the console shows it, at true speed. Its start, the change at half health, and the end.
Every third frame for 50 ms: exactly 60 a second, and odd, so whatever blinks every other frame still blinks."""
from bl import *
from importlib import import_module
START_S,BEFORE_S,AFTER_S,END_S,GONE_S=15,1.5,7,3.5,4.5
def record(b,flip,x,seed):
    g=B(b,flip,x=x); g.step(seed); h=getattr(import_module(b+'_hero'),b.capitalize()+'Hero')(g); h.plan=None; g.w('masks',5); shots=[]; low=dead=None
    if b=='drain': h.clash=True
    for f in range(9000):
        if f%3==0: shots.append((f,g.p.screen.image.convert('RGB').copy()))
        h.frame() if dead is None else g.hold(); g.step(1)
        if low is None and g.c('boss_low'): low=f
        if dead is None and g.c('boss_phase')!=2: dead=f
        if g.c('masks')<4: g.w('masks',5)
        if dead is not None and f>dead+GONE_S*60: break
    want=lambda f: f<START_S*60 or low-BEFORE_S*60<f<low+AFTER_S*60 or f>dead-END_S*60
    print(b,'won after %.0f s, half at %.0f s, shown'%(dead/60,low/60),sum(want(f) for f,_ in shots)/20,'s'); return [s for f,s in shots if want(f)]
def save(shots,path,z):
    # One set of colours for all of it, so that only what moved is stored.
    seen={}
    for s in shots[::4]:
        for n,c in s.getcolors(256): seen[c]=seen.get(c,0)+n
    best=sorted(seen,key=seen.get,reverse=True)[:250]; flat=Image.new('P',(1,1)); flat.putpalette(sum((list(c) for c in best),[])+list(best[0])*(256-len(best)))
    fr=[s.resize((160*z,144*z),0).quantize(palette=flat,dither=0) for s in shots]
    fr[0].save(path,save_all=True,append_images=fr[1:],duration=50,loop=0,disposal=1,optimize=True); print(path,'%.2f MB'%(os.path.getsize(path)/1e6),len(fr),'frames',len(seen),'colours')
if __name__=='__main__':
    a=sys.argv; save(record(a[1],*[int(v) for v in (a[3:6]+['0','60','0'][len(a[3:6]):])]),a[2],2)
