from lab import *
import re
order=re.findall(r'^\s+room\(\w+, \w+, "([^"]+)"',open(S+'/wick-beasts/rom/knight_pool.blood').read(),re.M)
n,hx,hy,i=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); g=lab(1,60,80); g.w('flip_next',int(n[-1]=='~')); g.step(1); g.goto(12+order.index(n.rstrip('~')),hx,hy)
for f in range(400):
    g.w('masks',4); g.w('inv',9); g.p.tick(1,False)
    if f%40==0: m=g.p.memory; print(f,state(g,i),'rest',g.a(i,'rest'),'more',list(m[0xDC00+i*16:0xDC10+i*16]),'own',list(m[0xDD00+i*16:0xDD10+i*16]),'quiet',g.r('quiet'),'turns',g.r('turn_1'),g.r('turn_2'),'cam',g.r('cam_x'),g.r('cam_y'))
