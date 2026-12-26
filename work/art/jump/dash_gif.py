"""The dash, before above and after below, from two films by film.py. python dash_gif.py BEFORE.npz AFTER.npz OUT.gif SIZE [slow]
At size 1 it's what the console shows, at its own speed."""
import sys,numpy as np; from PIL import Image
A,B=np.load(sys.argv[1]),np.load(sys.argv[2]); Z=int(sys.argv[4]); SLOW=len(sys.argv)>5; GAP=4; fr=[]; ms=[]
for k,a in (('dash',9),('dash_run',9),('dash_air',7)):
    n=min(len(A[k]),len(B[k]))
    for f in range(a,n,1 if SLOW else 2):                                          # a GIF's shortest delay is 20 ms: every other frame keeps the console's time
        o=Image.new('RGB',(160*Z,(160+GAP)*Z),(70,70,84))
        for i,z in enumerate((A,B)): o.paste(Image.fromarray(z[k][f][64:144]).resize((160*Z,80*Z),0),(0,i*(80+GAP)*Z))
        fr.append(o); ms.append(70 if SLOW else (30,30,40)[len(ms)%3])
    ms[-1]=400
pal=Image.new('RGB',(fr[0].width,fr[0].height*3))
for i in range(3): pal.paste(fr[len(fr)*(2*i+1)//6],(0,i*fr[0].height))
pal=pal.quantize(255,dither=0); fr=[f.quantize(palette=pal,dither=0) for f in fr]; fr[0].save(sys.argv[3],save_all=True,append_images=fr[1:],duration=ms,loop=0); print(len(fr),sum(ms),'ms')
