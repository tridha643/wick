"""Run the engine's packed ambush with one real loadout per ROM boot."""
from arms_proofs import *
import inspect

def measure(i=None,trace=0):
 s=inspect.getsource(speed).replace('@proof','')
 def setup(room,x,y):
  if i is None:g=arena(room=room,x=x,y=y)
  else:
   g=equip(i);g.goto(room,x,y);g.clear();g.w('layout',0);g.step(2)
   eq(g.r('blade' if i in BLADES else 'ember'),i)
  if trace:
   def stamp(n):
    current.append((n,(g.p.memory[0xFF44]-144)%154))
    if n=='hide_rest':
     frames.append((current[-1][1],g.logic,current[:]))
     current.clear()
   for n in ('player','shots_update','actors_update','boss_update','camera','draw_sprites','draw_actors','draw_shots','draw_beads','hide_rest'):
    register(g,BANK[n],SYM[n],stamp,n)
  return g
 current=[];frames=[]
 assert 'g=arena(' in s and 'g.p.hook_register(' in s and 'assert worst[0]<150' in s
 s=s.replace('g.p.hook_register(','register(g,').replace('assert worst[0]<150','return worst[0]')
 def report(*args):
  print(' '.join(map(str,['stock' if i is None else i,*args])),flush=True)
 ns=dict(globals(),arena=setup,print=report)
 exec(s,ns)
 worst=ns['speed']()
 check_hooks()
 if trace:
  assert frames
  for row in sorted(frames,reverse=True)[:trace]:print(row)
 sys.stdout.flush()
 # 119 was the limit before combos and score were joined. With them the slowest weapon ends at 128.
 assert worst<=146,(i,worst)

if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(2) as p:p.map(measure,[*range(16),FISTS])
