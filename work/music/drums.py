"""Separate pulse 2 and noise via NR51 for one loop, then measure at album gain."""
import numpy as np
from songs import songs
from verify import boot, s

def measure(i, lamps):
    speed, _, _, name, _, bars, _ = songs[i]
    frames = len(bars)*8*(2*(speed&127)+(speed>>7))
    p = boot(i,lamps=lamps)
    p.memory[0xff25] = 0x28  # left pulse 2, right noise
    audio = []
    hits = 0
    for _ in range(frames):
        if not p.memory[s['mu_step']] and p.memory[s['mu_kit']]:
            hits += 1
        p.tick(1,False,True)
        audio.append(p.sound.ndarray.copy())
    p.stop(save=False)
    x = np.concatenate(audio).astype(float)
    # Same DC blocker as listen.py.
    for k in range(2):
        channel=x[:,k]
        dc = 0.
        for j,v in enumerate(channel):
            dc += .0025*(v-dc)
            channel[j] = v-dc
    if i==12:
        intro=20*np.log10(x[:11*48000].std(axis=0)*730/32768)
        print(name,'first 11s lead / kit dBFS, kit relative dB',
              *np.round(intro,2),round(float(intro[1]-intro[0]),2))
    levels=20*np.log10(x.std(axis=0)*730/32768)
    print(name,lamps,hits,'hits, lead / kit dBFS, kit relative dB',
          *np.round(levels,2),round(float(levels[1]-levels[0]),2),flush=True)

if __name__=='__main__':
    for song,lamps in [(11,0),(0,3),(0,4),(12,0)]:
        measure(song,lamps)
