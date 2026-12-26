"""Draws rooms as the console holds them: ./py poolview.py OUT.png 'room name'[~] ...   (~ turns it round)"""
from klib import *
import sys,os
sys.path.insert(0,os.path.join(HERE,'../../../tools'))
from solve_rooms import load
def rooms(): return load(os.path.dirname(ROOT)+'/../knight_pool.blood')
def names(): return [r.name for r in rooms()]
FIRST=0
def number(n): return FIRST+names().index(n)
def full(g):
    m=g.p.memory; w,h=m[SYM['room_w']]*2,m[SYM['room_h']]*2; im=Image.new('RGB',(w*8,h*8)); px=im.load()
    pal=[]
    pa=BANK['area_palettes']; base=SYM['area_palettes']+(m[SYM['area']]*3+m[SYM['palette_page']]%3)*256+192
    raw=[m[pa,base+i] for i in range(64)]
    for i in range(32):
        v=raw[i*2]|raw[i*2+1]<<8; pal.append(tuple((v>>s&31)*255//31 for s in(0,5,10)))
    for y in range(h):
        for x in range(w):
            t=m[0xD000+y*32+x]; c=m[0xD400+y*32+x]; b=c>>3&1; at=0x9000+t*16 if t<128 else 0x8000+t*16
            for j in range(8):
                sy=7-j if c&64 else j; lo,hi=m[b,at+sy*2],m[b,at+sy*2+1]
                for i in range(8):
                    s=i if c&32 else 7-i; px[x*8+i,y*8+j]=pal[(c&7)*4+(lo>>s&1)+(hi>>s&1)*2]
    return im
if __name__=='__main__':
    ims=[]; g=G()
    for n in sys.argv[2:]:
        g.goto(number(n.rstrip('~')),flip=n.endswith('~')); ims.append(full(g))
    H=max(i.height for i in ims); out=Image.new('RGB',(sum(i.width+8 for i in ims),H),'white'); x=0
    for i in ims: out.paste(i,(x,0)); x+=i.width+8
    out.resize((out.width*3//2,out.height*3//2),0).save(sys.argv[1])
