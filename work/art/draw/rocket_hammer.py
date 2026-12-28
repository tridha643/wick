"""The rocket hammer: seven heads at sixteen angles, the fire out of their bells, where the hammer is on every frame of
every blow, and the big fire painted on the wall behind.

    python3 rocket_hammer.py --write        puts the art into knight_hammer_art.blood at the root
    python3 rocket_hammer.py                only counts it

Heads and flames are sprites. The arc, the cone and the burst are background tiles, several stages on the same cells."""
import functools,math,os,random,sys
import numpy as np

# ---- heads ----
# A war hammer: a flat face ahead, its engine roaring out of the back, and rockets strapped along both sides of it.
D=13;L=20                                                  # how far ahead its face is, and how far out from his hand
# On his shoulder the haft is longer, and leans with him: up while he falls, level, back while he climbs or runs. The last has
# no gaps for his fists, for when his hands are busy. His hand is then the haft's foot.
CARRY=(-126,-134,-146,-133);PLAIN=3
def reach(th):return 30 if th%22.5 else L
def grips(th,s=1):
    "where his two fists are on the haft, from his hand, the lower one first"
    a=math.radians(th);up,side=((2.6,8.2),0) if th%22.5 else ((1.2,7),1.5*s)
    return [(round(math.cos(a)*q-math.sin(a)*side),round(math.sin(a)*q+math.cos(a)*side)) for q in up]
def open_hands(th):
    "whether the haft has gaps for his fists: not when they're busy, nor behind his back"
    return abs(th) not in(-CARRY[PLAIN],180+CARRY[PLAIN],67.5,112.5) or th==-67.5
R=(0,5,5.4,6,6,6.6,7,7.4)                                  # half the height of its block
ENGINE=(0,0,3,3.4,3.6,3.8,4.3,5);END=9                       # half as wide as the engine's mouth is, and how far back
ROAR=(0,0,8,12,13,16,20,25)                                # how long its fire is while he carries it
JETS_AT={1:(6.2,),2:(6.4,),3:(-6.4,6.4),4:(-6.8,6.8),5:(-6.6,6.6,11.4),6:(-7.4,7.4,13),7:(-11.6,-6.8,6.8,11.6)}
JET=(0,2.3,2.3,2.4,2.4,2.3,2.8,2.3)                        # half as wide as each rocket is
BACK=7                                                     # where they end
def part(lv,p,q):
    "what's at p from the middle of the head and q ahead of the shaft: (part, plain ink)"
    r=R[lv];iron=lv>=5;broad=lv in(4,6);wide=r+(3.4 if broad else 1)
    if 9.5<q<=D and abs(p)<=wide-(1 if q>D-1 else 0):return('face','white' if lv==7 else 'face')
    if broad and 5<=q<=9.5 and r-1<abs(p)<=r+3.4-(9.5-q)*.7:return('flange','steel')
    if iron and 8.1<q<=9.5 and abs(p)<=r-1:return('body','band')
    if 5<=q<=9.5 and abs(p)<=r-(8-q)*.35*(q<8):return('body','iron' if lv==7 else 'steel')
    w=JET[lv]
    for i,c in enumerate(JETS_AT[lv]):
        a=abs(p-c)
        if -4.6<=q<=3.4 and a<=w-(1 if q>2.2 else 0):
            if -1.6<=q<=-.2:return('tube%d'%i,'trim' if lv==5 else 'band')
            return('tube%d'%i,'iron' if lv in(5,7) else 'steel')
        if -BACK<=q<-4.6 and a<=w-.2+(-4.6-q)*.45:return('lip%d'%i,'lip' if q<1-BACK else 'iron' if lv in(5,7) else 'steel')
    if abs(q-1)<=2.6 and r-2.6<=p<=r+1.5:return('cap','iron' if lv==7 else 'steel')
    if -3<=q<5 and abs(p)<=3.6:return('neck','iron' if iron else 'steel')
    if lv==1 and -9<q<-3 and abs(p)<=2.6:return('back','spike')      # a blunt back, no engine yet
    if lv>1 and -END<=q<-3 and abs(p)<=2.4+(ENGINE[lv]-2.4)*((-3-q)/6)**1.5:return('mouth','lip' if q<1-END else 'white' if lv==7 and q<2.4-END else 'iron' if iron else 'steel')
    return None
