from test import *
g=G(boot=155)
d=dict(run_met=255,run_oils=[3,5,7],run_flare=2,run_flare_time=125,run_points=[1,0x23,0x45],power_best=9,ember=8,run_found=[255,255],run_blade_temper=17,run_blade_level=3,run_bank=[0,1,5,0],run_offer=[2,3,8,7],run_prices=[0,0x25,0,0x40,0,0x55,0,0x15,0,0x50],wax=[0,0,5,1],run_reward=7,run_prize=2,near_weapon=3,power_book=[5,0x83,255],run_outfits=63,run_time=[0x88,0x13],run_forge_open=1)
setg(g,**d)
for i in [0,1,2,3,4,5,6,7,8,9,10]:
 setg(g,test_page=i,test_loaded=1,near_weapon=3)
 tap(g,'start')
 if i==0:
  for b in ['right','right','right','down','down','down','right']:tap(g,b)
 if i==3:tap(g,'a')
 if i==4:tap(g,'a')
 if i==7:tap(g,'right')
 if i==10:setg(g,run_time=[0x88,0x13])
 tap(g,'a' if i>=8 else 'b');g.shots.pop()
g.sheet('/tmp/wick-b2/all.png',4,2)
