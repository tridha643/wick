"""Steer between landings in the pool's original orientation. Coordinates in cells."""
import os
from pathlib import Path
import sys

import klib as k

WORK = Path(os.environ['WORK']) / 'work'
sys.path.extend([str(WORK / 'bosses-early/tests'), str(WORK / 'bosses-late/t')])
from worm_hero import WormHero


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
        return 'b' if self.frames % 12 < 4 else ''

    def move(self, x, y, attack=True, jump=False):
        """Aim for this footing. Drop through thin shelves and flap near the apex."""
        t = 0
        for i in range(340):
            px, py = self.pos()
            d = self.steer(x)
            if not d and abs(py-y) < 5 and self.r('ground'):
                return
            if self.r('leave') or not self.r('masks'):
                break
            keys = d
            if self.r('ground') and t <= 0:
                if py < y and self.r('on_ledge') and abs(px-x) < 14:
                    self.play('2 da3')
                    continue
                if py > y+6 or jump or (i % 100 == 99 and d):
                    t = 38
                    jump = False
            if t > 0:
                if t not in (19, 20):
                    keys += 'a'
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
                self.log('clear', self.frames-start, 'frames, offer', r('run_reward'))
                return
            x, y = self.pos()
            d = self.steer(r('room_right')//2, 14)
            if living:
                _, tx, ty, _, hp = min(living, key=lambda a: abs(a[1]-x)+abs(a[2]-y))
                d = self.steer(tx, 20)
                if (r('face') == 0) != (tx > x) and tx != x:
                    d = self.steer(tx, 0)
                if ty < y-20 and abs(tx-x) < 17:
                    d += 'u'
                if (ty < y-37 or i % 190 in range(18)) and i % 60 < 18:
                    d += 'a'
                if ty > y+18 and r('on_ledge') and i % 20 == 0:
                    self.play('2 da3')
                    continue
            self.step(d+self.slash())
            if not r('masks'):
                break
        raise AssertionError(('fight', self.state()))

    def take(self, kind):
        _, x, y, _, item = self.actors(kind)[0]
        self.move(x, y, False)
        self.play('6 u4 18')
        self.log('take', kind, item, 'abilities', self.r('abilities'))

    def boss(self):
        r = self.r
        area = r('run_area')
        assert not r('mu_wait')
        before = self.wax()
        for _ in range(100):
            if r('boss_phase') == 2:
                break
            self.step(self.steer(120))
        assert r('doors_on') and r('mu_wait')
        hero = WormHero(self)
        for i in range(15000):
            if r('boss_phase') != 2 or not r('masks'):
                break
            if i % 900 == 0:
                self.log('boss hp', self.word('boss_hp'), 'song', r('mu_song'))
            hero.frame()
            self.step(''.join(key for key, name in self.buttons.items() if name in self.held))
        assert r('boss_phase') == 3 and not r('mu_wait'), self.state()
        self.step('', 690)
        assert self.wax()-before == 60, self.state()
        self.log('boss down', i, 'frames')
        if not r('lit') & (1 << area):
            _, x, y, *_ = self.actors(k.GREAT)[0]
            self.move(x-16, y, False)
            self.play('5 rb4 185')
        assert r('lit') & (1 << area) and not r('mu_wait')
        self.log('lamp lit')
        self.land(3, 3, attack=False)
        self.land(5, 3, attack=False)
        direction = 'l' if r('room_flip') else 'r'
        for a, n in [("", 8), ("a", 18), ("", 14), ("a", 12), ("", 2), ("da", 3)]:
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
                self.play('2 da3')
                continue
            if side == 2 or side < 2 and py > y+6:
                if i % 49 not in (18, 19, 35, 36):
                    d += 'a'
            self.step(d + (self.slash() if r('run_kind') in (k.FIGHT, k.ENTRANCE) else ''))
        self.step('', 35)
        assert r('room') != room and (r('run_area')+128 if dest >= 128 else r('run_node')) == dest, (room, dest, self.state())
        assert bool(r('mu_wait')) == (r('run_kind') != k.BOSS), self.state()

    def room(self):
        self.unstick()
        r = self.r
        room = r('room')
        kind = r('run_kind')
        if room == 84:
            return self.exit(3)
        if room == 0:
            self.land(10, 6)
            self.fight()
        if room == 9:
            self.land(4, 2)
            self.step(('l' if r('room_flip') else 'r')+'da', 4)
            self.land(9.5, 6)
            self.land(8, 6)
            self.step(('r' if r('room_flip') else 'l')+'da', 4)
            self.land(3.5, 8)
            self.land(5, 10)
        if room == 3:
            self.land(5, 4)
            self.play('35 a1 26 db5 50')
        if room == 12 or room == 1:
            self.land(3, 6)
            self.land(7, 4, jump=True)
            if room == 1:
                self.land(11, 2)
        if kind == k.AMBUSH or kind == k.SHRINE:
            self.fight()
            if kind == k.SHRINE:
                self.take(k.K['gift'])
                assert r('abilities') & 1
        if kind == k.LAMPS:
            self.take(k.LAMP)
            assert r('resting') and r('masks') == r('masks_max')
        if kind == k.BOSS:
            self.boss()
        if kind == k.REST:
            assert r('masks') == r('masks_max') and not self.wax()
            self.take(k.K['gift'])
            assert r('run_oils') != 255
            return
        self.exit()

    def rootwell(self):
        for _ in range(15):
            rest = self.r('run_kind') == k.REST
            self.room()
            if rest:
                return
        raise AssertionError(self.state())
