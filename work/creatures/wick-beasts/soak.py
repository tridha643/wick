"""Every pool room with creatures, both ways round, 60 seconds. The candle can't be hurt and moves to a new standing place every ten seconds.
For each creature: how long it goes without attacking him or being next to him, whether it leaves the room, and what its think costs."""
from lab import *
import re,random,collections,json
part,parts=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]; SECS=int(os.environ.get('SECS','60'))
NAME={v:k for k,v in K.items()}; FIGHTS=set(range(1,K['smoke']))-{0}
rooms=[l.rstrip('\n').split('\t') for l in open(S+'/wick-run/rom/build/grids.txt')]
order=re.findall(r'^\s+room\(\w+, \w+, "([^"]+)"',open(S+'/wick-beasts/rom/knight_pool.blood').read(),re.M)
LET='cfhxskwdepaqCFHXKPAR'
def spots(g):
    "standing places the candle can get to from where it came in: two cells up in a jump, any way down"
    w,h=g.r('room_w'),g.r('room_h'); m=g.p.memory; c=[list(m[0xC700+y*16:0xC700+y*16+w]) for y in range(h)]
    free=lambda x,y: 0<=x<w and 0<=y<h and c[y][x] in(0,1,4,5) and (y==0 or c[y-1][x] in(0,1,4,5))
    stands=lambda x,y: y+1<h and (c[y+1][x]>=0x80 or c[y+1][x]==1) and c[y][x]!=1
    out=set(); seen=set(); X,Y=g.r('px')/16,g.r('py')/16; near=sorted((abs(x-X)+abs(y-Y),x,y) for x in range(w) for y in range(h) if free(x,y) and stands(x,y)); todo=[(near[0][1],near[0][2],0,0)]
    while todo:
        x,y,up,far=q=todo.pop()
        if q in seen or not free(x,y): continue
        seen.add(q)
        if stands(x,y): out.add((x,y)); up,far=2,3
        if up>0: todo.append((x,y-1,up-1,far))
        if c[y][x]!=5: todo.append((x,y+1,0 if not stands(x,y) or c[y+1][x]==1 else -9,far)) if y+1<h and c[y+1][x]<0x80 else None
        if far>0 or stands(x,y): todo+= [(x-1,y,0 if not stands(x,y) else up,max(far-1,0)),(x+1,y,0 if not stands(x,y) else up,max(far-1,0))]
    return sorted((x*16,y*16) for x,y in out if 0<x<w-1)
cost=collections.Counter(); report=[]
def job(name,flip):
    g=lab(1,60,80); R=random.Random(name+str(flip)); g.w('flip_next',flip); g.step(1); g.goto(12+order.index(name)); sp=spots(g)
    if os.environ.get('DBG'): print(name,flip,'room',g.r('room'),len(sp))
    born={}; since={}; worst={}; gone=[]; atk=collections.Counter(); lastxy={}; H={}; still={}; idle=[]
    hx,hy=g.r('px'),g.r('py'); n=0; wave=0; m=g.p.memory
    for f in range(SECS*60):
        if f%600==0 and f:
            hx,hy=R.choice(sp); g.w('px',hx); g.w('py',hy); g.w('vy',0)
            for k in since: since[k]=0
        g.w('masks',4); g.w('inv',9); g.w('stagger',0)
        if f%1200==1190 and g.r('ambush'): 
            for i in range(12):
                if g.a(i,'kind') in FIGHTS: g.a(i,'kind',0)
        g.p.tick(1,False); g.t+=1
        px,py=g.r('px'),g.r('py'); left,bottom=g.r('room_right'),g.r('room_bottom')
        for i in range(12):
            k=g.a(i,'kind')
            if k not in FIGHTS:
                if i in born and born[i][0] in FIGHTS and f%1200<1185 and g.r('waves')==0 or i in born and not(1185<f%1200) and i in born and f-born[i][1]<1100 and k==0 and lastxy[i][1]>=bottom-8: gone.append((NAME[born[i][0]],f,lastxy[i]))
                born.pop(i,None); continue
            if born.get(i,(0,))[0]!=k: born[i]=(k,f); since[i]=0
            st,x,y=g.a(i,'state'),g.a(i,'x'),g.a(i,'y'); lastxy[i]=(x,y,st)
            near=abs(x-px)<26 and abs(y-py)<26
            if st==2: atk[NAME[k]]+=1
            seen=m[0xDC00+i*16+8]
            since[i]=0 if near or not seen or st==2 and abs(x-px)<110 and abs(y-py)<90 else since[i]+1
            if f%25==0: H.setdefault(i,[]).append((f,st,x,y))
            if since[i]==590 and os.environ.get('TR'): print('  ',name,flip,NAME[k],'hero',(px,py),' '.join(f'{"CRXtBFbS"[s]}{a},{b}' for q,s,a,b in H[i][-24:]))
            q=still.get(i); 
            if q is None or abs(q[0]-x)>6 or abs(q[1]-y)>6 or near or not seen or st in(1,2) or g.a(i,'open'): still[i]=(x,y,f)
            elif f-q[2]==260: idle.append((NAME[k],f,(x,y),(px,py),st))
            if since[i]>worst.get(NAME[k],(0,))[0]: worst[NAME[k]]=(since[i],f,i,(x,y),(px,py),st)
    report.append((name,flip,worst,gone,dict(atk)))
    bad={k:v for k,v in worst.items() if v[0]>=360}
    print(f'{name}{"~" if flip else ""}:',' '.join(f'{k} {v[0]/60:.1f}s' for k,v in sorted(worst.items())),'LOST '+str(gone[:4]) if gone else '','IDLE '+str(idle[:4]) if idle else '','| slow',bad if bad else '-',flush=True)
todo=[(r[2],f) for r in rooms if any(c in LET for c in r[3]) or len(r)>4 and r[4].strip() for f in(0,1) if r[2] in order]
if only: todo=[t for t in todo if any(o in t[0] for o in only)]
for t in todo[part::parts]: job(*t)
