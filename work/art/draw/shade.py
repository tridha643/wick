"""The Shade. Coordinates on the wall are pixels, from its top left."""
from PIL import Image, ImageDraw
import numpy as np

SOOT = [(0,0,1), (5,7,11), (15,24,29)]
IRON = [(0,0,1), (9,12,16), (21,26,28)]
GLOW = [(0,0,1), (9,12,16), (21,29,31)]
FIRE = [(19,4,1), (31,14,1), (31,31,17)]
DANGER = [(6,1,2), (28,4,5), (31,27,20)]
EYES = [
    [".....2....2.....","...223....322...","..2333....3332..",".23333....33332.",".23332....23332.","..222......222.."],
    ["................","................",".....2....2.....","..2233....3322..",".23332....23332.","..222......222.."],
    ["................","................","................","................","..2222....2222..","................"]]

def pixels(rows):
    return np.array([[0 if c=='.' else int(c) for c in row] for row in rows],np.uint8)

class Wall:
    def __init__(self):
        self.im=Image.new('L',(104,80))
        self.d=ImageDraw.Draw(self.im)
        self.steel=Image.new('L',self.im.size)
        self.sprites=[]

    def hood(self,x,y,blink=0):
        # A bent peak, double seam, cavern under the brim. (x,y) at crown.
        def path(q): return [(x+u,y+v) for u,v in q]
        def line(q,c=2): self.d.line(path(q),c)
        def fill(q,c): self.d.polygon(path(q),c)
        edge=[(-18,4),(-12,1),(-7,0),(1,0),(7,2),(12,6),(16,12),(17,16),(15,22),(12,25)]
        fill(edge+[(5,28),(-9,30),(-17,24),(-13,14),(-10,8)],1)
        fill([(-13,4),(-7,1),(1,1),(8,4),(12,8),(16,15),(10,12),(7,12),(3,10),(-2,14),(-7,21),(-6,14),(-11,18),(-6,8),(-10,10),(-8,5)],2)
        line(edge,3)
        line([(-17,4),(-10,4),(-6,7)],2)
        line([(-4,2),(1,2),(5,4)],3)
        line([(-5,5),(-2,7),(-5,7),(-7,10)],1)
        line([(3,6),(7,9),(10,10)],1)
        line([(-8,23),(-4,16),(3,10),(11,12),(15,15)],2)
        line([(-3,16),(3,11),(7,12)],3)
        line([(-13,16),(-14,21),(-9,25),(2,29),(10,26)],2)
        line([(-9,25),(-3,27)],3)
        line([(16,16),(14,22),(12,23)],2)
        self.sprites.append(('eyes'+str(blink),x-4,y+15,pixels(EYES[blink]),GLOW))

    def cloak(self,x,y,tail=0):
        d=self.d
        hem=[(x-10,y+4),(x-20,y+6),(x-26,y+10),(x-31,y+17),(x-34,y+28),(x-37,y+34),(x-33,y+31),
             (x-37,65),(x-43,74-tail),(x-35,70-tail),(x-39,79-tail),(x-25,77-tail),(x-23,71-tail),
             (x-21,78-tail),(x-11,79-tail),(x-9,74-tail),(x-7,79-tail),(x+8,78-tail),(x+20,64),(x+16,y+14),(x+8,y+7)]
        d.polygon(hem,1)
        d.line(hem[:6],3,2)
        d.line(hem[6:10],3)
        d.line([(x-22,y+9),(x-28,y+15),(x-32,y+25),(x-31,y+25),(x-27,y+20)],2)
        d.line([(x-31,y+27),(x-34,62),(x-40,71-tail)],2)
        d.polygon([(x-24,y+24),(x-29,66),(x-34,75-tail),(x-30,72-tail),(x-26,74-tail)],2)
        d.line([(x-21,y+31),(x-20,63),(x-16,74-tail)],2)
        d.line([(x-20,y+13),(x-12,y+8),(x-6,y+8)],2)
        d.line([(x-17,y+14),(x-10,y+11),(x-4,y+16),(x+5,y+17)],2)
        d.line([(x-16,y+16),(x-6,y+19),(x+3,y+19)],2)

    def disc(self,x,y,w=23,h=29,lean=0):
        if lean:
            face=Wall()
            face.disc(x,y,w,h)
            self.shield=(x,y)
            for v in range(y-h,y+h+1):
                u=x-w+round(lean*(y-v)/h)
                box=(x-w,v,x+w+1,v+1)
                mask=face.steel.crop(box).point(lambda p:p*255)
                self.im.paste(face.im.crop(box),(u,v),mask)
                self.steel.paste(face.steel.crop(box),(u,v),mask)
            return
        self.shield=(x,y)
        d=self.d
        def oval(r): return (x-round(w*r),y-round(h*r),x+round(w*r),y+round(h*r))
        d.ellipse(oval(1),2,1)
        ImageDraw.Draw(self.steel).ellipse(oval(1),1)
        d.arc(oval(1),200,345,3)
        d.arc(oval(.94),189,275,3)
        d.ellipse(oval(.82),2,1)
        d.arc(oval(.77),8,152,1)
        d.arc(oval(.77),194,239,3)
        for u,v in [(.48,-.44),(.39,-.41),(-.49,.56),(.46,.36),(.6,.32),(-.38,-.46)]:
            a,b=x+int(u*w),y+int(v*h)
            d.line((a,b,a+2,b-3),3 if v<0 else 1)
        d.rectangle((x-2,y-int(h*.8),x+2,y+int(h*.8)),2,1)
        d.rectangle((x-int(w*.8),y-2,x+int(w*.8),y+2),2,1)
        d.line((x-1,y-int(h*.8)+1,x-1,y-8),3)
        d.line((x-int(w*.8)+1,y-1,x+int(w*.8)-1,y-1),3)
        for a in range(0,360,30):
            for r in ((.9,.58) if a%90==0 else (.9,)):
                u=x+round(w*r*np.cos(np.radians(a)))
                v=y+round(h*r*np.sin(np.radians(a)))
                d.ellipse((u-1,v-1,u+1,v+1),1)
                d.point((u,v-1),3)
        d.ellipse(oval(.39),2,1)
        d.arc(oval(.35),185,310,3)
        d.ellipse(oval(.28),2,1)
        d.arc(oval(.23),178,289,3)
        d.line((x-3,y,x+1,y-5),3)
        d.line((x-1,y+1,x+1,y-2),3)
        d.arc(oval(.22),20,103,1)

    def grip(self,x,y,side=1):
        for i in range(4):
            u,v=x+side*(i if i<2 else 3-i),y+3*i
            pts=[(u-4*side,v+2),(u-1*side,v),(u+3*side,v),(u+5*side,v+3)]
            self.d.line(pts,1,5)
            self.d.line(pts,2,2)
            self.d.point(pts[1],3)

