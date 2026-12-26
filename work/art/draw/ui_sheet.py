from tempfile import gettempdir
from ui_icons import *; from kit import Image, to8, BAYER
K=(0,1,2)
PALS=[[(3,5,9),K,(6,10,15),(12,19,22)],[(6,8,13),K,(14,18,23),(30,28,23)],[(13,6,2),K,(31,18,4),(31,28,14)],[(5,5,6),K,(10,10,12),(17,17,19)],[(12,7,2),K,(25,18,6),(31,29,20)],[(3,9,5),K,(12,22,9),(27,31,16)],[(8,4,13),K,(20,12,28),(29,25,31)],[(3,6,14),K,(10,20,30),(28,31,31)]]
if __name__=='__main__':
    names=list(ICONS); W=12; im=Image.new('RGB',(W*20,(len(names)+W-1)//W*20))
    for i,n in enumerate(names):
        a,p=ICONS[n]
        for y in range(16):
            for x in range(16): im.putpixel((i%W*20+x+2,i//W*20+y+2),to8(PALS[p][a[y,x]] if a[y,x] else PALS[p][0 if BAYER[y%4,x%4]<(1-(x+y)/30)*.8 else 1]))
    im.save(f'{gettempdir()}/ui_icons.png'); im.resize((im.width*6,im.height*6),0).save(f'{gettempdir()}/ui_icons5.png')
