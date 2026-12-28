"""Steer between landings in the pool's original orientation. Coordinates in cells."""
from itertools import count
import os
import re
from pathlib import Path
import sys

import klib as k
import crossfire

WORK = Path(os.environ['WORK']) / 'work'
sys.path.extend([str(WORK / 'bosses-early/tests'), str(WORK / 'bosses-late/t')])
os.environ.setdefault('OUT', '/tmp')
from worm_hero import WormHero
from bell_hero import BellHero
from drain_hero import DrainHero
from fight import MothHero, SnufferHero

# Preferred approach to obstacles, snapped to actual footing by land().
STEPS = {
    18: [(9, 7), (11, 7), (11, 10)],
    19: [(7, 6), (13, 6)],
    20: [(2, 8), (5, 6), (10, 6), (14, 6)],
    22: [(7, 6), (10, 3)],
    23: [(10, 6), (8, 4)],
    24: [(4, 12), (5, 9), (5, 7), (9, 5), (7, 2)],
    27: [(4, 5), (8, 4)],
    30: [(4.5, 5), (4, 7)],
    35: [(10, 11)],
    37: [(6, 6), (11, 4)],
    40: [(7, 6), (6, 10)],
    46: [(3, 11), (4, 9), (2, 7), (3, 5), (2, 1)],
    47: [(6, 8), (6, 6)],
    51: [(7, 6), (13, 6)],
    54: [(4, 7), (7, 5), (10, 7)],
    55: [(3, 11), (2, 9), (4, 7), (3, 5), (5, 4), (3, 2)],
    56: [(3, 12), (4, 9), (4, 7), (5, 4), (4, 2)],
    57: [(3, 5), (6, 4)],
    58: [(5, 7), (3, 5), (5, 3)],
    63: [(6, 10)],
    65: [(6, 7)],
    69: [(6, 10), (10, 7)],
    70: [(5, 7), (8, 6), (13, 7)],
    72: [(5, 6), (10, 8)],
    73: [(4, 7), (7, 6), (10, 6)],
    75: [(2, 8), (4, 6), (6, 4), (10, 4)],
    76: [(3, 5), (6, 3), (10, 3), (12, 5)],
    78: [(5, 8), (5, 4), (10, 2)],
}


HALL = k.SYM['sh_room']

class RouteMiss(AssertionError):
    """A timed manoeuvre failed. Game assertions must still fail immediately."""


