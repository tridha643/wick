"""Every new frame of the jump at 4x, with its flame and what it leaves behind. python sheet.py OUT.png"""
import os,sys; D=os.path.dirname(os.path.abspath(__file__))+'/../draw'; sys.path.insert(0,D); OUT=os.path.abspath(sys.argv[1]); os.chdir(D)
from fighter import *
import flames as FLM
from PIL import ImageDraw
CW,CH,Z=52,60,4; BG=(3,6,8); FI=LOOKS['suit'][2]
ROWS=[('Up, by speed',['take_off','drive','rise','tuck']),('The turn, and down',['top','over','open','fall','stream','plunge']),('Second jump: the somersault, then he opens out',['flip','unfurl']),('Third jump, with the wings',['wings']),
    ('Landing at a run',['skim','steady']),('Landing after a long drop',['slam']),('Landing',['land']),('Hopping onto a ledge, standing and at a run',['dip','skip']),('Dash on the ground, and in the air',['bolt','skid','dash'])]
def flame_of(n,mood,i):
    fx,fy=flame_root(n)
    if mood in LAG: a,x,y=LAG[mood](i,3); return a,fx+x,fy+y
    a=FLM.one(mood,i,3); return a,fx-8,fy-15-(a.shape[0]-16)
def cell(n,mood,i,kick):
    c=Image.new('RGB',(CW,CH),to8(BG)); X,Y=26,54
    for q in range(CW): c.putpixel((q,Y),(38,48,62))
    if kick: k,j,up=kick; [paint(c,a,X+x,min(Y+y+up,CH-a.shape[0]),STEEL if pal=='STEEL' else FI) for pal,a,x,y in KICKS[k][2][j]]
    a,x,y=flame_of(n,mood,i); paint(c,a,X+x,Y+y,FI)
    for w,a,x,y,p in reversed(parts(n,None,'suit')):
        if w not in ('flame','fire'): paint(c,a,X+x,Y+y,p)
    return c
out=[]
for title,names in ROWS:
    r=[]
    for an in names:
        mood,_,st=A[an]; t=0
        for n,h in st:
            for q in range(0,h,MOODS[mood][1]) if mood in ('flip',) else (0,):
                f=t+q; k=KICK_OF.get(an); j=f//KICKS[k][0] if k else 9
                if k and j<3: j=min(2,max(j,[x for x,_ in st].index(n))) if len(st)>2 else j
                r.append((n,cell(n,mood,f//MOODS[mood][1]%len(MOODS[mood][0]),(k,j,0) if j<3 and not (k=='ring' and j==2) else None)))
            t+=h
    out.append((title,r))
W=max(len(r) for _,r in out)*CW*Z; o=Image.new('RGB',(W,len(out)*(CH*Z+34)),(14,16,22)); d=ImageDraw.Draw(o)
for y,(title,r) in enumerate(out):
    d.text((8,y*(CH*Z+34)+4),title,fill=(255,190,100),font_size=16)
    for x,(n,c) in enumerate(r): o.paste(c.resize((CW*Z,CH*Z),0),(x*CW*Z,y*(CH*Z+34)+28)); d.text((x*CW*Z+6,y*(CH*Z+34)+32),n,fill=(170,180,200),font_size=12)
o.save(OUT); print(o.size)
