"""A scripted player for Wickfall. Reads the well and the creatures, picks a way down, shoots what is below, stomps what it can."""
import heapq, random
from wf import *

SOFT = (1, 2, 5, 6)


class Bot:
    def __init__(s, g, seed=0, skill=1.0):
        s.g, s.r, s.skill = g, random.Random(seed), skill
        s.hold = 0
        s.plan = None
        s.was = 0
        s.stuck = 0
        s.last = None
        s.gift = s.r.randrange(3)

    def blocks(s, py):
        """Rows of 16 pixels from the candle's down: '.', '#', '='."""
        g = s.g
        top = py >> 4
        out = []
        raw = g.m[0xD000:0xD400]
        for r in range(10):
            row = raw[((top + r) & 15) * 64:][:20:2]
            out.append(['.' if t < 32 else '=' if t < 36 else '|' if t < 40 else '#' for t in row])
        return out

    def route(s, rows, x, feet, danger):
        """The columns to be in, row by row, cheapest first."""
        n = len(rows)
        best = {(0, x): 0}
        back = {}
        heap = [(0, 0, x)]
        while heap:
            cost, r, c = heapq.heappop(heap)
            if cost > best[(r, c)]:
                continue
            if r >= n - 1 or r >= 7:
                path = [(r, c)]
                while path[-1] in back:
                    path.append(back[path[-1]])
                return path[::-1]
            for dr, dc, price in ((0, -1, 1.0), (0, 1, 1.0), (1, 0, 1.0)):
                nr, nc = r + dr, c + dc
                if not 1 <= nc <= 8:
                    continue
                cell = rows[nr][nc]
                if cell in '#|':
                    continue
                if cell == '=':
                    price += 3 if dr else 4
                price += danger.get((nr, nc), 0)
                k = (nr, nc)
                if cost + price < best.get(k, 1e9):
                    best[k] = cost + price
                    back[k] = (r, c)
                    heapq.heappush(heap, (cost + price, nr, nc))
        return [(0, x)]

    def keys(s):
        g = s.g
        if g['state'] == 2:
            s.gift = s.r.randrange(3)
            return A if g['over_wait'] == 0 and g['frame'] % 24 < 3 else 0
        px, py, vy, cam = g['px'], g['py'], g['vy'], g['cam']
        ground, ammo, camp = g['ground'], g['ammo'], g['camp']
        if vy > 127:
            vy -= 256
        rel = lambda y: ((y - cam + 40) & 255) - 40
        me = rel(py)
        k = 0
        if camp and rel(g['camp_y']) >= me - 8:
            # Walk to a gift and take it.
            spot = (24, 72, 120)[s.gift]
            if ground:
                if abs(px - spot) > 6:
                    return RIGHT if px < spot else LEFT
                return B if g['frame'] % 12 < 3 else 0
        rows = s.blocks(py)
        danger = {}
        below = []
        for m in g.monsters():
            kind, mx, my = m[0], m[1], rel(m[2])
            if kind == 4:
                continue
            dy = my - me
            r, c = (dy + (py & 15) + 8) // 16, (mx + 8) // 16
            if kind == 3:
                for rr in (-1, 0, 1):
                    for cc in (-1, 0, 1):
                        danger[(r + rr, c + cc)] = 12 if not (rr or cc) else 5
            elif 0 <= r < 10:
                danger[(r, c)] = danger.get((r, c), 0) + (1 if s.skill > .5 else 0)
            if dy > 0:
                below.append((dy, abs(mx - px), kind, mx))
        for shot in range(10):
            b = g.at('b0', 40)[shot * 4:][:4]
            if b[0] == 6:
                r, c = (rel(b[2]) - me + (py & 15) + 8) // 16, (b[1] + 4) // 16
                for rr in range(-2, 1):
                    danger[(r + rr, c)] = danger.get((r + rr, c), 0) + 6
        here = min(8, max(1, (px + 8) // 16))
        path = s.route(rows, here, 0, danger)
        # Head for the column where the path next goes down.
        want = here
        drop = None
        for (r0, c0), (r1, c1) in zip(path, path[1:]):
            if r1 > r0:
                want, drop = c0, rows[r1][c1]
                if r0 > 0 or rows[1][c0] != '.' or True:
                    break
        goal = want * 16
        if abs(px - goal) > 1:
            k |= RIGHT if px < goal else LEFT
        else:
            s.jitter = 0
        # A crate below him in the way, before any rock.
        under = [rows[r][want] for r in range(1, 5)]
        first = next((c for c in under if c != '.'), '.')
        feet_crate = first == '=' and abs(px - goal) <= 5
        near = [b for b in below if b[1] < 14 and 14 < b[0] < 70 and b[2] != 7]          # shots bounce off an anvil
        spiky = [b for b in near if b[2] == 3]
        shoot = False
        if ground:
            s.hold = 0
            if feet_crate:
                k |= A if g['frame'] % 20 < 10 else 0
                s.was = k
                return k
            pos = (px, py)
            s.stuck = s.stuck + 1 if pos == s.last else 0
            s.last = pos
            if s.stuck > 30 and g['frame'] % 16 < 8:
                k |= A
            s.was = k
            return k
        if ammo:
            if spiky or (near and s.r.random() < .5 * s.skill):
                shoot = True
            if feet_crate:
                shoot = True
            if vy > 30 and near:
                shoot = True
        if shoot:
            # A held button keeps firing, but the first press must be new.
            if g['firing'] or not s.was & A:
                k |= A
        s.was = k
        return k
