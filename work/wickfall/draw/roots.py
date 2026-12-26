"""Depth 2, the root shaft: roots thicker than the hero have grown down the well and split it. Black-green.

The five places below the old well share the helpers at the top. In all of them colours 0, 1 and 2 are the same in the wall and
prop palettes (wall, black shape, soft shade), so a prop can overlap the wall's shapes; only colour 3 changes."""
from kit import *


def dim(pal, k=.58): return [tuple(int(v * k) for v in c) for c in pal]


def palettes(wall, black, soft, pale, accent, rock, bar=None):
    """The eight palettes of a place. `accent` is colour 3 of a prop: its lit edge or its glow."""
    w, p = [wall, black, soft, pale], [wall, black, soft, accent]
    return [w, dim(w), rock, None, p, dim(p), [wall, (12, 6, 4), (31, 18, 5), (31, 29, 18)], [(1, 1, 3), (16, 4, 5), (31, 15, 6), (31, 30, 25)]]


def rockset(draw):
    """32 rock tiles from draw(p, up, down, left, second). A right edge is a left edge turned round, so it costs nothing."""
    def one(e, second):
        up, down, left, right = (e >> i & 1 for i in range(4))
        p = Pic(8, 8); draw(p, up, down, left or right, second)
        if left and right:
            q = Pic(8, 8); draw(q, up, down, 1, 1 - second); p.a[:, 4:] = q.a[:, :4][:, ::-1]
        elif right: p.a = p.a[:, ::-1].copy()
        return p.a
    return [one(e, s) for s in (0, 1) for e in range(16)]


def strip(p): return [p.a[i * 8 % p.h:i * 8 % p.h + 8] for i in range(8)]


def used(p, plain, extra=None):
    """PROP where a picture differs from the plain wall."""
    d = (p.a != plain.a).reshape(16, 8, 16, 8).any((1, 3))
    return np.where(d, PROP, WALL)


