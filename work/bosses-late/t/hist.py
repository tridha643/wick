from klib import *; import poolview, collections, os; OUT=os.environ['OUT']
for n in ("the moth's bed","his room"):
    g=G(); g.goto(poolview.number(n)); m=g.p.memory
    print(n,'room',g.r('room'),'area',g.r('area'),'flip',g.r('room_flip'),'page',g.r('palette_page'),'boss',g.r('boss'),g.r('boss_phase'),'px',g.r('px'),g.r('py'),'cam',g.r('cam_x'),g.r('cam_y'),g.r('cam_bottom'))
    c=collections.Counter(hex(m[0xD400+i]&0x9f) for i in range(768)); print(c)
    for y in range(24): print('%2d '%y+''.join('.123456789'[m[0xD400+y*32+x]&7] for x in range(32)), ' '.join('%02x'%m[0xD000+y*32+x] for x in range(0,32)))
    poolview.full(g).resize((512,384)).save(OUT+'/room_%s.png'%n[-4:].strip())
