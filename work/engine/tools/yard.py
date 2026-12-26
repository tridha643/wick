"""Watch a boss or a creature in a plain room.
  ROM=<folder>/build/wick-knight ./py yard.py boss AREA [frames]     the boss of that area, with a hero who only stands there
  ROM=<folder>/build/wick-knight ./py yard.py NAME [frames]          one creature, by its row's name with _ for spaces
Saves yard.png (a picture every 6 frames) and prints the busiest frame: the picture must be ready before line 154."""
from klib import *
import poolview
yard=len(poolview.names())
a=sys.argv[1:]; boss=a[0]=='boss'; n=int(a[2] if boss and len(a)>2 else a[1] if not boss and len(a)>1 else 288)
g=G(boot=150); area=int(a[1]) if boss else 0; g.goto(yard if boss and area==0 else yard+1+area if boss else poolview.number('small lamp'),100 if boss else 40,144 if boss else 80)
if not boss: g.clear(); g.step(2); g.put(0,K[a[0]],120,80,20,1,rest=1)
end=[]; g.p.hook_deregister(0,SYM['wait_frame']) if 0 else None
g.p.hook_register(0,SYM['wait_frame'],lambda _: end.append((g.p.memory[0xFF44]-144)%154),None)
for i in range(n):
    g.w('masks',4); g.w('inv',9); g.step(1)
    if i%6==0 and len(g.shots)<48: g.shot()
g.sheet('yard.png',8,1); print('busiest frame',max(end[2:]),'of 154 lines; state',g.r('boss_state') if boss else g.a(0,'state'),'actors',[g.a(i,'kind') for i in range(12)])
