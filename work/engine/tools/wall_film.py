"""Films the wall moves at play size. ./py wall_film.py OUT.png"""
from proofs import *
from PIL import Image,ImageDraw
def film(title,g,keys,every=3):
    out=[]; f=0
    for hold,n in keys:
        g.hold(*hold)
        for _ in range(n):
            g.w('inv',0); g.step(1); f+=1
            if f%every==0: out.append((f,g.r('grip'),g.r('kick_time'),g.p.screen.image.convert('RGB').copy()))
    return title,out
def shaft(left=False,**k):
    g=ledge.bench({y:'#..............#' for y in range(1,12)},left,**k); g.w('masks',4); g.step(2); return g
def rows():
    g=shaft(); g.w('px',222); g.w('py',80); g.step(2); yield film('grip, slide, kick, back',g,[(('right',),42),(('right','a'),20),(('right',),22)])
    g=shaft(abilities=2); g.w('px',18); g.w('py',90); g.step(2); yield film('left, with the gift: climb',g,[(('left',),24),(('left','a'),14),(('left',),14),(('left','a'),14),(('left',),18)])
    g=ledge.bench({n:'........########' for n in range(9,12)}); g.w('masks',4); g.w('px',108); g.w('py',176); g.step(3); yield film('jump, jump, lift, pull up',g,[(('right','a'),18),(('right',),4),(('right','a'),18),((),30)])
    g=shaft(); g.w('px',222); g.w('py',80); g.step(2); yield film('slash and shot on the wall',g,[(('right',),20),(('right','b'),3),(('right',),21),(('right','b'),40)])
if __name__=='__main__':
    R=list(rows()); W=max(len(r[1]) for r in R); w,h=80,96; sheet=Image.new('RGB',(W*(w*2+4),len(R)*(h*2+16)),'white'); d=ImageDraw.Draw(sheet)
    for j,(title,shots) in enumerate(R):
        d.text((4,j*(h*2+16)),title,fill='black')
        for i,(f,grip,kick,im) in enumerate(shots):
            # The half of the screen he is on.
            left=j==1; x=0 if left else 80
            if j==2: x=40
            y=min(48,144-h)
            if j==1: y=20
            sheet.paste(im.crop((x,y,x+w,y+h)).resize((w*2,h*2),0),(i*(w*2+4),j*(h*2+16)+14)); d.text((i*(w*2+4)+60,j*(h*2+16)),f'{f} g{grip} k{kick}',fill='red')
    sheet.save(sys.argv[1]); print(sheet.size)
