"""Draw the 32 px menu portraits. Run with Python from anywhere to rebuild knight_portraits.blood."""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
from kit import BAYER, np

# Ink 1 is the black edge. Leave zero clear until the slab goes behind the drawing.
y, x = np.mgrid[8:40, 8:40]
SLAB = (.85 - .4 * (x+y)/47 <= BAYER[y%4, x%4]).astype('uint8')


def plate(d, x, y, w, h, dark=False):
    """Bevel the upper left edge of a piece of metal, leaving a seam below."""
    box = (x, y, x+w-1, y+h-1)
    d.rounded_rectangle(box, 1, 1)
    d.rectangle((x+1, y+1, x+w-2, y+h-2), 1 if dark else 2)
    d.line((x+1, y+h-3, x+1, y+2, x+2, y+1, x+w-2, y+1), 3)
    if dark:
        d.line((x+2, y+h-2, x+w-2, y+h-2, x+w-2, y+2), 2)


def flare(d, x, y, w, h):
    d.polygon([(x-w,y),(x-1,y-1),(x,y-h),(x+1,y-1),
               (x+w,y),(x+1,y+1),(x,y+h),(x-1,y+1)], 3)


def spear(d, n):
    # Steel, barbs, hot spine, paired barbs, licking fire, a second point, split wings.
    d.line((2,29,23,8), 2, 3)
    d.line((2,28,23,7), 3)
    d.line((6,22,9,25), 2, 2)
    if n == 6:
        d.polygon([(1,30),(5,20),(10,19),(12,21),(11,26)], 2)
        d.polygon([(1,30),(5,20),(10,19)], 3)
    if n == 7:
        d.polygon([(1,22),(7,23),(9,29),(5,26),(1,30),(3,25)], 3)
    if n in (2,4,7):
        for k in ([15,20] if n == 4 else [17]):
            length = 10 if n == 7 else 7
            d.polygon([(k+3,28-k),(k-length,30-k),(k-2,33-k),
                       (k+1,37-k),(k+1,31-k+length)], 2)
            d.line((k-length,30-k,k,29-k,k+2,31-k+length), 3, 2)
    if n in (3,5,7):
        for a,b in [(13,18),(18,13)] + ([(8,23)] if n == 7 else []):
            d.polygon([(a,b),(a-1,b-5),(a+2,b-10),(a+2,b-5),(a+5,b-5),
                       (a+5,b-2),(a+10,b-2),(a+5,b+1)], 2)
            d.line((a+1,b-6,a+1,b-2,a+6,b-1), 3, 2)
    r = (0,2,3,3,3,5,4,5)[n]
    d.polygon([(14,17),(21-r,10-r),(30,1),(21+r,10+r)], 2)
    d.polygon([(14,17),(21-r,10-r),(30,1)], 3)
    if n >= 3:
        d.line((12,19,28,3), 3, 2)
    if n == 3:
        d.polygon([(12,17),(10,12),(12,6),(13,12),(16,11),(17,15)],2)
        d.line((12,10,13,15,17,13),3,2)
    if n == 5:
        d.polygon([(8,22),(7,15),(12,9),(11,15),(18,12),(18,21),(14,18),(12,24)],2)
        d.line((9,19,12,15,11,20,17,14),3,2)
        d.polygon([(17,13),(17,5),(21,2),(20,7),(26,6),(24,11),(30,10),(26,15)], 2)
        d.line((15,16,21,10,22,7,29,2), 3, 3)
    if n == 7:
        d.polygon([(20,9),(26,1),(30,1),(30,6),(22,12)], 2)
        d.line((22,9,30,1), 1, 3)
        d.line((25,9,30,4), 3, 2)


