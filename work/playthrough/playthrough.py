"""Play the built Wick cartridge. No save file on disk is read or overwritten."""
from collections import Counter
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
from recovery import Progress, Stuck
from ordinary import Ordinary
from route import HALL, Route, RouteMiss

ROOMS = solve_rooms.load()
BUTTONS = dict(zip('rludabst', 'right left up down a b start select'.split()))


class Player(Route):
    buttons = BUTTONS
    second = False
    progress = None

    def __init__(self, ram=bytes(8192)):
        self.previous_page = None
        self.damage = Counter()
        self.deaths = Counter()
        self.rolls = self.dashes = 0
        self.rolling = False
        self.dashing = False
        self.gains = Counter()
        self.spent = Counter()
        self.abilities = 0
        self.upgrades = 0
        self.last_wax = 0
        self.earned = 0
        self.offers = set()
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
        self.map_failure = None
        self.watch = set()
        self.boot(ram)

    def boot(self, ram):
        self.pending_map = None
        self.p = klib.PyBoy(klib.ROOT + '.gbc', window='null', cgb=True,
                           sound_emulated=True, ram_file=io.BytesIO(ram))
        self.p.set_emulation_speed(0)
        self.held = set()
        self.p.hook_register(0, klib.SYM['after_vblank'], Player.observe, self)
        self.p.hook_register(klib.BANK['pw_felt'], klib.SYM['pw_felt'], Player.hurt, self)

    def hurt(self):
        # At pw_felt the old mask count is still in WRAM and A holds the new one.
        # A heal on the same frame would hide the hit from a frame-to-frame diff.
        m = self.p.memory
        hp = self.p.register_file.A
        loss = m[klib.SYM['masks']] - hp
        killer = m[klib.SYM['killer']]
        who = next((name for name, num in klib.K.items() if num == killer), killer)
        if killer == 0:
            who = 'terrain'
        elif killer & 64:
            who = 'chase smoke' if self.r('run_kind') == klib.CHASE else 'boss'
        room = self.r('room')
        self.damage[room] += loss
        if not hp:
            self.deaths[room] += 1
            self.lethal_frame = self.frames
        self.log('hit' if hp else 'killed by', who, 'lost', loss, 'remaining', hp)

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
            self.pending_map = None
            self.log('the shadow hall' if room == HALL else ROOMS[room].name, 'bank', self.wax('run_bank'))
            self.offers.clear()
            if self.r('run_kind') == klib.BOSS:
                self.log('upgrades', sum(self.r('run_up', j) for j in range(8)),
                         'cabinet', bool(self.r('run_met') & 2),
                         'oils', [self.r('run_oils', j) for j in range(3)])
            if self.r('run_kind') == klib.CHANDLER:
                self.log('shop prices', [int(bytes(self.mem[i:i+2]).hex()) for i in
                                         range(klib.SYM['run_prices']-0xc000, klib.SYM['run_prices']-0xc000+10, 2)],
                         'offers', [self.r('run_offer', j) for j in range(4)])
        r = self.r
        if r('run_kind') == klib.REST:
            levels = sum(r('run_up', j) for j in range(8))
            if levels != self.upgrades:
                self.upgrades = levels
                self.log('permanent upgrades', levels, 'bank', self.wax('run_bank'))
        if r('dash_time') and not self.dashing:
            self.dashes += 1
        self.dashing = bool(r('dash_time'))
        if r('roll_time') and not self.rolling:
            self.rolls += 1
        self.rolling = bool(r('roll_time'))
        if r('abilities') != self.abilities:
            self.abilities = r('abilities')
            self.log('ability mask', self.abilities, self.pos(), 'weapons', self.actors(klib.WEAPON))
        wax = self.wax()
        delta = wax - self.last_wax
        if delta > 0:
            self.earned += delta
            self.gains[room] += delta
        if delta < 0 and r('run_kind') == klib.CHANDLER:
            self.spent[room] -= delta
        self.last_wax = wax
        if not r('room_w') or r('shade_bg') != 3 or r('leave') or r('asleep'):
            self.last_combat = None
            return
        for _, x, y, _, weapon in self.actors(klib.WEAPON):
            if weapon not in self.offers:
                self.log('weapon', weapon, 'at', x, y)
                self.offers.add(weapon)
        if r('px') > r('room_right') or r('py') > r('room_bottom'):
            self.warn('outside room', self.pos())
        if r('ambush') and not self.seen_enemies:
            self.seen_enemies = any(0 < self.mem[i] < klib.SMOKE for i in range(0x400, 0x4c0, 16))
        if r('ambush') or r('boss_phase') == 2:
            if self.last_combat and self.frames > self.last_combat + 1:
                self.log('gap', self.frames - self.last_combat - 1)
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
        if self.pending_map and self.frames >= self.pending_map[0]:
            self.check_map()
        if r('room_boss'):
            phase = r('boss_phase')
            if self.songs.get(key, -1) != song:
                self.songs[key] = song
                self.log('boss phase', phase, 'music', song)
            if phase == 2 and song != self.p.memory[klib.SYM['bk_song']] and r('run_area') != 5:
                self.warn('unexpected boss music', song)
            # Song 8 is the brief lamp cue after victory.
            if phase != 2 and song is not None and r('run_area') and not (phase == 0 and song == 8):
                self.warn('music outside fight', song)

    def check_map(self):
        """Compare visible room tiles and CGB attributes with the engine's drawing."""
        if self.pending_map and self.frames < self.pending_map[0]:
            return
        # The hammer's fire stays on the wall through the slow motion of a kill. Compare once that's over.
        if self.r('slow'):
            self.pending_map = self.frames + 12, set()
            return
        m = self.p.memory
        width = self.r('room_w') * 2
        start, end = 0, width
        if self.r('smoke'):
            # smoke_column paints the door side and two cells ahead in VRAM.
            obscured = self.r('smoke_col') + 2
            if self.r('smoke_side'):
                end = max(0, width-obscured)
            else:
                start = min(width, obscured)
        differences = {}
        for bank, name in enumerate(('map_tiles', 'map_colours')):
            for y in range(2 * self.r('room_h')):
                src = klib.SYM[name] + y * 32
                dst = 0x9800 + y * 32
                actual = m[bank, dst+start:dst+end]
                expected = m[src+start:src+end]
                if actual != expected:
                    for x, (want, got) in enumerate(zip(expected, actual), start):
                        if want != got:
                            differences[name, y, x] = want, got

        # Closing doors take several VBlanks to draw. Only fail if the same
        # cell in the same bank is still wrong twelve video frames later.
        due, original = self.pending_map or (0, set())
        self.pending_map = None
        if not original:
            if differences:
                self.pending_map = self.frames + 12, set(differences)
            return
        persistent = original & differences.keys()
        if persistent:
            for name, y, x in sorted(persistent):
                want, got = differences[name, y, x]
                self.log('background differs', name, 'row', y, 'column', x,
                         f'expected 0x{want:02x} VRAM 0x{got:02x}', 'first seen', due-12)
            self.map_failure = f'persistent background mismatch in room {self.r("room")}, cells {len(persistent)}'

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

    def physical(self, *buttons):
        keys = set(buttons)
        for b in self.held - keys:
            self.p.button_release(b)
        for b in keys - self.held:
            self.p.button_press(b)
        self.held = keys

    def step(self, keys='', count=1):
        if self.second and self.page() is None:
            # Up jumps, Select takes. Down+B remains the roll.
            if keys == 'u':
                keys = 't'
            elif 'd' not in keys:
                keys = keys.replace('b', 'u').replace('uu', 'u')
        self.physical(*(BUTTONS[k] for k in keys))
        if not self.tape or self.tape[-1][0] != keys:
            self.tape.append([keys, 0])
        for _ in range(count):
            self.tape[-1][1] += 1
            self.frames += 1
            self.p.tick(1, True, True)
            if self.map_failure:
                # Raise outside the emulator callback. A blank-cartridge
                # retry must never turn a bad picture into a passing run.
                raise AssertionError(self.map_failure)
            if self.progress and hasattr(self, 'mem'):
                self.progress.check(self)
            page = self.page()
            if page != self.previous_page:
                self.last_combat = None
                self.previous_page = page
                if page is not None:
                    print(f'{self.frames:6} page {page}', flush=True)

    def play(self, text):
        for token in text.split():
            if token == '!':
                self.power_off()
                continue
            keys = token.rstrip('0123456789')
            self.step(keys, int(token[len(keys):]))

    def record(self, path):
        path.write_text(' '.join(f'{k}{n}' for k, n in self.tape) + '\n')

    def page(self):
        m = self.p.memory
        return m[klib.SYM['pg_id']] if m[klib.SYM['page_up']] else None

    def opening(self, start=90):
        self.step('', start)
        assert self.page() == 12
        self.play('s2 58')
        r = self.r
        # Follow the low passage, leaping the single block in Waking. From on top of it he would reach the wax shelf.
        wall = self.grid().g[-3].rindex('#', 0, -1)*16
        for _ in range(100):
            if r('room') == 94 and r('doors_on') and r('px') >= r('room_right')-16:
                break
            if r('room') == 92 and wall-60 <= r('px') <= wall and r('ground') and r('py') >= 96:
                self.play('rb12 r3')
            else:
                self.play('ra7 r8')
        assert r('room') == 94, self.state()
        self.fight()
        self.exit(1)
        assert self.visited == [92, 93, 94, 95], self.visited

        # Jump from the edge, strike down on the lantern over the spikes, and jump again off the bounce.
        while r('px') < 70:
            self.step('r')
        self.step('rb', 20)
        for _ in range(60):
            if r('px') >= 106 and r('vy') < 128:
                break
            self.step('r')
        self.step('rda', 6)
        for _ in range(30):
            if r('bounce'):
                break
            self.step('r')
        assert r('bounce'), self.state()
        self.step('r', 14)
        self.step('rb', 20)
        for _ in range(120):
            if r('room') != 95 or r('leave'):
                break
            self.step('r')
        self.step('', 35)
        assert r('room') == 96, self.state()
        for _ in range(40):
            if r('doors_on') and r('px') >= r('room_right')//2-20:
                break
            self.play('ra6 r7')
        self.fight()
        if r('room') != 96:  # chased somebody back out through the open door
            raise RouteMiss(('great hall', self.state()))
        _, lamp, height, *_ = self.actors(klib.GREAT)[0]
        self.land(5, 9, attack=False)
        self.land(3, 7, attack=False)
        self.step('', 4)  # let go of the jump, or the next press isn't one
        self.move(lamp-17, height, False)
        for _ in range(20):
            self.play('5 ra6 12')
            if r('lit'):
                break
        assert r('lit') == 1, self.state()
        self.log('Great Lamp lit')
        # Fall between the lamp and the right bank before heading for the door.
        self.land(10, 11, attack=False)
        for _ in range(80):
            if r('leave') or r('run_area') == 0:
                break
            if r('on_ledge'):
                self.play('rdb4 r12')
            else:
                self.play('ra6 r7')
        self.step('', 45)
        assert (r('room'), r('run_area'), r('masks')) == (84, 0, 6), self.state()
        self.log('Crossing')


