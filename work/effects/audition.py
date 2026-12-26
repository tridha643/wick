"""Run beside combined/arrange.py in a disposable build of the current music cart."""
import hashlib
import io
from itertools import combinations
from pathlib import Path
from collections import Counter
import numpy as np
from pyboy import PyBoy
import arrange as old

from arrange import (s, B, bank, chord_pitch, db, freq, k_weight, loudness,
                     pcm, read, save, w, K, S, H, G)

# Channel 4. Keep the strike palette identical to mu_instruments.
# Each segment holds (frames, NR42, NR43). 08 leaves the DAC on in a gap.
drums = {
    'swing': [(1,0x41,G),(1,0x61,S),(2,0x61,H),(1,0x51,S),(2,0x41,G),(2,0x21,K)],
    'hit': [(1,0x71,S),(2,0x81,K),(1,0x51,G),(1,0x41,K)],
    'tough-hit': old.drums['tough-hit'],
    'kill': [(1,0xA1,S),(2,0x91,K),(1,0x51,G),(1,0x51,H),(3,0x31,S)],
    'shoot': [(1,0x81,H),(1,0x61,S),(1,0x31,H),(3,0x08,H),(1,0x51,S),(1,0x31,H)],
    'jump': [(1,0x61,K),(1,0x51,0x4F),(1,0x61,0x4E),(1,0x61,0x4D),
             (1,0x61,0x4C),(1,0x61,0x3F),(1,0x51,0x3E),(2,0x51,0x3D),(2,0x41,0x3C)],
    'land': [(2,0x91,K),(1,0x71,G),(1,0x41,S)],
    'roll': [(2,0x51,S),(2,0x31,G),(1,0x61,H),(2,0x41,S)],
    'empty': [(1,0x61,0x2B),(2,0x08,H),(1,0x61,0x3B),(1,0x51,K)],
    'refused': [(1,0x71,G),(4,0x81,0x5B),(3,0x08,K),(1,0x71,G),(5,0x81,0x5C)],
    'hurt': old.drums['hurt'],
    'spend': [(2,0x61,G),(1,0x41,0x19),(1,0x08,H),(1,0x41,0x1B),(1,0x31,H),
              (1,0x08,H),(1,0x41,0x1A),(2,0x31,0x1B),(1,0x31,0x19),(2,0x61,K),
              (1,0x41,0x1B),(3,0x08,H),(1,0x31,0x19),(3,0x21,0x1B),(2,0x08,H),(2,0x51,K)],
}

# Channel 1. Only damage and the alarm use literal frequencies.
# A broken, falling klaxon. Duty and period change together at frame rate.
pulses = {
    'warning': [(1,2,0xD1,289),(1,0,0xE1,251),(1,2,0xD1,265),(1,1,0xE1,221),
                (2,2,8,221),(1,2,0xD1,239),(1,0,0xE1,205),(1,2,0xD1,218),
                (1,1,0xE1,187),(2,2,0xC1,174)],
    'hurt': old.pulses['hurt'],
}
# Every column rises or stays level. Move the higher note earlier until it
# takes over. Leave the third sixteenth ringing just up to the next payment.
ladder = ['001','011','111','112','122','222','223','233','333']
for j,(length,duty,env) in enumerate([(3,2,0x72),(2,1,0x61),(5,2,0x61)]):
    for degree in range(4):
        pulses[f'ring{j}.{degree}'] = [(length,duty,env,degree)]
for j,(length,duty,env,degree) in enumerate([(2,0,0x71,1),(5,1,0x71,3)]):
    pulses[f'wax{j}'] = [(length,duty,env,degree)]
for j,(length,degree) in enumerate([(3,3),(2,2),(3,3),(4,1)]):
    pulses[f'coin{j}'] = [(length,0,0x71,degree)]


