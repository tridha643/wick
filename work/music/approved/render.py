"""Run the cartridge one frame at a time. Only event calls and the lamp flag are patched."""
import io,wave
from audit import *
from pyboy import PyBoy
FPS=4194304/70224
SR=48000
gain=730
def scene(s):
 def call(key,id=0,chain=0):
  return bytes([6,chain,62,id,205])+s['sfx_'+key].to_bytes(2,'little')
 def cue(i):return call('world',i)
 song=1
 events={}
 def put(t,e):events[t]=events.get(t,b'')+e
 kills=[60,96,131,269,304,339,490,525,560,756,791,1095]
 warn={222:2+song,685:15+song}
 for j,t in enumerate(kills):
  w=(song*3+j)%16
  if j%3==0:
   put(t-43,call('attack',w))
   put(t-38,call('hit',w))
   put(t-27,call('attack',w))
   put(t-21,call('hit',w)+call('crit'))
  put(t-7,call('attack',w))
  if j==11:
   put(t,call('last'))
  else:
   tough=j in (3,8)
   put(t,call('tough' if tough else 'kill',w,min(j,8)))
   if j in (1,5,9):put(t,call('chain_up'))
   if j in (4,7):put(t,call('style'))
  for delay in ([36,42,48] if j==11 else [18,24]):
   put(t+delay,cue(50))
 put(367,cue(71));put(389,cue(72+song%5))
 put(420,call('attack',8));put(426,call('multi',8))
 put(440,call('hit',3)+call('crit'));put(452,cue(84))
 put(613,call('chain_low'));put(651,call('chain_lost'))
 put(865,call('finisher'));put(909,cue(77));put(969,cue(77));put(1029,cue(78))
 for t,i in warn.items():
  put(t,call('attack',3)+cue(i))
  put(t+2,call('hit',3)+call('crit'))
  put(t+5,call('attack',3))
  put(t+7,call('hit',3))
  put(t+9,call('finisher'))
 # Two simultaneous tells; WICKED upon reaching the ninth kill.
 put(685,cue(1))
 put(560,call('reward',16))
 return events
