"""Engine stress sample. Use a frozen copy, no paths back to the project."""
import os
os.environ['ROM']='build/wick-knight'
from klib import *
from collections import Counter
from test import ids
from pathlib import Path
import hashlib
def run(mode):
    g=G(boot=150,rom=io.BytesIO(Path(ROOT+'.gbc').read_bytes()))
    g.goto(1,60,80)
    g.clear()
    g.w('inv',0); g.w('masks',4); g.w('glow',9)
    g.step(2)
    p=g.p
    print(mode)
    if mode=='skip-burst':
        bank=BANK['body_loop']
        offset=(bank-1)*16384
        addr=Path(ROOT+'.gbc').read_bytes().index(b'\xfe\x05\xc2'+SYM['body_hits'].to_bytes(2,'little'),offset+SYM['body_loop'])-offset
        def skip(_):
            if p.register_file.A==6:p.register_file.A=5
        p.hook_register(bank,addr,skip,None)
    calls=[]; starts=[]; steps=[]
    def listen(k):
        r=p.register_file
        if k.startswith('play_'):
            name=voices.get((r.D<<8)|r.E)
            if name:starts.append((t,name))
            steps.append(t)
        else:
            key=ids[r.A] if k=='sfx_world' else k[4:]
            calls.append((t,key,r.A,r.B,g.r('kills')))
    voices={SYM[k]:k for k in SYM if k.startswith(('pulse_','noise_'))}
    for k in SYM:
        if k in ['play_pulse','play_noise'] or (k.startswith('sfx_') and k not in ['sfx_tick','sfx_index'] and not BANK[k]):
            p.hook_register(BANK[k],SYM[k],listen,k)
    for t in range(1195):
        if t%120==0:
            g.clear()
            g.w('px',60);g.w('py',80);g.w('face',0);g.w('dir',0);g.w('masks',4)
            mobs=[(CRAWLER,82,80,2),(CRAWLER,86,80,4),(FLY,116,72,2),(CRAWLER,137,80,4)]
            if mode=='range':mobs=[(CRAWLER,82,80,4),(FLY,119,54,2),(CRAWLER,152,80,8),(FLY,186,42,6)]
            for i,(mob,x,y,hp) in enumerate(mobs):
                g.put(i,mob,x,y,hp,1,rest=0 if i>1 else 60)
        a=t%120
        g.hold(*(['b'] if a in [3,4,5,25,26,27] or 46<=a<109 else []))
        g.step()
    p.stop(save=False)
    def report(data):
        frames=Counter(t for t,*_ in data)
        print(len(data),len(frames),max(sum(frames[i] for i in range(t,t+60)) for t in range(1136)),max(frames.values()),Counter(k for _,k,*_ in data))
    report(calls);report(starts)
    print('first kills',[r for r in calls if r[1]=='kill'][:10])
    print('steps',len(steps))
    for file,records in [('requests',calls),('voices',starts)]:
        Path(mode+'-'+file+'.tsv').write_text('\n'.join('\t'.join(map(str,row)) for row in records)+'\n')
    print('ROM sha256',hashlib.sha256(Path(ROOT+'.gbc').read_bytes()).hexdigest())
if __name__=='__main__':
    for mode in ('live','skip-burst','range'):run(mode)
