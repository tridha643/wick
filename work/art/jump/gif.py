"""gif.py before.npz after.npz out.gif : before | after, each move at true speed, then at a quarter"""
import sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
A,B=np.load(sys.argv[1]),np.load(sys.argv[2]); Z=2; W,H=160,128; GAP=4; TOP=22
try: F=ImageFont.load_default(13)
except TypeError: F=ImageFont.load_default()
S=[('dash','DASH, ON THE GROUND AND IN THE AIR',8,150),('ledge','HOPPING ONTO A LEDGE',26,80),('double','DOUBLE JUMP',26,120),('stand_double','DOUBLE JUMP, STANDING',10,110),('run_jump','RUNNING JUMP',26,88),('hop','SHORT HOP',18,64),('drop','LONG DROP',0,78),('run_land','LANDING AT A RUN',26,82),('triple','THIRD JUMP, WITH THE WINGS',10,122)]
S=[s for s in S if s[0] in A]; fr=[]; du=[]
def shot(k,n,t,slow):
    o=Image.new('RGB',((W*2+GAP)*Z,H*Z+TOP),(10,10,14)); d=ImageDraw.Draw(o)
    for i,z in enumerate((A,B)): o.paste(Image.fromarray(z[k][n][16:16+H]).resize((W*Z,H*Z),0),(i*(W+GAP)*Z,TOP))
    d.text((6,3),'BEFORE',fill=(150,150,165),font=F); d.text(((W+GAP)*Z+6,3),'AFTER   '+t+('   1/4 SPEED' if slow else ''),fill=(255,176,80),font=F); return o
for k,t,a,b in S:
    b=min(b,len(A[k]),len(B[k]))
    for slow in (0,1):
        # a GIF's shortest delay is 20 ms: every other frame at 30 or 40 ms keeps the console's time (33.5 ms a pair)
        for j,n in enumerate(range(a,b,1 if slow else 2)): fr.append(shot(k,n,t,slow)); du.append((70,60,70)[j%3] if slow else (30,30,40)[j%3])
        du[-1]=350
pal=fr[len(fr)//3].quantize(255,dither=0); every=Image.new('RGB',(W*2,H*len(S)))
for i,(k,_,a,b) in enumerate(S): every.paste(Image.fromarray(B[k][min(a+28,len(B[k])-1)][16:16+H]),(0,i*H)); every.paste(Image.fromarray(A[k][a][16:16+H]),(W,i*H))
ImageDraw.Draw(every).rectangle((0,0,8,8),fill=(255,176,80)); ImageDraw.Draw(every).rectangle((0,8,8,16),fill=(150,150,165)); pal=every.quantize(255,dither=0)
fr=[f.quantize(palette=pal,dither=0) for f in fr]; fr[0].save(sys.argv[3],save_all=True,append_images=fr[1:],duration=du,loop=0,optimize=False)
print(len(fr),sum(du)/1000,'s')
