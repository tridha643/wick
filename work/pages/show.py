from test import *
g=boot()
d=dict(run_met=255,run_oils=[3,5,7],run_flare=2,run_flare_time=125,run_points=[1,0x23,0x45],power_best=9,ember=8,run_found=[255,255],run_blade_temper=17,run_blade_level=3,run_bank=[0,1,5,0],run_offer=[2,3,9,7],run_prices=[0,0x25,0,0x40,0,0x55,0,0x15,0,0x50],wax=[0,0,5,1],run_reward=3,run_prize=2,near_weapon=3)
setg(g,**d)
for i in [0,1,2,5,6]:
 setg(g,test_page=i,near_weapon=3)
 tap(g,'start')
 if i==0:tap(g,'right')
 if i==2:tap(g,'right');tap(g,'right');tap(g,'a')
 tap(g,'b');g.shots.pop()
g.sheet('/tmp/wick-b2/screens.png',3,2)
