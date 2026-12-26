from klib import *
def mark(ctx):
 g,n=ctx
 print(n,g.t,g.p.memory[0xff44],hex(g.p.register_file.SP),g.r('pg_id'),g.r('pg_choice'),g.p._cycles())
def boot():
 g=G(boot=155)
 for n in ['pg_show','pg_enter','pg_draw','pg_flip','pg_idle','pg_close','pg_check','pg_restore','pg_read']:g.p.hook_register(BANK[n],SYM[n],mark,(g,n))
 return g
def setg(g,**d):
 for k,v in d.items():
  for i,z in enumerate(v if isinstance(v,list) else [v]):g.w(k,z,i)
 g.step()
def tap(g,b,n=4):
 g.press(b);g.step(n);g.shot()
if __name__=='__main__':
 g=boot();setg(g,run_met=255,run_oils=[3,5,7],run_flare=2,run_flare_time=125,run_points=[1,0x23,0x45],power_best=9,ember=8)
 g.shot();tap(g,'start');tap(g,'left');tap(g,'left');tap(g,'left');tap(g,'b');setg(g,test_page=3,run_forge_open=1,run_up=[0,0,0,0,0,0,1]);tap(g,'up');tap(g,'a');tap(g,'right');tap(g,'a');g.sheet('/tmp/wick-b2/probe.png',3,2)
