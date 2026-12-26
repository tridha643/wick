"""Depth 3, the bell shaft: a tower turned inside out, one rope down the middle of it all, dusk in the windows. Plum and rose."""
from kit import *
from roots import palettes, rockset, strip, used, fit


def wall():
    """Slim columns in clusters down both sides, a stone ring round the shaft every 64 lines, and the rope."""
    p = Pic(128, 128)
    p.put(p.X < 20, 2)
    for x, w in ((4, 1), (9, 1), (13, 1), (19, 1)): p.put(p.rect(x, 0, w, 128), 1)
    y = (p.Y - 9 * (1 - ((p.X - 64) / 64) ** 2) - 6) % 64
    p.put((y < 9) & (p.X >= 20), 2); p.put((y < 1) | (y > 8) & (y < 9), 1)
    p.put((y > 3) & (y < 4) & (p.X < 20), 1)
    rope(p)
    return p.mirror()


def rope(p):
    r = p.rect(61, 0, 3, 128)
    p.put(r, 1); p.put(r & ((p.Y + (p.X - 61) * 3) % 16 < 3), 2)


def far_bell(p, x, y, r, top):
    """The same bell, a long way back in the dark."""
    b = p.poly(smooth([(x, y), (x - .45 * r, y + .15 * r), (x - .6 * r, y + r), (x - r, y + 1.6 * r)]) + smooth([(x + r, y + 1.6 * r), (x + .6 * r, y + r), (x + .45 * r, y + .15 * r), (x, y)]))
    p.put(b | p.ell(x, y + 1.75 * r, r * .24) | p.rect(x - 1, top, 2, y - top + 1), 2)


def bell(p):
    """A bell the size of a house, hung on the rope that goes on down to the next one, and others far behind it."""
    out = [(64, 20), (53, 21), (46, 26), (43, 34), (41, 50), (38, 64), (32, 76), (22, 86), (20, 92), (64, 92)]
    b = p.poly(smooth(out[:-2], 8) + out[-2:]) | p.ell(64, 18, 7, 6)
    clap = p.rect(61, 90, 6, 10) | p.ell(64, 103, 9, 8)
    p.put(clap, 1); p.put(b, 1)
    for y, h in ((30, 1), (34, 1), (72, 1), (75, 1), (87, 1)): p.put(b & p.rect(0, y, 128, h), 2)
    p.put(p.stroke([(51, 38), (49, 52), (46, 66)], 1.3) & b, 2)
    p.put(p.edge(b, -1, 0) | p.edge(b, 0, -1) & (p.X < 58), 3)
    p.mirror()
    q = wall(); far_bell(q, 36, 98, 12, 92); far_bell(q, 96, 28, 9, 12)
    near = b | clap; near |= near[:, ::-1]
    p.a[~near] = q.a[~near]


def windows(p):
    """Two lancets on the evening sky, each as tall as a tower."""
    def lancet(cx, half, top, foot): return p.rect(cx - half, top + half * 1.7, 2 * half, foot - top - half * 1.7) | p.ell(cx + half * .9, top + half * 1.7, half * 1.9) & p.ell(cx - half * .9, top + half * 1.7, half * 1.9) & (p.Y < top + half * 1.8)
    f, g = lancet(40, 16, 16, 112), lancet(40, 12, 22, 108)
    p.put(f, 1); p.put(p.edge(f, -1, -1) & (p.X < 40), 2)
    p.put(g, 3)
    p.dith(g, 2, np.clip((84 - p.Y) / 64, 0, .85))
    p.put(p.rect(39, 0, 2, 128) & g, 1)
    for s in (0, 1):
        x = (34, 46)[s]
        p.put(g & (p.Y > 44) & (p.Y < 52) & ~p.ell(x, 53, 5, 7.5), 1)
    p.put(p.ring(40, 39, 5.5, 1.4), 1)
    p.put(g & p.rect(0, 74, 128, 2), 1)
    p.a[:, 40:56] = p.a[:, 24:40][:, ::-1]
    p.mirror()


def place():
    plain, a, b = wall(), wall(), wall()
    bell(a); windows(b)
    pics = [plain, a, b]
    return fit(dict(name='bell shaft', back=[p.a for p in pics], backpal=[used(p, plain) for p in pics], rock=rocks(), side=sides(), deep=deeps(), pal=PAL))


PAL = palettes((9, 5, 11), (4, 2, 7), (7, 4, 9), (12, 7, 14), (18, 10, 17), [(2, 1, 3), (8, 4, 9), (17, 10, 15), (28, 18, 23)])
PAL_DEEP = palettes((4, 7, 12), (1, 2, 6), (3, 5, 10), (6, 10, 14), (9, 14, 18), [(1, 1, 3), (3, 6, 10), (8, 14, 18), (19, 25, 28)])


def deep_place(): return dict(place(), name='bell shaft, frost', pal=PAL_DEEP)


def rock(p, up, down, side, second):
    """Black stone in bronze trims: a bright lip, a thin band under it, small arches along the bottom."""
    if side:
        p.a[:, 0] = 2
        if second: p.a[3, 0:3] = 2; p.a[4, 0] = 0
    if down:
        p.a[7] = [1, 2, 2, 1, 1, 2, 2, 1]; p.a[6] = [2, 0, 0, 2, 2, 0, 0, 2]; p.a[5] = 1
    if up:
        p.a[0] = 3; p.a[1] = 2; p.a[3] = 1
        p.a[4] = [1, 0, 0, 1, 1, 0, 0, 1]
        if side: p.a[1:3, 0] = 2; p.a[1, 1] = 3
    if not up and not down and not side and second: p.a[2, 1:6] = 1; p.a[6, 3:8] = 1


def rocks(): return rockset(rock)


def sides():
    """Bronze collars on the shaft's own edge."""
    p = Pic(8, 32)
    p.a[:, 6] = 2; p.a[:, 4] = 1
    p.a[4:11, 7] = 2; p.a[4, 5:] = 3; p.a[5, 7] = 3; p.a[10, 5:] = 2; p.a[7, 5:7] = 1
    return strip(p)


def deeps():
    p = Pic(8, 32); p.a[7, 2:] = 1; p.a[23, :5] = 1
    return strip(p)