def resolve(events, grid):
    noise, pulse, origin, ducks = {}, {}, {}, set()
    priority = {}
    wax = -99
    for t, items in sorted(events.items()):
        kill = max((k for k in items if k.startswith('kill-')), default=None)
        possible = set(items) & drums.keys()
        if kill:
            possible.add('kill')
        if 'crit' in items and 'hit' in items:
            possible.add('tough-hit')
        for k in ('hurt','kill','tough-hit','hit','shoot','empty','spend','refused','swing','jump','land','roll'):
            if k in possible:
                if k in ('roll','land','jump') and any(noise.get(t-d) in ('hit','tough-hit','kill','shoot','swing') for d in (1,2)):
                    break
                noise[t] = k
                break

        if 'hurt' in items or 'warning' in items:
            pulse[t] = 'hurt' if 'hurt' in items else 'warning'
            priority[t] = 12
        if ('style' in items and kill in ('kill-4','kill-9')) or ('combo' in items and not kill):
            rank, phrase = 9, ['hook'+str(i) for i in range(4)]
        elif kill:
            rank, phrase = 8, [f'ring{i}.{d}' for i,d in enumerate(ladder[int(kill[-1])-1])]
        elif 'spend' in items:
            rank, phrase = 6, ['coin'+str(i) for i in range(4)]
        elif 'wax' in items and t-wax >= 10:
            rank, phrase = 3, ['wax0','wax1']
            wax = t
        else:
            continue
        tick = grid[t]
        for i,key in enumerate(phrase):
            if rank <= priority.get(tick,0):
                break
            pulse[tick], priority[tick], origin[tick] = key, rank, (t,i)
            tick = grid[tick+1]

    lock = 0
    for t,k in sorted(pulse.items()):
        if k in ('warning','hurt'):
            lock = t+sum(row[0] for row in pulses[k])
        elif t < lock:
            del pulse[t]
            continue
        if k in ('hurt','hook0'):
            ducks.add(t)
    return noise, pulse, origin, ducks


def setup(song):
    source = bytearray(old.BASE)
    source[s['select_song']+1] = song
    start = s['mu_hooks'] + 4*song
    hook = source[start:start+4]
    lib = dict(pulses)
    for i,degree in enumerate(hook):
        length,duty,env,_ = old.pulses[f'hook{i}'][0]
        lib[f'hook{i}'] = [(length,duty,env+(0x20 if i == 3 else 0x10),degree)]
    p = PyBoy(io.BytesIO(source), window='null', cgb=True, sound_emulated=True)
    p.set_emulation_speed(0)
    for _ in range(180):
        p.tick(1,False,True)
        if p.memory[s['mu_wait']]:
            break
    grid = []
    for t in range(1240):
        if t:
            p.tick(1,False,True)
        grid.append(t+p.memory[s['mu_step']])
    p.stop(save=False)
    return source, lib, grid


