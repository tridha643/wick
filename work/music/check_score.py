"""Run in the restored current/ cartridge. T-cycles include CALL and bank restore."""
from pathlib import Path
from songs import songs, chordid
from verify import boot, s, rom, cmd
from listen import blackout

sizes = [s[b]-s[a] for a,b in [('music_start','fx_begin'),('mu_score','score_end'),
                               ('data_begin','world_data_end')]]
assert max(sizes) <= 16384
print('fixed music, banked music, banked SFX, audio WRAM:', *sizes, s['flare_wait']+1-s['mu_song'])
peaks = [0,0,0]
def watch(p):
    times = {}
    def mark(name):
        m = p.memory
        if name.startswith('mu_'):
            assert not m[s['pulse' if name=='mu_comp_on' else 'noise']]
            assert max(m[s['pulse']],m[s['noise']]) < 8 and not m[s['quiet_wait']]
            return
        times[name] = p._cycles()
        if name=='done':
            assert m[0x4000]==0xda
            # Exclude LD C,1 and the NOPs used to pad the event slot.
            music = times['before_fx']-times['tick']-8
            both = times['timing']-times['tick']-8
            total = both+times['done']-times['timing']-4*(33-event_size)
            for i,cycles in enumerate((music,both,total)):
                assert 0 < cycles < 140448
                peaks[i] = max(peaks[i],cycles)
    for name in ['tick','before_fx','timing','done','mu_comp_on','mu_drum_on']:
        p.hook_register(3 if name.startswith('mu_') else 0,s[name],mark,name)

def quiet(p):
    for t in range(32):
        p.tick(1,False,True)
        assert not p.memory[s['mu_wait']] and not p.memory[s['mu_step']]
        if t>=1: assert not p.sound.ndarray.any(),t

def score(i,lit,lamps):
    speed,_,_,name,hook,bars,loop = songs[i]
    p = boot(i,lit,lamps,watch)
    m = p.memory
    def v(k): return m[s['mu_'+k]]
    h = s['mu_hooks']+v('hook')
    assert v('hook')==i*4 and rom[h:h+4]==bytes(map(int,hook))
    light = lit or lamps==4
    assert v('light')==light and v('lamps')==lamps
    if i in (5,13,14,15,6):
        # Boss rooms start in silence. First tick must sound all three attacks.
        assert (v('bar'),v('step'),v('age'),v('decay'),v('kit'))==(0,0,52,62,1)
        assert (m[0xff21],m[0xff22])==(0x81,0x54)
    if i==18:
        samples=blackout(p,bars)
        assert all(not a.any() for a in samples[2:96])
    else:
        # Include the complete returning bar, including the loop pointer wrap.
        for j,(chord,rows) in enumerate(bars + bars[:int(loop)]):
            for row,(lead,bass,comp,drum) in enumerate(rows):
                wait = (speed&127)+bool(speed&128 and row%2)
                assert (v('bar'),v('chord'),v('speed'))==(row,chordid(chord),wait),(name,j,row)
                assert v('comp')==(comp if i or lamps>=2 else 0)
                assert v('kit')==(drum if drum!=5 and (i or lamps>=3) else 0)
                if lead>1 and (lead<128 or light):
                    a=0x4000+s['mu_pitch']+2*(lead&63)
                    assert (v('low'),v('hi'))==tuple(rom[a:a+2]) and v('age')==52
                elif lead==1: assert not v('level')
                else: assert v('age')!=52
                if bass>1 and (bass<128 or light or lamps): assert v('decay')==62
                elif bass==1: assert not v('decay')
                else: assert v('decay')!=62
                for t in range(wait):
                    assert v('wait')==wait-t and v('step')==(-t)%wait
                    p.tick(1,False,True)
        if loop:
            assert v('bar')==0 and v('chord')==chordid(bars[1][0])
            cmd(p,'music_stop')
            cmd(p)  # clear the harness command
        assert not v('wait')
    quiet(p)
    p.stop(save=False)
    print(i,name,lit,lamps,len(bars),'loop + stop' if loop else 'one-shot',flush=True)

def call(label,a=0,b=0):
    return bytes([6,b,62,a,205])+s[label].to_bytes(2,'little')

def warnings():
    global event_size
    ids=[row.split('\t') for row in Path('../approved/ids.tsv').read_text().splitlines()[1:31]]
    loops=[i for i,x in enumerate(songs) if x[-1]]
    p=boot(watch=watch)
    m=p.memory
    def step(data=b''):
        global event_size
        event_size=len(data)
        assert event_size<=30
        m[0,s['event']:s['event']+30]=list(data.ljust(30,b'\0'))
        p.tick(1,False,True)
    def ptr(k):return m[s[k]+2]+256*m[s[k]+3]
    for n in range(900):
        if n%70==0:
            step(call('music_start',loops[n//70]))
            m[s['mu_heat']]=3
        a,b=divmod(n,30)
        step(call('sfx_world',a)+call('sfx_world',b)+call('sfx_finisher'))
        assert ptr('pulse')==s['pulse_'+ids[a][1]]+5
        assert ptr('noise')==s['noise_trill_'+ids[b][1]]+3
        for t in range(25):
            if t: step(call('sfx_kill',t%16,5)+call('sfx_crit')+call('sfx_attack',t%16))
            assert (m[s['pulse']]==8)==(t<int(ids[a][4]))
            assert (m[s['noise']]==8)==(t<int(ids[b][4]))
            assert m[0xff25]==255
    step(call('sfx_world',29)+call('music_blackout'))
    for t in range(24):
        if t:step()
        assert (m[s['pulse']]==8)==(t<23)
    p.stop(save=False)
    print('900 ordered warning pairs under finisher/kill/crit/attack plus 23-frame blackout OK')

event_size=0
for i in range(len(songs)):
    for lamps in range(5 if i==0 else 1):
        score(i,False,lamps)
    if i in range(1,5):score(i,True,0)
print('peak T music / both ticks', *peaks[:2],flush=True)
warnings()
print('incl stress, peak T music / both ticks / ticks + events', *peaks)

# Two identical runs with different output routing. Isolate the actual first
# warning voice and compare to everything else over the same script window.
import numpy as np
def window(song,warning,route,frames):
    p=boot(song,lit=song<=4)
    m=p.memory
    m[s['mu_heat']]=3
    p.tick(100,False,True)
    m[0xff25]=route
    cmd(p,'sfx_world',warning)
    samples=[]
    for t in range(frames):
        assert m[s['pulse']]==8 and m[0xff25]==route
        cmd(p)
        samples.append(p.sound.ndarray[:,0].copy())
    p.stop(save=False)
    a=np.concatenate(samples).astype(float)
    dc=0
    for j,x in enumerate(a):
        dc+=.0025*(x-dc)
        a[j]=x-dc
    return a.std()

areas=[1,1,1,1,3,2,4,2,3,4,12,12,2]+[5]*3+[13]*3+[14]*3+[15]*3+[6]*5
diff=[]
for i,song in enumerate(areas):
    frames=int(Path('../approved/ids.tsv').read_text().splitlines()[1+i].split('\t')[4])
    warn,music=[window(song,i,route,frames) for route in (0x11,0xee)]
    diff.append(20*np.log10(warn/music))
print('warning minus music dB RMS by ID',np.round(diff,2))
print('min / median / max',np.round([min(diff),np.median(diff),max(diff)],2))
