"""Plays the test cartridge in PyBoy. One emulator at a time."""
import pathlib, wave, warnings
warnings.filterwarnings('ignore')
import numpy as np
from pyboy import PyBoy

OUT = pathlib.Path('/tmp/sound')
ROM = OUT / 'cart/build/sound.gbc'
RATE = 48000
FPS = 4194304 / 70224
SONGS = 'title well roots bells cistern silk hall camp over best roots-deep bells-deep cistern-deep silk-deep sky'.split()
EFFECTS = ('death ouch spit warn stomp best gift heal boom start gate crate chip slam shot empty '
           'load jump land near clink wind').split()


class Cart:
    def __init__(s, rom=ROM):
        s.p = PyBoy(str(rom), window='null', cgb=True, sound_emulated=True, sound_volume=100, log_level='ERROR')
        s.p.set_emulation_speed(0)
        s.m = s.p.memory
        s.sym = dict((n, int(a)) for a, n in (l.split() for l in open(ROM.with_suffix('.sym'))))
        s.costs, s.sound = [], []
        if rom == ROM:
            while not s['ready']:
                s.p.tick(1, False, False)
            s['heat'] = 1

    def __getitem__(s, name):
        return s.m[s.sym['ws_' + name]]

    def __setitem__(s, name, value):
        s.m[s.sym['ws_' + name]] = value

    def ask(s, *names):
        for name in names:
            n = EFFECTS.index(name)
            s[f'ask{n // 8}'] |= 1 << n % 8

    def play(s, song):
        s['song'] = SONGS.index(song) + 1

    def tick(s, n=1):
        for _ in range(n):
            s.p.tick(1, False, True)
            s.sound.append(s.p.sound.ndarray.astype(np.float32).mean(axis=1))
            s.costs.append(s.cost())

    def cost(s):
        """Machine cycles of the last ws_tick, from two timers of 4 and 64 cycles."""
        a = s.sym['cost']
        fine, coarse = s.m[a], s.m[a + 1]
        best = min((fine + 256 * k for k in range(4)), key=lambda x: abs(x * 4 - coarse * 64 - 32))
        return best * 4

    def take(s):
        a = np.concatenate(s.sound)
        s.sound = []
        return a

    def stop(s):
        s.p.stop(save=False)


def flat(a, k=0.0025, block=2048):
    """The console's output capacitor: takes out the constant part."""
    a = np.asarray(a, float)
    r = (1 - k) ** np.arange(1, block + 1)
    out, level = np.empty(len(a)), a[0]
    for i in range(0, len(a), block):
        x = a[i:i + block]
        q = r[:len(x)]
        levels = q * (level + k * np.cumsum(x / q))
        out[i:i + block] = x - levels
        level = levels[-1]
    return out


def rms(a):
    return 20 * np.log10(max(1e-9, np.sqrt(np.mean(np.square(a)))) / 128)


def save(name, a, gain=1.0):
    a = np.clip(flat(a) * 256 * gain, -32767, 32767).astype('<i2')
    OUT.mkdir(exist_ok=True)
    with wave.open(str(OUT / (name + '.wav')), 'wb') as w:
        w.setparams((1, 2, RATE, 0, 'NONE', 'NONE'))
        w.writeframes(a.tobytes())