def flipv(p, top, h):
    """Make the lower half of h rows, from top, the upper half upside down."""
    p.a[top + h // 2:top + h] = p.a[top:top + h // 2][::-1]; return p


def fit(place, limit=122, say=False):
    """Make near twins among the background tiles the same, cheapest first, until the place fits."""
    flips = lambda t: (t, t[:, ::-1], t[::-1], t[::-1, ::-1])
    key = lambda t: min(f.tobytes() for f in flips(t))
    lum = np.array([[sum(c) for c in place['pal'][q]] for q in (WALL, PROP)], float)
    back, spent = place['back'], 0
    fixed = {key(t) for t in list(place['rock']) + list(place['side']) + list(place['deep'])}
    cells = [(n, y, x) for n in range(3) for y in range(16) for x in range(16)]
    cut = lambda n, y, x: back[n][y * 8:y * 8 + 8, x * 8:x * 8 + 8]
    while (n := count(place)) > limit:
        homes = {}
        for c in cells: homes.setdefault(key(cut(*c)), []).append(c)
        keys = [k for k in homes]
        pics = np.array([np.frombuffer(k, np.uint8).reshape(8, 8) for k in keys])
        best = None
        for i, k in enumerate(keys):
            if len(homes[k]) > 6 or k in fixed: continue
            tone = lum[int(any(place['backpal'][c[0]][c[1]][c[2]] == PROP for c in homes[k]))]
            for f in range(4):
                a = tone[flips(pics[i])[f]]
                d = np.abs(tone[pics] - a)
                # A changed pixel on the tile's rim breaks a line, so it counts double.
                w = np.ones((8, 8)); w[0] = w[7] = w[:, 0] = w[:, 7] = 2
                cost = (d * w).sum((1, 2)) * len(homes[k]); cost[i] = 1e9
                j = int(cost.argmin())
                if best is None or cost[j] < best[0]: best = (cost[j], i, j)
        _, i, j = best
        for c in homes[keys[i]]:
            t = cut(*c); g = min(flips(pics[j]), key=lambda q: np.abs(lum[1][q] - lum[1][t]).sum()); cut(*c)[:] = g
        spent += best[0]
        if say: print(n, best[0], homes[keys[i]][0])
    return place


# ---- the place ----

def wall():
    """Great roots down both sides, near ones wide and far ones thin, never at the same height left and right. Between them the
    shaft is empty. Everything here is its own mirror image about y 16 and 48, which halves the tiles."""
    p = Pic(128, 128)
    k = (p.Y - 16) / 64 * 2 * np.pi
    t, u = np.cos(k), np.cos(2 * k)
    p.put(np.abs(p.X - 37 - 6 * t + 1.5 * u) < 4.6 - 1.4 * t, 2)
    near = p.X < 19 - 5 * t + 2.5 * u
    p.put(near, 2); p.put(p.edge(near, 1, 0), 1)
    p.put((p.X < 9.5 - 4 * t + u) & (p.X > 7 - 5.5 * t), 1)
    p.put((np.abs(p.X - 14 + 5 * t - 2 * u) < .6) & (t < .6), 1)
    p.a[:, 64:] = np.roll(p.a[:, :64][:, ::-1], 32, 0)
    return p


def great(p):
    """One root as thick as a tower crosses the shaft from the left wall to the right one. Turned upside down it is the same."""
    line = [(-30, 12), (4, 15), (36, 28), (56, 48), (64, 64), (72, 80), (92, 100), (124, 113), (158, 116)]
    m = p.stroke(line, 15)
    fine = p.stroke([(44, 22), (68, 21), (92, 34), (104, 56)], 2.4, .7)
    p.put(fine & (p.Y < 64), 1); p.put(m, 1)
    for d, a, b in ((-6, 10, 60), (6, 18, 56)):
        p.put(p.stroke([(x + d * .7, y - d * .7) for x, y in line], .75) & (p.X > a) & (p.X < b), 2)
    p.a[64:] = p.a[:64][::-1, ::-1]


def pod(p, x, y, top):
    p.put(p.rect(x - 1, top, 2, y - top + 2), 1)
    b = p.ell(x, y + 9, 7.6, 9.4) | p.poly([(x - 4, y + 15), (x + 4, y + 15), (x, y + 23)])
    p.put(b, 1); p.put(p.ell(x, y + 9, 4.8, 6.2), 3); p.put(p.ell(x, y + 7.4, 5, 5.4), 2)


def husks(p):
    """Two seed husks, each longer than the hero is tall three times over, nodding from the great roots. They fell open long ago."""
    q = Pic(64, 128); q.a[:] = p.a[:, :64]
    stem = q.stroke([(12, 34), (18, 18), (32, 7), (44, 10), (48, 24)], 2.6, 1.3)
    q.put(stem, 1)
    side = [(48, 22), (41, 26), (35, 38), (33, 52), (35, 64), (32, 76), (27, 84)]
    shell = q.poly(smooth(side) + [(36, 82), (41, 73), (44, 80), (48, 90)] + [(96 - x, y) for x, y in [(44, 80), (41, 73), (36, 82)]] + smooth([(96 - x, y) for x, y in side[::-1]]))
    q.put(shell, 1)
    for d in (4, 9): q.put(q.stroke([(48 - d * .5, 30), (48 - d, 44), (48 - d * 1.05, 58), (48 - d * .9, 70)], .6) & shell, 2)
    q.a[24:, 48:] = np.where(shell[24:, 48:], q.a[24:, 32:48][:, ::-1], q.a[24:, 48:])
    q.put(q.edge(shell, -1, 0) | q.edge(shell, -1, -1) & (q.X < 48), 3)
    p.a[:, :64] = q.a; p.a[:, 64:] = np.roll(q.a[:, ::-1], 32, 0)


def place():
    plain = wall()
    a, b = wall(), wall()
    great(a); pod(a, 104, 54, 50)
    husks(b)
    pics = [plain, a, b]
    return fit(dict(name='root shaft', back=[p.a for p in pics], backpal=[used(p, plain) for p in pics], rock=rocks(), side=sides(), deep=deeps(), pal=PAL))


PAL = palettes((3, 7, 5), (1, 3, 3), (2, 5, 4), (5, 9, 6), (6, 12, 7), [(0, 1, 1), (3, 6, 4), (9, 14, 6), (21, 28, 13)])
PAL_DEEP = palettes((10, 8, 2), (3, 3, 1), (7, 6, 2), (13, 10, 3), (18, 14, 4), [(1, 1, 0), (6, 5, 1), (15, 13, 3), (30, 29, 14)])


def deep_place(): return dict(place(), name='root shaft, lit gold', pal=PAL_DEEP)


MOSS = [[3, 5, 4, 2, 2, 3, 4, 2], [2, 3, 6, 5, 3, 2, 3, 3]]


def rock(p, up, down, side, second):
    """Earth in the grip of moss: a bright turf on top, threads below, knuckles of root at the sides."""
    if side:
        p.a[:, 0] = 2; p.a[2:5, 0] = 1; p.a[2:5, 1] = 2
        if second: p.a[6, 0] = 1
    if down:
        p.a[7] = [1, 2, 1, 1, 0, 1, 2, 1] if not second else [1, 1, 2, 1, 1, 1, 0, 1]
        for x, n in ((1, 2), (6, 3)) if not second else ((2, 3), (4, 1)): p.a[7 - n:7, x] = 1
    if up:
        for x, n in enumerate(MOSS[second]):
            p.a[1:n, x] = 2; p.a[n - 1:n + 1, x] = 1
        p.a[0] = 3
        if side: p.a[1, 0] = 2
    if not up and not down and not side and second: p.text(0, 0, '________ ________ _11_____ ___11___ _____1__ _____1__')


def rocks(): return rockset(rock)


def sides():
    p = Pic(8, 32)
    w = [7, 7, 6, 6, 5, 5, 5, 6, 6, 7, 7, 7, 7, 6, 5, 4, 4, 5, 6, 7, 7, 7, 7, 7, 6, 6, 5, 5, 6, 6, 7, 7]
    for y in range(32):
        p.a[y, w[y]] = 2; p.a[y, w[y] - 1] = 1
        if w[y] == 7 and w[y - 1] < 7: p.a[y, 6:8] = 3
    return strip(p)


def deeps():
    p = Pic(8, 32)
    p.put(p.stroke([(5, -2), (3, 6), (5, 16), (3, 26), (5, 34)], .7), 1)
    return strip(p)
