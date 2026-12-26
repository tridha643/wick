from proof_power import *
g=arena()
g.put(0,CRAWLER,84,80,2,1);g.step(1);g.press('b',n=2)
for i in range(70):
 g.step()
 if i in [3,11,24,33,42,65]:
  g.shot();print('t',i,g.r('power_pop'),g.r('pw_wide'),g.r('pw_dirty'),g.r('pw_life'),g.wax())
g.clear();g.w('masks',2);g.step(7);g.shot()
g.w('masks',5);g.step(7);g.shot()
g.sheet('pops.png',4,2)
