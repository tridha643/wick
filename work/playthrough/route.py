"""Steer between landings in the pool's original orientation. Coordinates in cells."""
import os
from pathlib import Path
import sys

import klib as k

WORK = Path(os.environ['WORK']) / 'work'
sys.path.extend([str(WORK / 'bosses-early/tests'), str(WORK / 'bosses-late/t')])
os.environ.setdefault('OUT', '/tmp')
from worm_hero import WormHero
from bell_hero import BellHero
from drain_hero import DrainHero
from fight import MothHero, SnufferHero

# Safe intermediate landings, in unmirrored room coordinates.
STEPS = {
    4: [(10, 6), (10, 8), (10, 10)],
    5: [(4, 12)],
    18: [(9, 10)],
    20: [(2, 6), (5, 4), (10, 4), (14, 4)],
    21: [(6, 12), (3, 10), (7, 8), (4, 6), (8, 4), (6, 2)],
    22: [(7, 6), (10, 3)],
    23: [(10, 6), (8, 4)],
    24: [(4, 12), (5, 9), (5, 7), (9, 5), (7, 2)],
    25: [(9, 8)],
    27: [(4, 5), (8, 4)],
    30: [(4.5, 5), (4, 7)],
    35: [(10, 11)],
    37: [(6, 5), (11, 3)],
    39: [(8, 6)],
    40: [(7, 6), (6, 10)],
    45: [(6, 11), (3, 10), (7, 8), (4, 6), (8, 4), (6, 2)],
    46: [(3, 11), (4, 9), (2, 6), (2, 3)],
    47: [(6, 11), (9, 9), (9, 6)],
    51: [(7, 5)],
    54: [(4, 7), (7, 5), (10, 7)],
    55: [(3, 11), (2, 9), (4, 7), (3, 5), (5, 4), (3, 2)],
    56: [(3, 12), (4, 9), (4, 7), (5, 4), (4, 2)],
    57: [(3, 5), (6, 4)],
    58: [(5, 7), (3, 5), (5, 3)],
    59: [(4, 8), (8, 6)],
    63: [(6, 10)],
    65: [(6, 7)],
    69: [(6, 10), (10, 7)],
    70: [(5, 6), (8, 5), (13, 6)],
    72: [(5, 5), (10, 7)],
    73: [(4, 6), (7, 5), (10, 5)],
    75: [(4, 6), (6, 4), (10, 4)],
    76: [(4, 7), (8, 7), (12, 7)],
    78: [(5, 8), (9, 6), (6, 4), (10, 2)],
}