def fingers(b,x,y,reach=0):
    """The wrist and the heel of the palm stay planted while the thumb opens."""
    d=b.d
    d.ellipse((x-7,y-6,x+7,y+6),1)
    for i,drop in enumerate((7,10,11,9)):
        u=x+3*i-5
        v=y+drop
        q=[(u,y),(u+1,y+4),(u+reach,v),(u+reach+2,v-1)]
        d.line(q,1,4)
        d.line(q[:3],2,2)
        d.line(q[1:2]+[(u+1,y+5)],3)
    d.line([(x+4,y-3),(x+8,y),(x+8,y+4)],1,4)
    d.line([(x+4,y-4),(x+8,y),(x+8,y+3)],2,2)
    d.line([(x-6,y),(x-4,y-4),(x+2,y-5)],3)

def collar(b,x,y):
    d=b.d
    d.polygon([(x-18,y-6),(x-7,y-1),(x+3,y+1),(x+16,y-5),(x+12,y+4),(x+3,y+7),(x-8,y+4)],1)
    d.line([(x-19,y-6),(x-9,y-1),(x+2,y+2),(x+15,y-4)],2,2)
    d.line([(x-8,y+3),(x+2,y+6),(x+7,y+4)],2)
    d.line([(x+8,y),(x+14,y-3)],3)

def stand(name,i):
    b=Wall()
    walk=name.endswith('walk')
    bare=name.startswith('bare')
    turn=name=='turn'
    dy=(0,1,0,-1)[i] if walk else i
    x=48 if turn else 49
    b.cloak(x,13+dy,(2,4,3,1)[i] if walk else i)
    if walk:
        # The planted foot cancels the wall's two-pixel advance.
        for foot,lift in [((35,33,31,33)[i],(0,0,0,3)[i]),((60,62,64,62)[i],(0,4,0,0)[i])]:
            boot(b,foot,79-lift)
    else:
        boot(b,35)
        boot(b,59)
    if bare:
        sleeve(b,(61,27+dy),(75,36+dy),(79,48+dy))
        fingers(b,79,48+dy,2)
        sleeve(b,(34,27+dy),(24,43+dy),(30-(0,2,4,2)[i],55+dy))
        fingers(b,30-(0,2,4,2)[i],55+dy)
        b.d.line([(41,43),(48,48),(52,46),(57,52),(61,47)],2,2)
        b.d.line([(45,55),(47,63),(54,71)],2,2)
        b.d.line([(66,52),(66,64),(63,69)],2)
        collar(b,51,33+dy)
    b.hood(x+(3 if bare else -5 if turn else 0),max(0,1+dy-int(walk)),int(turn))
    if not bare:
        sx=51 if turn else 62
        sy=51 if not walk else 50+dy
        radius=26 if turn else 23
        b.disc(sx,sy,radius,28)
        b.grip(sx-radius+3,sy-19,-1)
        b.grip(sx+radius-8,sy-24)
    return shifted(b,2*i if walk else 0)

GROUPS = dict(guard=2,turn=1,walk=4,slam_up=2,slam=2,bent=1,charge=2,dazed=2,sink=1,
              knee=2,rise=1,bare=2,bare_walk=4,throw_up=1,throw=1,fists_up=1,fists=1,hurt=1,melt=6)
POSES = [(name,i) for name,n in GROUPS.items() for i in range(n)]

def boot(b,x,y=79):
    b.d.polygon([(x-6,y-12),(x+4,y-9),(x+5,y-5),(x+12,y-3),(x+13,y),(x-6,y)],1)
    b.d.line([(x-3,y-8),(x+4,y-6),(x+5,y-4),(x+11,y-3)],2,2)
    b.d.line([(x+5,y-5),(x+11,y-3)],3,2)

def sleeve(b,start,elbow,end):
    d=b.d
    d.line([start,elbow,end],1,14,joint='curve')
    d.line([(x-3,y-4) for x,y in (start,elbow,end)],2,3)
    d.line([(x-3,y-6) for x,y in (elbow,end)],3)
    x,y=elbow
    d.line([(x-6,y+2),(x,y+4),(x+4,y+4)],2)
    x,y=end
    d.ellipse((x-6,y-6,x+6,y+6),1,2)
    for i in range(3): d.line((x-3+i*3,y-2,x-4+i*3,y+3),2)

