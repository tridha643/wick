from verify import boot,s
from songs import songs
import numpy as np, wave, sys, os
from pathlib import Path
def listen(i,lit=0,lamps=0):
 sp,duty,env,title,hook,bars,loop=songs[i]
 p=boot(i,lit,lamps)
 samples=[]
 m=p.memory
 def v(k):return m[s['mu_'+k]]
 n=0
 while True:
  if v('step')==0:
   if not v('wait'):
    assert not loop and n==16*len(bars),(title,n)
    break
   if n==16*len(bars):
    assert loop and v('bar')==0
    break
   assert v('bar')==n%16,(n,v('bar'))
   assert v('speed')==(sp&127)+bool(sp&128 and n%2)
   assert len(samples)==n*(sp&127)+(n//2 if sp&128 else 0)
   if i==0: assert v('lamps')==lamps and v('light')==(lamps==4)
   n+=1
  samples.append(p.sound.ndarray[:,0].copy())
  p.tick(1,False,True)
  assert len(samples)<=len(bars)*16*6+1
 if not loop:
  for _ in range(8):
   samples.append(p.sound.ndarray[:,0].copy())
   p.tick(1,False,True)
 p.stop(save=False)
 a=np.concatenate(samples).astype(float)
 dc=0
 for j,x in enumerate(a):
  dc+=.0025*(x-dc)
  a[j]=(x-dc)*730
 assert max(abs(a))<32767
 file=title.lower()+(f'-{lamps}' if i==0 else '-lit' if lit else '-dark' if 1<=i<=4 else '')+'.wav'
 with wave.open('album/'+file,'wb') as w:
  w.setparams((1,2,48000,0,'NONE','NONE'))
  w.writeframes(np.rint(a).astype('<i2').tobytes())
 print(file,len(bars),round(len(a)/48000,3),round(20*np.log10(a.std()/32768),2),round(20*np.log10(max(abs(a))/32768),2),flush=True)
if __name__=='__main__':
 Path('album').mkdir(exist_ok=True)
 for i in map(int,sys.argv[1:]):
  for lamps in range(5 if i==0 else 1):listen(i,lamps=lamps)
  if 1<=i<=4:listen(i,1)
