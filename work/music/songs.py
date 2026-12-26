"""Readable source score. Position 0..f is the sixteenth in a bar. Prefix + lamp, ~ echo, - cut."""
from build import *
def pitch(x):
 if x=='-':return 1
 prefix=128 if x[0]=='+' else 64 if x[0]=='~' else 0
 x=x.lstrip("~+").replace("G#","Ab").replace("D#","Eb")
 v=12*(int(x[-1])+1)+roots.index(x[:-1])-32
 assert 4<=v<64,x
 return v|prefix
def line(text):
 out=[0]*16
 for token in text.split():
  i=int(token[0],16)
  assert not out[i],token
  out[i]=pitch(token[1:])
 return out
def bar(c,lead,bass,comp,kit):
 kit=kit.replace(' ','')
 assert len(kit)==16,kit
 return c,list(zip(line(lead),line(bass),[x+12 if x and (x&63)<16 else x for x in line(comp)],['.KShgw'.index(x) for x in kit]))
songs=[None]*19
def add(i,name,speed,duty,env,hook,bars,loop=True):
 assert songs[i] is None and 0<(speed&127)<=6-bool(speed&128) and len(hook)==4
 songs[i]=speed,duty,env,name,hook,bars,loop
add(1,'Deadpan',6,64,0x55,'0012',deadpan)
# BELFRY. Tall open fifths, displaced by an octave each time the bell swings back.
def bell(c,l,v=0,k=None):
 r,f,t,reply={'D':('D3','A3','F#4','D4'),'Bm':('B2','F#3','D4','B3'),'G':('G2','D3','B3','G3'),'A':('A2','E3','C#4','A3'),'Em':('E2','B2','G3','E3'),'F#m':('F#2','C#3','A3','F#3')}[c]
 b=[f'0{r} 6{f} 8{reply} c- e{f}',f'0{r} 4- 7{f} a{reply} e-',f'0{r} 4{f} 8{reply} b{f} e{t}',f'0{r} 6- c{f}'][v]
 a=[f'4{t} 6+{reply} c{f} e+{t}',f'2+{f} 5{t} b+{reply} d{f}',f'2{t} 6+{f} a{t} e+{reply}',f'4{t} c+{f}'][v]
 drums=['K..h .wh. S..h .wh.','K..h .w.K S.h. .wh.','K.h. Sw.h K.hK Sw.h','K... ..h. S... ....'][v]
 return bar(c,l,b,a,k or drums)
BA=[
 bell('D','0D5 6A4 9F#5 e~D5'),
 bell('Bm','0B4 5- 7D5 aF#4 e~B4',1),
 bell('G','0D5 6G4 9B4 e~G4'),
 bell('A','0C#5 4B4 8A4 c- e+E5',3),
]
BB=[
 bell('Bm','0F#5 4E5 7D5 b~F#4 e-',1),
 bell('F#m','0A4 4C#5 8F#5 c~C#5'),
 bell('G','0E5 3D5 6B4 aG4 d+A4'),
 bell('A','0A4 5- 8~E5 b~C#5 eA4',1,'K..h .whK S.h. g.gg'),
]
BC=[
 bell('Em','0G4 3B4 6E5 a~B4 e+G4',1),
 bell('G','0B4 3D5 6G5 a~D5 e+B4',1),
 bell('A','0E5 4C#5 8A4 bG4 eE4',0),
 bar('D','0F#4 6~D5 9-','0D3 6A3 8D3 a-','4A3 7+F#4','K... ..h. S... ....'),
]
BD=[
 bell('Bm','0B4 3F#5 6D5 9B4 cF#4 eA4',2),
 bell('G','0G4 3D5 6B4 9G4 cD4 eF#4',2),
 bell('D','0F#4 3A4 6D5 9F#5 cE5 eD5',2),
 bell('A','0C#5 4E5 8A4 a~C#5 e+E5',2),
]
BE=[
 bell('Em','0E5 5B4 8G4 cB4 eD5',2),
 bell('Bm','0F#5 5D5 8B4 c~F#4 e-',2),
 bell('G','0G5 4F#5 7D5 aB4 eG4',2),
 bell('A','0A4 3B4 6C#5 9E5 c- e~A4',1,'K..h Sw.h K... g.gg'),
]
BF=[
 bell('G','0D5 6G4 9B4 e~D5'),
 bell('A','0E5 4C#5 8A4 c~E4 e+G4',1),
 bell('D','0F#4 4A4 7D5 c~D4',3),
 bar('A','0~C#5 6~A4 9- e+A4','0A2 6E3 8A2 c-','4C#4 e+E4','K... ..h. S... ..h.'),
]
add(2,'Belfry',5,0,0x56,'0232',BA+BB+BA+BC+BD+BE+BA+BF)
# CISTERN. Drag the second kick back, then drip a little answer into the gap.
def wet(c,l,v=0,k=None):
 r,f,t,up={'Cm':('C2','G2','Eb3','C3'),'Fm':('F2','C3','Ab3','F3'),'Ab':('Ab2','Eb3','C4','Ab3'),'G':('G2','D3','B3','G3'),'Eb':('Eb2','Bb2','G3','Eb3'),'Bb':('Bb2','F3','D4','Bb3')}[c]
 bass=[f'0{r} 5- 7{f} 9- b{up} e{f}',f'0{r} 3- 6{f} 8{r} d{up} f-',f'0{r} 4{f} 7{up} a- c{t} e{f}',f'0{r} 7- 9{f} d-'][v]
 comp=[f'3{t} 6+{up} a{f} d+{t}',f'3+{up} 5{t} a{t} f+{f}',f'2{t} 5+{f} 9{t} d+{up}',f'3{t} a+{up}'][v]
 drums=['K..h .w.K S.wh ...h','K..h ..Kw S..h .Kwh','K..h Kwh. S.wh K.hg','K... ...h S... ....'][v]
 return bar(c,l,bass,comp,k or drums)