class Route:
    def actors(self, *kinds):
        return [self.mem[i:i+5] for i in range(0x400, 0x4c0, 16) if self.mem[i] in kinds]

    def state(self):
        names = 'room px py ground inv masks glow resting waves ambush doors_on run_reward run_leave'
        return {n: self.r(n) for n in names.split()} | {'actors': self.actors(*range(1, 18))}

    def pos(self):
        return self.r('px'), self.r('py')

    def target(self, x):
        return int(self.r('room_right') - x * 16 if self.r('room_flip') else x * 16)

    def steer(self, x, margin=2):
        dx = x - self.r('px')
        return '' if abs(dx) <= margin else 'l' if dx < 0 else 'r'

    def slash(self):
        return 'a' if self.frames % 12 < 4 else ''

    def move(self, x, y, attack=True, jump=False):
        """Aim for this footing. Drop through thin shelves and flap near the apex."""
        t = 0
        for i in range(340):
            px, py = self.pos()
            d = self.steer(x)
            if not d and abs(py-y) < 5 and self.r('ground'):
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
        raise AssertionError(('missed landing', x, y, self.state()))

    def land(self, x, y, **kwargs):
        self.move(self.target(x), y*16, **kwargs)

    def fight(self):
        r = self.r
        start = self.frames
        for i in range(3000):
            living = self.actors(*range(1, k.SMOKE))
            if not living and not r('waves') and not r('ambush'):
                self.step('', 26)
                if r('run_kind') == k.AMBUSH and not self.seen_enemies:
                    self.warn('ambush without enemies')
                self.log('clear', self.frames-start, 'frames, offer', r('run_reward'))
                return
            x, y = self.pos()
            d = self.steer(r('room_right')//2, 14)
            if living:
                if i > 1300 and i % 200 == 0:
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
        raise AssertionError(('fight', self.state()))

    def take(self, kind):
        _, x, y, _, item = max(self.actors(kind), key=lambda a: a[2])
        self.move(x, y, False)
        self.play('6 u4 18')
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
        for _ in range(100):
            if r('boss_phase') == 2:
                break
            self.step(self.steer(120))
        assert r('doors_on') and r('mu_wait')
        hero = [None, WormHero, BellHero, DrainHero, MothHero, SnufferHero][area](self)
        for i in range(26000):
            if r('boss_phase') != 2 or not r('masks'):
                break
            if i % 900 == 0:
                self.log('boss hp', self.word('boss_hp'), 'song', r('mu_song'))
            hero.frame()
            self.step(''.join(key for key, name in self.buttons.items() if name in self.held))
        assert r('boss_phase') == 3 and not r('mu_wait'), self.state()
        if area == 5:
            for _ in range(3000):
                if r('run_wins') and r('page_up'):
                    break
                self.step()
            assert r('page_up') and r('run_wins')
            self.log('credits', r('mu_song'))
            self.play('60 s5 125')
            assert r('run_area') == 0 and r('room') == 84
            self.log('back in the Crossing')
            return
        self.step('', 690)
        assert self.wax()-before >= 60, self.state()
        self.log('boss down', i, 'frames')
        if not r('lit') & (1 << area):
            _, x, y, *_ = self.actors(k.GREAT)[0]
            self.move(x-3 if area == 3 else x-16, y, False)
            self.play('5 ra4 185')
        assert r('lit') & (1 << area) and not r('mu_wait')
        self.log('lamp lit')
        if area != 1:
            return
        self.land(3, 3, attack=False)
        self.land(5, 3, attack=False)
        direction = 'l' if r('room_flip') else 'r'
        for a, n in [("", 8), ("b", 18), ("", 14), ("b", 12), ("", 2), ("db", 3)]:
            self.step(direction+a, n)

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
        for i in range(500):
            if r('leave') or r('room') != room:
                break
            px, py = self.pos()
            d = 'lr'[side] if side < 2 else self.steer(x)
            if side == 3 and r('on_ledge') and not d:
                self.play('2 db3')
                continue
            if side == 2 or side < 2 and py > y+6:
                if i % 49 not in (18, 19, 35, 36):
                    d += 'b'
            self.step(d + (self.slash() if r('run_kind') in (k.FIGHT, k.ENTRANCE) else ''))
        self.step('', 35)
        assert r('room') != room and (r('run_area')+128 if dest >= 128 else r('run_node')) == dest, (room, dest, self.state())
        assert bool(r('mu_wait')) == (r('run_kind') != k.BOSS), self.state()

    def room(self):
        self.unstick()
        r = self.r
        room = r('room')
        kind = r('run_kind')
        if self.cycles and room in (84, 14, 15):
            before = room, r('run_node'), r('masks'), self.wax(), r('abilities'), r('lit')
            self.power_off()
            self.step('', 115)
            assert before == (r('room'), r('run_node'), r('masks'), self.wax(), r('abilities'), r('lit'))
            self.log('resumed', self.pos())
        if room == 84:
            return self.exit(3)
        if kind == k.FORK:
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
        if room == 59:
            self.step("b", 20)
        if room in STEPS:
            for x, y in STEPS[room]:
                if room == 20 and x == 10:
                    d = self.steer(self.target(x))
                    self.step(d + "b", 10)
                    self.step(d, 2)
                    self.step(d + "db", 3)
                self.land(x, y)
        if room == 63:
            self.play("6 db3 18")
        if room == 71:
            for x in (3, 9):
                self.land(x, 6)
                self.step(('l' if r('room_flip') else 'r')+'db', 5)
        if room == 0:
            self.land(10, 6)
            self.fight()
        if room == 9:
            self.land(4, 2)
            self.step(('l' if r('room_flip') else 'r')+'db', 4)
            self.land(9.5, 6, attack=False)
            self.land(8, 6)
            self.step(('r' if r('room_flip') else 'l')+'db', 4)
            self.land(3.5, 8)
            if r("run_wins"):
                self.land(3.5, 10)
            self.land(5, 10)
        if room == 3:
            self.land(5, 4)
            self.play('35 b1 26 da5 50')
            if self.r("py") == 64:
                self.land(5, 4, attack=False)
                self.play("15 b1")
                for _ in range(50):
                    if 53 <= r("py") < 64 and r("vy") < 128:
                        break
                    self.step()
                self.play("da4 45")
        if room in (1, 12):
            self.land(3, 6)
            self.land(7, 4, jump=True)
            if room == 1:
                self.land(11, 2)
        if kind in (k.AMBUSH, k.SHRINE):
            self.fight()
            if (room, self.visited[-2]) in ((10, 90), (26, 91)) and r('run_smoke_area') and self.wax() >= 25:
                # Turn back with the ambush purse. The first stall is on the upper shelf.
                self.step('', 80)
                self.exit(r('run_enter'))
                before, item = self.wax(), r('run_offer')
                price = int(bytes([r('run_prices'), r('run_prices', 1)]).hex())
                if r('room') == 90:
                    self.land(2, 7, attack=False)
                else:
                    self.land(7, 6)
                    self.play('10 b16 2 b14 2 b15 28')
                    self.land(4, 2, attack=False)
                self.play('5 u4 15')
                assert r('run_sold') & 1 and self.wax() == before-price
                assert r('blade' if item < 8 else 'ember') == item
                self.log('bought weapon', item, 'for', price)
                # Re-equip the Pin the purchase put on the floor.
                if r("room") == 90:
                    self.play("30 u4 15")
                    assert r("blade") == 0
                if r('room') == 91:
                    self.land(7, 2, attack=False)
                    self.play('5 db3 24')
                self.exit()
                assert r('room') == room and not r('waves')
            if kind == k.SHRINE:
                if room == 44:
                    self.land(1, 8)
                    self.land(3, 6)
                    self.land(6, 5)
                bit = 1 << (r('run_area')-1)
                if not r('abilities') & bit:
                    self.take(k.K['gift'])
                    assert r('abilities') & bit
            if room == 44:
                self.land(8, 11)
            if room == 62 and r("run_wins"):
                self.land(6, 6)
                if not r('run_smoke_area') and self.actors(k.WEAPON):
                    self.take(k.WEAPON)
                    assert r('blade') != 0
            if room == 28:
                self.land(8, 9)
        if room == 80:
            if r("run_wins") and not r("run_smoke_area"):
                self.take(k.WEAPON)
                assert r("blade") != 0
            self.land(3, 7)
            self.land(6, 5)
            self.land(10, 7, jump=True)
        if kind == k.LAMPS and recover:
            for _ in range(80):
                if not r("run_smoke_here"):
                    break
                self.play("a4 9")
            assert not r("run_smoke_here") and not r('run_smoke_area'), self.state()
            assert self.wax() == before + held and self.wax('smoke_wax') == 0
            self.log('smoke returned', held, 'wax')
            if r('smoke_blade') != 0:
                self.step('', 32)
                self.take(k.WEAPON)
                assert self.equipment()[:3] == self.equipment(smoke=True)[:3]
                self.log('recovered blade, level, tempers', self.equipment()[:3])
        if kind == k.LAMPS:
            self.take(k.LAMP)
            assert r('resting') and r('masks') == r('masks_max')
        if kind == k.BOSS:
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
            assert r('masks') == r('masks_max') and not self.wax()
            if r('run_oils',2) == 255:
                self.take(k.K['gift'])
                assert r('run_oils') != 255
            if room == 87:
                self.land(5, 8)
                self.land(7, 6)
                self.land(5, 4)
        self.exit()

    def campaign(self):
        for _ in range(70):
            self.room()
            if self.r('run_wins'):
                return
        raise AssertionError(self.state())

    def gate(self, area):
        if area == 1:
            return self.exit(3)
        if area == 2:
            self.land(9, 6)
            self.land(11, 4)
            self.land(9, 2)
            return self.exit(2)
        self.exit(1)
        if area == 5:
            self.land(2, 6)
            self.land(4, 4)
            self.land(7, 2)
            return self.exit(2)
        self.land(7, 8)
        self.exit(1)
        if area == 3:
            self.land(6, 8)
            return self.exit(3)
        self.land(7, 6)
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
        for _ in range(6000):
            if not r('masks'):
                break
            self.step(self.steer(120) if r('boss_phase') == 1 else '')
        assert not r('masks'), self.state()
        start = self.frames
        for _ in range(250):
            self.step('l')
            if r('room') == 84 and r('masks') and not r('resting') and r('px') < 195:
                break
        elapsed = self.frames - start
        if elapsed > 120:
            self.warn('restart over two seconds', elapsed)
        self.log('control after', elapsed, 'frames', 'smoke', self.wax('smoke_wax'), 'from', hex(seed))
        assert r('room') == 84 and r('px') < 195 and not r('resting')
        assert permanent == (r('lit'), r('abilities'), self.wax('run_bank'))
        assert not self.wax() and r('run_smoke_area') == area and self.wax('smoke_wax') == held
        assert self.equipment(smoke=True) == gear
        assert self.equipment() == (0, 1, 0, 0, 8, 1, 0, 0)
        assert r('run_shelf') == 16*area + node and self.word('run_seed') != seed
        assert r('run_oils') == 255 and not r('glow') and r('masks') == r('masks_max')
        self.step('', 12)

    def death_test(self, area):
        for trip in ('die', 'recover'):
            self.gate(area)
            assert self.r('run_area') == area
            for _ in range(15):
                if self.r('run_kind') == k.BOSS:
                    assert trip == 'die'
                    self.die()
                    break
                recover = self.r('run_smoke_here')
                self.room()
                if recover:
                    assert trip == 'recover'
                    return
            else:
                raise AssertionError(self.state())
        raise AssertionError('no smoke')
