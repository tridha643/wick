from verify import boot,s
from songs import songs
import numpy as np, wave, sys, os
from pathlib import Path
def listen(i,lit=0):
 sp,duty,env,title,hook,bars,loop=songs[i]
 p=boot(i,lit)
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
 file=title.lower()+('-lit' if lit else '-dark' if 1<=i<=4 else '')+'.wav'
 with wave.open('album/'+file,'wb') as w:
  w.setparams((1,2,48000,0,'NONE','NONE'))
  w.writeframes(np.rint(a).astype('<i2').tobytes())
 print(file,len(bars),round(len(a)/48000,3),round(20*np.log10(a.std()/32768),2),round(20*np.log10(max(abs(a))/32768),2),flush=True)
if __name__=='__main__':
 Path('album').mkdir(exist_ok=True)
 for i in map(int,sys.argv[1:]):
  listen(i)
  if 1<=i<=4:listen(i,1)
