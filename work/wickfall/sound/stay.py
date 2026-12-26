"""A real game with one heart left: the end of a depth, a minute at the camp, then on.
`stay.py ROM NAME [HEARTS]` writes /tmp/sound/NAME.wav. ROM is a path without its ending."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import wf
from bot import Bot
from cart import *

BEFORE, STAY, AFTER = 20 * 60, 60 * 60, 12 * 60


def main(rom, name, hearts=1):
    g = wf.Game(rom, sound=True)
    bot = Bot(g, 3)
    sound, rested, left, marks = [], 0, 0, {}
    while left < AFTER:
        g['hearts'] = int(hearts)
        if g['camp'] and g['ground']: marks.setdefault('on the camp floor', len(sound))
        if marks and rested < STAY:
            # He waits, and hops now and then as people do.
            rested += 1
            keys = wf.A if rested % 420 < 6 else 0
        else:
            keys = bot.keys()
            if marks and not g['camp']:
                left += 1
                marks.setdefault('gift taken', len(sound))
        g.step(keys)
        sound.append(g.p.sound.ndarray.astype(np.float32).mean(axis=1))
        assert g['state'] == 1 and len(sound) < 12000
    g.p.stop(save=False)
    start = max(0, marks['on the camp floor'] - BEFORE)
    save(name, np.concatenate(sound[start:]))
    print(name, {k: round((v - start) / FPS, 1) for k, v in marks.items()}, f'{(len(sound) - start) / FPS:.0f} s')


main(*sys.argv[1:])
