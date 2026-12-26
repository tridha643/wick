"""Renders every song and effect to /tmp/sound and measures them. `measure.py songs|effects`"""
import re, sys
from cart import *

SOUND_BLOOD = pathlib.Path(__file__).resolve().parents[3] / 'sound.blood'
VOICES = {'all': 0xFF, 'tune': 0x22, 'second': 0x11, 'bass': 0x44, 'drums': 0x88}


def bars(c, song):
    """Bars before the loop returns, read from the order list."""
    a, n = c.sym[f'ws_order_{SONGS.index(song)}'], 0
    while c.m[a] != 0xFF:
        a, n = a + 6, n + 1
    return n


def songs(names):
    print(f"{'song':14}{'bars':>5}{'speed':>6}{'secs':>7}{'peak':>7}" + ''.join(f'{v:>8}' for v in VOICES) + '   dB RMS')
    for name in names or SONGS:
        row = []
        for voice, mask in VOICES.items():
            c = Cart()
            c.play(name)
            c.tick()
            c.m[0xFF25] = mask
            c.take()
            n = bars(c, name) * 16 * c['speed']
            c.tick(n)
            a = c.take()
            f = flat(a)
            row.append(rms(f))
            if voice == 'all':
                peak = 20 * np.log10(np.abs(f).max() / 128)
                info = bars(c, name), c['speed'], n / FPS
                save('song-' + name, a)
            c.stop()
        print(f'{name:14}{info[0]:5}{info[1]:6}{info[2]:7.1f}{peak:7.1f}' + ''.join(f'{v:8.1f}' for v in row), flush=True)


def effects(names):
    print('effect    frames    peak  dB RMS while it sounds')
    for name in names or EFFECTS + ['low']:
        c = Cart()
        c['chain'] = 3
        if name == 'low':
            c['low'] = 1
            c.p.memory[c.sym['ws_pulse']] = 0
        c.tick(2)
        c.take()
        c.ask(name) if name != 'low' else (c.play('over'), c.tick(1), None)
        c.tick(100)
        a = c.take()
        f = flat(a)
        loud = [np.sqrt(np.mean(np.square(b))) for b in np.array_split(f, len(c.costs[-100:]))]
        on = [i for i, v in enumerate(loud) if v > .15]
        save('fx-' + name, a)
        end = on[-1] + 1 if on else 0
        print(f'{name:8}{end:8}{20 * np.log10(np.abs(f).max() / 128 + 1e-9):8.1f}{rms(f[:max(1, end) * 803]):8.1f}', flush=True)
        c.stop()


if __name__ == '__main__':
    {'songs': songs, 'effects': effects}[sys.argv[1]](sys.argv[2:])