CA=[
 wet('Cm','0G4 3Eb4 6D4 7C4 c- e~G3'),
 wet('Ab','0C4 5- 9~Eb4 c~C4 f-',1),
 wet('Fm','0Ab4 3F4 6Eb4 7C4 c- e~F3'),
 wet('G','0B3 5D4 8G3 d- f+D4',3),
]
CB=[
 wet('Eb','0Bb3 3Eb4 7G4 b~Eb4 e-',1),
 wet('Bb','0F4 6D4 9Bb3 d+F4'),
 wet('Ab','0C4 3Eb4 7Ab4 aG4 dEb4',1),
 wet('G','0D4 6B3 8- b~D4 e~B3',0,'K..h ...K S..h .gg.'),
]
CC=[
 wet('Ab','0Eb4 3C4 6Bb3 7Ab3 c~C4'),
 wet('Fm','0C4 5Ab3 8F3 c- e+C4',1),
 wet('G','0G3 3B3 6D4 7F4 aD4 dB3'),
 bar('Cm','0C4 6~C3 8-','0C2 6G2 8C3 b-','3Eb3 6+G3','K... ..h. S... ....'),
]
CD=[
 wet('Fm','0C5 6Ab4 9G4 cF4',2),
 wet('Cm','0Eb4 6G4 9C5 e~G4',2),
 wet('Ab','0Eb5 6C5 9Ab4 cEb4',2),
 wet('G','0D4 3G4 7B4 b~D4 e-',1),
]
CE=[
 wet('Fm','0Ab4 3G4 6F4 7C4 aF4 dAb4',2),
 wet('Eb','0G4 3F4 6Eb4 7Bb3 aEb4 dG4',2),
 wet('Ab','0C5 5Ab4 8Eb4 bC4 eEb4',1),
 wet('G','0B3 3D4 6G4 9- b~G3',3,'K..h ..Kw S... g.g.'),
]
CF=[
 wet('Ab','0C4 3Eb4 7Ab4 c~C4'),
 wet('Bb','0D4 3F4 7Bb4 c~D4',1),
 wet('Cm','0G4 3Eb4 6D4 7C4 b~G3 e-',0),
 wet('G','0B3 6~D4 9G3 c- f+D4',3,'K... ...h S... ..g.'),
]
add(3,'Cistern',6,128,0x55,'2100',CA+CB+CA+CC+CD+CE+CA+CF)

