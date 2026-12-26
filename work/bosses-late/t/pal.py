from klib import *; import poolview, collections
g=G(); g.goto(poolview.number('his room')); m=g.p.memory; S=SYM
print('boss',g.r('boss'),'page',g.r('palette_page'))
at=S['area_palettes']; b=BANK['area_palettes']
for page in (15,17):
    for pal in range(8):
        v=[m[b,at+page*256+192+pal*8+i] for i in range(8)]
        print(page,pal,[(c&31,c>>5&31,c>>10) for c in (v[j]|v[j+1]<<8 for j in range(0,8,2))])
t=collections.defaultdict(set)
for i in range(768): t[m[0xD000+i],m[0xD400+i]>>3&1].add(m[0xD400+i]&7)
print({hex(k[0]):v for k,v in t.items() if len(v)>1}); print(len(t),min(k[0] for k in t),max(k[0] for k in t),[k for k in t if k[1]==0])
g.w('px',100); g.step(30); print('phase',g.r('boss_phase'))
for i in range(768): t[m[0xD000+i],m[0xD400+i]>>3&1].add(m[0xD400+i]&7)
print({hex(k[0]):v for k,v in t.items() if len(v)>1 or k[0]<0x80 or k[0]>0xcb})
print([ [hex(m[0xD000+y*32+x])+':'+str(m[0xD400+y*32+x]&7) for x in range(4)] for y in range(16,20)])
