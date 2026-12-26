"""Play the built Wick cartridge. No save file on disk is read or overwritten."""
import argparse
import io
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
os.environ['WORK'] = str(ROOT)
sys.path[:0] = [str(ROOT / 'work/engine/tools'), str(ROOT / 'tools')]
import klib
import solve_rooms

ROOMS = solve_rooms.load() + solve_rooms.opening()
BUTTONS = dict(zip('rludabst', 'right left up down a b start select'.split()))


class Player:
    def __init__(self):
        self.frames = 0
        self.tape = []
        self.visited = []
        self.p = klib.PyBoy(klib.ROOT + '.gbc', window='null', cgb=True,
                           sound_emulated=True, ram_file=io.BytesIO(bytes(8192)))
        self.p.set_emulation_speed(0)
        self.held = set()
        self.p.hook_register(0, klib.SYM['after_vblank'], Player.observe, self)

    def observe(self):
        self.mem = self.p.memory[0xc000:0xca00]
        room = self.r('room')
        if self.r('room_w') and (not self.visited or room != self.visited[-1]):
            self.visited.append(room)
            self.log(ROOMS[room].name)

    def r(self, name, offset=0):
        return self.mem[klib.SYM[name] - 0xc000 + offset]

    def word(self, name):
        return self.r(name) + 256 * self.r(name, 1)

    def wax(self, name='wax'):
        return int(''.join(str(self.r(name, i)) for i in range(4)))

    def log(self, *message):
        print(f"{self.frames:6} seed {self.word('run_seed'):04x} room {self.r('room'):2}"
              f" hp {self.r('masks')} wax {self.wax():3}", *message, flush=True)

    def hold(self, *buttons):
        keys = set(buttons)
        for b in self.held - keys:
            self.p.button_release(b)
        for b in keys - self.held:
            self.p.button_press(b)
        self.held = keys

    def step(self, keys='', count=1):
        self.hold(*(BUTTONS[k] for k in keys))
        if self.tape and self.tape[-1][0] == keys:
            self.tape[-1][1] += count
        else:
            self.tape.append([keys, count])
        for _ in range(count):
            self.frames += 1
            self.p.tick(1, True, True)

    def play(self, text):
        for token in text.split():
            keys = token.rstrip('0123456789')
            self.step(keys, int(token[len(keys):]))

    def opening(self):
        self.step('', 150)
        self.play('rb7 r8 ' * 38)
        assert self.visited == [92, 93, 94, 95], self.visited
        self.play('r3 ra18 r2 ra18 r27 r6 ra18 r2 ra18 r28')
        self.play('rb6 r7 ' * 6 + 'b6 7 ' * 80)
        assert self.r('room') == 96 and not self.r('waves')
        self.play('l9 6 a20 28 la17 l6 24 ra19 r19 15 rb5 r10 180')
        assert self.r('lit') == 1
        self.log('Great Lamp lit')
        self.play('r50 52 da6 28')
        for _ in range(12):
            self.play('rb6 r7')
            if self.r('leave') or self.r('run_area') == 0:
                break
        self.step('', 45)
        assert (self.r('room'), self.r('run_area'), self.r('masks')) == (84, 0, 6)
        self.log('Crossing')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', type=Path)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    g = Player()
    try:
        if args.replay:
            g.play(args.replay.read_text())
            g.log('end of tape')
        else:
            g.opening()
    finally:
        g.p.stop(False)
        if args.record:
            args.record.write_text(' '.join(f'{k}{n}' for k, n in g.tape) + '\n')


if __name__ == '__main__':
    main()
