"""trace.py 'room[~]' hx hy secs : where everybody goes while the candle stands there"""
from lab import *
import re
order=re.findall(r'^\s+room\(\w+, \w+, "([^"]+)"',open(S+'/wick-beasts/rom/knight_pool.blood').read(),re.M); NAME={v:k for k,v in K.items()}
n,hx,hy,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); g=lab(1,60,80); g.w('flip_next',int(n[-1]=='~')); g.step(1); g.goto(12+order.index(n.rstrip('~')),hx,hy); T={}
for f in range(int(secs*60)):
    g.w('masks',4); g.w('inv',9); g.p.tick(1,False); g.t+=1
    if f%30==0 or 1:
        for i in range(12):
            k=g.a(i,'kind')
            if 0<k<K['smoke']: 
                t=T.setdefault((i,NAME[k]),[]); s=g.a(i,'state')
                if not t or t[-1][1]!=s or f-t[-1][0]>=60: t.append((f,s,g.a(i,'x'),g.a(i,'y')))
m=g.p.memory
for y in range(g.r('room_h')): print(' '.join(f'{m[0xC700+y*16+x]:2x}' if m[0xC700+y*16+x] else ' .' for x in range(g.r('room_w'))))
print('hero',g.r('px'),g.r('py'))
for k,v in T.items():
    if len(sys.argv)<6 or sys.argv[5] in k[1]: print(k,' '.join(f'{a}:{"CRXtBFbS"[s]}{x},{y}' for a,s,x,y in v)[:1500])