class Route:
    preferred_blade = None

    def actors(self, *kinds):
        return [self.mem[i:i+5] for i in range(0x400, 0x4c0, 16) if self.mem[i] in kinds]

    def state(self):
        names = 'room px py ground inv masks glow resting waves ambush doors_on run_reward run_leave'
        return {n: self.r(n) for n in names.split()} | {'actors': self.actors(*range(1, 35))}

    def pos(self):
        return self.r('px'), self.r('py')

    def target(self, x):
        return int(self.r('room_right') - x * 16 if self.r('room_flip') else x * 16)

    def steer(self, x, margin=2):
        dx = x - self.r('px')
        return '' if abs(dx) <= margin else 'l' if dx < 0 else 'r'

    def slash(self):
        room = self.r('room')
        period = 8 if room == 42 else 12
        if self.progress and room == 79 and not self.r('room_flip'):
            period = 14
        return 'a' if self.frames % period < 4 else ''

    def move(self, x, y, attack=True, jump=False):
        """Aim for this footing. Drop through thin shelves and flap near the apex."""
        t = 0
        aim = x
        for i in range(2400):
            px, py = self.pos()
            if i == 340 and self.progress:
                return self.recover(x, y, attack)
            if i == 340 and self.r('room') == 18:
                break
            if i == 340:
                self.log('retry landing', x, y, 'from', px, py)
                if self.r("masks") <= 3 and self.r("glow") >= 6:
                    self.play("6 da140 8")
                    continue
            # An enemy can knock us several shelves below our target. Climb
            # back up one reachable shelf at a time using the actual grid.
            # If steering in flight still leaves us below the ledge, hold
            # one target for an entire jump before picking another.
            plan = i < 900 or self.r("ground")
            if plan:
                aim = x
            if plan and i >= 340 and py-y > 70:
                choices = [(16*col, py-16*(row-1)) for row, cells in enumerate(self.grid().g)
                           for col, cell in enumerate(cells) if cell == '-' and 24 <= py-16*(row-1) <= 60]
                if choices:
                    aim, _ = min(choices, key=lambda p: abs(p[0]-px) - p[1])
            d = self.steer(aim)
            if aim == x and not d and abs(py-y) < 5 and self.r('ground'):
                return
            if self.r('leave'):
                return
            if not self.r('masks'):
                break
            keys = d
            if self.r('ground') and t <= 0:
                if py < y and self.r('on_ledge') and abs(px-x) < 14:
                    self.play('2 db3')
                    continue
                if py > y+6 or jump or (i % 100 == 99 and d):
                    t = 56 if py-y >= 64 and self.r("abilities") & 4 and self.r("run_wins") else 38
                    jump = False
            if t > 0:
                if t not in (19, 20, 39, 40):
                    keys += 'b'
                t -= 1
            self.step(keys + (self.slash() if attack else ''))
        if self.r('room') == 18 and y == 112 and x == self.target(9) and self.r('masks'):
            # A short jump can leave us underneath the stone. Go around to
            # the thin shelf instead and jump through it.
            self.land(11, 10)
            self.land(11, 7)
            return
        raise RouteMiss(('missed landing', x, y, self.state()))

    def land(self, x, y, **kwargs):
        # Aim at the closest supported cell. Allow half-cell targets on wide shelves.
        grid = self.grid()
        x = self.target(x)
        candidates = []
        for row, (air, below) in enumerate(zip(grid.g, grid.g[1:])):
            previous = False
            for col, (a, b) in enumerate(zip(air, below)):
                if a not in '#~^v' and b in '#~-=|:':
                    if previous and (col-1)*16 < x < col*16:
                        candidates.append((x, row*16))
                    candidates.append((col*16, row*16))
                    previous = True
                else:
                    previous = False
        self.move(*min(candidates, key=lambda p: abs(x-p[0])+abs(y*16-p[1])), **kwargs)

    def platforms(self):
        """Horizontal shelves, bottom to top, before mirroring."""
        grid = self.grid()
        rows = [row[::-1] if self.r('room_flip') else row for row in grid.g]
        return [(m.start(), m.end()-1, y-1) for y in reversed(range(len(rows)))
                for m in re.finditer('-+', rows[y])]

    def pit_fight(self):
        """Fight above the thorns. Flap toward the nearest bank on the way down."""
        r = self.r
        if r('run_smoke_area'):
            self.play('da125 6')
            reach = 24
        else:
            heal = 130 if r('room_flip') else 145
            if not self.progress and r('masks') <= 2:
                heal = 190  # spend all three heals before the ambush
            self.play(f'da{heal} 6')
            reach = 12 if r('room_flip') else 9
        for i in count() if self.progress else range(3800):
            living = self.actors(*range(1, k.SMOKE))
            x, y = self.pos()
            if not r('masks'):
                break
            if not living:
                if not r('waves') and not r('ambush'):
                    self.step('', 26)
                    return
                self.step(self.steer(40 if x < 104 else 168, 6))
                continue
            _, tx, ty, *_ = min(living, key=lambda a: abs(x-a[1])+abs(y-a[2]))
            d = self.steer(tx, reach)
            if (r('face') == 0) != (tx > x) and tx != x:
                d = self.steer(tx, 0)
            if ty < y-16 and abs(tx-x) < 18:
                d += 'u'
            cross = x < 144 and tx > 100 or x > 64 and tx < 108
            if (cross and y >= 110 or ty < y-30) and r('ground'):
                d += 'b'
            if not r('ground') and r('vy') >= 128 and 'b' in self.held:
                d += 'b'
            if y < ty-22 and r('on_ledge') and abs(tx-x) < 40 and (x < 64 or x > 144 or y < 80):
                self.play('1 db3')
                continue
            if 60 < x < 148 and y > 95 and r('vy') < 128:
                d = ('r' if x > 104 else 'l') + ('b' if 'b' not in self.held else '')
            if y > 110 and (x < 64 or x > 144) and not r('ground') and r('vy') < 128:
                d = 'l' if x < 64 else 'r'
            self.step(d + ('a' if i%8 < 4 else ''))
        raise RouteMiss(('pit fight', self.state()))

    def fight(self):
        if self.r('room') == 80:
            return self.pit_fight()
        r = self.r
        start = self.frames
        hall = not self.progress and r('run_area') == 5 and r('run_kind') == k.AMBUSH
        if hall:
            crossfire.heal(self)
        for i in count() if self.progress else range(3000):
            living = self.actors(*range(1, k.SMOKE))
            if not living and not r('waves') and not r('ambush'):
                self.step('', 26)
                if r('run_kind') == k.AMBUSH and not self.seen_enemies:
                    self.warn('ambush without enemies')
                self.log('clear', self.frames-start, 'frames, offer', r('run_reward'))
                if hall:
                    crossfire.heal(self)
                return
            if hall:
                if not r('masks'):
                    break
                self.step(crossfire.defend(self, living))
                continue
            x, y = self.pos()
            d = self.steer(r('room_right')//2, 14)
            if living:
                if self.progress and self.frames-self.progress.last >= 420 and i % 120 == 0:
                    _, tx, ty, *_ = min(living, key=lambda a: abs(a[1]-x)+abs(a[2]-y))
                    self.recover(tx, ty, True, chase=True)
                    continue
                if i > 1300 and i % 200 == 0:
                    if r("room") == 60 and living[0][2] < 65:
                        self.land(7, 4, attack=False)
                        continue
                    if r("room") == 26:
                        self.land(5, 7, attack=False)
                        self.land(7, 5, attack=False)
                    self.play("5 b17 2 b12 bua5 10 ua4")
                _, tx, ty, _, _ = min(living, key=lambda a: abs(a[1]-x)+abs(a[2]-y))
                d = self.steer(tx, 20)
                if (r('face') == 0) != (tx > x) and tx != x:
                    d = self.steer(tx, 0)
                if ty < y-20 and abs(tx-x) < 17:
                    d += 'u'
                if (ty < y-37 or i % 190 in range(18)) and i % 60 < 18:
                    d += 'b'
                if ty > y+18 and r('on_ledge') and i % 20 == 0:
                    self.play('2 db3')
                    continue
            self.step(d+self.slash())
            if not r('masks'):
                break
        raise RouteMiss(('fight', self.state()))

    def take(self, kind):
        _, x, y, _, item = max(self.actors(kind), key=lambda a: a[2])
        self.move(x, y, False)
        self.play('6 u4 18')
        if self.page() in (6, 8, 10):
            self.log("page", self.page(), "offers", [self.r("run_offer", j) for j in range(4)])
            self.play("a3 20")
            if self.page() is not None:
                self.play("b3 20")
            assert self.page() is None, self.page()
        self.log('take', kind, item, 'abilities', self.r('abilities'))

    def boss(self):
        r = self.r
        area = r('run_area')
        assert not r('mu_wait')
        before = self.wax()
        if area == 2 and r('px') > 120:
            self.step('', 16)
        if area == 4:
            d = self.steer(120)
            for keys, n in [('', 12), ('b', 10), ('', 2), ('db', 3), ('', 25)]:
                self.step(d+keys, n)
        for _ in count() if self.progress else range(100):
            if r('boss_phase') == 2:
                break
            self.step(self.steer(120))
        assert r('doors_on') and r('mu_wait')
        hero = [None, WormHero, BellHero, DrainHero, MothHero, SnufferHero][area](self)
        for i in count() if self.progress else range(26000):
            if r('boss_phase') != 2 or not r('masks'):
                break
            if i % 900 == 0:
                self.log('boss hp', self.word('boss_hp'), 'song', r('mu_song'))
            # The proof's frame() clears tap_wait in RAM. Only use its decisions.
            hero.t += 1
            hero.cool -= 1
            if area < 4 or not hero.v('stop') or not hero.queue:
                keys = hero.queue.pop(0) if hero.queue else hero.think() or ()
            buttons = ''.join({'right':'r', 'left':'l', 'a':'b', 'b':'a', 'up':'u', 'down':'d'}[key] for key in keys)
            if r('tap_wait') and 'd' not in buttons:
                side = 'r' if r('tap_side') == 1 else 'l'
                if self.buttons[side] not in self.held:
                    buttons = buttons.replace(side, '')
            self.step(buttons)
        assert r('boss_phase') == 3 and not r('mu_wait'), self.state()
        if area == 5:
            for _ in count() if self.progress else range(3000):
                if self.page() == 14:
                    break
                self.step()
            assert self.page() == 14
            self.log('dawn')
            self.play('20 a2 18')
            assert self.page() == 17
            self.log('credits', r('mu_song'))
            self.play('60 s5 125')
            assert r('run_area') == 0 and r('room') == 84
            self.log('back in the Crossing')
            return
        self.step('', 690)
        assert self.wax()-before >= 60, self.state()
        self.log('boss down', i, 'frames')
        assert r('lit') & (1 << area) and not r('mu_wait')
        self.log('lamp lit')
        if self.preferred_blade in (5, 6) and area == self.preferred_blade - 4:
            # The Worm and Bell leave their blades on the arena floor.
            drops = [a for a in self.actors(k.WEAPON) if a[4] == self.preferred_blade]
            if not drops:
                raise RouteMiss(("missed boss drop", self.preferred_blade, self.state()))
            _, x, y, *_ = drops[0]
            self.move(x, y, False)
            self.play('6 u4 18')
            if r('blade') != self.preferred_blade:
                raise RouteMiss(("missed pickup", self.preferred_blade, self.state()))
            self.log('equipped', r('blade'))
        if area != 1:
            return
        self.land(6, 5, attack=False)
        self.land(8, 5, attack=False)
        self.step('', 16)
        direction = 'l' if r('room_flip') else 'r'
        for a, n in [("", 14), ("b", 18), ("", 2), ("b", 10), ("", 2), ("db", 3)]:
            self.step(direction+a, n)

    def shade(self):
        """Break the shield from the front, answer each warning, and leave by the far door."""
        def r(name):
            return self.p.memory[k.SYM[name]]

        for _ in range(100):
            if r('boss_phase') == 2:
                break
            self.step('r')
        assert r('boss_phase') == 2, self.state()
        SLAM, CHARGE, REACH, THROW, FISTS = 1, 2, 3, 4, 7
        start, masks = self.frames, r('masks')
        for _ in range(9000):
            if r('boss_phase') != 2 or not r('masks'):
                break
            state, age = r('boss_state'), r('sh_age')
            x, him = r('px') + 8, r('rig_x_2')
            near = 'l' if x > him else 'r'
            keys = near if abs(x - him) > 34 or (near == 'l') != bool(r('face')) else ''
            low = state == THROW and (age < 40 and not r('sh_high') or age >= 40 and r('sh_high'))
            if state == REACH and age > 8:
                away = x - r('sh_spot')
                side = 'r' if (away > 0 if abs(away) > 4 else x < 120) else 'l'
                keys = side if abs(away) < 30 else ''
            elif state == CHARGE and 38 <= age < 42:
                keys = near + 'db'
            elif state in (SLAM, FISTS) and 34 <= age < 50 or low and 32 <= age < 50:
                keys += 'b'
            if 'd' not in keys:
                keys += self.slash()
            self.step(keys)
            if r('masks') < masks:
                self.log('hurt', state, age, 'at', x, 'by', him, 'high', r('sh_high'), 'bare', r('sh_bare'))
            masks = r('masks')
        if not r('masks'):
            raise RouteMiss(('the Shade', self.state()))
        self.log('Shade down', self.frames - start, 'frames')
        for _ in range(900):
            if r('room') != HALL:
                break
            self.step('r')
        assert r('room') != HALL, self.state()
        self.step('', 35)

    def exit(self, side=None):
        r = self.r
        room = r('room')
        if side is None:
            side = r('run_leave')
        dest = r('run_exits', side)
        assert dest != 255 and not r('run_locks', side), self.state()
        cells = self.grid().door(side)
        x = int(sum(x for x, y in cells)*16 / len(cells))
        y = max(y for x, y in cells)*16
        gun_line = (not self.progress and side < 2 and r('run_kind') == k.FIGHT
                    and self.actors(crossfire.GUN) and self.actors(*crossfire.MELEE))
        for i in count() if self.progress else range(500):
            if r('leave') or r('room') != room:
                break
            if self.progress and i and i % 250 == 0:
                self.recover(x, y, r('run_kind') in (k.FIGHT, k.ENTRANCE), side)
                continue
            px, py = self.pos()
            d = 'lr'[side] if side < 2 else self.steer(x)
            if gun_line and py == y:
                self.step(crossfire.defend(self, self.actors(*crossfire.MELEE), d))
                continue
            if i > 180 and side < 2 and py < y-16 and r('on_ledge'):
                self.play('2 db3 10')
                continue
            if side == 3 and r('on_ledge') and not d:
                self.play('2 db3')
                continue
            if side == 2 or side < 2 and py > y+6:
                if i % 49 not in (18, 19, 35, 36):
                    d += 'b'
            self.step(d + (self.slash() if r('run_kind') in (k.FIGHT, k.ENTRANCE) else ''))
        # A missed jump can commit to another branch (Split Root, Landing).
        # Validate the destination against the doorway actually crossed.
        crossed = (r('leave') & 127) - 1
        if 0 <= crossed < 4 and crossed != side and (self.progress or room == 12):
            dest = r('run_exits', crossed)
            assert dest != 255 and not r('run_locks', crossed), self.state()
            self.log('missed exit', side, 'took', crossed, 'to', dest)
        elif 0 <= crossed < 4 and crossed != side:
            raise RouteMiss(('wrong door', side, crossed, self.state()))
        self.step('', 35)
        if r("room") == room and r("leave"):
            self.step("", 30)
        if r('room') == room and side < 2:
            self.step('lr'[side], 40)
        assert r('room') != room and (r('run_area')+128 if dest >= 128 else r('run_node')) == dest, (room, dest, self.state())
        assert r('room') == HALL or bool(r('mu_wait')) == (r('run_kind') != k.BOSS), self.state()

    def room(self):
        assert not self.page()
        r = self.r
        room = r('room')
        kind = r('run_kind')
        if self.cycles and room in (84, 14, 15):
            before = room, r('run_node'), r('masks'), self.wax(), r('abilities'), r('lit')
            self.power_off()
            self.play('95 s2 58')
            assert before == (r('room'), r('run_node'), r('masks'), self.wax(), r('abilities'), r('lit'))
            self.log('resumed', self.pos())
        if room == 84:
            return self.exit(3)
        if room == HALL:
            return self.shade()
        if kind == k.FORK:
            if room == 41 and r("masks") <= 4:
                self.play("12 da120 8")
            for side in range(4):
                if r('run_signs', side) == 3:
                    return self.exit(side)
        # In Dry Dock, our approach to the lamp can already kill the smoke.
        recover = kind == k.LAMPS and r('run_smoke_here')
        if recover:
            before, held = self.wax(), self.wax('smoke_wax')
            assert self.actors(k.SMOKE), self.state()
            if room == 31:
                self.land(9, 9)
        if room == 47 and r("room_flip") and r("px") > 158:
            self.play("lb18 l6")
        if room == 38 and r("room_flip"):
            self.play("ldb4 l18")
        if room == 42 and r("room_flip"):
            self.play("ldb3 l12 lb18 l2 lb18 l2 lb13 la4 8")
        if room == 45:
            self.step("", 8)
        if room == 36 and r("room_flip") and r("glow") <= 3:
            self.play("l12 lb18 l2 ldb4 l24")
        elif room == 36 and r("room_flip") and r("masks") <= 4:
            self.play("10 ldb4 la7 l10 lba16 l2 lb16 l2 ldb4 la9")
        if room == 27 and r("masks") <= 3:
            self.play("6 da145 6")
        if room in (60, 78):
            self.step("", 4)
        if room == 19:
            self.step(("l" if r("room_flip") else "r")+"db", 5)
        if room == 59:
            self.step("b", 20)
        if room == 72 and r('run_smoke_area') and r('room_flip'):
            # Stay above both acolytes on the way back to the Hall lamp.
            self.play('l34 lb22 l2 ldb4 l24')
            return self.exit()
        if room in (21, 45):
            # Alternate sides of the stair. Stay on the inside of each shelf.
            for (lo, hi, y), aim in zip(self.platforms(), (6, 3, 7, 4, 8, 6)):
                self.land(max(lo, min(hi, aim)), y)
        if room in (3, 5, 6):
            shelves = self.platforms()
            if room == 6:
                for lo, hi, y in reversed(shelves):
                    if lo <= 6 <= hi:
                        self.land(6, y)
            if room == 3:
                lo, hi, y = max(shelves, key=lambda s: s[1]-s[0])
                self.land(lo+1, y)
            self.land({3: 7, 5: 4, 6: 6}[room], self.grid().h-2)
        if room == 39:
            # Catch the projecting edge of the middle shelf from below.
            lo, _, y = self.platforms()[1]
            self.move(self.target(lo-1), y*16)
        if room in STEPS:
            for x, y in STEPS[room]:
                if room == 20 and x == 10:
                    d = self.steer(self.target(x))
                    self.step(d + "b", 10)
                    self.step(d, 2)
                    self.step(d + "db", 3)
                self.land(x, y, jump=room in (19, 51))
        if room == 63:
            self.play("6 db3 18")
        if room == 71:
            for x in (3, 9):
                self.land(x, 6)
                self.step(('l' if r('room_flip') else 'r')+'db', 5)
        if room == 0:
            lo, hi, y = self.platforms()[0]
            self.land(lo+1, y)
            self.fight()
        if kind in (k.AMBUSH, k.SHRINE):
            if r("run_smoke_area") and room in (28, 62):
                self.step("", 4 if room == 28 else 8)
            if room == 44:
                if r("masks") == 4:
                    self.step("", 4 if r("glow") else 50)
                self.land(4, 11)
                self.play("a5 9 a6 10 a6 12")
                # The divider reaches the floor. Finish the entry bank before
                # crossing it, or a lunger can survive below the far lip.
                for _ in range(0 if self.progress else 600):
                    near = [a for a in self.actors(*range(1, k.SMOKE))
                            if (a[1]-self.target(6)) * (self.target(4)-self.target(6)) > 0]
                    if not near:
                        break
                    _, tx, ty, *_ = near[0]
                    d = self.steer(tx, 14)
                    if (r('face') == 0) != (tx > r('px')):
                        d = self.steer(tx, 0)
                    self.step(d + ('u' if ty < r('py')-18 else '') + self.slash())
                self.land(1, 8)
                self.land(3, 6)
                self.land(6, 5)
                self.land(8, 11)
            if room == 62:
                d = self.steer(100)
                self.step(d+'db', 5)
                self.step(d, 20)
            if self.progress and room == 79:
                self.play("da179 7" if r("room_flip") else "da165 10")
            if room == 27:
                self.step("", 24)
            if kind == k.AMBUSH and room not in (10, 79, 80) and r("masks") <= 3 and r("glow") >= 6:
                self.play("5 da65 6 da65 5")
            self.fight()
            if room == 42 and r("masks") <= 2:
                self.play("20 da140 5")
            if kind == k.SHRINE:
                bit = 1 << (r('run_area') - 1)
                if not r('abilities') & bit:
                    _, x, y, *_ = self.actors(k.K['gift'])[0]
                    if room == 28 and r('py') < 113:
                        self.land(8, 9, attack=False)
                    if room == 44 and r('py') < y:
                        # Drop through the shelf beside the fountain, then walk
                        # under the stone ceiling to the wings.
                        self.land(8, 11, attack=False)
                    self.move(x, y, False)
                    self.step('', 8)
                assert r('abilities') & bit, self.state()
                self.log('touch gift', bit, 'abilities', r('abilities'))
            if room in (43, 44) and r("masks") <= 3:
                self.play("6 da145 6")
        if self.progress and room == 79:
            self.play("25 da150 5")
        if room == 80:
            self.play('30 da152 10')
            if abs(self.r('px')-self.target(12)) < 50:
                return self.exit()
            if r("run_wins") and not r("run_smoke_area"):
                self.take(k.WEAPON)
                assert r("blade") != 0
            self.land(3, 7)
            self.land(6, 5)
            self.land(10, 7, jump=True)
        if kind == k.LAMPS and recover:
            for i in count() if self.progress else range(80):
                if not r("run_smoke_here"):
                    break
                if i >= 20 and i % 10 == 0 and self.progress and self.actors(k.SMOKE):
                    _, x, y, *_ = self.actors(k.SMOKE)[0]
                    self.recover(x, y, True, chase=True)
                else:
                    self.play('ua4 8' if room == 31 else 'a4 9')
            assert not r("run_smoke_here") and not r('run_smoke_area'), self.state()
            assert self.wax() >= before + held and self.wax("smoke_wax") == 0
            self.log('smoke returned', held, 'wax')
            if self.progress and self.actors(k.WEAPON):
                self.step('', 32)
                self.take(k.WEAPON)
                self.log('smoke pickup, gear', r('blade'), r('ember'))
            elif not self.progress and r('smoke_blade') != 0:
                self.step('', 32)
                self.take(k.WEAPON)
                assert self.equipment()[:3] == self.equipment(smoke=True)[:3]
                self.log('recovered blade, level, tempers', self.equipment()[:3])
        if kind == k.LAMPS:
            self.take(k.LAMP)
            if self.progress and not r('resting'):
                # A weapon can intercept Up. Stand at the edge of the lamp's
                # wider interaction range and leave the swapped weapon behind.
                _, x, y, *_ = self.actors(k.LAMP)[0]
                for offset in (-16, 16):
                    self.move(x+offset, y, False)
                    self.play('6 u4 18')
                    if r('resting'):
                        break
            if self.progress and not r('resting'):
                self.warn('missed rest')
            else:
                assert r('resting') and (r('masks') == r('masks_max') or r('blade') == 7)
        if kind == k.BOSS:
            if self.cycles and room == 32:
                self.step("", 14)
            self.boss()
            if r('run_area') == 0:
                return
            if room == 66:
                self.land(11, 6)
                self.land(14, 9, jump=True)
        if kind == k.CHANDLER:
            self.take(k.K['gift'])
            self.log('shop, sold mask',r('run_sold'))
        if kind == k.REST:
            # The Cap prevents healing even at a lamp (make_whole).
            assert (r('masks') == r('masks_max') or r('blade') == 7) and not self.wax()
            if r('run_oils',2) == 255:
                self.take(k.K['gift'])
                assert r('run_oils') != 255
        self.exit()

    def campaign(self, delays=None):
        for _ in count() if self.progress else range(70):
            if delays and self.r('room') in delays:
                self.step('', delays[self.r('room')])
            self.room()
            if self.second and self.r('run_kind') == k.REST:
                assert self.r('lit') & 2 and self.r('layout') == 1
                self.log('Rootwell complete on layout two')
                return
            if self.r('run_wins'):
                return
        raise AssertionError(self.state())

    def gate(self, area):
        if area == 1:
            return self.exit(3)
        if area == 2:
            self.play("b18 2 b18 2 b16")
            self.land(5, 2)
            return self.exit(2)
        self.exit(1)
        if area == 5:
            self.land(5, 2)
            return self.exit(2)
        self.exit(1)
        if area == 3:
            return self.exit(3)
        self.play("r19 rb18 r2 rb18 r2 rb12 r20")
        self.exit(1)

    def equipment(self, smoke=False):
        base = 'smoke_blade' if smoke else 'blade'
        return tuple(self.r(base, i) for i in range(8))

    def die(self):
        r = self.r
        area = r('run_area')
        permanent = r('lit'), r('abilities'), self.wax('run_bank')
        seed = self.word('run_seed')
        held = self.wax()
        gear = self.equipment()
        node = r('run_node')
        self.log('waiting for lethal hit', permanent)
        for i in range(2000):
            if not r('masks'):
                break
            if area in (3, 5):
                self.step(self.steer(80 if area == 3 else 120))
            else:
                self.step(self.steer(r('room_right')//2) if i < 110 else '')
        assert not r('masks'), self.state()
        start = self.frames
        for _ in range(150):
            if self.page() == 13:
                break
            self.step()
        assert self.page() == 13
        self.play('12 a2 26')
        for _ in range(120):
            self.step('l')
            if r('room') == 84 and r('masks') and not r('resting') and r('px') < 99:
                break
        elapsed = self.frames - start
        if elapsed > 120:
            self.warn('restart over two seconds', elapsed)
        self.log('control after', elapsed, 'frames', 'smoke', self.wax('smoke_wax'), 'from', hex(seed))
        assert r('room') == 84 and r('px') < 99 and not r('resting')
        assert permanent == (r('lit'), r('abilities'), self.wax('run_bank'))
        assert not self.wax() and r('run_smoke_area') == area and self.wax('smoke_wax') == held
        assert self.equipment(smoke=True) == gear
        assert self.equipment() == (0, 1, 0, 0, 8, 1, 0, 0)
        assert r('run_shelf') == 16*area + node and self.word('run_seed') != seed
        assert r('run_oils') == 255 and not r('glow') and r('masks') == r('masks_max')
        self.step('', 12)
        self.power_off()
        self.play('95 s2 58')
        assert r('room') == 84 and r('run_smoke_area') == area
        assert self.wax('smoke_wax') == held and self.equipment(smoke=True) == gear
        assert permanent == (r('lit'), r('abilities'), self.wax('run_bank'))
        self.log('continued after death', area)

    def death_test(self, area):
        if area == 2:
            self.step('', 12)
        self.gate(area)
        assert self.r('run_area') == area
        if area == 5:
            self.room()
            forward = 'l' if self.r('room_flip') else 'r'
            self.play(f'{forward}a5 {forward}8 ' * 10)
        if area == 3:
            self.land(10, 11)
        self.die()
        if area in (2, 3, 5):
            self.step("", 8 if area == 5 else 1)
        if area == 5:
            # Spend the won cartridge's bank at the Crossing cabinet.
            self.exit(1)
            self.move(64, 112, False)
            self.play('6 u3 18')
            assert self.page() == 9
            self.play('a2 18 ' * 4 + 'b2 18')
            assert self.r('run_up') == 4
            self.land(5, 2)
            self.exit(2)
        else:
            self.gate(area)
        for _ in range(15):
            recover = self.r('run_smoke_here')
            self.room()
            if recover:
                return
        raise AssertionError('no smoke')
