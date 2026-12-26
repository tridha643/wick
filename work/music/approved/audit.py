from pathlib import Path
from collections import Counter
import numpy as np
names='Crossing Rootwell Belfry Cistern Mothwood Guardians Snuffer Rest Lamp Ability Death Title'.split()
def load(d):
 r=Path(d,'test.gbc').read_bytes()
 s={l.split()[1]:int(l[3:7],16) for l in Path(d,'test.sym').read_text().splitlines()}
 return r,s
def score(d,n):
 r,s=load(d)
 stride=4 if d=='.' and n==1 else 2
 a=s[f'mu_order_{n}']+0x4000
 rows=[]; order=''
 while r[a] not in (0,255):
  b=int.from_bytes(r[a+1:a+3],'little')
  order+=chr(65+next(i for i in range(18) if s[f'mu_phrase_{n}_{i}']==b))
  b+=0x4000
  rows+=list(zip(*(r[b+i:b+stride*r[a]:stride] for i in range(stride))))
  a+=3
 return r[s['mu_songs']+n*5],order,np.array(rows)
def note(v):
 n=v&63
 if n<2:return '.-'[n]
 return ('~' if v&64 else '')+'C C# D Eb E F F# G Ab A Bb B'.split()[(n+32)%12]+str((n+32)//12-1)
def silent_runs(z):
 return [b-a for a,b in zip(np.where(np.diff(np.r_[0,z,0])==1)[0],np.where(np.diff(np.r_[0,z,0])==-1)[0])]
def audit():
 f=open('transcription.md','w')
 print('# Original cartridge transcription\n\nDecoded from the supplied ROM score rebuilt in baseline. Each cell is one row. Read the lead over the bass. A dot lets the envelope run (including a lamp note skipped in dark), a dash cuts and ~ is a softer retrigger. Flats are enharmonic spellings. The section letters follow the ROM. No new notes inferred.\n',file=f)
 for n,name in enumerate(names):
  speed,order,rows=score('baseline',n)
  width=[8,6,9,10,7,16,16,8,8,8,8,8][n]
  print(name,order,width,len(rows)//width,speed,round(speed*len(rows)/59.7275,2))
  for lit in (False,True):
   z=rows.copy()
   if not lit:z[z>=128]=0
   z &=127
   att=(z&63)>1
   bars=z.reshape(-1,width,2)
   zero=~att[:,1].reshape(-1,width).any(axis=1)
   print('lit' if lit else 'dark',att.sum(axis=0), 'bassless',np.flatnonzero(zero)+1,'max attack gap',max(silent_runs(~att.any(axis=1)) or [0]),'distinct',len({b.tobytes() for b in bars}))
   if n not in (1,5):continue
   print('##',name,('lit' if lit else 'dark'),f'· {speed} frames per row\n\n```',file=f)
   for i,bar in enumerate(bars):
    for j,v in enumerate(('L','B')):
     print(f'{i+1:2d}{order[i//(len(bars)//len(order))]} {v}  '+' '.join(f'{note(k):>4}' for k in bar[:,j]),file=f)
   print('```\n',file=f)
if __name__=='__main__':audit()