def hammer(d, n):
    # The hammer at rest has one, two, three or four rockets strapped to its head.
    cx = 15 if n < 3 else 17
    top = (0,7,6,5,3,4,2,1)[n]
    plate(d,cx-2,11,6,20)
    for y in (23,27):
        d.line((cx-1,y,cx+2,y-1), 1)
    plate(d,cx-7,9,17,8,n>=5)
    if n > 1:
        h = 2+n//2
        d.polygon([(cx-6,12-h),(cx-6,12+h),(2,14+h),(5,13),(1,10),(6,11),
                   (4,8),(cx-8,11-h)], 2)
        d.polygon([(cx-7,10),(cx-7,14),(3,12)], 3)
        d.line((cx-6,12-h,cx-6,12+h), 3, 2)
    jets = {1:[5],2:[4],3:[4,16],4:[3,17],5:[4,16,20],6:[2,17,21],7:[1,5,16,20]}
    for y in jets[n]:
        plate(d,cx-5,y,11,5,n in (5,7))
        d.line((cx,y+1,cx,y+3),1)
        d.polygon([(cx-6,y+1),(cx-6,y+3),(cx-10,y+2)],3)
    if n in (4,6):
        d.polygon([(20,7),(27,top),(27,24-top),(20,17)], 2)
    plate(d,22 if n>2 else 20,top,9,26-2*top,n in (5,7))
    d.rectangle((28 if n>2 else 26,top+2,29 if n>2 else 27,23-top),3 if n==7 else 2)
    if n<=3:
        x = 22 if n==3 else 20
        d.line((x+4,top+1,x+4,24-top),3,2)
        d.line((x+1,top+3,x+2,top+3),3)
    if n in (4,6,7):
        d.line((26,top+1,26,24-top),3,2)
    if n>=5:
        d.line((cx-4,14,cx+4,14),2,2)
        d.line((cx+2,10,cx+2,15),3)
    if n>=5:
        d.line((cx,21,cx,29),2,3)
        d.line((cx-1,22,cx-1,29),3)
        d.line((cx-2,29,cx+2,29),3,2)
    if n == 7:
        d.rectangle((22,6,24,18),1)
        d.line((22,9,22,15),3)


def stock(d, x, y, w=11):
    d.polygon([(x,y+3),(x+3,y),(x+w,y),(x+w,y+8),(x+6,y+8),
               (x+4,y+14),(x,y+14)],2)
    d.line((x+1,y+8,x+1,y+3,x+3,y+1,x+w-1,y+1),3,2)
    d.line((x+2,y+12,x+4,y+8),1)
    d.line((x+4,y+3,x+4,y+6),3)
    d.line((x+6,y+9,x+7,y+11,x+10,y+11,x+11,y+8),2,2)


def fork(d, n):
    # Fork I is the two-prong pistol already in the ROM.
    stock(d,2,10)
    if n>=3:
        plate(d,1,7,12,14,n==7)
        for x in range(4,11,3):
            d.line((x,11,x,16),1 if n<7 else 2)
    reach = (0,0,6,8,8,10,10,10)[n]
    for s in (-1,1):
        y = 14+s*reach
        tip = (0,0,28,26,29,24,29,26)[n]
        d.line((11,14+s*2,16,y,tip,y),1,7)
        d.line((11,14+s*2,16,y,tip,y),2,5)
        d.line((12,13+s*2,16,y-1,tip,y-1),3,2)
        if n in (2,4,6):
            plate(d,tip-3,y-4,6,9,n==4)
        if n in (4,6):
            d.polygon([(17,y),(22,y),(20,y-5*s)],3)
        if n==7:
            d.line((23,y,28,y-4*s,25,14+s*3),3,3)
    if n>=5:
        plate(d,11,11,15,7,n==7)
    if n==3:
        d.polygon([(24,9),(17,15),(21,15),(18,20),(26,13),(22,13)],3)
    else:
        flare(d,21 if n<5 else 26,14,4,4 if n<5 else n)


