"""Most boss sprites on one line, by pose, once settled and while moving."""
from tempfile import gettempdir
from bossproofs import *
from collections import defaultdict
g=B(b,0,x=30); h=H(g); g.w('masks',5); m=g.p.memory; mx=defaultdict(int); av=defaultdict(list); shots={}
row=len([1 for _ in range(1)])
for i in range(2600):
    h.frame(); g.w('masks',5); g.step(1)
    n=g.c('back_n')//4; rows=[0]*280; at=0xDEA0
    for k in range(n):
        y=m[at+k*4+1]
        for l in range(y,y+16): rows[l]+=1
    key=(g.c('boss_state'),(g.c('rig_pose')|g.c('rig_pose_2')<<8)-(SYM[b+'_poses']&0xFFFF)); w=max(rows); av[key].append(w)
    if w>mx[key]: mx[key]=w; shots[key]=g.p.screen.image.convert('RGB').copy()
P=int(sys.argv[2]) if len(sys.argv)>2 else 8
for k in sorted(mx): print('state',k[0],'pose',k[1]//(P*4),'most',mx[k],'mean %.1f'%(sum(av[k])/len(av[k])),len(av[k]))
ks=sorted(shots,key=lambda k:-mx[k])[:8]; im=Image.new('RGB',(160*4,144*2))
for j,k in enumerate(ks): im.paste(shots[k],(j%4*160,j//4*144))
im.resize((1280,576),0).save(f'{gettempdir()}/lines.png'); print(ks)
