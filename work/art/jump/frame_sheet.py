"""A move frame by frame at 4x from a film, then black shapes at play size against his other moves. python frame_sheet.py dash|wall FILM.npz OUT.png"""
import os,sys; D=os.path.dirname(os.path.abspath(__file__))+'/../draw'; sys.path.insert(0,D); MOVE=sys.argv[1]; FILM,OUT=map(os.path.abspath,sys.argv[2:]); os.chdir(D)
from fighter import *
import flames as FLM
from PIL import ImageDraw
film=np.load(FILM); Z,W,COLS=4,68,6
JUMP=('jump and fall',['take_off_2','drive','rise','top','fall_1'])
# each row: title, film, first frame, frames, top of the picture on the screen (None: it follows him)
ROWS,H,SHAPES=dict(
    dash=([('On the ground, side let go: launch, travel, skid. One picture a frame of the game','dash',18,22,88),('On the ground, side held: straight into the run','dash_run',18,20,88),('In the air','dash_air',33,13,60)],48,
        [('launch',['bolt_1','bolt_2']),('travel',['bolt_3','bolt_4','bolt_5','bolt_6']),('skid',['skid_1','skid_2','skid_3']),('air dash',['dash_1','dash_2','dash_3','dash_4','dash_5']),('run',['run_1','run_2','run_3','run_4','run_5']),('roll',[n for n,_ in A['roll'][2]][:5]),JUMP]),
    wall=([('The catch, then the slide. One picture a frame of the game','slide',25,30,None),('The kick','slide',55,18,None),('Up onto a ledge','up',62,18,None)],60,
        [('catch',['grip_1','grip_2','grip_3']),('slide',['cling_1','cling_3','cling_5']),('kick',['push_1','push_2','push_3','push_4']),('pull up',['pull_1','pull_2','pull_3','pull_4']),JUMP,('dash',['dash_1','dash_2','dash_3','dash_4'])]))[MOVE]
def shape(n):
    "him and his flame in black, his feet on row 44"
    c=Image.new('RGB',(52,50),(214,220,226)); black=[(0,0,0)]*3; mood,at=None,0
    for m,_,st in A.values():
        t=0
        for q,h in st:
            if q==n and mood is None: mood,at=m,t
            t+=h
    ps=[p for p in parts(n,None,'suit') if p[0] not in ('flame','fire')]
    if mood and mood!='roll':
        i=at//MOODS[mood][1]%len(MOODS[mood][0]); fx,fy=flame_root(n)
        if mood in LAG: a,x,y=LAG[mood](i,3)
        else: a=FLM.one(mood,i,3); x,y=-8,1-a.shape[0]
        paint(c,a,28+fx+x,44+fy+y,black)
    for _,a,x,y,_ in ps: paint(c,a,28+x,44+y,black)
    return c
def corner(k,f,y0):
    "the top left of the part of the screen to show: held on his flame, or on his feet if the film says where they are"
    if k+'_at' in film: x,y=film[k+'_at'][f]; return max(0,min(160-W,int(x)-34)),max(0,min(144-H,int(y)-46))
    s=film[k][f][y0:y0+H].astype(int); lit=np.argwhere((s>[200,150,0]).all(2)&(s[:,:,2]<230)); cx=int(np.median(lit[:,1])) if len(lit) else 80; return max(0,min(160-W,cx-44)),y0
row=lambda n:-(-n//COLS)*(H*Z+4)+30
o=Image.new('RGB',(COLS*(W*Z+4),sum(row(n) for _,_,_,n,_ in ROWS)+30+-(-len(SHAPES)//3)*170),(14,16,22)); d=ImageDraw.Draw(o); y=0
for title,k,first,n,y0 in ROWS:
    d.text((8,y+6),title,fill=(255,190,100),font_size=16); y+=28
    for i in range(n):
        x,top=corner(k,first+i,y0); at=(i%COLS*(W*Z+4),y+i//COLS*(H*Z+4))
        o.paste(Image.fromarray(film[k][first+i][top:top+H,x:x+W]).resize((W*Z,H*Z),0),at); d.text((at[0]+5,at[1]+3),str(i+1),fill=(170,180,200),font_size=12)
    y+=row(n)-28
d.text((8,y+6),'Black shapes at play size and at twice that',fill=(255,190,100),font_size=16); y+=30
for i,(name,ns) in enumerate(SHAPES):
    x,yy=8+i%3*(o.width//3),y+i//3*170; d.text((x,yy),name,fill=(170,180,200),font_size=13)
    for j,n in enumerate(ns): s=shape(n); o.paste(s,(x+j*52,yy+118)); o.paste(s.resize((104,100),0),(x+j*104,yy+16)) if j<5 else None
o.save(OUT); print(o.size)
