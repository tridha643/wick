"""All six outfits side by side on the real ROM: a run, a dash, a double jump, slashes and wall kicks. WORK=<repo root> python film.py OUT.gif [first last]
With two numbers it saves a sheet of the screens between them instead, one row an outfit."""
import os,sys; sys.path.insert(0,os.environ['WORK']+'/work/art/wall'); from film import *
from multiprocessing import Pool
from PIL import Image,ImageDraw
OUT=('Black suit','Plain wax','Beeswax','Bell ringer','Moth cloak','Burnt out'); B=('b',); CW,CH,Z=104,88,2
# each take: a real room, his place, his gifts, the buttons
TAKES=((13,20,160,1,[(N,20),(R,34),(N,2),(R,3),(N,3),(R,14),(N,22),(L,14),(LA,20),(L,2),(LA,22),(L,8),(N,20),(R,4),(N,6),(B,3),(N,9),(B,3),(N,9),(B,3),(N,40)]),
    (28,186,88,2,[(R,24),(LA,14),(L,8),(RA,14),(R,14),(N,16)]),(62,168,30,0,[(R,54),(RA,14),(L,8),(R,40)]))
def take(job):
    "his part of every screen, the camera easing after him"
    o,(rows,x,y,gifts,keys)=job; g=G(boot=150); g.w('outfit',o); g.goto(rows,x,y,exits=(255,)*4); g.clear()
    for n,v in dict(waves=0,ambush=0,stagger=0,push=0,abilities=gifts,masks=4,px=x,py=y,vy=0).items(): g.w(n,v)
    g.step(2 if y<100 else 40); out=[]; at=None
    for hold,n in keys:
        g.hold(*hold)
        for _ in range(n):
            g.clear(); g.w('inv',0); g.step(1); s=np.asarray(g.p.screen.image.convert('RGB')); me=np.array((g.r('px')-g.r('cam_x')+8-CW/2,g.r('py')-g.r('cam_y')+16-CH*.68)); at=me if at is None else at+(me-at)*.25
            u,v=(int(np.clip(round(q),0,m)) for q,m in zip(at,(160-CW,144-CH))); out.append(s[v:v+CH,u:u+CW].copy())
    return out
def panel(shots):
    im=Image.new('RGB',(3*CW*Z+8,2*(CH*Z+16)+4),(12,14,20)); d=ImageDraw.Draw(im)
    for o,s in enumerate(shots): x,y=o%3*(CW*Z+4),(o//3)*(CH*Z+20); im.paste(Image.fromarray(s).resize((CW*Z,CH*Z),0),(x,y+16)); d.text((x+4,y+2),OUT[o],fill=(220,215,200))
    return im
if __name__=='__main__':
    with Pool(3) as p: got=p.map(take,[(o,t) for t in TAKES for o in range(6)],1)
    takes=[got[i*6:i*6+6] for i in range(len(TAKES))]; assert all(len(a)==len(t[0]) for t in takes for a in t)
    if len(sys.argv)>2:
        a,b=map(int,sys.argv[2:4]); step=max(1,(b-a)//12); every=[[s for t in takes for s in t[o]] for o in range(6)]
        Image.fromarray(np.concatenate([np.concatenate(e[a:b:step],1) for e in every])).save(sys.argv[1]); sys.exit()
    fr=[panel([t[o][f] for o in range(6)]) for t in takes for f in range(0,len(t[0]),2)]; ms=[(30,30,40)[i%3] for i in range(len(fr))]; ms[-1]=400     # a GIF's shortest delay is 20 ms: every other frame keeps the console's time
    pal=Image.new('RGB',(fr[0].width,fr[0].height*6))
    for i in range(6): pal.paste(fr[len(fr)*(2*i+1)//12],(0,i*fr[0].height))
    pal=pal.quantize(255,dither=0); fr=[f.quantize(palette=pal,dither=0) for f in fr]; fr[0].save(sys.argv[1],save_all=True,append_images=fr[1:],duration=ms,loop=0); print(len(fr),'pictures',sum(ms),'ms')
