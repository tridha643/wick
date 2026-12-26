from arms_proofs import *
from PIL import ImageDraw,ImageFont
names="Pin|Twin needles|Match spear|Scissors|Fishhook|Thorn whip|Bell hammer|Snuffer's cap|Spark|Scatter|Gob|Long needle|Wax mines|Halo|Drain jet|Moth swarm".split('|')
def sheet():
 out=Image.new('RGB',(4*328+8,4*320+8),'#080d1c');draw=ImageDraw.Draw(out)
 font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',15)
 for i in range(16):
  d=(i//4+i%4)%2;g=equip(i,d);g.goto(2,84,144);g.clear();g.w('px',84);g.w('py',144);g.w('inv',0);g.w('glow',9);g.w('layout',1);g.w('dir',d);g.w('face',d);g.w('pin_flash',0);g.step(20)
  assert g.r('blade' if i<8 else 'ember')==i
  g.hold('a' if i<8 else 'b')
  t=[4,4,9,4,9,6,11,4,8,7,9,8,7,10,13,7][i]
  g.step(t)
  x=8+i%4*328;y=8+i//4*320
  out.paste(g.p.screen.image.convert('RGB').resize((320,288),0),(x,y))
  draw.text((x+4,y+293),('%02d  '%i)+names[i],font=font,fill='#f5e2b9')
 out.save('wick-arms.png')
if __name__=='__main__':sheet()