def flame(lv,p,q,f,burn,rise=0,size=1,small=True):
    "fire out of the rockets: a small one at rest, long when they push. Out of the engine it never stops, and curls up at rest"
    best=None
    for i,c in enumerate(JETS_AT[lv] if small else ()):
        z=-q-BACK;ln=4+(f+i)%2 if not burn else ((9+lv*(.8 if lv<7 else 1.3))*burn+(f*3+i*2)%4)*size**3     # these give way first
        if not -.6<=z<=ln:continue
        w=JET[lv]+.8;u=max(0,z)/ln;b=(w*.6*(1-u*u) if not burn else w*(1.05-u**1.4))
        x=abs(p-c-(math.sin(z*.9+f*2+i)*.8 if u>.35 else 0))
        if x<=b:best=6 if x<=b*.45 and u<.5 else 5 if x<=b*.8 and u<.8 else 4
    z=-q-END
    if lv==1 or z<-.6:return best
    long=size*ROAR[lv]*(1+.45*burn)*(1,.84,1.08,.92)[f%4];w=ENGINE[lv]+.7
    for i,(off,l,wide) in enumerate(((0,1,1),(-.55,(.5,.72,.6,.8)[f%4],.6),(.55,(.78,.55,.7,.48)[f%4],.6))):
        u=max(0,z)/(long*l)
        if u>1:continue
        mid=off*w*(1+.5*u)+math.sin(z*.6-f*1.57+i*2)*1.6*u+(0 if burn else rise*z*z*.014)
        half=w*wide*(1-u**1.6)*(1+.18*math.sin(z*1.5+f*1.9+i*2.3))+.25;x=abs(p-mid)/half
        if x<=1:best=max(best or 0,6 if x<.56-.5*u and u<.55 else 5 if x<.8-.15*u and u<.8 else 4)
    return best
@functools.cache
def hammer(lv,th,s=1,f=0,burn=0,shaft=True,lit=True,size=1,small=True):
    """{(x,y): ink} from his hand. th is where the shaft points, 0 ahead and 90 down; s=1 strikes clockwise."""
    a=math.radians(th);c,d=math.cos(a),math.sin(a);tx,ty=-d*s,c*s;l=reach(th);n=l+34
    P={};G={}
    for y in range(-n,n+1):
        for x in range(-n,n+1):
            hit={};p=x*c+y*d;q=x*tx+y*ty
            for i in(-.33,0,.33) if -26<q<D+2 and -6<p<l+18 else ():
                for j in(-.33,0,.33):
                    X=x+i;Y=y+j;p=X*c+Y*d;q=X*tx+Y*ty;v=part(lv,p-l,q)
                    if v is None and shaft and abs(q-(0 if th%22.5 else 1.5))<=1.45 and -1<=p<=l:v=('shaft','grip' if p<1.5 and int(p*2+99)%4<2 else 'iron' if lv==7 else 'steel')
                    if v:hit[v]=hit.get(v,0)+1
            if hit and sum(hit.values())>=5:P[x,y]=max(hit,key=hit.get)
            else:
                v=flame(lv,p-l,q,f,burn,-d,size,small) if lit else None
                if v:G[x,y]=v
    out={}
    def same(x,y,k):return (x,y) in P and P[x,y][0]==k
    for (x,y),(k,m) in P.items():
        top=not same(x,y-1,k);top2=not same(x,y-2,k);low=not same(x,y+1,k);side=not same(x-1,y,k)
        if m=='lip':v=5
        elif m in('band','grip'):v=1
        elif m=='trim':v=2
        elif m=='white':v=3 if not low else 2
        elif m=='iron':v=2 if (x,y-1) not in P or k=='shaft' and side else 1   # only its outline catches light
        elif m=='steel':v=3 if top or top2 and k!='shaft' else 1 if low else 2
        elif m=='face':v=1 if low else 3 if top or top2 or side else 2
        else:v=2 if low or not same(x+1,y,k) and not top else 3
        out[x,y]=v
    # where two parts meet a dark line keeps them apart
    for (x,y),(k,m) in P.items():
        if out[x,y]==2 and any((x+i,y+j) in P and P[x+i,y+j][0]!=k and P[x+i,y+j][0]<k for i,j in((0,1),(1,0),(0,-1),(-1,0))) and k!='shaft':out[x,y]=1
    edge=[(x+i,y+j) for x,y in P for i,j in((1,0),(-1,0),(0,1),(0,-1))]
    o={q:1 for q in edge if q not in P}
    o.update({q:v for q,v in G.items()});o.update(out)
    if open_hands(th):
        for x,y in grips(th,s):
            for i in(-1,0,1):
                for j in(-1,0,1):o.pop((x+i,y+j),None)
    return o

# ---- big fire: 1 orange, 2 black, 3 cream, 0 the room ----
def paint(w,h,fn):
    a=np.zeros((h,w),np.uint8)
    for y in range(h):
        for x in range(w):a[y,x]=fn(x,y)
    return a
def rolls(c,core=.62):
    "a cloud of round rolls [(x,y,r)]: cream in the middle, orange at the edge, a black line where one covers another"
    def f(x,y):
        best=0
        for i,(a,b,r) in enumerate(c):
            d=math.hypot(x+.5-a,y+.5-b)
            if d>r:continue
            u=math.hypot(x+.5-a+r*.12,y+.5-b-r*.18)/r
            v=3 if u<core else 1
            if d>r-1 and any(math.hypot(x+.5-p,y+.5-q)<s-1.5 for p,q,s in c[:i]):v=1
            best=v or best
        return best
    return f
def rock(a,x,y,s,floor):
    for j in range(-s,s+1):
        for i in range(-s,s+1):
            if abs(i)+abs(j)*1.1>s*1.35:continue
            X=int(round(x))+i;Y=int(round(y))+j
            if 0<=X<a.shape[1] and 0<=Y<floor:a[Y,X]=1 if j>=s-1 else 2    # lit from below