def strike(b,x,second=False):
    d=b.d
    for side in (-1,1):
        for j,h in enumerate((15,9,5)):
            u=x+side*(5+6*j+7*second)
            v=79-h+second*5
            d.polygon([(u-side*7,79),(u-side*3,v+7),(u+side*3,v),(u+side*2,v+7),(u+side*8,v+6),(u+side*5,79)],3)
            d.line((u,v+6,u-side*5,79),2,2)
        for dist,dy in [(13,15),(18,10)]:
            u=x+side*(dist+second*6)
            v=79-dy-3*second
            d.polygon([(u-2,v),(u,v-2),(u+3,v-1),(u+1,v+3)],1)
            d.line((u-2,v,u,v-2,u+2,v-1),3)
    d.polygon([(x-25,79),(x-18,76),(x-6,75),(x,72),(x+10,76),(x+24,79)],3)

def run_legs(b,i):
    d=b.d
    back=18-4*i
    boot(b,back,79-4*i)
    d.line([(back,72-4*i),(31,55),(42,47)],1,12)
    d.line([(back+4,72-4*i),(34,59),(43,52)],2,2)
    d.line([(back-5,69-4*i),(26,53)],3,2)
    front=57-4*i
    d.line([(40,52),(front,57),(front,74)],1,14,joint='curve')
    boot(b,front)
    d.line([(front-3,55),(front,57),(front-2,69)],2,3)
    d.line([(front+3,54),(front+6,57),(front+5,69),(front+11,75)],3,2)

def lunge(charge=False,i=0,bent=False):
    b=Wall()
    d=b.d
    run_legs(b,i if charge else 0)
    y=18 if charge else 20 if bent else 10+3*i
    tip=41 if charge else 58 if bent else 49+i*4
    tail=[(56,y+12),(45,y+5),(34,y+6),(23,y+11),(14,y+20),(6,tip),
          (7,tip+3),(19,tip),(9,tip+10),(14,tip+11),(29,53+6*bent),(24,60+8*bent),
          (38,57),(34,63),(49,57),(53,62),(65,50),(68,37)]
    d.polygon(tail,1)
    d.line(tail[:6],3,2)
    d.line(tail[7:10],2,2)
    for n in range(3):
        d.line([(42+n*4,y+10+n*4),(30+n*5,y+12+n*5),(11+n*10,tip+1+n*6)],2,2)
    sleeve(b,(40,y+21),(52,48 if charge else 49),(72,48))
    b.hood(49 if charge else 50,y,int(bent))
    if charge:
        b.disc(80,45,16,26)
        b.grip(66,42,-1)
    else:
        b.disc(80,51,14,28,4)
        b.grip(67,46,-1)
        if not bent: strike(b,78,i)
    return b

def lift(i):
    b=Wall()
    b.cloak(46,13+i,3)
    boot(b,28)
    boot(b,62)
    y=37-i*9
    sleeve(b,(34,35),(48,39-i*5),(68,y-4))
    sleeve(b,(53,31),(72,32-i*9),(86,y-11))
    b.hood(39,8-4*i)
    b.d.line([(36,41),(48,45),(63,37-i*6)],2,2)
    b.d.line([(28,40),(36,48),(48,50)],2,2)
    b.disc(77,y,16,28,3-6*i)
    b.grip(63,y-6,-1)
    b.grip(88,y-15)
    return b

def daze(i):
    b=Wall()
    b.cloak(50,18,1)
    boot(b,33)
    boot(b,59)
    b.hood(40+i*2,12-i*2,2-i)
    collar(b,44,42-i*2)
    sleeve(b,(32,37),(22,49),(22,63))
    fingers(b,22,63)
    b.disc(73,55,20,24,7)
    b.grip(55,42,-1)
    return b

def fist(b,x,y):
    d=b.d
    d.ellipse((x-11,y-10,x+10,y+9),1,2)
    for j in range(4):
        u=x-10+5*j
        v=y+abs(2-j)
        d.rounded_rectangle((u,v-7,u+5,v+4),2,2,1)
        d.line((u+1,v-6,u+3,v-6),3,2)
    d.line([(x-8,y+3),(x-3,y-1),(x+4,y)],1,7)
    d.line([(x-8,y+3),(x-3,y-1),(x+4,y)],2,3)

def smash(up):
    b=Wall()
    d=b.d
    if up:
        b.cloak(49,16,3)
        boot(b,36)
        boot(b,60)
        for x,sgn in [(15,-1),(87,1)]:
            sleeve(b,(50+sgn*14,34),(x-sgn*4,39),(x,13))
            fist(b,x,11)
            d.line((x-4,25,x-4,33),3,2)
        b.hood(49,8)
        collar(b,49,37)
    else:
        run_legs(b,0)
        b.cloak(51,26,8)
        b.hood(53,24,1)
        for x,sgn in [(23,-1),(80,1)]:
            sleeve(b,(50+sgn*12,39),(x+sgn*4,47),(x,65))
            fist(b,x,69)
            strike(b,x,True)
    return b

