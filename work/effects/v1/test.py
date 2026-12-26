from render import *
import render,re,itertools
src=Path('knight_sfx_world.blood').read_text()
ids=re.findall('"([a-z_]+)"',src.split('] = [')[1].split(']')[0])
assert len(ids)==len(set(ids))==85
def cue(name):return call('world', ids.index(name) if isinstance(name,str) else name)
def world(p,*events):
 cmd=b''.join(events)
 a=step(p,cmd)
 cost=starts[-1]-4*(33-len(cmd))
 return a,cost
def state(p,v):
 m=p.memory;z=s[v]
 return (m[z],m[z+1],m[z+2]+256*m[z+3])
def finish(p,n=140):
 for _ in range(n):step(p)
 assert state(p,'pulse')[0]==state(p,'noise')[0]==0
def run():
 p=boot(False)
 costs=[];caps=[]
 tbl=[]
 print('added',s['world_end']-s['fx_end'],s['world_data_end']-s['data_begin']-3324)
 for i,name in enumerate(ids):
  frames=[step(p) for _ in range(3)]
  a,c=world(p,cue(i));costs.append(c);frames.append(a)
  pr=max(state(p,'pulse')[0],state(p,'noise')[0]);assert pr,(i,name)
  v='+'.join(str(n) for n,k in [(1,'pulse'),(4,'noise')] if state(p,k)[0])
  n=0
  while state(p,'pulse')[0] or state(p,'noise')[0]:
   frames.append(step(p));n+=1
   assert n<160
  assert p.memory[0xff12] in (0,8) and p.memory[0xff21] in (0,8)
  frames+=[step(p) for _ in range(15)]
  save(f'{i:02}-{name}',frames)
  tbl.append((i,name,pr,v,n,c))
  if i<30:
   a,c=world(p,cue(0),cue(i))
   assert state(p,'noise')[0]==8
   caps.append(c-costs[0]);finish(p,25)
 print('T cycles tick',min(ticks),max(ticks),'trigger',min(costs),max(costs),'overlap',min(caps),max(caps))
 print('Great Lamp, boss death',tbl[49],tbl[33])
 assert tbl[49][4]==120
 Path('ids.tsv').write_text('ID\tSound\tPriority\tChannel\tFrames\tCall T (incl. LD B, LD A)\n'+'\n'.join('\t'.join(map(str,r)) for r in tbl)+'\n')
 finish(p)
 clip(p,'wax-chain',{i*6+3:cue('wax') for i in range(9)}|{93:cue('wax')},115)
 m=p.memory
 for i in range(245):
  world(p,cue('low'))
  assert m[s['heart_wait']]==120-i%120
  assert state(p,'pulse')[0]==(i%120<16)
 finish(p,25)
 for i in range(10):
  world(p,cue('wax'))
  assert m[s['wax_step']]==min(i,7)
  assert state(p,'pulse')[2]==s['pulse_wax_top' if i>=7 else 'pulse_wax_note']+5
  finish(p,5)
 finish(p,34)
 world(p,cue(50))
 assert m[s['wax_step']]==0
 finish(p,25)
 for i in (85,127,128,255):
  world(p,cue(i))
  assert not (state(p,'pulse')[0] or state(p,'noise')[0])
 print('cooldowns, wax cap/reset, invalid IDs pass')
 for i,j in itertools.product(range(30),repeat=2):
  world(p,cue(i),cue(j),call('finisher'))
  assert state(p,'pulse')[2]==s['pulse_'+ids[i]]+5 and state(p,'noise')[2]==s['noise_trill_'+ids[j]]+3,(i,j)
  for t in range(1,25):
   world(p,call('kill',t%16,5),call('crit'),call('attack',t%16))
   assert (state(p,'pulse')[0]==8)==(t<tbl[i][4]),(i,j,t)
   assert (state(p,'noise')[0]==8)==(t<tbl[j][4])
 print('900 warning pairs + kill/crit/attack every frame OK')
 for i in range(30):
  world(p,cue(i),cue(i),cue('hurt'))
  assert state(p,'pulse')[0]==state(p,'noise')[0]==9
  world(p,cue(i))
  assert state(p,'pulse')[0]==state(p,'noise')[0]==9
  finish(p,25)
 print('hurt wins in both orders, peak tick',max(ticks))
 p.stop(save=False)
 a,b=boot(True),boot(True)
 for i in range(1600):
  step(a);step(b,cue((i//11)%85) if i%11==0 else b'')
  assert a.memory[0xff16:0xff1f]==b.memory[0xff16:0xff1f]
  assert a.memory[s['mu_wait']:s['mu_notes']+2]==b.memory[s['mu_wait']:s['mu_notes']+2]
 a.stop(save=False);b.stop(save=False)
 print('music state and registers unchanged for 1600 frames')
if __name__=='__main__':run()