def scatter(d,n):
    # Single, double and triple barrels. The even ranks have ribbed sleeves.
    stock(d,1,12,12)
    count = min(3,(n+1)//2)
    h = 10-count
    for i in range(count):
        y = 15-(count*h)//2+i*h
        end = 30 if i==count//2 else 27
        plate(d,10,y,end-8,h,n==7)
        d.line((13,y+2,end-3,y+2),3)
        d.line((15,y+1,15,y+h-2),1)
        if n%2==0:
            for x in range(18,end-2,4):
                d.line((x,y+1,x,y+h-2),1)
                d.line((x+1,y+1,x+1,y+h-3),3)
        d.line((end-2,y+1,end-2,y+h-2),1)
        d.line((end-1,y+1,end-1,y+h-2),3)
    if n%2==0:
        plate(d,24,13-count*h//2,7,count*h+4,True)
        for i in range(count):
            y = 15-count*h//2+i*h
            d.rectangle((26,y+1,29,y+h-2),2)
            d.line((27,y+1,29,y+1),3)
    if n==7:
        plate(d,22,3,9,24)
        for y in (6,13,20):
            d.rectangle((25,y,30,y+3),1)
            d.line((26,y,29,y),3)


def gob(d,n):
    # Show the molten charge seated inside the launcher's dark flared lip.
    r = 3+n
    cy = 20-r//2
    d.ellipse((16-r,cy-r,16+r,cy+r),2)
    d.polygon([(16-r+1,cy-r//2),(14,cy-r-2),(18,cy-r-6),
               (18,cy-r-2),(16+r-1,cy-r//2)],2)
    d.arc((17-r,cy-r+1,15+r,cy+r-1),160,268,3,2)
    if n>=3:
        d.ellipse((18,cy+1,20,cy+3),3)
    if n>=5:
        d.polygon([(12,cy-2),(16,cy-9),(16,cy-4),(20,cy-6),(18,cy),(13,cy+1)],3)
    lip = 6+n
    d.polygon([(4,30),(6,22),(18,22),(16,26),(11,26),(9,30)],2)
    d.line((5,29,8,23,15,23),3,2)
    d.polygon([(16-lip,19),(16+lip,19),(22,26),(10,26)],1)
    d.line((16-lip,19,10,25,22,25,16+lip,19),2,3)
    d.line((16-lip,20,16+lip,20),3,2)
    d.line((10,23,22,23),1)
    d.line((12,25,20,25),3)
    d.line((7,28,9,28),1)
    if n%2==0 or n==7:
        for x in (15-lip,14+lip):
            plate(d,x,13 if n>=6 else 16,4,10 if n>=6 else 7)
    if n in (4,6,7):
        flare(d,6,8,3,4)
    if n==7:
        flare(d,26,5,3,4)
        d.line((8,23,24,23),3,2)


def needle(d,n):
    # Open coil at the breech, bright lance through the ferrule and swept barbs.
    d.arc((1,8,15,24),35,318,2,4)
    d.arc((2,9,14,23),155,300,3,2)
    d.ellipse((4,13,11,20),1)
    flare(d,8,16,4,5)
    r = (0,2,3,3,3,5,6,7)[n]
    d.polygon([(10,12),(19,16-r),(30,16),(19,16+r),(10,20)],2)
    d.polygon([(10,12),(19,16-r),(30,16),(11,16)],3)
    plate(d,11,10,5,13,n>=5)
    d.line((15,15,28,15),3,2)
    if n==2 or n>=5:
        d.polygon([(17,16),(23,11),(30,16),(23,21)],2)
        d.line((18,16,23,12,30,16),3,2)
    if n==3:
        d.line((18,15,29,15),2,3)
        d.line((21,15,29,15),3,2)
        flare(d,20,16,4,8)
    if n in (4,6,7):
        for s in (-1,1):
            d.polygon([(22,16),(13,16+s*10),(15,16+s*4),(18,16)],2)
            d.line((14,16+s*9,21,16),3,2)
    if n==5:
        d.polygon([(16,12),(24,10),(30,16),(24,22),(16,20)],2)
        d.line((16,15,29,15),3,3)
        for x in (16,20,24):
            d.line((x,12,x+3,20),1,2)
            d.line((x+1,12,x+4,20),3)
    if n==6:
        d.polygon([(20,16),(24,10),(30,16),(24,22)],3)
        d.line((20,11,22,16,20,21),1,2)
    if n==7:
        d.polygon([(19,16),(22,5),(25,13),(30,16),(25,19),(22,27)],2)
        flare(d,22,16,8,13)
        d.line((17,16,29,16),3,3)
        d.line((19,14,22,16,19,18),1,2)


def chain(d,n):
    # Links trail under the launch rail, below a single, double or split harpoon.
    d.line((2,14,22,14),2,4)
    d.line((2,12,20,12),3)
    d.line((5,16,15,16),1)
    d.line((7,12,7,15),1)
    d.line((10,12,10,15),1)
    drop = 3 if n>=3 else 0
    d.line((4,15,4,20+drop,8,24+drop,14,24+drop,19,19),2,2)
    for x,y in [(4,19+drop),(9,23+drop),(15,22+drop)]:
        d.ellipse((x-3,y-2,x+3,y+2),1)
        d.ellipse((x-3,y-2,x+3,y+2),outline=3,width=2)
        d.line((x-1,y+2,x+1,y+2),2)
        d.line((x-1,y,x+1,y),1)
    r = (0,3,4,4,6,5,6,6)[n]
    d.polygon([(14,14),(18,14-r),(23,14-r),(30,14),(23,14+r),(18,14+r)],2)
    d.polygon([(14,14),(18,14-r),(23,14-r),(30,14)],3)
    for k in ([16] if n in (2,3,5,7) else [14,19] if n in (4,6) else []):
        for s in ([-1] if n==2 else [-1,1]):
            d.polygon([(k+5,14),(k-3,14+s*8),(k,14+s),(k+1,14)],2)
            d.line((k-3,14+s*8,k+2,14+s*2),3,2)
    d.line((16,14,27,14),3)
    if n in (3,4,6):
        d.line((14,9,17,14,14,19),1,2)
    if n>=5:
        for x in ([6] if n==5 else [4,10]):
            d.polygon([(x-2,12),(x-2,8),(x+1,2),(x+1,7),(x+3,6),(x+3,12)],2)
            d.line((x,11,x+1,7),3,2)
    if n==7:
        d.polygon([(16,12),(30,7),(28,13),(21,15),(28,16),(30,21),(16,16)],3)
        d.polygon([(18,14),(30,11),(30,17)],1)


def halo(d,n):
    # Six hooked cutters grow into a hot wheel with a dark open core.
    count = (0,6,8,10,10,8,10,8)[n]
    radius = (0,10,11,12,12,14,14,15)[n]
    hub = (0,7,8,9,9,10,10,11)[n]
    def point(angle,r):
        return (round(15.5+r*cos(angle)),round(15.5+r*sin(angle)))
    for i in range(count):
        a = 2*pi*i/count
        t = 2*pi/count
        tip = point(a+t*.80,radius)
        base = point(a,hub-2)
        d.polygon([base,point(a+.24*t,radius-1),tip,point(a+.66*t,hub-2)],2)
        d.polygon([base,point(a+.24*t,radius-1),tip],3)
    d.ellipse((16-hub,16-hub,15+hub,15+hub),2 if n!=7 else 1)
    d.arc((16-hub,16-hub,15+hub,15+hub),128,317,3,2)
    hole = hub-3
    d.ellipse((16-hole,16-hole,15+hole,15+hole),1)
    if n in (4,6):
        for i in range(3):
            a = 2*pi*i/3
            d.line([(15,15),point(a,hole+1)],3,3)
        d.ellipse((13,13,18,18),2)
    if n>=5:
        for i in range(0,count,2):
            a = 2*pi*i/count
            d.line([point(a,hub-3),point(a+.35,radius-2)],3,2)
    if n==7:
        d.ellipse((7,7,24,24),outline=2,width=2)
        flare(d,16,16,5,6)


def gatling(d,n):
    # Rear drum, feed, barrel cluster, then the collars and hot muzzle.
    plate(d,1,10 if n<3 else 7,8,12 if n<3 else 18,n>=5)
    d.line((6,16,19,16),2,7)
    d.line((6,13,14,13),3,2)
    d.line((3,16,6,16),1)
    d.line((4,11,4,14),3)
    if n>=3:
        for x in range(11,18,4):
            plate(d,x,4,5,24,n>=5)
    count = 2 if n==1 else 3 if n<5 else 4
    for i in range(count):
        y = 16-count*2+i*4
        end = 26 if n in (1,2) else 30
        d.rectangle((14,y,end,y+2),2)
        d.line((15,y,end-1,y),3)
    plate(d,10,8,7,16,n>=5)
    d.polygon([(11,21),(15,21),(10,27),(6,27)],2)
    d.line((8,25,12,22),3,2)
    d.line((12,12,15,12),3)
    d.line((12,18,15,18),3)
    d.line((12,20,15,20),2)
    for x in ([21] if n<=3 else [19,25]):
        d.line((x,17-count*2,x,14+count*2),2,2)
    if n in (4,6):
        plate(d,24,5 if n==6 else 7,6,22 if n==6 else 18,n==6)
        for y in range(10,23,4):
            d.rectangle((26,y,29,y+1),3)
    if n==7:
        for x in (18,24):
            for s in (-1,1):
                d.polygon([(x-2,16+s*7),(x-2,16+s*11),(x+1,16+s*14),
                           (x+1,16+s*11),(x+3,16+s*12),(x+3,16+s*7)],2)
                d.line((x,16+s*7,x,16+s*11),3,2)
        d.line((28,8,28,23),3,2)


def queen(d,n):
    d.polygon([(1,14),(4,11),(18,11),(18,18),(6,18),(5,22),(2,22)],2)
    d.line((2,16,4,12,16,12),3,2)
    d.line((7,16,13,16),1)
    d.line((6,19,10,20,12,18),2,2)
    if n>=4:
        plate(d,8,11,10,10,True)
        d.line((10,13,16,13),3)
    if n>=6:
        for x in (10,14):
            plate(d,x,8,4,16)
    span = (0,11,13,14,13,14,14,14)[n]
    for s in (-1,1):
        def wing(points,ink):
            d.polygon([(x,15+s*y) for x,y in points],ink)
        wing([(18,0),(13,span),(18,span-2),(24,6),(24,0)],2)
        wing([(18,1),(13,span),(18,span-3),(21,4)],3)
        if n in (2,3,5,6):
            wing([(18,span-3),(22,span),(25,6),(24,3)],3 if n>=5 else 2)
            wing([(18,span-4),(21,span-2),(20,6)],1)
        if n==6:
            wing([(15,4),(7,11),(13,10),(19,6)],3)
        if n==4:
            wing([(16,6),(11,10),(17,11),(23,4)],2)
        if n==3:
            wing([(16,5),(8,13),(16,12),(23,6)],3)
            wing([(13,11),(18,6),(16,10)],1)
        if n>=4:
            wing([(18,6),(20,9),(22,6),(20,4)],1)
        if n==7:
            wing([(19,3),(8,span),(17,span-2),(24,6)],3)
            wing([(15,10),(22,4),(18,9)],1)
            wing([(17,1),(6,5),(14,6)],3)
    plate(d,16,10,10,11,n in (4,7))
    d.polygon([(21,12),(30,15),(21,18)],3)
    d.line((6,15,18,15),2,2)
    if n in (2,5,6):
        d.line((19,13,19,17),1,2)
    if n>=4:
        flare(d,26,15,4,6 if n<7 else 9)


def whip(d,n):
    # A continuous lash with the grip low on the left and the free end up on the right.
    lash = [(12,20),(5,15),(4,11),(7,7),(12,6),(16,8),(19,14),(23,16),(26,14),(28,6),(30,4)]
    if n in (3,5,7):
        lash[5:9] = [(16,9),(18,17),(22,20),(27,17)]
    d.line(lash,2,4 if n<5 else 5,joint='curve')
    d.line([(x,y-1) for x,y in lash],3,2,joint='curve')
    thorns = [(6,8,2,4),(15,8,16,1),(23,lash[7][1],25,26),
              (27,10,23,5),(9,6,8,1),(17,12,12,15),(6,15,1,19)]
    for x,y,u,v in thorns[:n]:
        w = 2
        d.polygon([(x-w,y),(x,y-w),(u,v),(x+w,y),(x,y+w)],2)
        d.line((x,y,u,v),3,2)
    if n>=3:
        d.polygon([(20,lash[7][1]),(25,26),(25,lash[7][1]-1)],2)
        d.line((23,lash[7][1],25,25),3,2)
    if n>=4:
        d.polygon([(26,11),(25,5),(30,1),(30,9)],3)
    if n==6:
        d.polygon([(3,11),(1,8),(1,17),(5,14),(8,12)],3)
        d.line((4,11,8,6,13,6,18,13,22,16),3,2,joint='curve')
        d.line((3,13,7,9,12,8,17,15),2,2)
    if n==7:
        d.line((3,12,7,6,12,5,16,8,18,17,22,20,26,17),3,3,joint='curve')
        d.polygon([(19,17),(16,25),(23,19),(21,17)],3)
        d.line((18,17,22,20,26,17),2,2)
    d.line((3,28,13,19),1,10)
    d.line((3,28,13,19),2,7)
    d.line((2,27,12,18),3,3)
    d.line((9,16,15,22),2,3)
    d.line((10,15,16,21),3,2)
    if 3<=n<=5:
        d.line((5,23,9,27),1,2)
    elif n>=6:
        d.line((9,16,15,22),3,2)
        d.line((4,29,12,21),3,2)


def bow(d,n):
    # The drawn string, limbs and arrow share the diagonal. At IV the point begins to burn.
    d.line((4,4,5,26,27,27),2,2)
    limb = [(2,3),(12,5),(20,9),(26,18),(28,29)]
    d.line(limb,2,5 if n<=3 else 6,joint='curve')
    d.line([(x+1,y-1) for x,y in limb],3,2,joint='curve')
    if n==2:
        d.polygon([(1,1),(10,3),(2,8)],3)
        d.polygon([(23,29),(28,21),(30,30)],3)
        d.line((3,4,6,4),2)
        d.line((27,25,27,28),2)
    if n>=3:
        for x,y in ((4,4),(27,27)):
            d.ellipse((x-3,y-3,x+3,y+3),3)
            d.ellipse((x-1,y-1,x+1,y+1),1)
    if n>=5:
        d.line((2,11,10,10,18,13,22,20,21,29),2,4,joint='curve')
        d.line((2,10,10,9,18,12,22,20,22,29),3,2)
    d.line((2,29,27,4),1,6)
    d.line((2,29,27,4),3,3 if n<=4 else 5)
    d.polygon([(2,22),(9,29),(5,29),(2,26)],2)
    d.polygon([(20,5),(30,1),(26,11),(24,7)],3)
    d.line((23,5,28,3,26,8),2)
    if n==3 or n>=6:
        d.polygon([(13,12),(19,6),(25,12),(19,18)],1)
        d.polygon([(15,12),(19,8),(23,12),(19,16)],3)
        d.polygon([(17,12),(19,10),(21,12),(19,14)],2)
    if n>=4:
        flare(d,20,11,6 if n<=5 else 10,7 if n<=5 else 10)
    if n==4:
        d.line((15,13,20,11,23,6),2,2)
    if n>=6:
        d.line((11,19,25,5),2,2)
    if n==7:
        d.ellipse((10,3,27,20),outline=1,width=4)
        d.ellipse((11,4,26,19),outline=3,width=2)
        d.line((5,26,28,3),3,3)


WEAPONS = {2:spear, 6:hammer, 8:fork, 9:scatter, 10:gob, 11:needle, 12:chain,
           13:halo, 14:gatling, 15:queen, 5:whip, 16:bow}


def portrait(draw, n):
    im = Image.new('L',(32,32))
    draw(ImageDraw.Draw(im),n)
    edge = im.filter(ImageFilter.MaxFilter(3))
    return np.where(np.asarray(edge),np.maximum(1,np.asarray(im)),SLAB)


def tiles(pic):
    blocks = pic.reshape(4,8,4,8).transpose(0,2,1,3)
    planes = np.stack([blocks & 1, blocks >> 1],axis=-2)
    return np.packbits(planes,axis=-1).tobytes().hex().upper()


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[3]/'knight_portraits.blood'
    marker = '// Drawn by work/art/draw/portraits.py'
    code = path.read_text().split(marker)[0]
    ids = list(WEAPONS)
    rows = [ids.index(i)*7 if i in ids else 255 for i in range(18)]
    lines = [marker, f'const IDS: [u8; {len(ids)}] = {ids}', f'const ROWS: [u8; 18] = {rows}',
             f'const ART: [str; {len(ids)*7}] = [']
    for draw in WEAPONS.values():
        lines.append('    // '+draw.__name__)
        for n in range(1,8):
            keep = n==1 and draw in (fork,whip,bow)
            data = '' if keep else tiles(portrait(draw,n))
            lines.append(f'    "{data}",')
    path.write_text(code+'\n'.join(lines)+']\n')
