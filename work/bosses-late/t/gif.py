"""gif.py moth|snuffer OUT.gif: a fight from the real ROM at true speed, cut to its best moments. Every other frame, twice the size."""
from fight import *
from PIL import Image
boss,out=sys.argv[1:3]; MOTH=boss=='moth'; g=B(boss,0,x=100); h=(MothHero if MOTH else SnufferHero)(g); h.clash=True; F=[]; tick=0
def play(n,keep=True,until=None):
    "n frames of the fight, or fewer; every second one is kept"
    global tick
    for _ in range(n):
        fighting=g.c('boss_phase')==2 and (MOTH or g.c('snuf_end') in(0,3))
        h.frame() if fighting else g.hold(); g.step(1); tick+=1
        if g.c('masks')<3: g.w('masks',5)
        if keep and tick%2==0: F.append(g.p.screen.image.convert('RGB').copy())
        if until and until(): return
def health(n): g.w('boss_hp',n&255); g.w('boss_hp',n>>8,1)
if MOTH:
    play(760); health(g.hp()//2); play(900,until=lambda:g.c('late_dark') and g.c('boss_state')==1); play(520); health(5); play(2500,until=lambda:g.c('boss_phase')==3); play(330)
else:
    play(1180); health(g.hp()//2); play(1500,False,lambda:g.c('snuf_reach')); play(300); health(g.c('snuf_tenth')+6*Q); play(3000,False,lambda:g.c('snuf_end')); play(620,until=lambda:g.c('snuf_end')==3); play(400,until=lambda:g.c('boss_phase')==3); play(460)
# One palette for all of it, so a colour never shimmers from frame to frame.
seen=Image.new('RGB',(160,144*min(len(F),60)));
for i in range(min(len(F),60)): seen.paste(F[i*len(F)//min(len(F),60)],(0,144*i))
pal=seen.quantize(255,dither=Image.Dither.NONE); Q=[f.resize((320,288),Image.Resampling.NEAREST).quantize(palette=pal,dither=Image.Dither.NONE) for f in F]
# A GIF counts in hundredths: 33.49 ms a picture is 3, 3 and now and then 4 of them.
T=[]; owed=0.0
for _ in Q: owed+=200/59.7275; T.append(round(owed-sum(T)))
Q[0].save(out,save_all=True,append_images=Q[1:],duration=[t*10 for t in T],loop=0,optimize=False,disposal=1)
print(out,len(F),'pictures',round(sum(T)/100,1),'s',os.path.getsize(out)//1024,'KB','colours lost',sum(len({p for _,p in f.getcolors(9999)}-{tuple(pal.getpalette()[c*3:c*3+3]) for c in range(256)}) for f in F[::40]))
sheet=Image.new('RGB',(8*164,8*148)); 
for k in range(64): sheet.paste(F[k*len(F)//64],(k%8*164,k//8*148))
sheet.save(OUT+'/gif_%s.png'%boss)