def render(config, events, dry=False, control=False, solo=False):
    source, lib, grid = config
    song = source[s['select_song']+1]
    data, commands, pointers = bank(True,dry,source,drums,lib)
    noise, pulse, origin, ducks = resolve(events,grid)
    p = PyBoy(io.BytesIO(data), window='null', cgb=True, sound_emulated=True)
    p.set_emulation_speed(0)
    m = p.memory
    def value(k):
        return m[s['mu_'+k]]
    frames, state, rewards, costs = [], [], [], []
    end = 0
    starts, pitches, times = [], [], {}
    def mark(label):
        r = p.register_file
        if label == 'pitch':
            if m[0xff12] >> 4:
                pitches.append(r.A+256*r.C)
        elif label in ('pulse','noise'):
            addr = r.D*256+r.E
            if addr in pointers:
                starts.append(pointers[addr])
        else:
            times[label] = p._cycles()
    for label in ('tick','before_fx','timing','done'):
        p.hook_register(0,s[label],mark,label)
    for label in ('noise','pulse'):
        p.hook_register(3,s['play_'+label],mark,label)
    pos = data.index(b'\xe0\x13\x79\xe0\x14',s['play_pulse']+B)-B
    p.hook_register(3,pos,mark,'pitch')
    for _ in range(180):
        p.tick(1,False,True)
        if 'done' in times:
            break
    level = 1
    for t in range(52 if solo else 1196):
        cmd = b''
        if t:
            starts.clear()
            pitches.clear()
            times.clear()
            m[s['mu_heat']] = old.heat(t)
            if t in ducks:
                cmd += b'\xcd'+w(s['music_duck'])
            if not control:
                for channel,score in [('pulse',pulse),('noise',noise)]:
                    if t in score:
                        cmd += commands[channel,score[t]]
            m[0,s['event']:s['event']+32] = list(cmd.ljust(32,b'\0'))
            p.tick(1,False,True)
        music = times['before_fx'] - times['tick'] - 8
        fx = times['timing'] - times['before_fx']
        calls = times['done'] - times['timing'] - 4*(33-len(cmd))
        costs.append((music,fx,calls,fx+calls,music+fx+calls))
        assert 0 < music+fx+calls < 140448 and m[0x4000] == 0xda
        assert value('song') == song and value('hook') == 4*song
        assert value('step') == grid[t]-t and m[0xff25] == (0x99 if dry else 255)
        if value('bar') == value('step') == 0:
            level = old.heat(t)
        assert value('heat_now') == level
        if song == 1:
            assert value('chord') == old.chord(t)
        frames.append(p.sound.ndarray[:,0].copy())
        if m[s['pulse']] or m[s['noise']]:
            end = t+1
        state.append((bytes(m[0xff16:0xff1f]),tuple(value(k) for k in
                      'low hi age decay duty duck chord step bar heat_now kit comp'.split())))
        if control:
            continue
        assert starts == [(ch,score[t]) for ch,score in [('pulse',pulse),('noise',noise)] if t in score]
        if t in ducks:
            assert value('duck') == 5
        if 'warning' in events.get(t,[]):
            assert pulse[t] == 'warning'
        for event in events.get(t,[]):
            if event.startswith('kill-') or event in ('hit','tough-hit'):
                assert noise[t] in ('hit','tough-hit','kill')
            if event in ('shoot','swing'):
                assert t in noise
        if t in pulse and pulse[t] not in ('warning','hurt'):
            key = pulse[t]
            degree = lib[key][0][-1]
            c = value('chord')
            assert value('step') == 0 and pitches == [chord_pitch(c,degree)],(t,key,pitches)
            first,i = origin[t]
            tick = grid[first]
            assert 0 <= tick-first <= 5
            for _ in range(i):
                tick = grid[tick+1]
            assert tick == t
            if key.startswith('hook'):
                assert degree == data[s['mu_hooks']+value('hook')+i]
            rewards.append((t,key,c,degree,round(freq(pitches[0])),grid[first]-first))
        elif pitches:
            assert any(pulse.get(u) in ('warning','hurt') for u in range(t-11,t+1))
    p.stop(save=False)
    if not control and not dry:
        print('Hook',list(source[s['mu_hooks']+4*song:s['mu_hooks']+4*song+4]),
              'grid intervals',Counter(b-a for a,b in zip(grid,grid[1:]) if a != b))
        print('Noise', Counter(noise.values()),'pulse',Counter(k.split('.')[0] for k in pulse.values()))
        print('Chord notes',len(rewards),'delay range',min(row[-1] for row in rewards),max(row[-1] for row in rewards),
              'ducks',sorted(ducks),'T peaks music/fx/calls/fx+calls/all',np.max(costs,axis=0))
        extra = data[B+s['world_data_end']:B+0x8000].rstrip(b'\0')
        print('Added bank bytes',len(extra))
    return pcm(np.concatenate(frames).astype(float),38400 if solo else 960000), state, rewards, end


def shape(x):
    # Compare temporal envelopes in six bands, preserving duration but removing gain.
    samples = np.zeros(32*800)
    samples[:len(x)] = x
    spectrum = abs(np.fft.rfft(samples.reshape(32,800)*np.hanning(800)))**2
    bands = np.sqrt(np.add.reduceat(spectrum,[0,6,12,22,40,80],axis=1)).ravel()
    return bands/np.linalg.norm(bands)


