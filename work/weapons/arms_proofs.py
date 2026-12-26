from proofs import *
def equip(i,d=0):
 g=arena(x=72)
 if i not in [0,8]:
  g.put(0,WEAPON,72,80,i);g.step(3);g.press('up',n=2);g.step(4)
  assert g.r('blade' if i<8 else 'ember')==i,(i,g.info())
 g.clear();g.w('layout',1);g.w('glow',9);g.w('dir',d);g.w('face',d);g.step(3)
 return g
def practice(g,i,d=0,k=BRUTE,dist=None):
 if dist is None:dist={10:51,12:-13}.get(i,24)
 x=72+dist*(1-2*d)
 g.put(0,k,x,80,240,1-d)
 g.w('inv',100);g.w('pin_flash',0);g.step(2)
 return x
def bench(i):
 g=equip(i);x=practice(g,i)
 log=listen(g)
 for f in range(600):
  for n,v in [('px',72),('push',0),('inv',100),('glow',9)]:g.w(n,v)
  for n,v in [('x',x),('state',0),('dir',1),('rest',200),('knock',0)]:g.a(0,n,v)
  if i<8:
   g.hold('a') if not f%2 else g.hold()
  else:g.hold('b')
  g.step()
 print(i,(240-g.a(0,'hits'))/10,len(calls(log,'power_hit')),calls(log,'power_hit')[:10],flush=True)
def lines(g):
 rows=[g.m(0xc000+j) for j in range(0,160,4) if g.m(0xc000+j)]
 return max([sum(1 for y in rows if t<=y<t+16) for t in rows] or [0])
def shoot(g,i,steps=18):
 g.press('a' if i<8 else 'b',n=2);g.step(steps)
def both_targets(i,d):
 for k in (CRAWLER,BRUTE,'boss'):
  g=equip(i,d)
  dist={10:53,12:-13}.get(i,24)
  sign=1-2*d
  if k=='boss':
   g.goto(YARD,100,144);g.w('inv',100);g.w('dir',d);g.w('face',d);g.w('layout',1);g.w('glow',9)
   g.w('boss_x',100+dist*sign);g.w('boss_y',176);g.w('boss_dir',1-d);g.step(2)
  else:
   x=practice(g,i,d,k,dist)
   g.a(0,'open',100);g.a(0,'x',x);g.step()
  log=listen(g);shoot(g,i,24)
  damage=60-g.r('boss_hp') if k=='boss' else 240-g.a(0,'hits')
  assert damage>0,(i,d,k,damage,calls(log,'power_hit'),g.info(),g.r('arm_arc'),g.r('arm_delay'))