def reach():
    b=Wall()
    b.cloak(49,23,3)
    boot(b,35)
    boot(b,60)
    b.hood(57,17,1)
    sleeve(b,(34,41),(25,53),(38,69))
    fingers(b,38,68,3)
    sleeve(b,(66,43),(80,52),(83,70))
    for v in (75,78):
        b.d.ellipse((59,v-2,101,v+1),1,3 if v==78 else 2)
    b.d.polygon([(71,63),(78,64),(86,62),(93,76),(70,77)],1)
    b.d.line([(85,60),(91,72),(98,76)],3,2)
    return b

def toss(up):
    b=Wall()
    d=b.d
    if up:
        b.cloak(57,18,1)
        boot(b,42)
        boot(b,70)
        sleeve(b,(43,34),(25,32),(22,19))
        sleeve(b,(69,33),(78,45),(88,40))
        fingers(b,88,40)
        b.hood(59,10)
        b.disc(22,22,20,21)
        fracture(d,22,22)
        b.grip(38,18)
    else:
        run_legs(b,0)
        b.cloak(47,13,9)
        b.hood(55,7)
        sleeve(b,(37,34),(65,38),(88,31))
        for j in range(4):
            y=26+3*j
            d.line([(85,y+3),(93,y),(101-j,y-4+j*2)],1,4)
            d.line([(88,y+2),(93,y),(100-j,y-4+j*2)],2,2)
            d.line([(94,y),(100-j,y-4+j*2)],3,2)
        d.line([(77,16),(83,14),(100,12)],3,2)
        d.line([(84,44),(97,40)],3,2)
    d.line([(35,39),(49,46),(63,43)],2,2)
    d.line([(33,44),(42,50),(48,59)],2,2)
    return b

def fracture(d,x,y):
    for p in [[(-8,-20),(-3,-13),(-7,-10),(2,0),(2,7),(9,9),(7,14),(12,18)],
              [(0,-3),(8,-8),(11,-7),(19,-11)]]:
        d.line([(x+u,y+v) for u,v in p],1,3)
        d.line([(x+u+1,y+v) for u,v in p],3)

def flame(i):
    a=Image.new('L',(16,16))
    d=ImageDraw.Draw(a)
    d.polygon([(0,6),(4,8),(3,3),(6,6),(9,0),(10,8),(14,4),(13,8),(15,7),(13,13),(8,15),(3,13)],1)
    d.polygon([(2,8),(6,10),(5,6),(7,8),(9,3),(10,10),(13,8),(12,12),(8,15),(4,13)],2)
    d.polygon([(5,10),(7,11),(8,7),(10,11),(11,11),(8,14),(6,13)],3)
    if i: a=a.resize((12,12),0); q=Image.new('L',(16,16)); q.paste(a,(2,3)); a=q
    return np.asarray(a)

def knee(i=0):
    b=Wall()
    d=b.d
    b.cloak(52,22,2)
    boot(b,72)
    d.ellipse((34,61,59,79),1,2)
    d.ellipse((59,50,80,65),1,2)
    d.line([(75,55),(75,71)],1,10)
    d.line([(80,56),(79,69)],2,2)
    d.line([(60,56),(67,50),(74,50),(79,54)],3)
    sleeve(b,(61,35),(73,44),(82,60))
    sleeve(b,(33,39),(32,54),(43,68))
    b.hood(58,11+i,1)
    for path in [[(54,49),(46,45),(44,41),(41,42),(38,39)],[(52,49),(42,52),(41,56)],[(52,50),(56,58),(56,63)],[(56,49),(63,44),(65,45),(69,41)],[(57,52),(64,57)]]:
        d.line(path,3 if i==0 else 2)
    b.sprites.append(('heart'+str(i),46,40,flame(i),FIRE))
    dropped(b)
    return b

def dropped(b):
    """The broken rim has landed on its side with a piece missing."""
    b.disc(23,69,22,10,3)
    d=b.d
    d.polygon([(1,65),(6,60),(10,64),(15,63),(21,68),(13,68),(7,72),(1,71)],1)
    d.line([(10,62),(16,64),(21,68),(15,68),(9,72)],3)
    d.line([(21,68),(30,70),(27,73),(35,76)],1,3)
    d.line([(22,68),(30,69),(28,72),(35,75)],3)
    d.polygon([(1,79),(5,73),(13,75),(9,79)],2,1)
    d.line([(3,77),(6,74),(10,75)],3)
    del b.shield

def stagger(rising):
    b=Wall()
    d=b.d
    if rising:
        b.cloak(53,20,3)
        boot(b,39)
        boot(b,67)
        sleeve(b,(40,38),(30,49),(34,63))
        fingers(b,34,62,3)
        sleeve(b,(67,38),(79,43),(81,54))
        fingers(b,81,54)
        b.hood(55,10)
        collar(b,55,40)
        d.line([(47,49),(54,52),(58,50),(65,55)],2,2)
        dropped(b)
    else:
        b.cloak(44,14,3)
        boot(b,35)
        boot(b,60)
        sleeve(b,(38,28),(21,34),(13,24))
        fingers(b,13,25,-3)
        sleeve(b,(58,32),(73,40),(88,31))
        fingers(b,88,31,2)
        b.hood(38,3,2)
        collar(b,41,32)
        for path in [[(46,44),(53,53),(58,52),(67,61)],[(45,46),(41,55),(44,59),(40,65)],[(46,45),(55,41),(57,38)]]:
            d.line(path,3,2)
    return b