def db(a):return round(10*np.log10(max(1e-15,np.mean(a.astype(float)**2))),2)
def run(d='.',lit=False,fight=False,control=False):
 rom,s=load(d)
 speed,order,rows=score(d,1)
 data=bytearray(rom)
 if lit:data[s['light']:s['light']+3]=bytes([205])+s["music_lit"].to_bytes(2,"little")
 if control:
  data[s['mu_borrow']+0x8000]=201 # Mute idle parts while leaving fx timing and key in place.
  i=data.index(bytes([62,255,224,37]),0x150)
  data[i+1]=0x99
 p=PyBoy(io.BytesIO(data),window='null',cgb=True,sound_emulated=True)
 p.set_emulation_speed(0)
 events=scene(s) if fight else {}
 cycles={}; active=[]; gets=[]; flags=[]; costs=[];frames=[]
 def mark(k):
  cycles[k]=p._cycles()
  if k=='done':
   assert p.memory[0x4000]==0xda
   active.append(tuple(p.memory[s[z]] for z in ['pulse','noise','wicked','quiet_wait'])+(p.memory[0xff25],))
  if k in ('mu_comp_on','mu_drum_on'):
   assert p.memory[s['pulse' if k=='mu_comp_on' else 'noise']]==0
   assert max(p.memory[s['pulse']],p.memory[s['noise']])<8 and not p.memory[s['quiet_wait']]
   gets.append((len(active),k))
 for k in ['tick','before_fx','timing','done','mu_comp_on','mu_drum_on']:
  if k in s:p.hook_register(3 if k.startswith('mu_') else 0,s[k],mark,k)
 for j in range(160):
  p.tick(1,False,True)
  if active:break
 assert len(active)==1
 count=1196 if fight else len(rows)*speed
 for t in range(count+1):
  if t:
   cmd=events.get(t,b'')
   assert len(cmd)<=30
   p.memory[0,s['event']:s['event']+30]=list(cmd.ljust(30,bytes(1)))
   p.tick(1,False,True)
  assert len(active)==t+1
  if t==count:break
  frames.append(p.sound.ndarray[:,0].copy())
  flags.append(p.memory[s['mu_wait']]==speed)
  costs.append([cycles['before_fx']-cycles['tick']-8,cycles['timing']-cycles['before_fx'],cycles['done']-cycles['timing']-4*(33-len(events.get(t,b'')))])
 assert np.array_equal(np.where(flags)[0],np.arange(0,count,speed))
 if not fight:
  assert p.memory[s['mu_notes']]+256*p.memory[s['mu_notes']+1]==s['mu_phrase_1_0']+rows.shape[1]
  assert abs(len(np.concatenate(frames))-count*SR/FPS)<2
 p.stop(save=False)
 a=np.concatenate(frames).astype(float)
 if fight:a=a[:960000]
 dc=0.
 for i,x in enumerate(a):
  dc+=.0025*(x-dc)
  a[i]=(x-dc)*gain/32768
 name='rootwell-'+('fight' if fight else ('lit' if lit else 'dark'))
 if control:name='fx-control'
 print(d,name,len(a),round(len(a)/SR,4),'s; RMS/peak',db(a),db(np.array([max(abs(a))])))
 assert np.max(abs(a))<1
 if d=='.' and not control:
  with wave.open(name+'.wav','wb') as w:
   w.setparams((1,2,SR,0,'NONE','NONE'))
   w.writeframes(np.rint(a*32768).astype('<i2').tobytes())
 c=np.array(costs)
 tick=c[:,:2].sum(axis=1)
 print(' T music,fx,commands avg',np.round(c.mean(axis=0),1),'max',c.max(axis=0),'tick avg/max',round(tick.mean(),1),max(tick),'incl calls',max(c.sum(axis=1)), 'row/nonrow avg',round(tick[flags].mean(),1),round(tick[~np.array(flags)].mean(),1))
 state=np.array(active[:count])
 if fight:
  for t,v,i in [(222,0,3),(685,0,16),(685,1,1)]:
   dur=int(Path('ids.tsv').read_text().splitlines()[1+i].split('\t')[4])
   assert np.all(state[t:t+dur,v]==8) and np.all(state[t:t+dur,4]!=0)
  assert (state[1097:1101,4]==0).all() and state[1101,4]!=0
  assert state[560,2] and not state[651,2]
  print(' busy',np.count_nonzero(state[:,:2],axis=0),'warning frames',np.sum(state[:,:2]==8,axis=0),'events',sum(len(b)//7 for b in events.values()))
 if d=='.' and not control:
  for j,k in enumerate(['mu_comp_on','mu_drum_on']):
   played={t for t,z in gets if z==k and t<count}
   wanted=set()
   for t in range(0,count,speed):
    note=rows[t//speed,2+j]
    if note and ((j==0 and (lit or note<128)) or (j==1 and (note!=5 or state[t,2]))):wanted.add(t)
   assert played<=wanted
   assert all(t in played or state[t,j] or state[t,3] or max(state[t,:2])>=8 for t in wanted if t not in events)
   audible={t for t in played if not state[t,j] and state[t,4]}
   print(' ',k,len(wanted),'written',len(played),'still free after triggers',len(audible))
   if not fight:assert played==wanted
 if not fight:
  print(' attacks',[(np.count_nonzero(((v&63)>1)&((v<128)|lit))) for v in rows[:,:2].T])
  # Rectified change of log spectral magnitude every 10 ms, matched to the real frame clock.
  spec=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,1024)[::480]*np.hanning(1024)))
  onset=np.maximum(0,np.diff(np.log1p(spec),axis=0)).sum(axis=1)
  times=(np.arange(len(onset))*480+752)/SR
  phase=times*FPS/(speed*(4 if d=='.' else 3))
  ix=np.rint(phase*4).astype(int)%4
  print(' onset mean by beat phase',np.round([onset[ix==v].mean() for v in range(4)],2),'beat concentration',round(abs(np.sum(onset*np.exp(2j*np.pi*phase)))/onset.sum(),3))
  print(' quiet 50ms windows <-55dB',sum(db(x)<-55 for x in a[:len(a)//2400*2400].reshape(-1,2400)))
 return a,state
if __name__=='__main__':
 for d in ['baseline','.']:
  rom,s=load(d)
  print('ROM fixed music, fixed audio, music bank, FX bank, Rootwell, WRAM audio',s['fx_begin']-s['music_start'],s['world_end']-s['music_start'],s['score_end']-s['mu_score'],s['world_data_end']-s['data_begin'],s['mu_phrase_2_0']-s['mu_phrase_1_0'],s['flare_wait']+1-s['mu_song'])
  dark,_=run(d)
  run(d,True)
  fight,state=run(d,False,True)
 control,_=run('.',False,True,True)
 def window(x,t,frames):
  return x[round((t+1)*SR/FPS):round((t+1+frames)*SR/FPS)]
 for t,n in [(222,17),(685,20),(60,8),(78,5),(1095,36)]:
  print('frame',t,'uninterrupted music, fx-only, mix RMS',*[db(window(x,t,n)) for x in (dark,control,fight)])
 print('controls RMS first 20s',db(dark[:960000]),db(control),db(fight))
 pickup=[60,96,131,269,304,339,490,525,560,756,791,1095]
 wax=[t+dt for t in pickup for dt in ([18,24] if t!=1095 else [36,42,48])]
 gaps=[]
 for t in wax:
  gaps.append(db(window(control,t,5))-db(window(dark,t,5)))
 print('wax windows 5f',len(gaps),'effects minus music dB min/median/max',np.round([min(gaps),np.median(gaps),max(gaps)],2),'negative',sum(k<0 for k in gaps))
 print('musical row recurrence over full loop')
 for d in ['baseline','.']:
  sp,order,rows=score(d,1)
  n=6 if d=='baseline' else 16
  lead=rows[:,0].copy()
  lead[lead>=128]=0
  print(d,'exact opening lead bar',np.where((lead.reshape(-1,n)==lead[:n]).all(axis=1))[0]+1)
  if d=='.':
   print('chord tones + drums',np.sum(rows[:,2]>0),np.sum((rows[:,3]>0)&(rows[:,3]<5)),'quarter beat hits',np.sum((rows[::4,3]>0)&(rows[::4,3]<5)))
 # A separately played FX control includes any other effects present in the same window.
 def pingband(x):
  power=abs(np.fft.rfft(x*np.hanning(len(x))))**2
  h=np.fft.rfftfreq(len(x),1/SR)
  return 10*np.log10(max(1e-10,power[(h>980)&(h<2400)].sum()))
 band=[pingband(window(control,t,5))-pingband(window(dark,t,5)) for t in wax]
 print('980-2400 Hz effects minus music dB min/median/max',np.round([min(band),np.median(band),max(band)],2),'negative',sum(k<0 for k in band))
 print('pickup pulse priorities on first frame',Counter(int(state[t,0]) for t in wax))
 ok=np.array([state[t,0]==3 for t in wax])
 print('blocked pickup frames',[t for t in wax if state[t,0]!=3])
 for label,vals in [('wide',gaps),('980-2400 Hz',band)]:
  v=np.array(vals)[ok]
  print('accepted',label,len(v),'min/median/max difference dB',np.round([min(v),np.median(v),max(v)],2),'negative',sum(v<0))