def rule(i,d,yes):
 g=equip(i,d);s=1-2*d
 dist={4:34,5:51 if yes else 32,9:15 if yes else 24,10:52 if yes else 20,12:-13,13:35}.get(i,24)
 x=practice(g,i,d,CRAWLER if i==4 else BRUTE,dist)
 g.a(0,'x',x);g.a(0,'open',100 if i!=6 or yes else 0);g.a(0,'dir',1-d)
 if i==0:g.w('after_roll',15 if yes else 0)
 if i==1:g.w('streak',8 if yes else 7)
 if i==2:g.w('cut_next',2 if yes else 1);g.w('chain_wait',30)
 if i==3:g.a(0,'dir',d if yes else 1-d)
 if i==7:g.a(0,'hits',119 if yes else 120)
 if i==8:g.q.append((0xdc0f,55 if yes else 0))
 if i==11 and yes:g.put(1,BRUTE,72+51*s,80,200,1-d);g.a(1,'open',30)
 if i==12 and yes:g.a(0,'state',2);g.a(0,'wait',50)
 if i==13 and yes:
  for j,v in enumerate([90,72+18*s,0,72,0,0,0,0,56,1]):g.q.append((0xda80+j,v))
 if i==14 and yes:g.w('cells',128,80+((x+16 if not d else x-1)//16))
 if i==15:g.w('haste',30 if yes else 0)
 g.step()
 log=listen(g);shoot(g,i)
 if i==4 and yes:
  assert g.a(0,'x')!=x,(i,d,x,'no drag')
  shoot(g,i)
 hits=[b for _,b,_ in calls(log,'power_hit') if b&127<4]
 want=[False,True] if i in (4,11) and yes else [yes]
 assert hits and [bool(b&128) for b in hits]==want*int(len(hits)/len(want)),(i,d,yes,hits,want,g.r('arm_halo'),g.a(0,'x'),g.r('arm_dy'),g.r('arm_full'),g.a(0,'hits'))
 if i==7 and yes:assert g.a(0,'kind')==0 or g.a(0,'state') in (5,6)
def frame(i,d):
 g=equip(i,d);g.step(20);log=[];m=g.p.memory
 def h(_):
  log.append(tuple(m[SYM[n]] for n in ['keys','cut','shots_n','roll_time','anim_now']))
 g.p.hook_register(BANK['draw_cut'],SYM['draw_cut'],h,None)
 g.hold('a' if i<8 else 'b');g.step(3)
 k=16 if i<8 else 32
 t=next(j for j,r in enumerate(log) if r[0]&k)
 assert log[t][1 if i<8 else 2],(i,d,log)
 if i<8:
  g.hold('down','b','left' if d else 'right');g.step(3)
  assert next(r[1:4] for r in log if r[0]&32)[::2]==(0,23),(i,d,log)
def pair(i,d):
 g=equip(i,d);g.step(25)
 for j,x in enumerate((48,96)):g.put(j,BRUTE,x,80,220,j);g.a(j,'open',100)
 g.w('inv',112);g.step(2)
 for t in range(70):
  if i<8:
   g.hold('a') if not t%2 else g.hold()
  else:g.hold('b')
  g.step()
  assert lines(g)<=10,(i,d,t,lines(g),g.r('oam_i'))
def pixels(i,d):
 g=equip(i,d);g.step(24);m=g.p.memory;seen=set()
 g.p.hook_deregister(0,SYM['after_vblank'])
 def check(_):
  g.flush()
  if not g.r('hit_on') or not g.r('cut'):return
  pts=[]
  for j in range(0,g.r('oam_i'),4):
   y,x,t,c=m[0xc000+j:0xc004+j]
   if not 218<=t<240 or not y:continue
   for v in range(16):
    a=0x8000+t*16+2*v;bits=m[0,a]|m[0,a+1]
    for u in range(8):
     if bits&(128>>u):pts.append((x-8+(7-u if c&32 else u)+g.r('cam_x'),y-16+v+g.r('cam_y')))
  assert pts,(i,d,g.r('cut'),g.r('arm_arc'))
  box=[g.r('hit_x'),g.r('hit_y')];box.extend((box[0]+g.r('hit_w')-1,box[1]+g.r('hit_h')-1))
  got=[f(axis) for f in (min,max) for axis in zip(*pts)]
  err=[abs(a-b) for a,b in zip(box,got)]
  assert max(err)<=2,(i,d,g.r('arm_arc'),g.r('cut'),box,got,err)
  seen.add(g.r('arm_arc')//3)
 g.p.hook_register(0,SYM['after_vblank'],check,None)
 for j in range(g.r('w_steps')):
  g.press('a',n=2);g.step((g.r('w_every') if j+1<g.r('w_steps') else g.r('w_pause'))-2)
 g.step(4);g.w('layout',0);g.step(2);g.press('up','b',n=2);g.step(34)
 g.w('py',49);g.w('vy',0);g.step(2);g.press('down','b',n=2);g.step(18)
 eq(seen,{i*5+j for j in ([0,2,3,4] if i==4 else range(5))},f'poses {i}/{d}')
def one_test(i):
 import traceback
 for d in (0,1):
  for f,args in [(frame,()),(rule,(False,)),(rule,(True,)),(both_targets,()),(pair,())]+([(pixels,())] if i<8 else []):
   try:f(i,d,*args)
   except Exception as e:print('FAIL',f.__name__,i,d,type(e).__name__,str(e),flush=True)
 print('done',i,flush=True)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as p:p.map(one_test,list(range(16)))
