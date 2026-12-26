"""One recorded game twice: as the old game sounded, and the same moments played by the new sound.
`same_fight.py [TAPE] [FIRST PICTURE] [PICTURES] [SONG]`"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import tapes, wf
from cart import *

FIRST = {'pulse': 5, 'noise': 3}


def main(tape='deep0', first=1500, pictures=2200, song='well'):
    keys, todo = tapes.load(tapes.TAPES / f'{tape}.tape')
    first, pictures = int(first), int(pictures)
    real = wf.PyBoy
    wf.PyBoy = lambda *a, **k: real(*a, **{**k, 'sound_emulated': True, 'sound_volume': 100})
    g = wf.Game(tapes.OLD)
    starts = {g.sym[n] + FIRST[n[:5]]: n[6:] for n in g.sym if n[:6] in ('pulse_', 'noise_')}
    log, sound = [], []
    for i, k in enumerate(keys[:first + pictures]):
        for name, value in todo.get(i, []):
            g[name] = value
        change = k ^ g.held
        for b, name in enumerate(wf.NAMES):
            if change >> b & 1:
                (g.p.button_press if k >> b & 1 else g.p.button_release)(name)
        g.held = k
        g.p.tick(1, False, True)
        if i < first:
            continue
        sound.append(g.p.sound.ndarray.astype(np.float32).mean(axis=1))
        now = set()
        for v in ('pulse', 'noise'):
            a = g.sym[v]
            if g.m[a] and (g.m[a + 2] | g.m[a + 3] << 8) in starts:
                now.add(starts[g.m[a + 2] | g.m[a + 3] << 8])
        log.append((now, g['chain'], g['hearts']))
    g.p.stop(save=False)
    save('fight-old', np.concatenate(sound))

    c = Cart()
    c.play(song)
    seen, counts = set(), {}
    for now, chain, hearts in log:
        new, seen = now - seen, now
        c['chain'] = max(0, chain - 1)
        c['heat'] = 2 if chain >= 4 else 1
        c['low'] = int(hearts == 1)
        for name in new:
            c.ask({'crack': 'crate'}.get(name, name))
            counts[name] = counts.get(name, 0) + 1
        c.tick()
    save('fight-same-new', c.take())
    print(counts, 'worst tick', max(c.costs))
    c.stop()


main(*sys.argv[1:])
