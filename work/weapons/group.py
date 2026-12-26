from arms_proofs import *
import inspect
template=open('trace.py').read().split('exec(s)')[0]
exec(template)
for i in range(16):
 ns=globals().copy()
 code=s.replace("g=arena(room=4,x=100,y=176);",f"g=equip({i});g.goto(4,100,176);g.clear();g.w('layout',0);g.step(2);assert g.r('blade' if {i}<8 else 'ember')=={i};").replace('[:4]','[:1]').replace('print(t)','print('+str(i)+',t)')
 exec(code,ns);ns['speed']()