class Regular(Ordinary, Player):
    """The same cartridge and observers, with a fallible controller."""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ordinary', type=int, choices=range(1, 16), metavar='N',
                        help='try up to N times on one save (1 to 15), missing some presses')
    parser.add_argument('--slow', action='store_true', help='slow reactions, miss a third of jumps, never dash')
    parser.add_argument("--start", type=int, default=90, help="frames to wait before Start on New")
    parser.add_argument('--record', type=Path)
    parser.add_argument('--replay', type=Path, nargs='+', help='play physical tapes, power cycling between files')
    parser.add_argument('--deaths', action='store_true', help='branch from won battery in all five areas')
    parser.add_argument('--saves', action='store_true', help='cold boot every battery save')
    parser.add_argument('--layout2', action='store_true', help='switch in the Crossing and play Rootwell')
    parser.add_argument('--cycle', action='store_true', help='switch off and resume in the Crossing, lamp room and Worm arena')
    args = parser.parse_args()
    if args.ordinary and any((args.slow, args.replay, args.cycle, args.layout2, args.deaths, args.saves)):
        parser.error('--ordinary takes only --start and --record')
    g = Regular() if args.ordinary else Player()
    g.cycles = args.cycle
    if args.ordinary or args.slow:
        g.progress = Progress()
    if args.saves:
        from saves import Saves
        g.checks = Saves(g)
    try:
        if args.ordinary:
            g.attempts(args.start, args.ordinary)
        elif args.slow:
            from sloppy import play
            play(g, args.start)
        elif args.replay:
            for index, tape in enumerate(args.replay):
                if index:
                    g.power_off()
                g.play(tape.read_text())
                g.log('end of tape', g.pos(), 'wins', g.r('run_wins'), 'abilities', g.r('abilities'),
                      'blade', g.r('blade'), 'ember', g.r('ember'), 'prize', g.r('run_prize'),
                      'sold', g.r('run_sold'), 'smoke', g.wax('smoke_wax'))
        else:
            g.opening(args.start)
            if args.layout2:
                g.play('s2 12 l2 10 a2 10 b2 12')
                assert g.r('layout') == 1 and g.page() is None
                g.second = True
                g.log('layout two')
            # The finish check needs a newly recorded route even after timing
            # changes. On a failed fight or jump, vary the approach and play
            # again from New. Never rewind a cartridge or retry a game assertion.
            delays = {}
            for retry in range(7):
                try:
                    g.campaign(delays)
                    break
                except AssertionError as error:
                    failed = g.r('room')
                    if (g.map_failure or retry == 6 or not args.record or args.layout2 or args.deaths or
                            args.saves or args.cycle or (g.r('masks') and not isinstance(error, RouteMiss))):
                        raise
                    # If the approach cost half a health bar, change how we
                    # cross it instead of repeating the same near-lethal hits.
                    approach = max(g.visited[-3:-1], key=g.damage.__getitem__, default=failed)
                    if not g.r('masks') and 2*g.damage[approach] >= g.r('masks_max'):
                        failed = approach
                    delays[failed] = delays.get(failed, 0) + 5
                    g.log('retry from blank cartridge, waits', delays, error)
                    g.p.stop(False)
                    g = Player()
                    g.opening(args.start)
        if args.deaths:
            assert g.r('run_wins')
            ram = g.battery()
            for area in range(1, 6):
                branch = Player(ram)
                try:
                    branch.play('95 s2 58')
                    branch.death_test(area)
                finally:
                    branch.p.stop(False)
                    if args.record:
                        branch.record(args.record.with_suffix(f'.death{area}.keys'))
    except Stuck:
        if not args.record:
            args.record = Path(f'stuck-{args.start}-room{g.r("room")}.keys')
        g.log('stuck', g.pos(), 'no progress for 3600 frames, tape', args.record)
    finally:
        print('damage', dict(g.damage), 'deaths', dict(g.deaths), 'dashes', g.dashes)
        print('wax picked up', g.earned, dict(g.gains), 'spent in shops', dict(g.spent))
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
