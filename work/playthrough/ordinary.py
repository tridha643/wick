"""One cartridge, changing gear and missed presses. No retries or rewinds."""
from collections import Counter
import random

import klib as k
from recovery import Detour


class Died(Exception):
    pass


class Ordinary:
    active = False

    def step(self, keys='', count=1):
        if not self.active:
            return super().step(keys, count)
        # Drop a whole press, not just its first frame. Keep deliberate menu,
        # healing and scripted traversal sequences intact.
        if self.r('run_area') and count == 1 and not self.page():
            for button in 'ab':
                if button not in keys:
                    self.dropped.discard(button)
                elif self.buttons[button] not in self.held and button not in self.dropped:
                    self.presses[button] += 1
                    if not self.rng.randrange(8):
                        self.misses[button] += 1
                        self.dropped.add(button)
                if button in self.dropped:
                    keys = keys.replace(button, '')
        else:
            self.dropped.clear()
        super().step(keys, count)
        if not self.r('masks'):
            raise Died

    def recover(self, x, y, attack, side=None, chase=False):
        """Commit to one jump, then look again from wherever we landed."""
        path = Detour(self, (x, y))
        room = self.r('room')
        self.log('replan', (x, y), 'from', self.pos())
        start = self.frames
        while not self.r('leave') and self.r('room') == room:
            if chase and self.frames-start >= 180:
                return
            px, py = self.pos()
            if not self.r('ground'):
                self.step(self.steer(x) + (self.slash() if attack else ''))
                continue
            if abs(px-x) < 4 and abs(py-y) < 5 and side is None:
                return
            if side is not None and abs(px-x) < 12 and (
                    side < 2 and abs(py-y) < 10 or side == 2 and py <= 68 or side == 3 and py >= y-48):
                return
            tx, ty = path.next()
            drop = ty > py and self.r('on_ledge')
            jump = ty < py or (ty == py and abs(tx-px) > 24)
            if drop:
                self.play('2 db3')
            elif jump:
                self.step()
            for i in range(100):
                if self.r('leave') or self.r('room') != room:
                    return
                direction = self.steer(tx)
                press = jump and i < 38 and i not in (18, 19)
                self.step(direction + ('b' if press else '') + (self.slash() if attack else ''))
                if self.r('ground') and (not direction or i >= (7 if jump or drop else 20)):
                    break

    def stands(self, page):
        # Each gift's private bytes hold its slot, icon and interaction type.
        return [self.mem[0x400+i:0x405+i] for i in range(0, 192, 16)
                if self.mem[0x400+i] == k.K['gift'] and self.p.memory[0xdd02+i] == page]

    def cabinet(self):
        stands = self.stands(5)
        if not stands or self.wax('run_bank') < 60:
            return
        _, x, y, *_ = stands[0]
        if self.r("room") == 87:
            self.land(7, 7, attack=False)
            direction = self.steer(x)
            self.step(direction+"b", 10)
            self.step(direction, 2)
            self.step(direction+"db", 4)
        self.move(x, y, False)
        self.play('6 u3 18')
        if self.page() != 9:
            self.warn('missed cabinet', self.page())
            if self.page() is not None:
                self.play('b3 20')
            return
        bank = self.wax('run_bank')
        levels = [self.r('run_up', i) for i in range(8)]
        for upgrade in (0, 4, 1, 7, 2, 5, 6, 3):
            for _ in range(8):
                if self.p.memory[k.SYM['pg_choice']] == upgrade:
                    break
                self.play('r2 13')
            self.play('a2 18')
        self.play('b2 18')
        assert self.page() is None
        bought = [(i, self.r('run_up', i)) for i, level in enumerate(levels)
                  if self.r('run_up', i) != level]
        self.log('cabinet bought', bought, 'cost', bank-self.wax('run_bank'), 'bank', self.wax('run_bank'))

    def take(self, kind):
        if kind != k.K['gift']:
            return super().take(kind)
        shop = self.r('run_kind') == k.CHANDLER
        options = self.stands(2 if shop else 4)
        if shop:
            options = [a for a in options if a[4] < 16]
        if not options:
            return
        _, x, y, _, item = options[0]
        self.move(x, y, False)
        before = self.wax()
        self.play('6 u3 18 a3 18')
        if self.page() is not None:
            self.play('b3 20')
        assert self.page() is None
        self.log('shop' if shop else 'oil', item if shop else [self.r('run_oils', i) for i in range(3)],
                 'cost', before-self.wax(),
                 'gear', self.r('blade'), self.r('ember'))

    def loot(self):
        x, y = self.pos()
        weapons = [a for a in self.actors(k.WEAPON) if abs(a[2]-y) <= 6
                   and a[4] not in (self.r('blade'), self.r('ember'))]
        if not weapons:
            return
        _, tx, _, _, item = min(weapons, key=lambda a: abs(a[1]-x))
        # Walk to the nearest drop on this floor. Turn back at a drop-off.
        for _ in range(90):
            if abs(self.r('px')-tx) < 9:
                self.play('5 u3 16')
                self.log('pickup', item, 'gear', self.r('blade'), self.r('ember'))
                break
            if not self.r('ground') or self.r('leave'):
                break
            self.step(self.steer(tx))

    def exit(self, side=None):
        kind = self.r('run_kind')
        if kind in (k.FIGHT, k.AMBUSH, k.SHRINE) and not self.r('leave'):
            self.loot()
        if kind == k.REST:
            self.cabinet()
            # After two deaths, try the other route out of Rootwell.
            if self.r('room') == 87 and sum(self.deaths.values()) >= 2 and self.r('run_smoke_area') == 2:
                side = next((s for s in range(4) if self.r('run_exits', s) == 131), side)
        return super().exit(side)

    def restart(self):
        self.active = False
        for _ in range(160):
            if self.page() == 13:
                break
            self.step()
        assert self.page() == 13
        self.play('12 a2 26')
        elapsed = None
        for _ in range(120):
            self.step('r')
            if self.r('room') == 84 and self.r('masks') and not self.r('resting'):
                if self.r('px') > 99 and elapsed is None:
                    elapsed = self.frames-self.lethal_frame
                if self.r('px') > 118:
                    break
        assert elapsed is not None and self.r('px') > 118
        self.log('control after', elapsed, 'frames, bank', self.wax('run_bank'),
                 'smoke', self.wax('smoke_wax'))
        self.step('', 12)

    def attempts(self, start, limit):
        self.rng = random.Random(start)
        self.dropped = set()
        self.presses, self.misses = Counter(), Counter()
        self.opening(start)
        for n in range(1, limit+1):
            self.log('attempt', n, 'lit', self.r('lit'), 'bank', self.wax('run_bank'))
            if self.r('run_met') & 2:
                self.exit(1)
                self.cabinet()
                self.exit(0)
            self.active = True
            try:
                self.gate(next(area for area in (5, 4, 2, 1) if self.r('run_gates') & (1 << area)))
                self.campaign()
            except Died:
                self.log('death on attempt', n, 'lit', self.r('lit'))
                self.restart()
            else:
                self.log('won on attempt', n)
                break
        self.log('rolls', self.rolls, 'misses', dict(self.misses), 'presses', dict(self.presses))
