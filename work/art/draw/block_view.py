from tempfile import gettempdir
from block import *; from kit import Image, to8
W=['TRIPLE','BEHIND YOU','UPPERCUT','JUGGLE','HANGTIME','PINBALL','DRIVE-BY','SKEET','NO LOOK','RAIN','ONE TWO BANG','DOUBLE TAP','DANCE','BOWLING','CURTAIN CALL','WARM','LIT','BURNING','BLAZING','WICKED','ABCDEFGHIJKLM','NOPQRSTUVWXYZ']
B=[(9,11,14),(0,1,2),(31,18,4),(30,28,23)]
im=Image.new('RGB',(330,11*18+30))
for i,t in enumerate(W):
    a=word(t,14); im.paste(Image.fromarray(np.array([[to8(B[v]) for v in r] for r in a],np.uint8)),(2+i%2*165,2+i//2*18)); print(t,a.shape[1],end='; ')
im.save(f'{gettempdir()}/block1.png'); im.resize((im.width*4,im.height*4),0).save(f'{gettempdir()}/block.png')