def crack(a,cx,floor,reach,hot,seed):
    "glowing cracks run out along the top of the floor. What's between them is the floor's own dark"
    r=random.Random(seed);wide=int(cx*.9)//8*8                # whole cells, the same ones in every stage
    a[floor:floor+8,cx-wide:cx+wide]=2;a[floor,cx-wide:cx+wide]=1
    for x in range(cx,cx+wide):
        d=x-cx
        if d<reach*hot:a[floor,x]=3
        if d<reach*.75*hot+4:a[floor+1,x]=1
    for k in range(int(reach/7)):
        x=cx+3+k*7+r.randint(0,2);y=floor+1;n=max(2,int(7-k*.7))
        for _ in range(n):
            if x-cx<min(reach,wide)-1:
                a[y,int(x)]=3 if hot>.5 and k<3 else 1
                if k<2:a[y,int(x)+1]=1
            y+=1;x+=r.choice((-1,0,1,1))
            if y>=floor+8:break
def mirror(a,cx):
    for x in range(cx):a[:,cx-1-x]=a[:,cx+x]
    return a
TIER={1:dict(w=12,h=5,s=.78),3:dict(w=14,h=5,s=.92),5:dict(w=16,h=6,s=1.02),7:dict(w=18,h=6,s=1.14)}
# Tongues of the burst, right half: foot from the middle, height, how far its tip leans out, half its width.
# The head stands in the middle, so the tall ones are just beside it.
TONGUES={1:((0,18,0,7),(12,35,5,6.4),(22,23,11,5.2),(31,11,14,4)),
 3:((0,20,0,8),(16,39,6,6.8),(26,28,13,5.8),(37,14,16,4.6)),
 5:((0,22,0,9),(18,46,6,7.6),(30,33,13,6.8),(43,18,18,5.4)),
 7:((0,24,0,10),(9,30,1,7),(23,47,4,8.2),(35,37,14,7),(49,20,20,5.8))}
def tongues(list_,floor,cx,grow,lift=0,thin=1,t=0):
    "tapered fire with a cream heart, its tip torn"
    def f(x,y):
        v=floor-y-.5-lift;best=0
        for i,(x0,h,lean,w) in enumerate(list_):
            h=h*grow
            if v<0 or v>h:continue
            u=v/h;mid=cx+x0*(.9+.1*grow)+lean*u**1.5*grow+math.sin(v*.42+i*1.9+t)*1.5*u
            half=w*thin*(1-u**1.7)*(1+.35*max(0,.25-u)*4*(lift==0))+.4;d=abs(x+.5-mid)/half
            if d>1:continue
            z=3 if d<.56-.18*u and u<.80 else 1
            if z==3 or best==0:best=z
        return best
    return f
