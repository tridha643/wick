"""Wickfall in PyBoy: plays it one game frame at a time and reads its variables by name."""
import io, pathlib, warnings
warnings.filterwarnings('ignore')
from pyboy import PyBoy

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE / 'old/wickfall'
NEW = ROOT / 'build/wickfall'
RIGHT, LEFT, UP, DOWN, A, B, SELECT, START = (1 << i for i in range(8))
NAMES = ('right', 'left', 'up', 'down', 'a', 'b', 'select', 'start')
SOLID, CRATE, GATE = 32, 32, 36


class Game:
    def __init__(s, rom=NEW, save=None, view=False, sound=False):
        rom = pathlib.Path(rom)
        s.sym = {}
        for line in open(rom.with_suffix('.sym') if rom.suffix else str(rom) + '.sym'):
            at, name = line.split()
            s.sym[name] = int(at[3:], 16)
        path = rom if rom.suffix else str(rom) + '.gbc'
        s.rom = pathlib.Path(path).read_bytes()
        s.p = PyBoy(str(path), window='null', cgb=True, sound_emulated=sound, sound_volume=100,
                    ram_file=io.BytesIO(save if save is not None else bytes(131072)))
        s.p.set_emulation_speed(0)
        s.m = s.p.memory
        s.view = view
        s.sound = sound
        s.held = 0
        s.frames = 0
        # The first game frame is the one after the screen first comes on.
        while not (s['state'] == 1 and s['frame'] == 1):
            s.p.tick(1, view, False)
            s.frames += 1
            assert s.frames < 600, 'never started'

    def __getitem__(s, name):
        return s.m[s.sym[name]]

    def __setitem__(s, name, value):
        s.m[s.sym[name]] = value

    def at(s, name, n):
        a = s.sym[name]
        return s.m[a:a + n]

    def step(s, keys=0, pokes=()):
        """One picture. Keys held during it are read when it starts being drawn."""
        for name, value in pokes:
            s[name] = value
        change = keys ^ s.held
        for i, name in enumerate(NAMES):
            if change >> i & 1:
                (s.p.button_press if keys >> i & 1 else s.p.button_release)(name)
        s.held = keys
        s.p.tick(1, s.view, s.sound)
        s.frames += 1

    def image(s):
        return s.p.screen.image.convert('RGB').copy()

    def monsters(s):
        raw = s.m[0xC400:0xC460]
        return [raw[i:i + 8] for i in range(0, 96, 8) if raw[i]]

    def cell(s, x, y):
        """The map as the game sees it."""
        return s.m[0xD000 + (y >> 3 & 31) * 32 + (x >> 3 & 31)]
