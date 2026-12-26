"""The wall moves one after another, from a film by film.py. python gif.py FILM.npz OUT.gif SIZE [slow]. At size 1 it's what the console shows, at its own speed."""
import sys,numpy as np; from PIL import Image
D=np.load(sys.argv[1]); Z=int(sys.argv[3]); SLOW=len(sys.argv)>4; fr=[]; ms=[]
for k,a in (('slide',14),('climb',8),('up',30)):
    for f in range(a,len(D[k]),1 if SLOW else 2):                                  # a GIF's shortest delay is 20 ms: every other frame keeps the console's time
        fr.append(Image.fromarray(D[k][f]).resize((160*Z,144*Z),0)); ms.append(70 if SLOW else (30,30,40)[len(ms)%3])
    ms[-1]=400
pal=Image.new('RGB',(fr[0].width,fr[0].height*4))
for i in range(4): pal.paste(fr[len(fr)*(2*i+1)//8],(0,i*fr[0].height))
pal=pal.quantize(255,dither=0); fr=[f.quantize(palette=pal,dither=0) for f in fr]; fr[0].save(sys.argv[2],save_all=True,append_images=fr[1:],duration=ms,loop=0); print(len(fr),sum(ms),'ms')