# Scores below use a small figured bass alphabet. R T V O U = root, third, fifth, octave, tenth.
# Lower-case letters move one octave down, ! is a cut, + is a lamp-only attack.
def tone(m):
 return roots[m%12]+str(m//12-1)
def pattern(c,x,comp=False):
 r=36+chordid(c)%12
 if r<39:r+=12
 steps={'R':0,'T':3 if c.endswith('m') else 4,'V':7,'O':12,'U':15 if c.endswith('m') else 16,'W':19}
 a=[]
 for t in x.split():
  if t[-1]=='-':a.append(t);continue
  key=t[-1]
  m=r+steps[key.upper()]-(12 if key.islower() else 0)
  if comp:
   while m<48:m+=12
   while m>71:m-=12
  a.append(t[:-1]+tone(m))
 return ' '.join(a)
def part(c,l,b,a,d):
 return bar(c,l,pattern(c,b),pattern(c,a,True),d)
def phrase(text,style,offset=0):
 return [part(*s.split(':',1),*style[(j+offset)%len(style)]) for j,s in enumerate(text.strip().splitlines())]
empty='.... .... .... ....'
# Title. A little response in the empty half of each measure. Lift the veil eight bars in.
t0=[('0R 8V','','K... .... S... ....'),('0R 8T','cV','K... ..h. S... ..g.'),
    ('0R 6V cO','8T','K... ..K. S... ....'),('0R 8V c-','4U','K... ..h. S... ..g.')]
t1=[('0R 6V 8O eV','4U cT','K... S.h. K... S..h'),('0R 4V aO e-','6T cV','K..h S..K K..h S.g.')]
titlea='''Am:0A4 6C5 8B4 cE5
G:0D5 8~B4 d-
F:0A4 6E4 8G4 cA4
E:0B4 7- c~E4'''
titleb='''C:0C5 4B4 8G4 cE4
Dm:0F4 6A4 aD5 eC5
Am:0B4 4C5 8A4 c~E4
E:0G#4 8- e~B3'''
titlec='''F:0C5 4D5 8E5 cG5
Dm:0F5 6E5 8D5 cC5
G:0B4 4G4 8D5 cB4
E:0G#4 6B4 8E5 e-'''
titled='''Am:0A4 6C5 8B4 cE5
G:0D5 6B4 8G4 cD4
F:0E4 4F4 8A4 e~E4
E:0G#4 7- c~B3 e~E4'''
add(11,'Title',6,0,0x57,'0102',phrase(titlea,t0)+phrase(titleb,t0)+phrase(titlea,t1)+phrase(titlec,t1)+phrase(titleb,t1)+phrase(titled,t0))
# Crossing. Four new layers rise from the quiet two-part tune.
home=[('0R 6+V 8O e+V','4U a+T cV','K... ..h. S... ..h.'),
      ('0R 4+T 8V c+O','2+V 6U cT','K... ..g. S..h ....'),
      ('0R 6+V 8T c+V','4V 8+U eT','K... ..K. S... ..h.'),
      ('0R 4+V 8O b- e+V','6T a+V','K... ..h. S... ....')]
ha=phrase('''Em:0E4 6G4 8F#4 cB4
D:0A4 8~F#4 c+D5 e+A4
C:0G4 5E4 8D4 cE4
G:0B3 8- c+D4 e+G4''',home)
hb=phrase('''C:0E4 4G4 8C5 e+B4
G:0B4 6A4 8G4 c~D4
Am:0A4 4E4 8C4 c+D4
B:0D#4 8F#4 d-''',home)
# A step down through G, F#, E before the last climb.
hc=[
 bar('G','0B4 6D5 8C5 cB4','0G3 6+D3 8B2 e+D3','4B3 a+D4 cD3',home[0][2]),
 bar('D','0A4 6F#4 8D4 c+F#4','0F#3 4+A2 8D3 c+A2','2+A3 6F#4 cD4',home[1][2]),
 part('Em','0E4 4G4 8B4 c~E4',*home[2]),
 part('C','0G4 7- c+E4 e+G4',*home[3])]
hd=phrase('''Am:0C5 6B4 8A4 cE4
B:0F#4 6E4 8D#4 c+B3
Em:0E4 6G4 8B4 cE5
Em:0~B4 8- c+G4 e+F#4''',home)
add(0,'Crossing',133,128,0x56,'0102',ha+hb+ha+hc+hb+hd)
# Mothwood. 3+3+2 accents inside four. Two little wing beats, a feint, silence.
wing=[('0R 2- 3V 6O 8R bV eT','2T 5+V aT d+O','K.hh .wK. S.hh ..w.'),('0R 3T 6V 9- bO eV','1+V 4U 9+T cV','K..h .wh. S..K .whh'),('0R 3V 6O 8V bR d-','2T 6+U 9V e+T','K.hh ..Kw S.hh .w..'),('0R 3T 6V 8R c-','2U 5+V aT','K..h ..h. S..h ....')]
ma=phrase('''Am:0A4 2- 3C5 5- 6B4 8E5 b- e~C5
D:0D5 3A4 6F#4 8- b+A4 e+D5
G:0G4 2- 3B4 5- 6A4 8D5 b- e~B4
Em:0B4 3G4 6E4 9- d+B3''',wing)
mb=phrase('''C:0E4 3G4 6C5 8B4 bG4 e+E4
G:0D4 3G4 6B4 8- c~D5 eB4
D:0A4 3D5 6F#5 9E5 bD5 eA4
Am:0C5 3B4 6A4 a- d+E4''',wing)
mc=phrase('''D:0F#4 3A4 6D5 8~F#4 b- e+A4
G:0G4 3B4 6D5 8~G4 b- e+B4
Em:0E5 2D5 4B4 6G4 8E4 b~B3
Am:0A3 3C4 6E4 8A4 b-''',wing,2)
md=phrase('''F:0C5 1D5 3C5 6A4 8F4 d+G4
Dm:0A4 1B4 3A4 6F4 8D4 d+E4
G:0B4 1C5 3B4 6G4 8D5 bE5 eF#5
Em:0E5 4B4 8G4 c~E4''',wing,1)
me=phrase('''Am:0A4 3C5 6E5 8G5 bE5 eC5
D:0F#5 3D5 6A4 9F#4 c~D4
G:0D5 3B4 6G4 8D4 bG4 eB4
E:0G#4 3B4 6E5 8- e~E4''',wing,2)
# Hold the answer back for the last two wing beats into the repeat.
mf=mc[:2]+[
 part('E','0E5 2D5 4B4 6G#4 8E4 bB4 eG#4',*wing[0]),
 bar('Am','0A4 3C5 6E5 9- e~E4','0A2 3E3 6A3 9- eE3','2C4 5+E4','K..h ..K. S... ..gg')]
add(4,'Mothwood',132,0,0x43,'0102',ma+mb+ma+mc+md+me+ma+mf)
# Hall. Clip the title's A-C-B, hold back the high E, then let the D fall
# down a Bb triad. A small echo an octave too low answers the big gesture.
tread=[('0R 4V 8O cV','7T eV','K.h. S..h K.h. S..g'),
       ('0R 4T 8V cO e-','6V aU','K..h S.K. K.h. S..h')]
chase=[('0R 4V 8O b- cV','6U eT','K.h. S..K K.h. S.h.'),
       ('0R 4T 8V cO f-','2T 6V eU','K..h S.K. K..h S.gg')]
sha='''Am:0A4 3C5 5B4 7- aE5 e-
Bb:0D5 6Bb4 9F4 c- e~F3
Am:0A4 3C5 5B4 7- aE5 e-
E:0D5 3C5 5B4 8G#4 c- e~G#3'''
shb='''F:0A4 6G4 8F4 cC5
Dm:0A4 6F4 8D4 c- e~D3
Am:0E4 3A4 5C5 7- aB4 eA4
E:0G#4 6B4 8E4 c- e~E3'''
shc='''Dm:0D5 3F5 5E5 7- aA4 e-
Eb:0G4 6Bb4 9Eb5 c- e~Eb4
Am:0E5 4C5 8B4 cA4
E:0G#4 4B4 8E5 a-'''
# Keep walking under the false finish. G# in both parts points back to A.
shd=phrase(sha,chase)[:2]+[
 bar('Am','0A4 3C5 5B4 7- aE5 eD5','0A2 4B2 6C3 8B2 cA2 eG#2','2E3 7C4 cE3','K.h. S.K. K..h S.h.'),
 bar('E','0B4 6G#4 8E4 b- eG#4','0E2 4B2 8E3 cB2 eG#2','3G#3 aB3','K..h S.K. K.h. S.gg')]
add(12,'Snuffers-Hall',6,128,0x54,'0102',phrase(sha,tread)+phrase(shb,tread)+phrase(sha,chase)+phrase(shc,chase)+phrase(shb,chase)+shd)
# Short signatures. One-shot slots. Leave the final few steps quiet.
add(7,'Rest',6,128,0x55,'0102',[
 bar('F','0A4 3C5 4B4 6E5 8D5 cC5','0F3 4A3 8C4 cA3','2C4 aA3',empty),
 bar('Am','0A4 8~E4 c-','0A3 4E3 8A2 c-','4C4',empty)],False)
add(8,'Great-Lamp',4,64,0x55,'0102',[
 bar('Am','0A4 3C5 4B4 6E5 8D5 aB4 cG5 eE5','0A2 4E3 8A3 cE3','2C4 6A3 aC4 eE4','K... ..h. S... ...h'),
 bar('A','0C#5 2D5 4E5 6A5 e-','0A2 2E3 4A3 6C#4 8A3 e-','1E4 5C#4 aA3','K... ..h. .... ....')],False)
add(9,'Ability',4,0,0x53,'2012',[bar('Am','0E4 1A4 2C5 4E5 6D5 8C5 aB4 cA4 e-','0A2 2E3 4C4 6E3 8A3 c-','3C4 7E4','K... h... g... ....')],False)
add(10,'Death',5,0,0x54,'2100',[bar('Am','0E5 3C5 4B4 6G#4 8A4 cA3 f-','0A3 4E3 6G#3 8F3 aE3 cA2 f-','2C4 8A3','g... .... .... ....')],False)

# Thorn worm. A low D snarls up a semitone and snaps back. The reply waits
# for the offbeat. At bar 17 the answer climbs free of the pedal.
burrow=[('0R 3R 6V 8O a- cV eT','2U aT','K.hK Sw.h K.h. Sw.h'),
        ('0R 2- 4V 7R 8O b- eV','6T cV','K.h. S.hK K..h S.gg')]
burst=[('0R 2V 4O 6V 8R bV eO','3T 7U dV','K.h. SwK. K.hK Sw.h'),
       ('0R 3V 4O 7V 8T aV cO eV','2U 6T aU','K..K SwhK K.h. S.gg')]
wa=phrase('''Dm:0D4 3Eb4 4D4 6- 8A4 bF4 eD4
Dm:0- 3A3 4D4 7F4 8- c~A3
Bb:0D4 3Eb4 4D4 6- 8Bb4 bF4 eD4
A:0C#4 4E4 7A3 a- eC#4''',burrow)
wb=phrase('''Gm:0G4 3Ab4 4G4 8D5 bBb4 eG4
Dm:0F4 4A4 7D5 a- e~A4
Eb:0G4 2F4 4Eb4 8Bb3 cEb4
A:0E4 3F4 4E4 7C#4 aA3 d-''',burrow)
wc=phrase('''Bb:0F4 3D4 4F4 8Bb4 bA4
Gm:0G4 4D4 7Bb3 a- cD4
A:0E4 3F4 4E4 7C#4 8A3 c-
Dm:0D4 3Eb4 4D4 6- cA4 eC5''',burrow)
wd=phrase('''Bb:0D5 6C5 8Bb4 cF4 eBb4
C:0E5 6D5 8C5 bG4 eC5
Dm:0F5 3G5 4F5 8D5 bA4 eD5
A:0C#5 4B4 6A4 8E4 b- eA4''',burst)
we=phrase('''Gm:0Bb4 3A4 4G4 8D5 bG4 eBb4
Eb:0Eb5 4D5 6Bb4 8G4 cBb4
Dm:0A4 3Bb4 4A4 8F5 bD5 eA4
A:0E5 4C#5 6A4 8G4 aE4 cC#4 e-''',burst)
wf=phrase('''Gm:0G4 3Ab4 4G4 6- 8D5 bBb4 eG4
Dm:0F4 4A4 7D5 a- c~A4
Eb:0Bb4 3G4 4Eb4 8Bb3 cG3
A:0A3 3Bb3 4A3 6- 8E4 bC#4 e-''',burst)
add(5,'Thorn-worm',5,64,0x54,'0012',wa+wb+wa+wc+wd+we+wa+wf)

# Great bell. Two alternating peals, one early and one late. Bass swings
# between the floor and the clapper. Double the backbeat under the high peal.
swing=[('0R 6V 9O eV','3T cU','K..h ..K. S..h .wh.'),
       ('0R 5V 8T bV e-','2V 7T dU','K..h .K.h S..K ..g.')]
clang=[('0R 3V 6O 8R bV eO','2T 7U cT','K.hK SwK. K.hK Swh.'),
       ('0R 5V 6O 8V aT cV eR','3U 7V bT','K..h SK.h K.h. S.gg')]
ga=phrase('''Bm:0B4 6F#4 9D5 d~B4
G:0G4 5D5 8- b~B4
D:0A4 6D4 9F#5 d~A4
F#:0C#5 5Bb4 8F#4 d-''',swing)
gb=phrase('''Em:0G4 3B4 6E5 9B4 c~G4
Bm:0F#4 3B4 6D5 9B4 c~F#4
G:0D5 6B4 9G4 cA4
F#:0Bb4 5C#5 8- bF#4 dBb4''',swing)
gc=phrase('''G:0B4 6G4 9D5 d~G4
A:0C#5 5E5 8A4 b~E4
F#:0Bb4 3B4 6C#5 9Bb4 cF#4
Bm:0B4 5- 8~B3 c-''',swing)
# Over the double backbeat sing across the bar. The high F# hangs over
# the next downbeat before it falls to E. The same question ends lower.
gd=phrase('''D:0A4 6D5 9E5 dF#5
A:3E5 8C#5 c-
G:0B4 6D5 9E5 dG5
Bm:3F#5 8D5 cB4 e-''',clang)
ge=phrase('''Em:0E5 5D5 7B4 cG4
G:0A4 3B4 8D5 e-
A:0E5 5D5 7C#5 cA4
F#:0Bb4 3C#5 8F#4 c-''',clang)
gf=phrase('''Em:0B4 6E4 9G5 d~B4
G:0D5 5B4 8G4 b~D4
F#:0C#5 6Bb4 9F#4 cC#4
F#:0F#4 5- 8~F#3 b- eBb4''',swing)
add(13,'Great-bell',132,0,0x56,'0213',ga+gb+ga+gc+gd+ge+gd+gf)

# Drain. The intake pulls the second kick a sixteenth early every time.
# Low descending four-note line against a climbing bass, then double time.
pull=[('0R 3- 5T 7V bO eV','4T 9V dU','K..h .w.K S..h ..h.'),
      ('0R 3V 7O a- cV fT','2U 6T bV','K..K ..hK S.h. K..h')]
flood=[('0R 3V 5O 7V 8R bT dV fO','2U 6V aT eV','K.hK Sw.K K.hK S.wh'),
       ('0R 2T 4V 7O aV cT eV','3V 6U bT','K.h. Sw.K K.h. S.gg')]
da=phrase('''Cm:0G4 5F4 7Eb4 8C4 d-
Ab:3~C4 5Eb4 7G4 8Ab4 cEb4
Fm:0C5 5Bb4 7Ab4 8F4 d-
G:3~D4 5C4 7B3 8G3 eB3''',pull)
db=phrase('''Eb:0Bb3 3Eb4 7G4 aBb4 eG4
Bb:0F4 3Bb3 7D4 8- b~F4
Ab:0Eb4 5D4 7C4 8Ab3 cC4
G:0B3 3D4 7G4 a- e~G3''',pull)
dc=phrase('''Fm:0Ab4 5G4 7F4 8C4 cF4
Cm:0Eb4 5D4 7C4 8G3 d-
C#:0Ab3 3C#4 7F4 8Ab4 cF4
G:0D4 5C4 7B3 8- fG4''',pull)
dd=phrase('''Ab:0C5 5Bb4 7Ab4 8Eb4 bAb4 eC5
Bb:0D5 5C5 7Bb4 8F4 bBb4 eD5
Cm:0Eb5 5D5 7C5 8G4 bC5 eD5
G:0B4 3G4 7D4 8- cG4 eB4''',flood)
de=phrase('''Fm:0F5 3Eb5 7C5 8Ab4 bC5 eF5
Ab:0Eb5 3C5 7Ab4 8Eb4 bAb4 eC5
C#:0C#5 3Ab4 7F4 8C#4 cF4
G:0D4 5F4 7G4 8B4 cD5 f-''',flood)
df=phrase('''C#:0Ab4 5G4 7F4 8C#4 d-
Cm:3G4 5F4 7Eb4 8C4 cG3
G:0B3 3D4 7G4 8F4 bD4 eB3
G:0G3 5- 7~G4 8- eB3''',pull)
add(14,'Drain',133,128,0x55,'2210',da+db+da+dc+dd+de+dd+df)

# Great moth. A three-note dive followed by a shorter answer. Stretch
# those intervals across two bars on the second pass, above the fast kit.
dive=[('0R 3V 6O 8V bT eV','2U 5V aT','K..K .wK. S.h. .wh.'),
      ('0R 3T 6V 8O b- eV','2T 5V 9U dT','K.hh ..K. S..h ..gg')]
gust=[('0R 2V 3O 6V 8T bV cO eV','1T 5U 9V dT','K.hK SwK. K.hK Swh.'),
      ('0R 3V 6T 8O aV bT eR','2U 5V 9T cV','K.hh SwK. K.hh S.gg')]
fa=phrase('''Am:0E5 6C5 9A4 e-
G:0D5 6B4 9G4 c-
F:0C5 6A4 9F4 e-
E:0G#4 3B4 6E5 b-''',dive)
fb=phrase('''Dm:0F4 3A4 6D5 8E5 9F5 bE5 eD5
Am:0C5 3A4 6E4 8- b~A4
B:0F#4 3B4 6D#5 8E5 9F#5 bE5 eD#5
E:0E5 3B4 6G#4 8E4 c-''',dive)
fc=phrase('''Dm:0A4 1Bb4 3A4 6F4 8D4 cA4
F:0C5 1D5 3C5 6A4 8F4 bC4
E:0B4 3G#4 6E4 8B3 bE4 eG#4
Am:0A4 6C5 8E5 c-''',dive)
fd=phrase('''C:0G5 6E5 9C5 eG4
Dm:3A4 8D5 c-
G:0D5 6B4 9G4 eD4
C:3E4 8C5 c-''',gust)
fe=phrase('''F:0F5 6C5 9A4 eF4
Dm:3A4 8D5 c-
B:0F#5 6D#5 9B4
E:0E5 6B4 8G#4 c-''',gust)
ff=phrase('''F:0F5 1G5 3F5 6C5 8A4 bF4 eC4
Dm:0D4 3F4 6A4 8D5 b- eA4
E:0B4 1C5 3B4 6G#4 8E4 bB3 eG#3
E:0E4 3- 6~E5 8- bB4 eG#4''',gust)
add(15,'Great-moth',4,0,0x47,'2102',fa+fb+fa+fc+fd+fe+fa+ff)

# Snuffer. Take the title away at B. A low reply from the hands steps
# into the hole. Only the second half lets E and D through.
cap=[('0R 3V 4R 7V 8O a- cR eV','2T 6U cT','K..h Kw.K S.h. K.h.'),
     ('0R 4O 6V 8R cT eV','2V aU','K.h. K.h. S..h K.gg')]
clap=[('0R 2V 4O 6V 7T 8R bV cO eV','3T 6U aT','K.h. SwKK K.hK Swh.'),
      ('0R 3V 4T 6V 8O aV cT eR','2U 7T dV','K.hK Swh. K.K. S.gg')]
sa=phrase('''Am:0A4 6C5 8B4 a-
Bb:0- 4F4 6D4 8Bb3 c~F4
Am:0A4 6C5 8B4 a-
E:0- 4B3 6E4 8G#4 cE4 e-''',cap)
sb=phrase('''Dm:0F4 4A4 6D5 8C5 cA4
Eb:0G4 4Bb4 6Eb5 8D5 cBb4
Am:0C5 4B4 6A4 8E4 c~C4
E:0B3 4E4 6G#4 8- cB4 eG#4''',cap)
sc=phrase('''F:0C5 6A4 8G4 a-
Dm:0- 4A3 6D4 8F4 c~D4
E:0B4 6G#4 8E4 cB3
E:0E4 3- 8~E3 a-''',cap)
sd=phrase('''Am:0A4 6C5 8B4 cE5
G:0D5 4B4 6G4 8D4 cG4 eB4
F:0C5 6E5 8D5 cG5
E:0E5 4B4 6G#4 8E4 cB4 eG#4''',clap)
se=phrase('''Dm:0A4 3D5 4F5 8E5 bD5 eA4
Bb:0Bb4 3D5 4F5 8D5 bBb4 eF4
F:0A4 3C5 4F5 8G5 bF5 eC5
E:0E5 3D5 4B4 8G#4 aB4 cE5 e-''',clap)
sf=phrase('''Bb:0D5 6F5 8E5 a-
Am:0- 4C5 6B4 8A4 cE4
E:0G#4 3B4 4E5 8D5 aB4 cG#4
E:0E4 4- 8~B3 a- eG#4''',clap)
add(6,'Snuffer',5,128,0x55,'0102',sa+sb+sa+sc+sd+se+sd+sf)

# Morning. The same title rhythm in A major. The first four bars stand
# alone if the player passes through totals quickly. Leave the last A bare.
dawn=[('0R 8V','4U cV',empty),('0R 6T 8V cO','4V aT',empty)]
sun=[('0R 4T 8V cO','2U 6V aT eV','K... ..h. g... ..h.'),
     ('0R 6V 8O d-','4T aV','K... .... g... ....')]
ea=phrase('''A:0A4 6C#5 8B4 cE5
D:0D5 6A4 8F#4 c~A4
E:0G#4 4B4 8E5 cD5
A:0C#5 6B4 8A4 d-''',dawn)
eb=phrase('''F#m:0C#5 6E5 8D5 cF#5
C#m:0E5 6B4 8G#4 cB4
D:0A4 4B4 8D5 cF#5
E:0E5 6D5 8B4 c~G#4''',sun)
ec=phrase('''D:0F#4 6A4 8B4 cE5
A:0C#5 6B4 8A4 cE4
Bm:0D4 4F#4 8B4 cD5
E:0B4 6G#4 8E4 c~B3''',sun)
ed=phrase('''A:0A4 6C#5 8B4 cE5
D:0D5 6C#5 8A4 cF#4
E:0G#4 4B4 8E5 cG#4''',dawn)+[
 bar('A','0A4 8~A3 e-','0A2 4E3 8A3 e-','4C#4',empty)]
add(16,'Ending',6,128,0x57,'0102',ea+eb+ec+ed,False)

# Credits. Quote the approved knock, then let its answer take the lead.
# The false stop comes back in major. Unflag optional pickups for this roll.
def quote(start):
 return [(c,[(l&127,b&127,h&127,k) for l,b,h,k in rows]) for c,rows in deadpan[start:start+4]]
walk=[('0R 4T 6V 8O a- cV eT','2T 6V aU eV','K.h. Swh. K.h. Swh.'),
      ('0R 3- 6V 8T a- cV eO','2U 6V aT eV','K.h. Swh. K.K. S.gg')]
ra=quote(0)
rb=phrase('''F:0C5 3C5 4A4 7F4 b- e~A4
C:0G4 4E4 8C4 cE4 eG4
G:0B4 3B4 4A4 7G4 bD4 eG4
A:0A4 4C#5 8E5 b- eC#5''',walk)
rc=phrase('''G:0B4 4A4 8G4 cD4 eG4
A:0C#5 4B4 8A4 cE4 eA4
D:0D4 3D4 4F#4 7A4 b- e~F#4''',walk)+[
 bar('D','0D5 4- 8~D4 b-','0D3 6A2 8D3 a-','2F#3 6A3','K.h. Swh. K... ....')]
rd=phrase('''D:0D4 3D4 4F#4 7A4 b- e~F#4
G:0B4 4D5 8G5 b- eD5
Bm:0F#4 3F#4 4A4 7B4 b- e~D5
A:0E5 4C#5 8A4 cE4 eG4''',walk)
re=phrase('''G:0B4 6D5 8C5 cG5
D:0F#5 4E5 8D5 cA4
Em:0G4 3G4 4B4 7E5 b- eD5
A:0C#5 4B4 8A4 c- e~A3''',walk)
rf=phrase('''Bb:0D5 3D5 4C5 7Bb4 bF4 eD4
C:0E4 4G4 8C5 c~G4
Dm:0D4 3D4 4F4 7A4 bC5 eA4
A:0E4 4G4 7E4 8C#4 b- e~A3''',walk)
add(17,'Credits',6,64,0x55,'0012',ra+rb+ra+rc+rd+re+ra+rf)

# Blackout is a set of independent one-shots. The game calls for each
# answer on its first palette write. Three attacks track flame/glow/lamp.
add(18,'Blackout',3,0,0x56,'0123',[
 bar('Am','','','',empty),
 bar('Dm','0D4 2D4 4F4 7A4 c~D5 e-','0D2 4A2 8D3 e-','4F3 aA3',empty),
 bar('D','0D5 2A4 4F#5 9~D5 e-','0D3 4A3 8D3 e-','4F#3 aA3',empty),
 bar('Cm','0G4 2Eb4 4D4 6C4 b~G4 e-','0C2 4G2 8C3 e-','4Eb3 aG3',empty),
 bar('Am','0A4 2C5 4B4 6E5 aD5 eB4','0A2 4E3 8A3 cE3','4C4 aA3',empty),
 bar('A','0C#5 4E5 8A5 e-','0A2 4E3 8A3 e-','2E4 6C#4 aA3',empty)],False)

if __name__=='__main__':
 generate(songs)
