"""Rootwell A/B. Only private cart images are used. All audio comes from PyBoy."""
from pathlib import Path
import io, csv, wave, hashlib
from collections import Counter,defaultdict
import numpy as np
from pyboy import PyBoy

BASE=Path('test.gbc').read_bytes()
s={l.split()[1]:int(l[3:7],16) for l in Path('test.sym').read_text().splitlines()}
B=0x8000
FPS=4194304/70224
def w(n):return int(n).to_bytes(2,'little')
def rd(a,i):return int.from_bytes(a[i:i+2],'little')
def pitch(hz):return 0x8000|(2048-round(131072/hz))
def freq(v):return 131072/(2048-(v&2047))
def write(file,rows):
    with open(file,'w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
def read(file):
    return {int(v['frame']):v['input'].split() for v in csv.DictReader(open(file),delimiter='\t')}
chords=[14,7,14,21,5,0,7,21,14,7,14,21,7,21,14,14,10,5,0,7,10,0,14,9,14,7,14,21,14,7,10,9]
def chord(t):return chords[(t//96)%32]
def harmony(c):return [(c+i)%12 for i in [0,3 if c>=12 else 4,7]]
def mid(v):return round(69+12*np.log2(freq(v)/440))
def clock():
    # Read song 1 from the fixed copy once. Recheck the clock at every actual write.
    p=PyBoy(io.BytesIO(BASE),window='null',cgb=True,sound_emulated=True)
    p.set_emulation_speed(0)
    for _ in range(180):
        p.tick(1,False,True)
        if p.memory[s['mu_wait']] and p.memory[s['mu_bar']]==0 and p.memory[s['mu_rows']]==15:break
    else:raise RuntimeError('missing first row')
    table=[]
    for t in range(1240):
        if t:p.tick(1,False,True)
        table.append(t+p.memory[s['mu_step']])
    p.stop(save=False)
    return table
grid=clock()
def six(t):return grid[t]
def heat(t):return 3 if 629<=t<699 else 2 if 279<=t<629 or t>=1004 else 1
source=BASE
hook=list(source[s['mu_hooks']+4:s['mu_hooks']+8])
assert hook==[0,0,1,2]
def chord_pitch(c,d):return rd(source,s['mu_pings']+8*c+2*d)
for c in range(24):
    tones=[chord_pitch(c,j) for j in range(4)]
    assert tones==sorted(set(tones)) and all(mid(x)%12 in harmony(c) for x in tones)
# The four routine noise colours are sampled directly from Rootwell's ROM table.
kit=[source[B+s['mu_instruments']+i*2+1] for i in range(1,6)]
K,S,H,G,W=kit
assert kit==[0x54,0x25,0x12,0x35,0x12]
# duration, NR42, NR43. All strike scripts stay on the kit. No pulse on contact.
drums={
 'swing':[(1,0x21,G),(1,0x31,S),(1,0x41,H),(2,0x21,H)],
 'hit':[(1,0x81,S),(2,0x71,K),(2,0x31,G)],
 'tough-hit':[(1,0x91,S),(1,0x61,G),(3,0x91,K),(2,0x41,K)],
 'kill':[(1,0x91,S),(2,0x91,K),(1,0x51,G),(2,0x31,H)],
 'shoot':[(1,0x81,H),(1,0x71,S),(2,0x51,G),(1,8,H),(1,0x31,H)],
 'jump':[(1,0x51,K),(1,8,K),(1,0x21,G),(2,0x41,S),(2,0x31,H)],
 'land':[(1,0x51,K),(2,0x31,G)],
 'roll':[(2,0x31,S),(2,0x21,G),(1,0x31,H),(2,0x21,S)],
 'empty':[(1,0x51,0x2B),(1,8,H),(1,0x41,0x3B),(2,0x31,K)],
 'refused':[(2,0x41,K),(2,8,K),(3,0x41,K)],
 'hurt':[(2,0x91,0x1F),(3,0x81,0x2D),(5,0x61,0x2F)],
 'spend':[(2,0x61,K),(1,0x51,0x1B),(1,0x31,0x2D),(2,0x31,S),(1,0x51,0x1C),(2,0x31,0x2B),(1,8,G),(1,0x51,0x1D),(2,0x31,0x2C),(3,0x51,K)]
}
# duration, duty, NR12, frequency or degree. All rewards make exactly one pitch write.
pulses={
 'warning':[(1,0,0xD1,683),(1,0,0xE1,607),(1,0,0xD1,683),(2,0,8,607),(1,0,0xE1,683),(1,0,0xD1,607),(2,0,0xB1,683)],
 'hurt':[(1,2,0xB1,494),(2,2,0xA1,340),(3,2,0xA1,188),(5,2,0x71,104)],
}
# The ordinal within a chord is limited to four. Rise by degree, then by envelope.
for i in range(9):
    pulses['kill-'+str(i+1)]=[(4+i%3,1 if i%3!=1 else 2,0x51+16*(i//4),min(3,(i+1)//3))]
pulses['wax']=[(5,1,0x52,2)]
for i in range(4):pulses['hook'+str(i)]=[(3 if i<2 else 5,1,0x51 if i!=3 else 0x61,hook[i])]
# Resolve each voice just once. Higher ranks can displace a queued reply.
def arrange(events):
    noise={};priority={};pulse={};why={};ducks=set();wax=-99
    def propose(t,k,r,origin):
        if r>priority.get(t,-1):pulse[t]=k;priority[t]=r;why[t]=origin
    for t,items in sorted(events.items()):
        kills=[k for k in items if k.startswith('kill-')]
        if 'hurt' in items:
            propose(t,'hurt',12,t);ducks.add(t)
        elif 'warning' in items:
            propose(t,'warning',11,t)
        if kills:
            kill=max(kills)
            big='style' in items and kill in ['kill-4','kill-9']
            if big or 'finisher' in items:
                for j in range(4):propose(six(t)+j*6,'hook'+str(j),9,t)
                ducks.add(six(t))
            else:propose(six(t),kill,8,t)
        elif 'combo' in items:
            for j in range(4):propose(six(t)+j*6,'hook'+str(j),9,t)
            ducks.add(six(t))
        if 'wax' in items and t-wax>=10:
            propose(six(t),'wax',3,t);wax=t
        possible=set(items)&drums.keys()
        if kills:possible.add('kill')
        if 'crit' in items and 'hit' in items:possible.add('tough-hit')
        for k in ['hurt','kill','tough-hit','hit','shoot','empty','spend','refused','swing','jump','land','roll']:
            if k in possible:
                if k in ('roll','land','jump') and any(noise.get(t-d) in ('hit','tough-hit','kill','shoot','swing') for d in (1,2)):break
                noise[t]=k;break
    lock=0
    for t in sorted(list(pulse)):
        if pulse[t] in ('warning','hurt'):lock=t+(9 if pulse[t]=='warning' else 11)
        elif t<lock:del pulse[t]
    return noise,pulse,why,ducks
def oldcmd(k):
    d={'swing':('attack',0),'hit':('hit',0),'tough-hit':('world',30),'shoot':('attack',3),'empty':('world',62),'refused':('world',66),'hurt':('world',59),'warning':('world',3),'jump':('world',54),'land':('world',55),'roll':('roll',0),'wax':('world',50),'combo':('reward',1),'spend':('spend',1),'style':('style',0),'up':('chain_up',0),'lost':('chain_lost',0),'crit':('crit',0)}
    kill=k.startswith('kill-')
    typ,x=('kill',0) if kill else d[k]
    return bytes([6,int(k[-1])-1 if kill else 0,62,x,205])+w(s['sfx_'+typ])
def bank(new,dry,source=source,drums=drums,pulses=pulses):
    data=bytearray(source);commands={};starts={}
    if dry:
        data[s['mu_borrow']+B]=0xc9
        data[data.index(b'\x3e\xff\xe0\x25',0x150)+1]=0x99
    if not new:return bytes(data),commands,starts
    end=s['world_data_end']
    def add(b):
        nonlocal end
        pos=end;end+=len(b);assert end<=0x8000 and not any(data[B+pos:B+end])
        data[B+pos:B+end]=b
        return pos
    # In the new bank every non-literal pulse is a four-way chord degree.
    # Replace only the original fx_pitch dispatch. The original sequencer writes the APU.
    body=add(b'\xe5\xd5\x78\xcd'+w(s['music_ping'])+b'\xd1\xe1\x79\xc9')
    a=B+s['fx_pitch'];data[a:a+3]=b'\xc3'+w(body)
    for voice,lib in [('noise',drums),('pulse',pulses)]:
        for k,rows in lib.items():
            if voice=='noise':buf=b''.join(bytes(r) for r in rows)
            else:buf=b''.join(bytes([d,u<<6,e])+w(f if f<=3 else pitch(f)) for d,u,e,f in rows)
            addr=add(buf+b'\0');starts[addr]=(voice,k)
            rank=9 if k=='hurt' else 8 if k=='warning' else 6
            entry=add(b'\x11'+w(addr)+bytes([0x3e,rank,0xc3])+w(s['start_'+voice]))
            commands[voice,k]=b'\x21'+w(entry)+b'\xcd'+w(s['fx_call'])
    return bytes(data),commands,starts
def render(events,new=True,dry=False,control=False,n=1196,proof=None):
    data,commands,pointers=bank(new,dry)
    if not new:pointers={s[k]:(k[:5],k[6:]) for k in s if k.startswith(('pulse_','noise_'))}
    noise,pulse,origin,ducks=arrange(events)
    p=PyBoy(io.BytesIO(data),window='null',cgb=True,sound_emulated=True)
    p.set_emulation_speed(0)
    m=p.memory
    def value(k):return m[s['mu_'+k]]
    starts=defaultdict(list); pitches=defaultdict(list);booted=[]
    def mark(kind):
        r=p.register_file
        if kind=='done':booted.append(1)
        elif kind=='pitch':
            if m[0xff12]>>4:pitches[t].append(r.A+256*r.C)
        else:
            addr=r.D*256+r.E
            if addr in pointers:starts[t].append(pointers[addr])
    t=0
    p.hook_register(0,s['done'],mark,'done')
    for k in ('noise','pulse'):p.hook_register(3,s['play_'+k],mark,k)
    pos=data.index(b'\xe0\x13\x79\xe0\x14',s['play_pulse']+B)-B
    p.hook_register(3,pos,mark,'pitch')
    for _ in range(180):
        p.tick(1,False,True)
        if booted:break
    frames=[];state=[];on=[];rows=[['frame','input','chord','step','bar','heat','noise_start','pulse_start','pitch_Hz','rank','delay','duck','ch1','ch4']]
    waits=[];reward=[];level=1
    for t in range(n):
        if t:
            m[s['mu_heat']]=heat(t)
            cmd=b''
            if new and t in ducks:cmd+=b'\xcd'+w(s['music_duck'])
            if not control:
                if new:
                    if t in pulse:cmd+=commands['pulse',pulse[t]]
                    if t in noise:cmd+=commands['noise',noise[t]]
                else:cmd=b''.join(oldcmd(k) for k in events.get(t,[]))
            assert len(cmd)<=30
            p.memory[0,s['event']:s['event']+30]=list(cmd.ljust(30,b'\0'))
            p.tick(1,False,True)
        if t%96==0:level=heat(t)
        assert len(booted)==t+1 and value('song')==1 and m[0x4000]==0xda
        c=value('chord')
        assert (c,value('step'),value('bar'),value('heat_now'))==(chord(t),(-t)%6,t//6%16,level),(t,c,chord(t),value('heat_now'),level)
        assert m[0xff25]==(0x99 if dry else 255)
        gid=s['mu_hooks']+value('hook')
        assert list(data[gid:gid+4])==hook
        frames.append(p.sound.ndarray[:,0].copy())
        state.append((bytes(m[0xff16:0xff1f]),tuple(value(i) for i in ('low','hi','age','decay','duty','duck','chord','step','bar','heat_now','kit','comp'))))
        voices=starts.get(t,[])
        hz=pitches.get(t,[])
        rank=delay=''
        if new and not control:
            for typ,items in [('pulse',pulse),('noise',noise)]:
                if t in items:assert (typ,items[t]) in voices,(t,voices,items[t])
            if t in pulse and pulse[t] not in ('warning','hurt'):
                key=pulse[t];rank=pulses[key][0][-1]
                assert value('step')==0 and hz==[chord_pitch(c,rank)],(t,key,hz,c,rank)
                delay=t-origin[t]
                if key.startswith('hook'):
                    idx=int(key[-1]);assert rank==data[gid+idx];delay-=idx*6
                assert 0<=delay<=5
                waits.append(delay);reward.append((t,key,round(freq(hz[0])),delay))
            for k in events.get(t,[]):
                if k in ('hit','tough-hit') or k.startswith('kill-'):
                    assert any(v=='noise' and z in ('hit','tough-hit','kill') for v,z in voices),(t,k)
                if k=='warning':assert ('pulse','warning') in voices
            if not any(a<=t<a+9 for a,k in pulse.items() if k=='warning') and not any(a<=t<a+11 for a,k in pulse.items() if k=='hurt'):
                if hz:assert rank!='',(t,hz)
        use=[int(m[s[v]]!=0 and m[reg]>>4!=0) for v,reg in [('pulse',0xff12),('noise',0xff21)]]
        on.append(use)
        rows.append([t,','.join(events.get(t,[])),c,value('step'),value('bar'),level,*[','.join(z for v,z in voices if v==typ) for typ in ('noise','pulse')],','.join(str(round(freq(x),1)) for x in hz),rank,delay,value('duck'),*use])
    p.stop(save=False)
    if proof:
        write(proof+'-trace.tsv',rows)
        cnt=Counter(k for v in starts.values() for _,k in v)
        busy=np.array(on[:1195])
        print(proof,'frames with starts',len(starts),'voice starts',sum(cnt.values()),'pulse/noise',busy.sum(0),'both',busy.prod(1).sum(),'any',busy.any(1).sum(),'nonzero pulse writes',sum(map(len,pitches.values())),cnt)
        if new:
            print('chord proof',len(reward),'delay',Counter(waits),'pitches',min(x[2] for x in reward),max(x[2] for x in reward),'duck',sorted(ducks))
            print('impacts',sum(k in ('hit','tough-hit','kill') for k in noise.values()),'shot requests',sum('shoot' in v for v in events.values()),'shot voices',cnt['shoot'])
    return np.concatenate(frames).astype(float),state,rows
def pcm(a,size):
    y=a[:size].copy()
    assert len(y)==size
    dc=0
    for i,x in enumerate(y):
        dc+=.0025*(x-dc);y[i]=(x-dc)*730/32768
    assert abs(y).max()<1
    return y
def db(y):return 10*np.log10(max(1e-14,np.mean(y*y)))
def k_weight(y):
    # BS.1770 48 kHz K filters. Padded FFT evaluates both causal responses.
    n=1<<(len(y)+48000).bit_length()
    z=np.exp((-2j*np.pi/n)*np.arange(n//2+1))
    h=(1.53512485958697-2.69169618940638*z+1.19839281085285*z*z)/(1-1.69065929318241*z+.73248077421585*z*z)
    h*=(1-2*z+z*z)/(1-1.99004745483398*z+.99007225036621*z*z)
    return np.fft.irfft(np.fft.rfft(y,n)*h,n)[:len(y)]
def loudness(y):
    x=k_weight(y)
    block=np.convolve(np.mean(x.reshape(-1,4800)**2,axis=1),np.ones(4)/4,'valid')
    block=block[block>10**((-70+.691)/10)]
    return -.691+10*np.log10(np.mean(block[block>=np.mean(block)/10]))
def save(file,y):
    z=np.rint(y*32768)
    assert abs(z).max()<32767 and abs(z).max()>0
    with wave.open(file,'wb') as f:
        f.setparams((1,2,48000,0,'NONE','NONE'));f.writeframes(z.astype('<i2').tobytes())
    return z/32768
keys='swing hit tough-hit kill-1 hurt warning jump land roll shoot empty wax spend combo'.split()
def main():
    events=read('events.tsv')
    assert sum(map(len,events.values()))==197
    print('Base',hashlib.sha256(BASE).hexdigest(),'Hook',hook,'Noise',kit)
    meta=[['sound','pass','frames_from_input','RMS_800ms','peak','pulse_Hz']]
    for new,v in [(False,'old'),(True,'new')]:
        Path(v).mkdir(exist_ok=True)
        raw,state,trace=render(events,new,proof=v)
        ref=render(events,new,control=True)[1]
        assert ref==state
        dry,ds,dt=render(events,new,True)
        assert ds==state and dt==trace
        print(v,'lead/bass/clock control identical',len(state),'frames, wet and dry traces match')
        mixed=pcm(raw,960000);single=pcm(dry,960000)
        measured=loudness(mixed)
        matched=save('rootwell-'+v+'.wav',mixed*10**((-23-measured)/20))
        assert abs(loudness(matched)+23)<.01
        save('gain-'+v+'.wav',mixed);save('fight-'+v+'.wav',single)
        for label,a in [('same gain',mixed),('matched',matched),('dry',single)]:
            print(v,label,'LUFS/RMS/peak',np.round([loudness(a),db(a),20*np.log10(abs(a).max())],3))
        clips={}
        for k in keys+['kill-'+str(i) for i in range(2,10)]+['refused']:
            # Start on the first sixteenth after the downbeat. Keep a common 100 ms pre-roll.
            a,_,r=render({6:[k]},new,True,n=52)
            y=save(f'{v}/{k}.wav',pcm(a,38400))
            clips[k]=y
            end=max(row[0] for row in r[1:] if any(row[-2:]))
            meta.append([k,v,end-5,round(db(y),2),round(20*np.log10(abs(y).max()),2),' '.join(row[8] for row in r[1:] if row[8])])
        save(v+'-reel.wav',np.concatenate([clips[k][:30000] for k in keys]))
    write('solos.tsv',meta)
    print('OK')
if __name__=='__main__':main()
