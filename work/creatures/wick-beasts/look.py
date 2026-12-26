from lab import *
# look.py NAME x y [frames] [herox]
n,x,y=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); N=int(sys.argv[4]) if len(sys.argv)>4 else 300; hx=int(sys.argv[5]) if len(sys.argv)>5 else 60
g=lab(1,hx,80); g.put(0,K[n],x,y,60,1,rest=0); last=None; c=0
for i in range(N):
    g.w('masks',4); g.w('inv',9); g.step(1); s=state(g)
    if i%6==0 and len(g.shots)<48: g.shot()
    if s[0]!=last: print(f'{i:4} {ST[s[0]]:7} x{s[1]} y{s[2]} open{s[3]} dir{g.a(0,"dir")} hero {g.r("px")},{g.r("py")}'); last=s[0]
print('end',s,'kind',g.a(0,'kind')); g.sheet(S+f'/wick-beasts/look_{n}.png',8,1)
