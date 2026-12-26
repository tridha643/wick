from pathlib import Path
from pyboy import PyBoy
import io,wave,sys,numpy as np
rom=Path("test.gbc").read_bytes()
s={l.split()[1]:int(l[3:7],16) for l in Path('test.sym').read_text().splitlines()}
out=Path('wav')
out.mkdir(exist_ok=True)
names='pin match-spear twin-needles spark scatter scissors fishhook thorn-whip bell-hammer snuffers-cap gob long-needle wax-mines halo drain-jet moth-swarm'.split()
ticks=[]
starts=[]
def boot(music):
 data=bytearray(rom)
 if not music:
  data[s['select_song']+2:s['select_song']+5]=bytes(3)
  data[s['tick']:s['tick']+3]=bytes(3)
 p=PyBoy(io.BytesIO(data),window='null',cgb=True,sound_emulated=True)
 p.set_emulation_speed(0)
 def mark(ctx):
  global t0
  t0=p._cycles()
 def mark1(ctx):
  global t1
  t1=p._cycles()
  ticks.append(t1-t0)
 def mark2(ctx):
  starts.append(p._cycles()-t1)
  assert p.memory[0x4000]==0xda
 p.hook_register(0,s['before_fx'],mark,None)
 p.hook_register(0,s['timing'],mark1,None)
 p.hook_register(0,s['done'],mark2,None)
 p.tick(102,False,True)
 if not music:
  p.memory[0xff25]=0x99
 return p
def call(key,id=0,chain=0):
 return bytes([6,chain,62,id,205])+s['sfx_'+key].to_bytes(2,'little')
def step(p,cmd=b''):
 assert len(cmd)<=30
 p.memory[0,s['event']:s['event']+30]=list(cmd.ljust(30,bytes(1)))
 p.tick(1,False,True)
 return p.sound.ndarray[:,0].copy()
def save(name,frames,fight=False):
 a=np.concatenate(frames).astype(float)
 if fight:a=a[:960000]
 else:
  assert max(abs(a))>0 and max(a[-800:])==0,(name,max(abs(a)),max(a[-800:]))
  end=np.flatnonzero(a)[-1]
  a=a[:max(16800,end+9600)]
 dc=0
 for i,x in enumerate(a):
  dc+=.0025*(x-dc)
  a[i]=x-dc
 assert max(abs(a))<44
 with wave.open(str(out/(name+'.wav')),'wb') as w:
  w.setparams((1,2,48000,0,'NONE','NONE'))
  w.writeframes((a*730).astype('<i2').tobytes())
def clip(p,name,ev,n=55,fight=False):
 frames=[]
 for j in range(n):frames.append(step(p,ev.get(j,b'')))
 save(name,frames,fight)
