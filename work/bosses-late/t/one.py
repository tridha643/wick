from late import *
g=B('snuffer',flip=int(sys.argv[2]),god=True,x=100); g.tick(int(sys.argv[1])); g.p.screen.image.convert('RGB').resize((640,576),0).save('/tmp/late/t/one.png')
m=g.p.memory; print([hex(m[0xDE20+i]) for i in range(76)]); print([hex(m[0xCB00+i]) for i in range(56)],bin(m[SYM['worn_bg']]))
for y in range(12,20): print(''.join(str(m[0xD400+y*32+x]&7) for x in range(32)))
