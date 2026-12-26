"""Depth 4, the flooded pipes: iron plates, drain mouths and the water that falls out of them. Deep teal."""
from kit import *
from roots import palettes, rockset, strip, used, fit


def wall():
    """The inside of a riveted iron tube, and a fat pipe down each side."""
    p = Pic(128, 128)
    c = 10 * (1 - ((p.X - 64) / 64) ** 2)
    y = (p.Y - c - 4) % 64
    p.put(y < 7, 2); p.put((y < 1) | (y > 6) & (y < 7), 1)
    for k in range(-1, 3):
        for x in (36, 44, 52, 60): p.put(p.rect(x - 1, np.floor(10 * (1 - ((x - 64) / 64) ** 2)) + 7 + 64 * k, 2, 2), 1)
    body = (p.X < 26) & (p.X > 5)
    p.put(p.X < 5, 1); p.put(body, 2)
    p.put(p.rect(5, 0, 1, 128) | p.rect(25, 0, 1, 128) | p.rect(21, 0, 1, 128), 1); p.put(p.rect(9, 0, 2, 128), 0)
    f = (p.Y % 64 > 32) & (p.Y % 64 < 46) & (p.X < 29)
    p.put(f, 2); p.put(p.edge(f, 0, 1) | p.edge(f, 0, -1) | p.edge(f, 1, 0) | f & (p.Y % 64 > 38) & (p.Y % 64 < 40), 1)
    return p.mirror()


def fall(p, cx, half, top, end):
    """A sheet of water that breaks into mist before it lands."""
    m = p.rect(cx - half, top, half * 2, end - top)
    u = np.abs(p.X - cx)
    p.put(m, 2)
    for k, (d, off, n) in enumerate(((.5, 0, 6), (3.5, 5, 5), (5.5, 2, 7), (8.5, 4, 4), (10.5, 0, 6), (13.5, 3, 6))):
        if d < half - 1: p.put(m & (np.abs(u - d) < .6) & ((p.Y + off) % 8 < n), 3)
    p.put(m & (u > half - 1), 1)
    fade = np.clip((p.Y - end + 24) / 24, 0, 1)
    p.a[m & (p.bay < fade)] = 0


def grate(p):
    """A drain mouth wide enough to swallow a tower, barred, with a river coming out of it."""
    cx, cy = 64, 48
    p.put(p.ell(cx, cy, 39.5), 1)
    p.put(p.ring(cx, cy, 39.5, 1.1), 2); p.put(p.ring(cx, cy, 31, 1.1), 3)
    for k in range(12):
        t = (k + .5) / 12 * 2 * np.pi
        p.put(p.ell(cx + 35.2 * np.cos(t), cy + 35.2 * np.sin(t), 1.6), 2)
    hole = p.ell(cx, cy, 28.5)
    d = np.hypot(p.X - cx, p.Y - cy) / 28.5
    p.put(hole, 2); p.dith(hole, 3, np.clip(1.15 - d * 1.1, 0, .8))
    for x in (-20, -10, 0, 10, 20): p.put(hole & p.rect(cx + x - 1.5, 0, 3, 128), 1)
    for y in (-13, 13): p.put(hole & p.rect(0, cy + y - 1.5, 128, 3), 1)
    p.a[8:48] = np.where(p.ell(cx, cy, 40)[8:48], p.a[48:88][::-1], p.a[8:48])
    fall(p, cx, 16, 66, 124)
    p.mirror()


def mouths(p):
    """Two smaller pipes that open into the shaft, one high, one low."""
    for cx, cy, end in ((48, 24, 84), (80, 56, 116)):
        p.put(p.ell(cx, cy, 19.5), 1); p.put(p.ring(cx, cy, 19.5, 1.1), 3); p.put(p.ring(cx, cy, 14.5, 1), 2)
        fall(p, cx, 8, cy + 6, end)


def place():
    plain, a, b = wall(), wall(), wall()
    grate(a); mouths(b)
    pics = [plain, a, b]
    return fit(dict(name='flooded pipes', back=[p.a for p in pics], backpal=[used(p, plain) for p in pics], rock=rocks(), side=sides(), deep=deeps(), pal=PAL))


PAL = palettes((2, 8, 10), (0, 3, 5), (1, 6, 8), (4, 11, 13), (6, 15, 16), [(0, 1, 2), (2, 7, 9), (7, 17, 17), (16, 26, 24)])
PAL_DEEP = palettes((7, 5, 12), (2, 1, 5), (5, 3, 9), (9, 7, 14), (13, 11, 20), [(1, 0, 3), (6, 4, 11), (14, 11, 22), (22, 20, 30)])


def deep_place(): return dict(place(), name='flooded pipes, drowned in violet', pal=PAL_DEEP)


def rock(p, up, down, side, second):
    """Worn iron with a wet lip. Slime runs down from it and ends in beads."""
    if side:
        p.a[:, 0] = 2; p.a[3 if second else 6, 0] = 1
    if down:
        p.a[6] = 1; p.a[7] = [2, 2, 1, 1, 2, 2, 2, 1]
    if up:
        p.a[0] = 3; p.a[1] = 2
        for x, n in ((1, 3), (2, 5), (5, 2), (6, 1)) if not second else ((0, 1), (3, 2), (4, 4), (7, 1)):
            p.a[2:2 + n, x] = 1
            if n > 2: p.a[1 + n, x] = 2
    if not up and not down and not side and second: p.a[3:5, 3:5] = 1


def rocks(): return rockset(rock)


def sides():
    p = Pic(8, 32)
    p.a[:, 7] = 2; p.a[:, 5] = 1
    p.a[14:18, 7] = 0; p.a[14:18, 6] = 2; p.a[13, 6:] = 3; p.a[18, 6:] = 3; p.a[19, 7] = 3
    p.a[3:5, 2:4] = 1; p.a[27:29, 2:4] = 1
    return strip(p)


def deeps():
    p = Pic(8, 32); p.a[15:17] = 1; p.a[3:5, 3:5] = 1; p.a[27:29, 3:5] = 1
    return strip(p)
