from build import *
import io
from pyboy import PyBoy
rom,s=load('.')
def boot(n=1,lit=False,lamps=0,watch=None):
 r=bytearray(rom)
 r[s['select_song']+1]=n
 if n==0:
  # Redirect the three-byte light slot through unused fixed ROM.
  a=s['world_end']
  code=bytes([62,lamps,205])+s['music_lamps'].to_bytes(2,'little')+bytes([201])
  assert a+len(code)<0x4000
  r[a:a+len(code)]=code
  r[s['light']:s['light']+3]=bytes([205])+a.to_bytes(2,'little')
 if lit:r[s['light']:s['light']+3]=bytes([205])+s['music_lit'].to_bytes(2,'little')
 p=PyBoy(io.BytesIO(r),window='null',cgb=True,sound_emulated=True)
 p.set_emulation_speed(0)
 if watch:watch(p)
 for j in range(180):
  p.tick(1,False,True)
  if p.memory[s['mu_wait']] and p.memory[s['mu_bar']]==0 and p.memory[s['mu_rows']]==15:break
 else:raise ValueError('boot')
 return p
def cmd(p,label='',a=0):
 x=bytes([62,a,205])+s[label].to_bytes(2,'little') if label else b''
 p.memory[0,s['event']:s['event']+30]=list(x.ljust(30,b'\x00'))
 p.tick(1,False,True)
if __name__=='__main__':
 p=boot()
 m=p.memory
 def v(k):return m[s['mu_'+k]]
 hooks=rom[s['mu_hooks']+v('hook'):s['mu_hooks']+v('hook')+4]
 assert list(hooks)==[0,0,1,2]
 for t in range(3073):
  if t==19:m[s['mu_heat']]=3
  if t==202:m[s['mu_heat']]=0
  if t==320:m[s['mu_heat']]=1
  if t:cmd(p,'music_duck' if t==1 else '')
  i=t//6%512
  assert v('step')==(-t)%6 and v('bar')==i%16 and v('chord')==chordid(chords[i//16]),(t,v('step'),v('bar'),v('chord'))
  heat=1 if t<96 or t>=384 else 3 if t<288 else 0
  assert v('heat_now')==heat
  l,b,c,k=deadpan[i//16][1][i%16]
  if heat==0 and k>=3 or heat<3 and k==5:k=0
  assert v('kit')==k and v('comp')==c,(t,v('kit'),k)
  if t in (1,6): assert m[0xff17]==(0x45 if t==1 else 0x45),(t,m[0xff17])
  if t%6==0:
   for x,label in [(l,'low'),(b,'decay')]:
    if x>1 and x<128: assert (v(label)==rom[0x4000+s['mu_pitch']+2*(x&63)] if label=='low' else v(label)==62),(t,x,label,v(label))
  assert m[0x4000]==218
 print('512 rows and loop, lamp-off score, chord, heat, clock, hook, lead dip verified')
 for degree in range(4):
  cmd(p,'music_ping',degree)
  a=s['mu_pings']+8*v('chord')+2*degree
  assert p.register_file.B==rom[a] and p.register_file.C==rom[a+1]
 p.stop(save=False)
 print('music_ping returns correct bytes')
