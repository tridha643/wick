from klib import *; import poolview, os; OUT=os.environ['OUT']
from PIL import Image
g=G(); g.goto(poolview.number('his room')); g.w('palette_page',16); g.w('palette_dirty',1); g.step(3); im=poolview.full(g); print(im.size); im.crop((0,80,256,170)).resize((1024,360),0).save(OUT+'/one.png')
m=g.p.memory
for y in range(12,20): print(' '.join('%02x%s'%(m[0xD000+y*32+x],'><'[m[0xD400+y*32+x]>>5&1]) for x in range(2,28)))
