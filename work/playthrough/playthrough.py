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
from route import Route

ROOMS = solve_rooms.load() + solve_rooms.opening()
BUTTONS = dict(zip('rludabst', 'right left up down a b start select'.split()))


class Player(Route):
    buttons = BUTTONS

    def __init__(self, assist=False, ram=bytes(8192)):
        self.assist = assist
        self.frames = 0
        self.cycles = False
        self.checks = None
        self.seen_enemies = False
        self.tape = []
        self.visited = []
        self.last_combat = None
        self.late = {}
        self.songs = {}
        self.samples = {}
        self.watch = set()
        self.boot(ram)

    def boot(self, ram):
        self.p = klib.PyBoy(klib.ROOT + '.gbc', window='null', cgb=True,
                           sound_emulated=True, ram_file=io.BytesIO(ram))
        self.p.set_emulation_speed(0)
        self.held = set()
        self.p.hook_register(0, klib.SYM['after_vblank'], Player.observe, self)

    def battery(self):
        ram = io.BytesIO()
        self.p.stop(ram_file=ram)
        return ram.getvalue()

    def power_off(self):
        self.log('power off')
        self.tape.append(['!', ''])
        self.last_combat = None
        self.boot(self.battery())
        if self.checks:
            self.checks.attach()

    def observe(self):
        self.mem = self.p.memory[0xc000:0xca00]
        room = self.r('room')
        if self.r('room_w') and (not self.visited or room != self.visited[-1]):
            self.seen_enemies = False
            self.visited.append(room)
            self.log(ROOMS[room].name)
        r = self.r
        if not r('room_w') or r('shade_bg') != 3 or r('leave') or r('asleep'):
            self.last_combat = None
            return
        if r('px') > r('room_right') or r('py') > r('room_bottom'):
            self.warn('outside room', self.pos())
        if r('ambush') and not self.seen_enemies:
            self.seen_enemies = any(0 < self.mem[i] < klib.SMOKE for i in range(0x400, 0x4c0, 16))
        if r('ambush') or r('boss_phase') == 2:
            if self.last_combat and self.frames > self.last_combat + 1:
                self.late[room] = self.late.get(room, 0) + self.frames - self.last_combat - 1
            self.last_combat = self.frames
        else:
            self.last_combat = None
        song = r('mu_song') if r('mu_wait') else None
        key = room, r('boss_phase')
        self.samples[key] = self.samples.get(key, 0) + 1
        if self.samples[key] == (160 if key[1] == 2 else 20):
            self.check_map()
            if not r('room_boss'):
                self.log('area', r('run_area'), 'music', song)
                if song is None:
                    self.warn('silent room')
        if r('room_boss'):
            phase = r('boss_phase')
            if self.songs.get(key, -1) != song:
                self.songs[key] = song
                self.log('boss phase', phase, 'music', song)
            if phase == 2 and song != self.p.memory[klib.SYM['bk_song']] and r('run_area') != 5:
                self.warn('unexpected boss music', song)
            if phase != 2 and song is not None and r('run_area') != 0:
                self.warn('music outside fight', song)

    def check_map(self):
        """Compare visible room tiles and CGB attributes with the engine's drawing."""
        m = self.p.memory
        width = self.r('room_w') * 2
        for bank, name in enumerate(('map_tiles', 'map_colours')):
            for y in range(2 * self.r('room_h')):
                src = klib.SYM[name] + y * 32
                dst = 0x9800 + y * 32
                if m[bank, dst:dst+width] != m[src:src+width]:
                    self.warn('background differs', name, 'row', y)
                    break

    def warn(self, *issue):
        key = (self.r('room'), issue[0])
        if key not in self.watch:
            self.log('check', *issue)
            self.watch.add(key)

    def grid(self):
        room = ROOMS[self.r("room")]
        return room.flip() if self.r("room_flip") else room

    def r(self, name, offset=0):
        return self.mem[klib.SYM[name] - 0xc000 + offset]

    def word(self, name):
        return self.r(name) + 256 * self.r(name, 1)

    def wax(self, name='wax'):
        return int(''.join(str(self.r(name, i)) for i in range(4)))

    def log(self, *message):
        print(f"{self.frames:6} seed {self.word('run_seed'):04x} room {self.r('room'):2}"
              f" hp {self.r('masks')} wax {self.wax():3}", *message, flush=True)

    # Boss fighters use klib's logical button names. Tapes always use physical keys.
    hold = klib.G.hold

    def physical(self, *buttons):
        keys = set(buttons)
        for b in self.held - keys:
            self.p.button_release(b)
        for b in keys - self.held:
            self.p.button_press(b)
        self.held = keys

    def step(self, keys='', count=1):
        self.physical(*(BUTTONS[k] for k in keys))
        if self.tape and self.tape[-1][0] == keys:
            self.tape[-1][1] += count
        else:
            self.tape.append([keys, count])
        for _ in range(count):
            self.frames += 1
            self.p.tick(1, True, True)

    def play(self, text):
        for token in text.split():
            if token == '!':
                self.power_off()
                continue
            if token.startswith('@'):
                name, value = token[1:].split('=')
                self.nudge(name, int(value))
                continue
            keys = token.rstrip('0123456789')
            self.step(keys, int(token[len(keys):]))

    def nudge(self, name, value):
        if not self.assist or name not in ('px', 'py'):
            raise RuntimeError('assisted tape requires --assist')
        self.log('ASSIST', name, self.r(name), '->', value)
        self.p.memory[klib.SYM[name]] = value
        self.tape.append([f'@{name}=', value])

    def unstick(self):
        r = self.r
        x, y = self.pos()
        if r('cells', (y & 240) + ((x+8)//16)) != 0x85:
            return
        self.log('inside shut door', x, y)
        if not self.assist:
            self.play('r50 rb25 rdb5 r35 l40 rdb12 r40 ra20')
            raise AssertionError(('trapped', self.state()))
        if r('run_arrive') < 2:
            self.nudge('px', 16 if x < 10 else r('room_right')-16)
        else:
            self.nudge('py', 24 if y < 16 else r('room_bottom')-16)
        self.step('', 3)

    def record(self, path):
        path.write_text(' '.join(f'{k}{n}' for k, n in self.tape) + '\n')

    def opening(self):
        self.step('', 150)
        self.play('ra7 r8 ' * 3 + 'rb12 r3 ' + 'ra7 r8 ' * 34)
        assert self.visited == [92, 93, 94, 95], self.visited
        self.play('r3 rb18 r2 rb18 r27 r6 rb18 r2 rb18 r28')
        self.play('ra6 r7 ' * 6 + 'a6 7 ' * 80)
        assert self.r('room') == 96 and not self.r('waves')
        self.play('l9 6 b20 28 lb17 l6 24 rb19 r19 15 ra5 r10 180')
        assert self.r('lit') == 1
        self.log('Great Lamp lit')
        self.play('r50 52 db6 28')
        for _ in range(12):
            self.play('ra6 r7')
            if self.r('leave') or self.r('run_area') == 0:
                break
        self.step('', 45)
        assert (self.r('room'), self.r('run_area'), self.r('masks')) == (84, 0, 6)
        self.log('Crossing')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retry", type=int, help="wait this many frames then die for another seed")
    parser.add_argument('--record', type=Path)
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--assist', action='store_true', help='move out of a solid arrival tile')
    parser.add_argument('--deaths', action='store_true', help='branch from won battery in all five areas')
    parser.add_argument('--saves', action='store_true', help='cold boot every battery save')
    parser.add_argument('--cycle', action='store_true', help='switch off and resume in the Crossing, lamp room and Worm arena')
    args = parser.parse_args()
    g = Player(args.assist)
    g.cycles = args.cycle
    if args.saves:
        from saves import Saves
        g.checks = Saves(g)
    try:
        if args.replay:
            g.play(args.replay.read_text())
            g.log('end of tape', g.pos(), 'wins', g.r('run_wins'))
        else:
            g.opening()
            if args.retry is not None:
                g.room()
                purse = g.wax()
                if args.retry:
                    g.step("", args.retry)
                g.play("l900 10")
                assert g.r('room') == 84 and g.wax() == 0
                assert g.wax('run_bank') == max(60, purse//2)
                assert g.wax('smoke_wax') == purse - purse//2
                g.log('first death bank', g.wax('run_bank'), 'smoke', g.wax('smoke_wax'))
            g.campaign()
        if args.deaths:
            assert g.r('run_wins')
            ram = g.battery()
            for area in range(1, 6):
                branch = Player(args.assist, ram)
                try:
                    branch.step('', 150)
                    branch.death_test(area)
                finally:
                    branch.p.stop(False)
                    if args.record:
                        branch.record(args.record.with_suffix(f'.death{area}.keys'))
    finally:
        print('extra video frames between combat updates by room', g.late)
        g.p.stop(False)
        if args.record:
            g.record(args.record)
        if g.checks:
            g.checks.check()


if __name__ == '__main__':
    try:
        main()
    except AssertionError as error:
        sys.exit(f'Playthrough stopped {error}')
