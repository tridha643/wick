from tempfile import gettempdir
import sys; sys.path.insert(0,'.')
from fx import *
from fighter import *
import fighter as f
F_=[(19,7,1),(31,19,3),(31,31,24)]
o=Image.new('RGB',(150*3,90*2),to8((3,8,11)))
for i,(n,k,j) in enumerate([('coil',None,0),('through','through',0),('through','through',1),('through','through_big',0),('no_look',None,0),('settle',None,0)]):
    c=Image.new('RGB',(150,90),to8((3,8,11))); X,Y=80,80
    for q in range(150): c.putpixel((q,80),(90,110,120))
    if k: a,x,y=NAMES[k][2][j]; paint(c,a,X+x,Y+y,F_)
    for w,a,x,y,p in reversed(parts(n,None,'suit')): paint(c,a,X+x,Y+y,p)
    print(n,F[n].hand)
    o.paste(c,(i%3*150,i//3*90))
o.resize((1350,540),0).save(f'{gettempdir()}/fv.png')
