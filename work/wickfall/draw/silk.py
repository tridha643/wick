"""Depth 5, the moth nest: a shaft hung with dusty silk, and what the moths left behind on it. Warm ochre-brown."""
from kit import *
from roots import palettes, rockset, strip, used, fit


def wall():
    """Sheets of silk gathered to the wall every 64 lines on both sides. Between the knots they belly out into the shaft."""
    p = Pic(128, 128)
    t = np.abs(np.sin(p.Y / 64 * np.pi)) ** .62
    far = p.X < 24 + 12 * np.abs(np.cos(p.Y / 64 * np.pi)) ** .62
    p.put(far, 2); p.put(p.X < 5 + 25 * t, 2)
    for w in (25, 17, 9.5, 3):
        x = p.X - (5 if w > 20 else 3.5 if w > 12 else 2) - w * t
        p.put((x < 0) & (x > -1.1), 1); p.put((x < -1.1) & (x > -2.2) & (t > .55), 3)
    return p.mirror()


def wings(p):
    """Four wings the size of sails, folded and pinned to the wall. Only wings: whoever wore them is long gone."""
    low = p.poly(smooth([(61, 44), (48, 62), (42, 84), (40, 100), (44, 112), (50, 109), (54, 121), (59, 108), (62, 92)]))
    top = p.poly(smooth([(62, 14), (57, 10), (50, 14), (40, 28), (29, 46), (19, 68), (15, 86), (18, 95), (24, 90), (30, 95), (35, 86), (42, 87), (46, 77), (53, 74), (59, 60)]))
    for w, veins in ((low, ([(59, 60), (53, 84), (52, 112)],)),
                     (top, ([(55, 14), (38, 46), (21, 90)], [(57, 18), (47, 50), (34, 86)], [(59, 24), (54, 48), (46, 74)]))):
        p.put(w, 1)
        for q in veins: p.put(p.stroke(q, .75) & w, 2)
        p.put(p.edge(w, -1, 0) | p.edge(w, 0, 1), 2)
    p.mirror()


def cocoon(p, x, y, top):
    """Wound threads, thick at the shoulder and thin at the end. A little light is left inside and shows between the threads."""
    p.put(p.rect(x - 1, top, 2, y - top + 6), 1)
    half = smooth([(x, y), (x - 6, y + 4), (x - 10.5, y + 14), (x - 10, y + 24), (x - 5, y + 34), (x, y + 40)])
    b = p.poly(half + [(2 * x - i, j) for i, j in half[::-1]])
    p.put(b, 1)
    d = np.hypot((p.X - x) / 9, (p.Y - y - 20) / 15)
    p.dith(b & (d < 1), 3, np.clip(1.1 - d, 0, .8))
    for k in range(5): p.put(b & (np.abs(p.Y - (y + k * 8 + 3) - ((p.X - x) / 10) ** 2 * -5) < .8), 1)
    p.put(p.edge(b, -1, -1) & (p.X < x) | p.edge(b, 1, -1) & (p.X > x), 2)


def web(p):
    """An orb web as wide as the shaft, and two cocoons hung from it."""
    cx, cy, n = 64, 40, 12
    a = np.arctan2(p.Y - cy, p.X - cx); r = np.hypot(p.X - cx, p.Y - cy)
    f = np.abs((a / (2 * np.pi / n) + .5) % 1 - .5) * 2           # 1 on a spoke, 0 halfway between two
    lines = (1 - f) * np.pi / n * r < .62
    for q in (8, 16, 25, 34): lines |= np.abs(r * (1 + .1 * (1 - f ** 2)) - q) < .6
    p.put(lines & (r < 35 + 5 * f), 1)
    cocoon(p, 40, 64, 56); cocoon(p, 88, 80, 56)


def place():
    plain, a, b = wall(), wall(), wall()
    wings(a); web(b)
    pics = [plain, a, b]
    return fit(dict(name='moth nest', back=[p.a for p in pics], backpal=[used(p, plain) for p in pics], rock=rocks(), side=sides(), deep=deeps(), pal=PAL), 124)


PAL = palettes((10, 8, 5), (6, 4, 3), (8, 6, 4), (12, 10, 7), (18, 14, 8), [(2, 1, 1), (7, 5, 3), (17, 14, 9), (26, 23, 15)])
PAL_DEEP = palettes((7, 5, 3), (4, 2, 2), (5, 4, 2), (10, 7, 4), (15, 9, 3), [(1, 1, 1), (7, 4, 2), (15, 9, 3), (28, 20, 9)])


def deep_place(): return dict(place(), name='moth nest, embers', pal=PAL_DEEP)


def rock(p, up, down, side, second):
    """Dark earth under a cloth of silk: it hangs from the lip in swags and comes to points below."""
    if side:
        p.a[:, 0] = [2, 2, 1, 2, 2, 2, 1, 2]; p.a[5, 1] = 1
    if down:
        p.a[7] = [2, 1, 1, 0, 0, 1, 1, 2]; p.a[6] = [1, 2, 1, 1, 1, 1, 2, 1]; p.a[5, 2:6] = 1
    if up:
        p.a[0] = 3
        p.a[1] = [3, 2, 2, 2, 2, 2, 2, 3]; p.a[2] = [2, 1, 1, 1, 1, 1, 1, 2]; p.a[3] = [2, 2, 1, 1, 1, 1, 2, 2]; p.a[4] = [0, 1, 2, 2, 2, 2, 1, 0]
        if second: p.a[5:7, 4] = 1; p.a[7, 4] = 2
    if not up and not down and not side and second: p.text(0, 0, '________ 1_______ _11_____ ___111__')


def rocks(): return rockset(rock)


def sides():
    p = Pic(8, 32)
    for y in range(32):
        w = 7 - int(round(2.4 * np.sin((y % 16) / 16 * np.pi)))
        p.a[y, w] = 2; p.a[y, max(0, w - 2)] = 1
    p.a[0, 7] = p.a[16, 7] = 3; p.a[15, 7] = p.a[31, 7] = 3
    return strip(p)


def deeps():
    p = Pic(8, 32)
    p.put(np.abs(p.X - 4 - 2 * np.cos(p.Y / 32 * 2 * np.pi)) < .6, 1)
    return strip(p)
