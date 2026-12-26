"""Replan a missed jump from the cartridge's current collision cells."""
from collections import Counter
import ctypes
from heapq import heappop, heappush

import klib as k
import solve_rooms as solver


class Stuck(Exception):
    pass


class Progress:
    """New ground, actual damage dealt or an objective advanced. Loops don't count."""
    def __init__(self):
        self.visits = {}
        self.last = 0

    def check(self, game):
        r = game.r
        if not r('masks'):
            self.visits.clear()
            return
        # Returning to a side room should not restart the clock each time.
        room = (r('run_area'), r('run_node'), r('room'))
        self.seen = self.visits.setdefault(room, set())
        if r('ground'):
            self.mark(game.frames, ('footing', (r('px')+8)//16, r('py')//16))
        self.mark(game.frames, ('objective', r('waves'), r('ambush'), r('boss_phase'),
                                r('lit'), r('abilities'), r('run_smoke_here'), r('resting')))
        if r('boss_phase') == 2:
            self.mark(game.frames, ('boss', game.word('boss_hp')))
        for i in range(0x400, 0x4c0, 16):
            if 0 < game.mem[i] <= k.SMOKE:
                self.mark(game.frames, (r('waves'), i, game.mem[i], game.mem[i+4]))
        if game.frames - self.last >= 3600:
            raise Stuck

    def mark(self, frame, key):
        if key not in self.seen:
            self.seen.add(key)
            self.last = frame


def distance(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


class Detour:
    """Search reachable landings. Charge extra for repeating a failed approach."""
    def __init__(self, game, goal):
        self.goal = goal
        self.tried = Counter()
        self.game = game

    def next(self):
        g = self.game
        # See knight_rooms.blood. Open doors, smashed blocks and closed ambush
        # bars can differ from the pool. Each WRAM row has a 16-cell stride.
        room = g.grid()
        grid = [''.join('.-^vui'[v] if v < 6 else '#' if v == 128 else '~'
                        for v in g.mem[0x700+16*y:0x700+16*y+room.w]) for y in range(room.h)]
        live = solver.Room(room.name, room.area, room.kind, room.enter, room.leave, grid)
        space = solver.Space(live, g.r('abilities') & solver.WINGS, quick=True)
        buf = (ctypes.c_int * solver.NODES)()
        points = {(x, y) for x in range(0, 16*room.w, 16) for y in range(16, 16*room.h, 16)
                  if space.L.can_stand(x, y)}
        if not points:
            return self.goal
        start = min(points, key=lambda p: (distance(p, g.pos()), p))
        goal = min(points, key=lambda p: (distance(p, self.goal), p))
        if start == goal:
            return self.goal
        queue = [(0, start, start)]
        seen = set()
        while queue:
            cost, here, first = heappop(queue)
            if here in seen:
                continue
            seen.add(here)
            if here == goal:
                self.tried[start, first] += 1
                return first
            x, y = here
            # reach.c encodes standing nodes as row * 256 + pixel x.
            count = space.L.steps_from(y*16+x, buf)
            options = {(((n & 255)+8)//16*16, (n >> 8)*16) for n in buf[:count] if n < solver.LOW}
            options.update(((x-16, y), (x+16, y)))
            for to in options & points - seen:
                penalty = self.tried[here, to] * 100
                step = distance(here, to) + (24 if y != to[1] else 1)
                heappush(queue, (cost + step + penalty, to, to if here == start else first))
        return self.goal
