from arrange import *
scores={}
for name in ('old','new'):
    r=list(csv.DictReader(open(name+'-trace.tsv'),delimiter='\t'))[:1195]
    on=np.array([bool(x['pulse_start'] or x['noise_start']) for x in r])
    print(name,'peak start frames/60',np.convolve(on,np.ones(60),'valid').max())
    scores[name]=(sum(on),sum(int(x['ch1']) for x in r),sum(int(x['ch4'])*int(x['ch1']) for x in r))
    print(name,'frame 152 to 178',[i for i in range(152,179) if on[i]])
    if name=='new':
        print('changes',[(i,x['heat']) for i,x in enumerate(r) if i==0 or x['heat']!=r[i-1]['heat']])
        rewards=[x for x in r if x['rank']!='']
        assert all(int(x['step'])==0 and abs(freq(chord_pitch(int(x['chord']),int(x['rank'])))-float(x['pitch_Hz']))<=0.051 for x in rewards)
        assert all(int(x['duck'])==5 for x in r if x['pulse_start'] in ('hook0','hurt'))
        print('every pitch in live chord',len(rewards),'delay range, mean',min(int(x['delay']) for x in rewards),max(int(x['delay']) for x in rewards),round(np.mean([int(x['delay']) for x in rewards]),2))
        print('first pings',sum(x['pulse_start'] in ('wax','hook0') or x['pulse_start'].startswith('kill-') for x in rewards))
        assert all(x['pulse_start']=='warning' for x in r if 'warning' in x['input'])
        assert all(x['noise_start'] in ('hit','tough-hit','kill') for x in r if 'hit' in x['input'] or 'kill-' in x['input'])
        assert all(x['noise_start'] for x in r if 'shoot' in x['input'] or 'swing' in x['input'])
        assert all(all(row[2] in kit for row in drums[k]) for k in ('swing','hit','tough-hit','kill','shoot'))
files=sorted(Path('.').glob('*.wav'))+sorted(Path('old').glob('*.wav'))+sorted(Path('new').glob('*.wav'))
assert len(files)==54,len(files)
for f in files:
    with wave.open(str(f),'rb') as a:
        assert (a.getnchannels(),a.getsampwidth(),a.getframerate())==(1,2,48000)
        y=np.frombuffer(a.readframes(a.getnframes()),'<i2').astype(float)/32768
        assert 0<np.max(abs(y))<1
        assert len(y)==(38400 if f.parent!=Path('.') else 420000 if 'reel' in f.name else 960000)
        if 'rootwell-' in f.name:assert abs(loudness(y)+23)<.01
        if f.parent!=Path('.'):assert not y[-800:].any()
assert len(set(hashlib.sha256(f.read_bytes()).digest() for f in Path('new').glob('*.wav')))==23
Path('checksums.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in files))
print('verified 54 files',scores)