def main():
    events = read('events.tsv')
    assert sum(map(len,events.values())) == 197
    assert all(r[2] in old.kit for k in ('swing','hit','tough-hit','shoot','kill') for r in drums[k])
    print('Cart',hashlib.sha256(old.BASE).hexdigest())
    print('Fixed FX, bank FX, shared RAM',s['world_end']-s['fx_begin'],
          s['world_data_end']-s['data_begin'],s['flare_wait']+1-s['mu_song'])
    Path('v2').mkdir(exist_ok=True)
    configs = {name:setup(i) for name,i in [('rootwell',1),('mothwood',4)]}
    music = []
    for name,cfg in configs.items():
        print(name)
        mix,state,rewards,_ = render(cfg,events)
        backing,reference,_,_ = render(cfg,events,control=True)
        _,check,proof,_ = render(cfg,events,dry=True)
        assert state == reference == check and proof == rewards
        music.append(k_weight(backing))
        # Measure the actual warning start times against the same song windows.
        # A dry replay of just the tells excludes any simultaneous gunfire.
        tells = {t:['warning'] for t,items in events.items() if 'warning' in items}
        raw = render(cfg,tells,dry=True)[0]
        alarms = k_weight(raw)
        offsets = []
        for t in tells:
            frame = round(t*48000/old.FPS)
            start = frame + np.flatnonzero(abs(raw[frame:frame+1000]) > 0.015)[0]
            window = slice(start,start+round(12*48000/old.FPS))
            offsets.append(db(alarms[window])-db(music[-1][window]))
        print('Warnings against corresponding song windows',np.round(offsets,2))
        out = save(f'v2/{name}.wav',mix*10**((-23-loudness(mix))/20))
        assert abs(loudness(out)+23)<.01
        print('Backing RMS / K, mix LUFS raw / matched / peak',
              np.round([db(backing),db(music[-1]),loudness(mix),loudness(out),20*np.log10(max(abs(out)))],2))
    table = [['clip','frames','pulse Hz','K dBFS','vs Rootwell','vs Mothwood','RMS dBFS','centroid Hz']]
    shapes, rings = {}, []
    for key in old.keys + [f'kill-{i}' for i in range(2,10)] + ['refused']:
        clip,_,notes,end = render(configs['rootwell'],{6:[key]},dry=True,solo=True)
        y = save(f'v2/{key}.wav',clip)
        assert not y[-800:].any()
        # Count internal gaps against the clip. Exclude pre-roll and DC settling.
        start = np.flatnonzero(y)[0]
        span = slice(start,start+round((end-6)*48000/old.FPS))
        x = y[span]
        shapes[key] = shape(x)
        spec = abs(np.fft.rfft(x))**2
        centroid = np.average(np.fft.rfftfreq(len(x),1/48000),weights=spec)
        level = db(k_weight(y)[span])
        tones = [n[4] for n in notes] or [round(freq(old.pitch(f))) for _,_,e,f in pulses.get(key,[]) if e>>4]
        if key.startswith('kill-'):
            rings.append(tones)
        table.append([key,end-6,' '.join(map(str,tones)) or '-',
                      *np.round([level,*[level-db(track) for track in music],db(x)],2),round(centroid)])
        print(*table[-1])
    assert min(min(row[4:6]) for row in table[1:]) >= -3
    assert np.all(np.diff(rings,axis=0) >= 0) and np.all(np.diff(np.mean(rings,axis=1)) > 0)
    nearest = max((round(shapes[a]@shapes[b],3),a,b) for a,b in combinations(shapes,2)
                  if not (a.startswith('kill-') and b.startswith('kill-')))
    print('Closest pair outside the ladder',nearest)
    assert nearest[0] < 0.95
    Path('levels.tsv').write_text(''.join('\t'.join(map(str,row))+'\n' for row in table))
    assert len({p.read_bytes() for p in Path('v2').glob('*.wav')}) == 25


if __name__ == '__main__':
    main()
