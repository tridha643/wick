"""Label unretouched 160 x 144 captures. Run beside the scratch build."""
from PIL import Image, ImageDraw, ImageFont
from buttons import game, fight, press, eq, WEAPON, CRAWLER, ball

shots=[]
def capture(g,name,kind):
    eq(g.r('power_pop'),kind,name)
    g.shot()
    shots.append((name,g.shots[0]))
    print(name,kind,g.r('pw_badge'),g.r('pw_life'))
    g.p.stop(False)

g=game(actors=[],inv=0)
g.step(90)
assert not g.p.memory[0xff40]&32
capture(g,'Quiet room',0)
g=game(inv=0)
press(g,'a 13 a 13 a 8')
capture(g,'First triple',3)
g=game(actors=[ball,(116,),(140,)],inv=0)
press(g,'a 35')
capture(g,'One body, two hits',3)
g=game(actors=[ball],inv=0)
press(g,'a 11')
capture(g,'Kill',1)
g=game(actors=[ball],inv=0)
press(g,'a 50')
capture(g,'Wax collected',1)
g=game(actors=[(60,80,CRAWLER,40,1,8)],inv=0)
press(g,'r 10')
capture(g,'Hurt',2)
g=game(actors=[],inv=0)
press(g,'da73 4')
capture(g,'Healed',2)
g=game(actors=[],inv=0)
g.put(0,WEAPON,68,80,1)
g.q.append((0xdd02,1))
g.step(10)
capture(g,'Weapon nearby',4)
g=fight(hp=4,had_life=1,run_peak=9,inv=0)
press(g,'a 94')
capture(g,'Room grade',3)

sheet=Image.new('RGB',(1024,1000),'#13181b')
pen=ImageDraw.Draw(sheet)
font=ImageFont.truetype('DejaVuSans.ttf',17)
for i,(name,shot) in enumerate(shots):
    x,y=16+i%3*336,12+i//3*330
    pen.text((x,y),name,fill='#f5ebcf',font=font)
    sheet.paste(shot.resize((320,288),0),(x,y+26))
sheet.save('pops.png')
