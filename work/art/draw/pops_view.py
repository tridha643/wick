from tempfile import gettempdir
from ui_hud import *
import importlib
HEAD=[(2,2,4),(31,30,24),(31,21,9)]; ST=[(2,2,5),(18,22,27),(31,31,31)]; DG=[(5,0,2),(28,4,5),(31,27,20)]
o=Image.new('RGB',(160*3,68*4))
for k,(n,lit) in enumerate([(n,l) for n in 'crossing rootwell belfry cistern mothwood snuffer'.split() for l in (1,0)]):
    A=importlib.import_module(n).area(); b=A['pics']['back']; pl=A['lit' if lit else 'dark'][b.pal]; im=Image.new('RGB',(160,68))
    for y in range(68):
        for x in range(160): im.putpixel((x,y),to8(pl[b.a[y%b.h,x%b.w]]))
    def put(x,y,a,pal):
        for j,i in np.argwhere(a>0):
            if 0<=x+i<160 and 0<=y+j<68: im.putpixel((int(x+i),int(y+j)),to8(pal[a[j,i]-1]))
    put(2,0,points(10),HEAD); put(20,0,points(50),HEAD); put(38,0,points([30,250,80,900][k%4]),HEAD); put(64,0,points(1800),HEAD); put(90,0,points(9000),HEAD); put(116,0,word_art(WORDS[k%5]),HEAD)
    put(2,16,pair('+1',1),HEAD); put(10,16,coin(k%4),HEAD); put(24,16,health_pop(1),HEAD); put(46,16,health_pop(0),DG); put(68,16,pair('-2',0),ST); put(76,16,pair('5 ',0),ST); [put(90+f*10,16,coin(f),HEAD) for f in range(4)]; [put(100+f*20,48,pouch(f),HEAD) for f in range(3)]
    for i in range(4): put(2+i*18,34,stamp2(2+(i+k*4)%8),HEAD)
    d=2+k%8; put(78,34,stamp2(d,1),DG); put(80,36,stamp2(d,2),DG); put(100,33,stamp2(d,1),ST); put(106,38,stamp2(d,2),ST); [put(130+f*10,34,pair(p,1),HEAD) for f,p in enumerate(('27','84','60'))]
    o.paste(im,(k%3*160,k//3*68))
o.save(f'{gettempdir()}/pops1.png'); o.resize((o.width*3,o.height*3),0).save(f'{gettempdir()}/pops.png')