def melt(i):
    b=Wall()
    d=b.d
    top=(6,16,28,41,50,55)[i]
    # Each fold drains on its own. Keep a floor-level lip under the puddle.
    x=52
    pool=(28,35,40,46,49,43)[i]
    for j in range(-2,3):
        u=x+j*pool//3
        h=(4,7,10,8,6,3)[i]-abs(j)
        d.ellipse((u-pool//3,79-h*2,u+pool//3,79),1)
    for j in range(4):
        s=(-1,1)[j%2]
        u=x+s*(pool-6-j//2*6)
        v=77-3*(j//2)
        d.line((u,v,u-s*(6+j),v),2,2)
    if i<4:
        y=top+13
        edge=[(54,y+3),(42,y),(32,y+3),(24,y+10),(21-i*2,y+18),(18-i*2,69),(15-i*3,74)]
        right=[(87+i*2,74),(82+i,70),(78,y+15),(70,y+8),(63,y+4)]
        d.polygon(edge+right,1)
        d.line(edge[1:],3,2)
        d.line(right[1:],2,2)
        for j,u in enumerate([26,35,44,60,68,74]):
            v=y+12+j%3
            stop=min(77,v+(21,16,9,12,19,8)[j]-i*2)
            d.line([(u,v),(u-3,stop)],2,2)
            d.ellipse((u-4,stop-2,u-2,stop+1),2)
        if i<2:
            sleeve(b,(34,y+12),(31,49+6*i),(36,59+6*i))
            fingers(b,36,59+6*i)
            sleeve(b,(65,y+12),(75,49+6*i),(72,60+6*i))
            fingers(b,72,60+6*i)
    if i<5:
        b.hood(52,top,0 if i<4 else 1)
    else:
        d.polygon([(28,76),(34,73),(39,72),(44,68),(48,67),(52,68),(62,66),(68,68),(73,72),(84,75)],1)
        d.line([(35,73),(44,68),(49,67)],2,2)
        b.sprites.append(('eyes2',48,69,pixels(EYES[2]),GLOW))
    for u,v,j in [(19,59,0),(84,55,1),(30,51,2),(72,43,3),(44,31,4),(61,25,5)]:
        if i>=j//2 and i<=j+2:
            v+=6*(i-j//2)+max(0,i-3)*9
            d.polygon([(u,v-5),(u-2,v),(u-1,v+2),(u+1,v+2),(u+2,v)],1)
            d.line((u-1,v-2,u-1,v),2)
    return b

def shifted(b,dx):
    if dx:
        for im in (b.im,b.steel):
            im.paste(im.crop((0,0,104-dx,80)),(dx,0))
            ImageDraw.Draw(im).rectangle((0,0,dx-1,79),0)
        b.sprites=[(n,x+dx,y,a,p) for n,x,y,a,p in b.sprites]
        if hasattr(b,'shield'): b.shield=(b.shield[0]+dx,b.shield[1])
    return b

def pose(name,i):
    if name=='charge': return shifted(lunge(True,i),4*i)
    if name in ('slam','bent'): return lunge(False,i,name=='bent')
    if name=='knee': return knee(i)
    if name in ('guard','walk','turn','bare','bare_walk'): return stand(name,i)
    if name=='slam_up': return lift(i)
    if name=='dazed': return daze(i)
    if name=='sink': return reach()
    if name in ('throw_up','throw'): return toss(name=='throw_up')
    if name in ('fists_up','fists'): return smash(name=='fists_up')
    if name in ('rise','hurt'): return stagger(name=='rise')
    if name=='melt': return melt(i)
    raise ValueError(name)

def spinning(i):
    a=Image.new('L',(32,32))
    d=ImageDraw.Draw(a)
    d.ellipse((0,0,31,31),2,1)
    d.ellipse((3,3,28,28),1,3)
    d.ellipse((5,5,26,26),2)
    for j in range(4):
        angle=np.radians(j*90+i*22.5)
        def at(x,y):
            return (round(15.5+x*np.cos(angle)-y*np.sin(angle)),round(15.5+x*np.sin(angle)+y*np.cos(angle)))
        d.line([at(0,0),at(12,0)],1,5)
        d.line([at(0,0),at(12,0)],2,3)
        d.line([at(5,-1),at(11,-1)],3)
        for y in (-6,6):
            u,v=at(12,y)
            d.ellipse((u-1,v-1,u+1,v+1),1)
            d.point((u,v),3)
        if j==0:
            d.polygon([at(16,-5),at(12,-3),at(10,0),at(15,0),at(16,3)],0)
            d.line([at(13,-5),at(10,-2),at(7,-4),at(3,-1)],1,2)
    d.ellipse((9,9,22,22),2,1)
    d.ellipse((11,11,20,20),1,3)
    d.ellipse((13,12,19,18),2)
    d.line((13,16,16,13),3,2)
    d.arc((0,0,31,31),193+i*23,270+i*23,3,2)
    return np.asarray(a)

def hand(i):
    a=Image.new('L',(32,32))
    d=ImageDraw.Draw(a)
    d.ellipse((0,24,31,31),1,2)
    d.arc((0,24,31,31),187,314,3,2)
    d.arc((2,26,29,30),7,160,3)
    if not i: return np.asarray(a)
    drop=[0,18,0,9][i]
    palm=[(3,13),(9,11),(20,9),(28,14),(25,24),(27,31),(5,31),(7,24)]
    d.polygon([(x,y+drop) for x,y in palm],1)
    fingers=[[(10,22),(4,17),(3,12),(6,9)],[(10,15),(7,9),(9,4),(11,3)],
             [(14,15),(14,6),(17,2),(19,2)],[(19,15),(21,7),(24,4),(26,5)],[(23,19),(27,12),(30,10)]]
    for j,q in enumerate(fingers):
        path=[(x+(2 if i==3 and j<2 else -2 if i==3 and j>2 else 0),y+drop) for x,y in q]
        d.line(path,1,7,joint='curve')
        d.line([(x-2,y) for x,y in path],2,2)
        d.line([(x-2,y-1) for x,y in path[1:]],3,2)
    d.line([(5,16+drop),(10,21+drop),(13,25+drop)],2,2)
    d.line([(28,14+drop),(24,22+drop),(24,25+drop),(26,29+drop)],3,2)
    d.line([(3,17+drop),(8,22+drop),(6,29+drop)],3,2)
    d.line([(11,30),(16,29),(19,30)],2)
    return np.asarray(a)

def watch(i):
    a=Image.new('L',(16,16))
    d=ImageDraw.Draw(a)
    bottom=[(14,9),(12,12),(8,13),(4,12),(2,9)]
    top=[[(2,8),(8,5),(12,1),(14,2)],[(2,9),(8,8),(13,5),(14,6)],[(2,9),(7,11),(11,10),(14,8)]][i]
    d.line(top+bottom+[top[0]],1,3)
    d.polygon(top+bottom,2)
    if i<2:
        d.polygon(([(4,8),(9,6),(12,3)] if not i else [(4,10),(9,9),(12,7)])+[(12,9),(10,11),(6,11)],3)
    else: d.line([(4,9),(8,10),(13,8)],1,2)
    return np.asarray(a)

def pictures():
    for n,rows in zip(('eyes','eyes_half','eyes_shut'),EYES): yield n,pixels(rows),3
    yield 'heart',flame(0),1
    yield 'heart_2',flame(1),1
    for i in range(2):
        a=Image.new('L',(16,32))
        d=ImageDraw.Draw(a)
        paths=[[(1,0),(7,8),(3,10),(9,16)]]
        if i: paths.extend([[(9,16),(6,21),(11,23),(7,31)],[(8,15),(11,10),(15,11)]])
        for path in paths:
            d.line(path,1,4)
            d.line(path,3,2)
        yield f'crack_{i+1}',np.asarray(a),3
    for i in range(4): yield f'flying_{i+1}',spinning(i),3
    for i in range(4): yield f'hand_{i+1}',hand(i),3
    yield 'shard',pixels(['..33333.','.32221..','32221...','.221....','.21.....','..1.....']),3
    for i,n in enumerate(('watch','watch_half','watch_shut')): yield n,watch(i),3

def pack(b):
    a=np.asarray(b.im)
    steel=np.asarray(b.steel)
    tiles,ids,mapping=bytearray(),{},bytearray()
    for v in range(0,80,8):
        for u in range(0,104,8):
            cell=a[v:v+8,u:u+8]
            if not cell.any():
                mapping.extend((255,0))
                continue
            if cell.tobytes() not in ids:
                n=len(tiles)//16
                tiles.extend(np.packbits(np.stack([cell&1,cell>>1],axis=1),axis=2).tobytes())
                for f in range(4):
                    ids[cell[::(-1 if f&2 else 1),::(-1 if f&1 else 1)].tobytes()]=(n,32*f)
            n,f=ids[cell.tobytes()]
            mapping.extend((n,f+int(steel[v:v+8,u:u+8].any())))
    assert len(tiles)//16<128 and len(mapping)==260
    return tiles,mapping

def hood(eyes):
    """Half a cowl, reflected by the room painter. The seam is at x=24."""
    a=Image.new('L',(24,40))
    d=ImageDraw.Draw(a)
    edge=[(23,1),(18,2),(12,5),(7,10),(5,16),(2,20),(4,19),(1,26),(4,24),
          (0,32),(5,29),(3,36),(7,33),(6,38),(10,34),(14,36),(13,33),(20,38),(19,35),(23,39)]
    d.polygon(edge,1)
    d.polygon([(23,2),(16,4),(10,9),(7,16),(11,12),(9,18),(18,11),(23,9)],2)
    d.line(edge[:4],3)
    d.line([(7,11),(5,16),(4,17)],2,2)
    d.line([(15,8),(20,5),(23,5)],1)
    d.line([(10,19),(16,14),(22,11),(23,11)],2,2)
    d.line([(13,16),(18,13)],3)
    d.line([(7,20),(5,26),(9,22)],2)
    d.line([(1,30),(4,26)],3)
    d.line([(6,32),(9,27),(13,30),(20,33)],2,2)
    d.line([(9,29),(13,32)],3)
    d.line([(17,30),(22,32)],2)
    if eyes==2:
        d.line([(11,23),(14,25),(18,25),(21,23)],2,2)
    else:
        top=[(10,22),(15,20),(20,15),(21,16)] if not eyes else [(10,23),(16,22),(21,19)]
        d.polygon(top+[(21,23),(19,26),(15,27),(12,26)],2)
        d.polygon([(x+int(x<19),y+1) for x,y in top]+[(20,23),(18,25),(14,25)],3)
    return np.asarray(a)

def hood_code(hexdata):
    rows=[]
    for i in range(3):
        a=hood(i).reshape(5,8,3,8).transpose(0,2,1,3)
        tiles=np.packbits(np.stack([a&1,a>>1],axis=3),axis=4).tobytes()
        assert len(tiles)==240
        rows.append(hexdata(tiles))
    return '''/// Left half of the warning, three tiles across and five down. Mirror for the right.
pub fn hood(eyes: u64) -> Vec<u8> {
    let frames = [
        '''+',\n        '.join(rows)+''',
    ]
    pepper.knight_ui.bytes(frames[eyes])
}

/// The caller supplies colour zero from the wall under the hood.
pub fn hood_colours() -> Vec<u8> {
    let out: Vec<u8> = []
    for c in [
        0u16, pepper.knight_boss_art.rgb(4, 5, 9), pepper.knight_boss_art.rgb(6, 8, 12), pepper.knight_boss_art.rgb(9, 13, 17),
        0, pepper.knight_boss_art.rgb(2, 3, 6), pepper.knight_boss_art.rgb(5, 8, 13), pepper.knight_boss_art.rgb(13, 20, 24),
        0, pepper.knight_boss_art.rgb(0, 0, 1), pepper.knight_boss_art.rgb(5, 8, 13), pepper.knight_boss_art.rgb(19, 28, 31),
    ] {
        out.push((c & 255).to_u8())
        out.push((c >> 8).to_u8())
    }
    out
}
'''

def hall():
    """A repeated stone vault, with tall fluted columns at the ends."""
    roof=Image.new('L',(80,80),1)
    d=ImageDraw.Draw(roof)
    for y in range(0,80,8):
        d.line((0,y,79,y),2)
        for x in range(y%16,80,16): d.line((x,y,x,y+7),2)
    # The camera at ground level sees the last four rows of the arch.
    d.ellipse((1,33,78,108),2,1,2)
    d.ellipse((4,36,75,105),1,3,1)
    d.ellipse((8,40,71,101),2)
    d.ellipse((10,43,69,98),1)
    d.ellipse((13,46,66,95),0,3,2)
    d.rectangle((13,70,66,79),0)
    for x in (11,67):
        d.line((x,67,x,79),1,2)
    for x in (12,22,32):
        y=round(70-((37**2-(x-40)**2)**.5))
        u=round(40+(x-40)*.70)
        d.line((x,y,u,round(70+(y-70)*.70)),1,2)
    d.polygon([(34,33),(45,33),(43,45),(39,50),(36,45)],1,2)
    d.polygon([(39,36),(42,40),(39,45),(37,40)],3)
    d.rectangle((0,65,14,68),1)
    d.line((0,65,14,65),3)
    d.rectangle((0,70,11,79),1)
    d.line((0,70,11,70),2)
    for x in (3,7,10):d.line((x,71,x,79),2)
    # In the clear span, the three inks never overlap. One shows in each region.
    d.rectangle((24,56,55,79),0)
    d.rectangle((39,56,40,61),1)
    d.polygon([(39,60),(36,62),(35,67),(33,70),(33,71),(40,71),(40,60)],1)
    d.rectangle((39,73,40,74),1)
    d.line([(31,56),(31,60),(30,64)],2,2)
    d.polygon([(31,67),(29,71),(30,73),(32,73),(33,71)],2)
    d.polygon([(37,74),(35,77),(36,79),(38,79),(38,77)],2)
    d.line([(24,56),(26,63),(26,71),(30,77)],3,2)
    d.line([(26,67),(29,65),(29,62)],3)
    d.line([(27,73),(31,75),(33,74)],3)
    d.line([(26,69),(24,67)],3)
    d.line([(30,77),(34,77)],3)
    left=roof.crop((0,0,40,80))
    roof.paste(left.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(40,0))
    # Room rows 0 and 1 keep the baked ceiling. Reuse stonework on the outer pillars.
    ids,tiles,layout={},bytearray(),[]
    for y in range(2,10):
        for x in range(5):
            a=np.asarray(roof)[8*y:8*y+8,8*x:8*x+8]
            key=a.tobytes()
            if not a.any(): layout.append(255);continue
            if key not in ids:
                ids[key]=len(tiles)//16
                tiles.extend(np.packbits(np.stack([a&1,a>>1],axis=1),axis=2).tobytes())
            layout.append(ids[key])
    # The middle arches taper to a stone point. Only the outside shafts continue.
    finial=pixels(["22222222","11111111","33333331","1222221.","111111..","21121...","121.....","31......"])
    tiles.extend(np.packbits(np.stack([finial&1,finial>>1],axis=1),axis=2).tobytes())
    return tiles,layout

def hall_code(hexdata):
    tiles,layout=hall()
    return '''
/// Leave the 10 rows behind the moving cloak empty, except for the ledges.
pub fn hall(mut set: pepper.knight_rooms.TileSet, mut room: Vec<u8>, w: u64, floor: u64) {
    assert w == 15 && floor == 10
    let arch = pepper.knight_ui.bytes(TILES)
    let layout: [u8; 40] = LAYOUT
    let first = set.kept + pepper.knight_rooms.KEPT_FROM.to_u64()
    for i in 0..arch.len() { set.tiles.items.set(first * 16 + i, arch[i]) }
    set.kept += arch.len() / 16
    assert set.most() >= 91
    let cells = w * (floor + 2)
    for y in 2..floor * 2 {
        for x in 0..w * 2 {
            if y >= 16 && (x < 2 || x >= 28) { continue }
            if (y == 14 || y == 15) && (x >= 6 && x < 10 || x >= 20 && x < 24) { continue }
            let tile = pepper.knight_rooms.KEPT_FROM
            let attr: u8 = 8
            if y < 10 || x < 2 || x >= 28 {
                let col = x % 10
                let u = if col < 5 { col } else { 9 - col }
                let v = if y < 10 { y - 2 } else { 7 }
                let n = layout[v * 5 + u]
                if y == 9 && x >= 2 && x < 28 && u < 2 {
                    n = if u == 0 { (arch.len() / 16 - 1).to_u8() } else { 255 }
                }
                if n != 255 {
                    tile = first.to_u8() + n
                    attr = (if v >= 5 && u >= 3 { 13u8 } else { 9 }) | (if col < 5 { 0 } else { 32 })
                }
            }
            let at = cells + y * w * 2 + x
            room.items.set(at, tile)
            room.items.set(at + cells * 4, attr)
        }
    }
}

pub fn hall_colours(area: u64) -> Vec<u8> {
    let page = pepper.knight_art.area_palettes(pepper.knight_scenery.area(area))
    let colours = [page[192 + i] for i in 0..64u64]
    let ink = match area {
        2 => pepper.knight_boss_art.rgb(8, 8, 17),
        3 => pepper.knight_boss_art.rgb(4, 10, 12),
        _ => pepper.knight_boss_art.rgb(10, 7, 12),
    }
    for i in 0..7u64 {
        colours.items.set(i * 8, (ink & 255).to_u8())
        colours.items.set(i * 8 + 1, (ink >> 8).to_u8())
    }
    // One shared arch. Reveal the bell, dripping water or bare branches in palette 5.
    for i in 1..4u64 {
        let c = if i + 1 == area { pepper.knight_boss_art.rgb(2, 2, 5) } else { ink }
        colours.items.set(40 + i * 2, (c & 255).to_u8())
        colours.items.set(41 + i * 2, (c >> 8).to_u8())
    }
    colours
}
'''.replace('TILES',hexdata(tiles)).replace('LAYOUT',str(layout))

def export():
    from pathlib import Path
    from export_hero_art import art
    out=['/// The Shade. Generated by work/art/draw/shade.py.','namespace pepper.knight_shade_art','']
    def table(name,ty,rows):
        out.append(f'fn {name}() -> Vec<{ty}> {{\n    [')
        out.extend('        '+r+',' for r in rows)
        out.append('    ]\n}\n')
    def hexdata(data):
        return '"""\n'+''.join('            '+data[j:j+48].hex().upper()+'\n' for j in range(0,len(data),48))+'        """'
    parts=['heart','head','back','shield','body','hand']
    pics=list(pictures())
    for n,a,p in pics: out.append(art(n.upper(),a))
    names=[n for n,a,p in pics]
    prows=[]
    for n,a,p in pics:
        h,w=a.shape
        x,y=-w//2, -h if n.startswith('hand') else -h//2
        spots=[(x+u,y+v) for v in range(0,h,16) for u in range(0,w,8)]
        assert len(spots)<=8
        prows.append(f'pepper.knight_boss_art.pic({p}, {n.upper()}, {x}, {y}, {spots})')
    table('pictures','pepper.knight_boss_art.Pic',prows)
    table('parts','Vec<i64>',[str([255,0,0,0,0,0,0,0,0,0,at,255,size,wide,j,0]) for j,(at,size,wide) in enumerate(zip([0,4,8,10,18,20],[4,4,2,8,2,16],[2,2,0,2,0,4]))])
    poses,walls,wnames=[],[],[]
    for k,(n,i) in enumerate(POSES):
        b=pose(n,i)
        label=n+(f'_{i+1}' if i else '')
        wnames.append(label)
        row=[[0,0,255,0] for p in parts]
        for sprite,x,y,a,p in b.sprites:
            heart=sprite.startswith('heart')
            row[0 if heart else 1]=[x+a.shape[1]//2-52,y+a.shape[0]//2-80,int(sprite[-1])+3*heart,0]
        if hasattr(b,'shield'):
            x,y=b.shield
            row[3]=[x-52,y-80,255,0]
        poses.append(f'// {label}\n        '+str(sum(row,[])))
        tiles,mapping=pack(b)
        print(k,label,len(tiles)//16)
        walls.append(f'// {k} {label}\n        packed({hexdata(tiles)}, {hexdata(mapping)})')
    table('poses','Vec<i64>',poses)
    moves=[]
    for n in list(GROUPS)+['death']:
        q='melt' if n=='death' else n
        moves.append(str([[k,7,0,0,0,0,0,7,0,k,k] for k,(name,i) in enumerate(POSES) if name==q]))
    table('moves','Vec<Vec<i64>>',moves)
    table('order','i64',map(str,range(6)))
    table('facts','i64',map(str,[2,0,0,0,36,2]))
    table('colours','u16',[str(v) for pal in [FIRE,DANGER,GLOW,SOOT,IRON] for v in [0]+[r+32*g+1024*b for r,g,b in pal]])
    table('names','str',['"'+s+'"' for s in [' '.join(GROUPS)+' death','',' '.join(names),' '.join(parts),' '.join(wnames+[w+'_left' for w in wnames])]])
    out.append('''fn packed(tiles: str, map: str) -> pepper.knight_boss_art.Wall {
    pepper.knight_boss_art.Wall { w: 13, h: 10, px: [], second: 99, tiles: pepper.knight_ui.bytes(tiles), map: pepper.knight_ui.bytes(map) }
}
''')
    table('walls','pepper.knight_boss_art.Wall',walls)
    out.append(hood_code(hexdata))
    out.append(hall_code(hexdata))
    (Path(__file__).resolve().parents[3]/'knight_shade_art.blood').write_text('\n'.join(out))

if __name__=='__main__': export()