def slam(lv):
    "the floor bursts. Mirrored about the middle, a row of the floor below it"
    T=TIER[lv];W=T['w']*8;H=T['h']*8;cx=W//2;k=T['s'];out=[]
    rng=random.Random(lv)
    stones=[(rng.uniform(2,cx*.55),rng.uniform(.75,1.7)*(1+lv*.05),rng.uniform(1.7,3.3)*k**.5,rng.choice((2,2,3) if lv<5 else (2,3,3))) for _ in range(3+lv//2)]
    keep=mirror(paint(W,H,tongues(TONGUES[lv],H,cx,1,t=0)),cx)
    for t,dur in enumerate((1,3,3,4,5)):
        a=np.zeros((H+8,W),np.uint8)
        if t==0:                                             # the flash: a flat star, widest along the floor
            def f(x,y):
                X=abs(x+.5-cx);Y=H-y-.5;an=math.degrees(math.atan2(Y,X));d=math.hypot(X*.86,Y*1.05)
                spike=max(0,1-abs((an+7)%22.5-11.25)/9.5);lim=(12+18*spike**1.5*(1 if an<70 else .85)+(9 if an<12 else 0))*k
                return 3 if d<lim*.78 else 1 if d<lim else 0
            a[:H]=paint(W,H,f)
        elif t==1:
            a[:H]=paint(W,H,tongues(TONGUES[lv],H,cx,1,t=0))
        elif t==2:                                           # the tips go first: what's left is lower, thinner and further out
            a[:H]=paint(W,H,tongues([(x*1.1,h*.66,l*1.1,w) for x,h,l,w in TONGUES[lv]],H,cx,1,thin=.8,t=2))
        elif t==3:
            a[:H]=paint(W,H,tongues([(x*1.12,h*.36,l*.8,w) for x,h,l,w in TONGUES[lv]],H,cx,1,thin=.62,t=4))
        else:
            r2=random.Random(lv+9)
            for i in range(6+lv):
                x=cx+r2.uniform(2,cx*.85);h=r2.choice((2,3,4,5))
                for y in range(h):a[H-1-y,int(x)]=3 if y==0 else 1
                if h>3:a[H-1,int(x)+1 if x+1<W else int(x)]=1
        crack(a,cx,H,cx*(.35,.55,.8,.9,.9)[t],(1,1,.8,.5,.2)[t],lv)
        if 0<t<4:
            q=(0,2.2,5.5,10)[t]
            for x,vx,vy,s in stones:
                X=cx+x+vx*q*1.9;Y=H-4-vy*q*1.25+.21*q*q
                if Y<H-2:rock(a,X,max(3,Y),s-(t==3 and s>2),H)
        a=mirror(a,cx)
        if t in(0,3,4):
            for y in range(0,H,8):
                for x in range(0,W,8):
                    if not(keep[y:y+8,x:x+8].any()):a[y:y+8,x:x+8]=0
        out.append((dur,a))
    return dict(name=f'slam{lv}',stages=out,ox=-T['w']//2,oy=-T['h'],floor=T['h'])
def arcs(lv,a0,a1,w,h,cx,cy,tier,name=''):
    """the path of the head about his hand: bands of fire side by side, each with a torn, pointed end further along.
    cx, cy is his hand inside the shape. Angles as in heads.hammer."""
    r0=(15,0,17,0,18,0,18)[lv-1];fat=(17,0,20,0,23,0,27)[lv-1];out=[]
    #        from, to across, where it begins, its ink
    bands=[[(.00,.16,.42,1),(.16,.44,.26,3),(.44,.60,.10,1),(.60,.88,.0,3),(.88,1.0,.14,1)],
           [(.04,.16,.62,1),(.22,.40,.50,3),(.40,.50,.34,1),(.62,.80,.26,3),(.80,.92,.18,1)],
           [(.10,.18,.80,1),(.44,.54,.66,1),(.78,.88,.50,1)]]
    for t,dur in enumerate((3,3,4)):
        def f(x,y):
            X=x+.5-cx;Y=y+.5-cy;d=math.hypot(X,Y);an=math.degrees(math.atan2(Y,X));best=0
            for k in(-360,0,360):
                u=(an+k-a0)/(a1-a0)
                if not -.02<=u<=1:continue
                o=(d-r0-t*1.5)/fat
                for lo,hi,s0,ink in bands[t]:
                    mid=(lo+hi)/2;z=(hi-lo)/2*min(1,max(0,(u-s0)*(4 if t<2 else 7)))     # a pointed tail
                    if t:z*=min(1,max(0,(1.0-u)*6+.25))
                    if abs(o-mid)<=z:best=ink
            return best
        out.append((dur,paint(w*8,h*8,f)))
    return dict(name=name or f'arc{lv}',stages=out)
JETS={1:((0,54,0,6),(5,34,7,4.2),(9,20,8,3.4)),3:((3,60,4,5.5),(0,36,0,4),(9,34,10,4.2)),5:((0,70,0,7),(7,52,8,5),(12,30,14,4.4)),7:((3,78,3,6.5),(0,50,0,5),(10,60,10,5),(14,34,18,4.6))}
def blast(lv):
    "the second blow: fire out of the face in long tongues, top and bottom alike"
    w=(7,0,8,0,9,0,10)[lv-1];h=(4,0,4,0,6,0,6)[lv-1];W=w*8;H=h*8;out=[];cy=H//2
    keep=None
    for t,dur in enumerate((3,3,4)):
        if t==0:a=paint(H,W,tongues(JETS[lv],W,cy,1,t=0))
        elif t==1:
            a=paint(H,W,tongues([(x*1.15,l*1.02,n*1.3,wd) for x,l,n,wd in JETS[lv]],W,cy,1,thin=.62,t=2))
            for Y in range(W):
                for X in range(H):
                    if W-Y<W*.30-abs((abs(X+.5-cy)%9)-4.5)*2:a[Y,X]=0
        else:
            c=[]
            for x0,l,n,wd in JETS[lv]:c+=[(cy+x0*1.2+n*1.1,W-l*.92,wd*.42),(cy+x0*1.2+n*.7+1,W-l*.62,wd*.5)]
            a=paint(H,W,rolls([(x,max(r,y),max(1.8,r)) for x,y,r in c],core=.4))
        if t<2:                                                # its root is round and torn, and the head hides it
            for Y in range(W):
                for X in range(H):
                    d=abs(X+.5-cy)/cy
                    if W-1-Y<3+W*.32*d**1.5+(abs(X-cy)*5%7)*.6*(d>.15):a[Y,X]=0
            for Y in range(W-2):                               # orange along the tear
                for X in range(H):
                    if a[Y,X]==3 and not a[Y+1:Y+3,X].all():a[Y,X]=1
        a=mirror(a,cy);a=np.rot90(a,-1).copy()                # up becomes ahead
        if keep is None:keep=a
        elif t==2:
            for y in range(0,H,8):
                for x in range(0,W,8):
                    if not keep[y:y+8,x:x+8].any():a[y:y+8,x:x+8]=0
        out.append((dur,a))
    return dict(name=f'blast{lv}',stages=out)
def pack(e):
    "cells and tiles: a slot is what one cell shows in every stage, shared by its mirror images"
    S=[a for _,a in e['stages']];h,w=S[0].shape;slots={};cells=[]
    for y in range(h//8):
        for x in range(w//8):
            t=np.stack([a[y*8:y*8+8,x*8:x*8+8] for a in S])
            if not t.any():continue
            for fl in range(4):
                u=t[:,:,::-1] if fl&1 else t
                u=u[:,::-1] if fl&2 else u
                if u.tobytes() in slots:cells.append((x,y,slots[u.tobytes()],fl));break
            else:
                slots[t.tobytes()]=len(slots);cells.append((x,y,len(slots)-1,0))
    e.update(slots=[np.frombuffer(k,np.uint8).reshape(-1,8,8) for k in slots],cells=cells,n=len(S));return e
def swing(lv):
    "the first blow: from the floor behind his feet up over his head"
    r=(34,0,39,0,43,0,48)[lv-1];w=(r+27)//8+1;h=(r+20)//8+1
    return dict(arcs(lv,142,-88,w,h,24,h*8-14,lv,name=f'arc{lv}'),cx=24,cy=h*8-14)

# ---- where it is: shaft angle, blow, his hand from the middle of him and from the floor, burn ----
HOT,FLY,WARM=1.35,1.3,.7
LOW=-(D+1)                                                 # his hand when the face stands on the floor
REST=[(th,1,4,-9,0) for th in CARRY]                       # on his shoulder. Where his hand is comes with the pose
FLICKER=((0,1,0,1),(0,1,2,3),(0,1,2,1),(0,1,2,3))         # the pictures of its fire that take turns, by lean
def moves(lv):
    "five blows of twelve frames, then the ride twice. Every blow ends on his shoulder"
    held=REST[1]
    lift=[(67.5,-1,4,-15,HOT),(22.5,-1,7,-17,HOT),(-22.5,-1,8,-20,HOT),(-67.5,-1,6,-23,HOT),(-90,-1,4,-24,WARM),(-90,-1,3,-25,WARM),(-90,-1,3,-25,WARM),(-90,-1,2,-24,WARM)]+[held]*4
    ram=[(-90,1,6,-6,HOT),(-90,1,9,-6,HOT),(-67.5,1,10,-8,HOT),(-45,1,10,-11,WARM),(-45,1,9,-13,WARM),(-67.5,1,7,-16,WARM),(-90,1,3,-19,WARM)]+[held]*5
    down=(0,1,8,LOW);rise=[(*down,WARM),(-22.5,1,8,-16,WARM),(-67.5,1,4,-19,WARM)]+[held]*2
    slam=[(112.5,1,3,-29,HOT),(202.5,1,-2,-41,HOT),(292.5,1,2,-38,HOT)]+[(*down,HOT)]*2+[(*down,WARM)]*2+rise
    up=[(22.5,-1,5,-14,HOT)]+[(0,-1,3,-24,HOT)]*6+[(-22.5,-1,3,-24,WARM),(-67.5,-1,3,-25,WARM),(-90,-1,3,-25,WARM)]+[held]*2
    dive=[(0,1,0,LOW+4,HOT)]*3+[(0,1,0,LOW,HOT)]*2+[(0,1,0,LOW,WARM)]*2+rise
    ride=[(-90,1,12,-5,FLY)]*2
    return [lift,ram,slam,up,dive,ride]
TIER4={1:1,2:1,3:3,4:3,5:5,6:6,7:7}                         # whose fire it burns with
CALM={**TIER4,2:2}                                         # and at rest, for the first has no engine

# ---- into sprites of 8x16 ----
def load(spots):
    "how many are on the fullest line"
    return max((sum(y<=v<y+16 for _,y in spots) for v in range(-70,40)),default=0)
def cover(P,most,lines=99,over=(),low=False,dear={},free=-99):
    """the fewest sprites on a line over these pixels, then the fewest. What's over the limits goes, the
    emptiest first, and the dear pixels last. Above 'free' there's only his flame, and above that nothing"""
    best=None;xs=sorted({x for x,_ in P})
    for back in (0,1):
        for first in range(8):
            out=[];todo=xs[::-1] if back else xs[:]
            while todo:
                x=todo[0]+(-7 if back else 0)
                if not out:x+=first if back else -first
                todo=[u for u in todo if not x<=u<x+8]
                left=sorted({v for u,v in P if x<=u<x+8 and not any(X<=u<X+8 and Y<=v<Y+16 for X,Y in out)})
                # Hung from its top, or with nothing under its last pixel.
                while left:
                    y=left[-1]-15 if low else left[0]
                    out.append((x,y));left=[v for v in left if not y<=v<y+16]
            k=(len(out)>most,load(out),len(out))
            if best is None or k<best[0]:best=(k,out)
    out=best[1] if best else []
    ink=lambda s:sum(dear.get(q,1) for q in P if s[0]<=q[0]<s[0]+8 and s[1]<=q[1]<s[1]+16)
    busy=lambda v:sum(y<=v<y+16 for _,y in [*out,*over])>(lines if v>=free else 8 if v>=free-14 else 9)
    while len(out)>most or any(busy(v) and any(y<=v<y+16 for _,y in out) for v in range(-70,40)):
        full=out if len(out)>most else [s for s in out if any(busy(v) for v in range(s[1],s[1]+16))]
        s=min(full,key=ink);out.remove(s);LOST.append(ink(s))
    return out
def settle(P,spots):
    """the same sprites, slid up or down over their own empty rows. Those count on a line too, and at the bottom of a carried
    head they'd cut off goods on the floor, so an empty one costs more the lower it is, and far more than a fuller line higher up"""
    P={q for q,v in P.items() if v};ys=[y for _,y in spots];low=max(y for _,y in P);rooms=[]
    for x,Y in spots:
        ink=[v for u,v in P if x<=u<x+8 and Y<=v<Y+16] or [Y+15,Y];rooms.append(range(max(ink)-15,min(ink)+1))
    full={v:len({i for i,(x,Y) in enumerate(spots) for u,w in P if w==v and x<=u<x+8 and Y<=v<Y+16}) for v in range(low-19,low+17)}
    def cost():
        n=[sum(y<=v<y+16 for y in ys) for v in range(-70,40)]
        return sum(c*c+99*(c>6)+(3*(v-low+20)*max(0,c-full[v]) if v in full else 0) for v,c in zip(range(-70,40),n))
    best=cost();was=None
    while was!=best:
        was=best
        for i,room in enumerate(rooms):
            for y in room:
                old=ys[i];ys[i]=y;now=cost()
                if now<best:best=now
                else:ys[i]=old
    return [(x,y) for (x,_),y in zip(spots,ys)]
LOST=[]
def cut8(P,x,y):
    "one sprite's 32 bytes"
    out=bytearray()
    for v in range(16):
        lo=hi=0
        for u in range(8):
            k=P.get((x+u,y+v),0);lo=lo*2|k&1;hi=hi*2|k>>1
        out+=bytes((lo,hi))
    return bytes(out)
def splash(P,floor):
    "fire stops at the floor and runs out sideways along it"
    gone=[x for x,y in P if y>=floor];P={q:v for q,v in P.items() if q[1]<floor}
    if len(gone)>5:
        mid=sum(gone)/len(gone);wide=(max(gone)-min(gone))/2+9
        for x in range(int(mid-wide),int(mid+wide)+1):
            d=abs(x-mid)/wide;h=(1-d)*5+(x%4<2)*1.3*(d<.9)
            for y in range(int(floor-h+.5),floor):
                v=3 if floor-y<h*.55 and d<.7 else 2
                P[x,y]=max(P.get((x,y),0),v)
    return P
HAND={}                                                    # how low his hand is, at the lowest, with each picture of fire
DARK=set()                                                 # glowing pixels that got no sprite: iron after all
class Book:
    "tiles, lists and rows, each kept once"
    def __init__(s):s.art=[];s.steel=[];s.fire=[];s.bounds=[];s.memo={};s.spots={}
    def blob(s,b):
        if b not in s.art:s.art.append(b)
        return s.art.index(b)
    def view(s,lv,th,k):
        "the same picture serves its mirror image: a shaft that points back is one that points ahead, turned round"
        th=(th+180)%360-180;turned=abs(th)>90 or (th==-90 and k<0) or th==90
        if turned:th=(180-th+180)%360-180;k=-k
        return th,k,turned
    def lists(s,spots,pal):
        out=b''
        for i,(x,y) in enumerate(spots):out+=bytes((y&255,x&255,2*i,pal))
        return out
    def head(s,lv,th,k):
        key=('steel',lv)+s.view(lv,th,k)[:2]
        if key not in s.memo:
            _,_,t,z=key;P={q:1 if (lv,t,z,*q) in DARK else v for q,v in hammer(lv,t,z,0,0,lit=False).items() if v<4 or (lv,t,z,*q) in DARK};spots=cover(P,11,low=t<=-45);s.spots[key[1:]]=spots[:]
            if (t,z) in [s.view(lv,c,1)[:2] for c in CARRY]:spots=settle(P,spots)
            a=math.radians(t);n=(-math.sin(a)*z,math.cos(a)*z)      # the face first, then up the head, the handle last
            def rank(q):
                near=[(x,y) for x,y in P if q[0]<=x<q[0]+8 and q[1]<=y<q[1]+16];near=near or [q]
                p=sum(x*math.cos(a)+y*math.sin(a) for x,y in near)/len(near);return (p<reach(t)-R[lv]-1,-sum(x*n[0]+y*n[1] for x,y in near)/len(near))
            spots.sort(key=rank)
            xs=[x for x,_ in P];ys=[y for _,y in P];l,r,u,d=min(xs),max(xs),min(ys),max(ys)
            s.steel.append((s.blob(b''.join(cut8(P,*q) for q in spots)),s.lists(spots,4)))
            s.bounds.append(bytes(v&255 for v in(l+6,r-l+5,u+14,d-u+5)));s.memo[key]=len(s.steel)-1
        return s.memo[key]
    def flame(s,lv,th,k,burn,f,hand):
        real=lv;tier=TIER4 if burn else CALM;lv=tier[lv]
        if th==CARRY[PLAIN]:th=CARRY[1]                       # as good as the same angle
        key=('fire',lv,burn,f)+s.view(lv,th,k)[:2];HAND[key]=max(HAND.get(key,-99),hand)
        # A jet that would go into the floor needs a picture of its own.
        if not burn or max((y for (_,y),v in hammer(lv,*key[-2:],f,burn).items() if v>3),default=-99)+hand<0:hand=None
        key=(hand,)+key
        if key not in s.memo:
            t,z=key[-2:];same=[l for l in tier if tier[l]==lv];best=None
            # With the head six or seven on a line, for he has three or four. More in a view of two frames, fewer in a ride
            # and when the head is on the floor beside him.
            if burn==FLY:lines=5
            else:lines={-90:8,0:6}.get(t,7)
            glow=[(l,q) for l in same for q,v in hammer(l,t,z,0,0,lit=False).items() if v>3]
            def fit(f,size,small):
                "how many of its pixels have no sprite, its pixels and its sprites"
                P={}                                          # two levels share it: under the steel it may be too wide
                for l in same[::-1]:P.update({q:v-3 for q,v in hammer(l,t,z,f,burn,size=size,small=small).items() if v>3})
                if hand is not None:P=splash(P,-hand)
                spots=cover(P,6,lines,s.spots[real,t,z],t<=-45,{q:4 for _,q in glow},-26-HAND.get(key[1:],99))
                return sum(q not in steel and not any(X<=q[0]<X+8 and Y<=q[1]<Y+16 for X,Y in spots) for q in P),P,spots
            steel=hammer(real,t,z,0,0,lit=False)
            if burn==HOT and t==0 and hand is None:
                # Straight up it stands still long enough to see: the two that take turns, the first and last picture, are one size.
                def missing(size):return sum(fit(i,size,True)[0] for i in(0,3))/size**2
                best=fit(f*3,min((1,.92,.88,.84,.76,.68,.6),key=missing),True)
            else:
                # Never cut off square: what has no sprite burns shorter instead.
                tries=[(size,small) for size in(1,.92,.84,.76,.68,.6) for small in(True,False) if small or not burn and size>.6]
                for size,small in tries:
                    now=fit(f,size,small)
                    if best is None or now[0]<best[0]-3:best=now
                    if now[0]<4:break
            _,P,spots=best
            DARK.update((l,t,z,x,y) for l,(x,y) in glow if not any(X<=x<X+8 and Y<=y<Y+16 for X,Y in spots))
            spots.sort(key=lambda q:-sum(q[0]<=x<q[0]+8 and q[1]<=y<q[1]+16 for x,y in P))
            s.memo[key]=len(s.fire)
            for part in(spots[:3],spots[3:]):
                if part:s.fire.append((s.blob(b''.join(cut8(P,*q) for q in part)),s.lists(part,3),part is not spots and len(spots)>3 and part==spots[:3]))
        return s.memo[key]
    def cel(s,lv,m,f):
        th,k,x,y,burn=m;n=s.head(lv,th,k);b=s.bounds[n]
        foot=(b[2]+b[3]+256)%256;foot=foot-256 if foot>127 else foot          # never into the floor: his hand goes up instead
        if y+foot-18>0 and not(k==1 and th==0):y-=y+foot-18
        return bytes((n|s.view(lv,th,k)[2]<<7,s.flame(lv,th,k,burn,f,y),x&255,y&255))

# ---- big fire into tiles and cells ----
MOST=46
def runs(cells,w,turned,crack):
    "cells in the order they're painted, as runs along a row: solid?, x, y, then tile and colours, 0 ends it"
    out=b'';i=0
    if turned:cells=[(w-1-x,y,t,f^1) for x,y,t,f in cells]
    groups=[]
    for x,y,t,f in cells:groups.append((x,y,t,f))
    # the order between groups stays, but along a row they go left to right
    rows=[]
    for c in groups:
        if rows and rows[-1][0][1]==c[1]:rows[-1].append(c)
        else:rows.append([c])
    for r in rows:
        r.sort();run=[]
        for c in r+[None]:
            if run and (c is None or c[0]!=run[-1][0]+1 or len(run)==8):
                x,y=run[0][:2];out+=bytes((1+(y==crack),x,y))+b''.join(bytes((82+t,6|(f&1)<<5|(f&2)<<5)) for _,_,t,f in run)+b'\0';run=[]
            if c:run.append(c)
    return out+b'\0'
def fires(book):
    rows=[]
    for lv in(1,3,5,7):
        T={'swing':pack(swing(lv)),'blast':pack(blast(lv)),'slam':pack(slam(lv))};made={}
        for n,e in T.items():
            while len(e['slots'])>MOST:                      # the emptiest one goes
                k=min(range(len(e['slots'])),key=lambda i:np.count_nonzero(e['slots'][i]));del e['slots'][k]
                e['cells']=[(x,y,t-(t>k),f) for x,y,t,f in e['cells'] if t!=k]
            h,w=e['stages'][0][1].shape;h//=8;w//=8;first=e['stages'][0][1]
            seen=lambda c:first[c[1]*8:c[1]*8+8,c[0]*8:c[0]*8+8].any()
            cells=[c for c in e['cells'] if seen(c)]+[c for c in e['cells'] if not seen(c)]
            made[n]=dict(w=w,h=h,n=len(e['slots']),cells=[runs(cells,w,t and n!='slam',h-1 if n=='slam' else 99) for t in(0,1)],count=len(cells),
                stages=[(d,book.blob(b''.join(tile(s[i]) for s in e['slots']))) for i,(d,_) in enumerate(e['stages'])])
        a,b,c=(made[n] for n in('swing','blast','slam'))
        rows+=[(a,-2,4-a['w'],-a['h'],4,0),(b,3,-2-b['w'],-(5 if b['h']==4 else 6),2,0),(c,4-c['w']//2,-3-c['w']//2,1-c['h'],4,0),
               (c,1-c['w']//2,1-c['w']//2,1-c['h'],1,0),(c,3-c['w']//2,-2-c['w']//2,1-c['h'],1,0),(c,-c['w']//2,2-c['w']//2,1-c['h'],1,0)]
    return rows
def tile(a):
    out=bytearray()
    for r in a:out+=bytes((sum((int(v)&1)<<7-i for i,v in enumerate(r)),sum((int(v)>>1)<<7-i for i,v in enumerate(r))))
    return bytes(out)

def build():
    if not DARK:                                           # once to see where his hand is, then until nothing more goes dark
        DARK.add(0);build();DARK.clear();n=-1
        while n<len(DARK):n=len(DARK);DARK.add(0);build()
        LOST.clear()
    b=Book();cels=[];rests=[]
    for lv in range(1,8):
        out=b''
        for m in moves(lv):
            c=[b.cel(lv,q,i%2 if q[4] in(HOT,FLY) and m.count(q)>1 else 0) for i,q in enumerate(m)];out+=b''.join(c)
        cels.append(out);rests.append(b''.join(b.cel(lv,q,0)[:1]+b''.join(b.cel(lv,q,f%2 if lv==1 else f)[1:2] for f in turns) for q,turns in zip(REST,FLICKER)))
    fx=fires(b);return b,cels,rests,fx
def write():
    b,cels,rests,fx=build();x=lambda b:b.hex();out='// Drawn by work/art/draw/rocket_hammer.py. Change it there.\nnamespace pepper.knight_hammer_art\n\n'
    def many(name,doc,l):return '/// %s\npub const %s: [str; %d] = [\n%s]\n\n'%(doc,name,len(l),''.join('    "%s",\n'%v for v in l))
    out+=many('ART','Tiles, as they lie in the cartridge: a head, some fire, or one stage of the fire on the wall.',[x(v) for v in b.art])
    out+=many('STEEL','A head at one angle: which tiles, then y, x, tile and colours of each sprite.',['%04x%s'%(a,x(l)) for a,l in b.steel])
    out+=many('BOUNDS','What each head hits, from his hand: x, width, y, height.',[x(v) for v in b.bounds])
    out+=many('FIRE','The fire out of its bells and the glow inside, three sprites at most. 01 at the end: the next one belongs to it.',['%04x%s%s'%(r[0],x(r[1]),'01' if r[2] else '') for r in b.fire])
    out+=many('CELS','By level, five blows of twelve frames and then two of the ride: the head, 128 more when it is turned round, the fire, and where his hand is.',[x(v) for v in cels])
    out+=many('REST','By level, on his shoulder, once for each lean and once without gaps for his fists: the head, and the fire four times.',[x(v) for v in rests])
    shapes=[]
    for e,*_ in fx:
        if e not in shapes:shapes.append(e)
    out+=many('CELLS','The fire on the wall as runs of cells: 1 for wall or 2 for floor, x, y, then tile and colours. Facing right, then left.',[x(e['cells'][k]) for e in shapes for k in(0,1)])
    out+=many('STAGES','Its stages: how long, and which tiles.',[''.join('%02x%04x'%q for q in e['stages']) for e in shapes])
    out+='/// Swing, blast, slam, take-off, landing and the start of a ride, for levels I, III, V and VII: the shape, its first column to\n/// the right and to the left, its first row, how many rows, tiles, on which frame it may show, and whether it is turned round.\n'
    out+='pub const FIRES: [[i64; 8]; %d] = [\n%s]\n'%(len(fx),''.join('    %s,\n'%[shapes.index(e),r,l,y,e['h'],e['n'],c,t] for e,r,l,y,c,t in fx))
    root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')
    open(os.path.join(root,'knight_hammer_art.blood'),'w').write(out)
if __name__=='__main__':
    b,cels,rests,fx=build();ln=lambda l:sum(map(len,l))
    print('art',ln(b.art),'steel',len(b.steel),'fire',len(b.fire),'lists',sum(len(r[1]) for r in b.steel+b.fire),'cells',sum(ln(r[0]['cells']) for r in fx[::6]+fx[1::6]+fx[2::6]),'lost pixels',LOST)
    print('steel sprites',[len(r[1])//4 for r in b.steel]);print('fire',[len(r[1])//4 for r in b.fire])
    print([(r[0]['n'],r[0]['count']) for r in fx])
    if '--write' in sys.argv:write()
