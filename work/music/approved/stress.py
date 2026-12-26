from render import *
import itertools
rom,s=load('.')
p=PyBoy(io.BytesIO(rom),window='null',cgb=True,sound_emulated=True)
p.set_emulation_speed(0)
def call(k,id=0,b=0):
 return bytes([6,b,62,id,205])+s['sfx_'+k].to_bytes(2,'little')
def step(cmd=b''):
 assert len(cmd)<=30
 p.memory[0,s['event']:s['event']+30]=list(cmd.ljust(30,bytes(1)))
 p.tick(1,False,True)
 assert p.memory[0x4000]==218,(p.frame_count,hex(p.register_file.PC),p.memory[0x4000],cmd.hex())
def var(k):return p.memory[s[k]]
def ptr(k):return p.memory[s[k]+2]+256*p.memory[s[k]+3]
def watch(k):
 assert var('mu_wait')==var('mu_speed') and not var('quiet_wait')
 assert not var(k) and max(var('pulse'),var('noise'))<8
 log.append((p.frame_count,k))
log=[]
for k,label in [('pulse','mu_comp_on'),('noise','mu_drum_on')]:
 p.hook_register(3,s[label],watch,k)
for j in range(160):
 if log:break
 p.tick(1,False,True)
start=log[0][0]
# The warning takes pulse on a drum row. Its 12-frame timer ends right on the snare.
for i in range(1,37):
 step(call('world',0) if i==12 else b'')
 if 12<=i<24:assert var('pulse')==8
 if i==24:assert var('pulse')==0 and var('noise')==0
log=[(t-start,k) for t,k in log]
assert (12,'pulse') in log and (12,'noise') in log and (24,'noise') in log
assert (36,'noise') in log
print('same-frame theft, exact row release OK',log)
# End a five-frame pickup on the next comp row. Force a stop during a separate warning.
for i in range(37,62):
 step(call('world',50) if i==55 else b'')
 if 55<=i<60:assert var('pulse')==(3 if i<58 else 2)
assert (60+start,'pulse') in log
step(call('world',3)+bytes([205])+s['music_stop'].to_bytes(2,'little'))
assert var('pulse')==8 and p.memory[0xff12]>8 and not var('mu_wait')
for i in range(18):step()
step(bytes([62,1,205])+s['music_start'].to_bytes(2,'little')+bytes([205])+s['music_lit'].to_bytes(2,'little'))
assert var('mu_light')==1
ids=[row.split('\t') for row in Path('ids.tsv').read_text().splitlines()[1:31]]
for i,j in itertools.product(range(30),repeat=2):
 step(call('world',i)+call('world',j)+call('finisher'))
 assert ptr('pulse')==s['pulse_'+ids[i][1]]+5
 assert ptr('noise')==s['noise_trill_'+ids[j][1]]+3
 for t in range(1,25):
  step(call('kill',t%16,5)+call('crit')+call('attack',t%16))
  assert (var('pulse')==8)==(t<int(ids[i][4])) and (var('noise')==8)==(t<int(ids[j][4]))
for i in range(30):
 step(call('world',i)+call('world',i)+call('world',59))
 assert var('pulse')==var('noise')==9
 for j in range(18):step()
print('on-row pulse release, stop/restart, 900 warning pairs under repeated kill/crit/attack and 30 hurt overrides OK')
for n in range(12):
 if n==1:continue
 a,b,c=score('baseline',n)
 x,y,z=score('.',n)
 assert (a,b)==(x,y) and np.array_equal(c,z)
print('11 other ROM scores identical after decoding')
p.stop(save=False)
