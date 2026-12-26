"""Depth 6, the snuffer's hall: the bottom of the well is a cathedral, and every candle in it is out. Black, grey and bone."""
from kit import *
from roots import palettes, rockset, strip, used, fit


def wall():
    """Bundled columns down both sides; pointed vaults spring from them, one under the other, into the dark."""
    p = Pic(128, 128)
    for k in range(-1, 3):
        y0 = 64 * k + 62
        p.put(p.stroke([(24, y0), (30, y0 - 22), (44, y0 - 42), (66, y0 - 55)], 2.2) & (p.X < 64), 2)
    p.put(p.X < 26, 2)
    for x, w in ((3, 1), (8, 2), (15, 1), (18, 1), (25, 1)): p.put(p.rect(x, 0, w, 128), 1)
    y = (p.Y - 62) % 64
    cap = (y < 6) & (p.X < 28)
    p.put(cap, 2); p.put(p.edge(cap, 0, -1) | p.edge(cap, 0, 1) | p.edge(cap, 1, 0), 1)
    return p.mirror()


def dead(p, x, foot, h, half):
    """A giant candle, cold, with its wax run down over the edge of its dish."""
    m = p.rect(x - half, foot - h, 2 * half, h) & ~p.rect(x + half - 3, foot - h - 1, 4, 3)
    m |= p.rect(x - half - 1, foot - 8, 2 * half + 1, 8) | p.rect(x - 1, foot - h - 4, 1, 5)
    dish = p.rect(x - half - 3, foot - 2, 2 * half + 6, 3) | p.rect(x - 2, foot, 4, 6)
    p.put(m | dish, 1)
    p.put(p.edge(m, -1, 0) & (p.X < x - half + 1) & (p.Y > foot - h) & (p.Y < foot - 3) | p.edge(m, 0, -1) & (p.Y > foot - h - 1) & (p.Y < foot - h + 3), 2)
    p.put(p.rect(x - half + 3, foot - h + 3, 2, h * .4) | p.rect(x + 1, foot - h + 3, 1, h * .6), 2)


def chandelier(p):
    """A hoop of iron nearly as wide as the shaft, on chains from the columns. Its candles are thicker than the hero, and cold."""
    def chain(a, b):
        n = int(np.hypot(b[0] - a[0], b[1] - a[1]) / 5)
        for i in range(n + 1): p.put(p.ell(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, 1.9), 1)
    chain((20, 2), (62, 20)); chain((62, 24), (18, 74))
    back = p.ell(64, 78, 47, 10) & ~p.ell(64, 80, 45, 9) & (p.Y < 78); p.put(back, 1)
    hub = p.ell(64, 22, 6, 7) | p.rect(62.5, 22, 3, 94); p.put(hub, 1); p.put(p.edge(hub, -1, 0) & (p.Y < 40), 2)
    dead(p, 24, 78, 26, 5); dead(p, 44, 84, 30, 5); dead(p, 64, 88, 36, 6)
    front = p.ell(64, 80, 48, 16) & ~p.ell(64, 75, 48, 15.5) & (p.Y > 79); p.put(front, 1); p.put(p.edge(front, 0, -1), 2)
    p.put(p.stroke([(20, 86), (30, 100), (48, 108), (62, 110)], 1.4), 1)
    drop = p.ell(64, 112, 7, 6) | p.poly([(60, 116), (68, 116), (64, 125)]); p.put(drop, 1); p.put(p.edge(drop, -1, -1) & (p.X < 64), 2)
    p.mirror()


def lancets(p):
    """Three tall windows with bone-white light behind them, and cold candles in front."""
    def lan(cx, half, top, foot):
        s = top + half * 2.6
        return p.rect(cx - half, s, 2 * half, foot - s) | p.ell(cx + half * 1.6, s, half * 2.6, half * 2.6) & p.ell(cx - half * 1.6, s, half * 2.6, half * 2.6) & (p.Y < s + 1)
    p.put(p.rect(32, 60, 64, 60), 0)                                  # no second vault between the windows
    for cx, half, top, foot in ((40, 7.5, 32, 120), (64, 10, 8, 120)):
        f, g = lan(cx, half, top, foot), lan(cx, half - 3, top + 6, foot - 3)
        p.put(f, 1); p.put(p.edge(f, -1, -1), 2); p.put(g, 3)
        p.put(g & p.rect(cx - .5 if cx < 64 else 63, 0, 1 if cx < 64 else 2, 128), 1)
        p.dith(g, 1, np.clip((p.Y - 70) / 50, 0, 1) * .95)
    p.mirror()


def place():
    plain, a, b = wall(), wall(), wall()
    chandelier(a); lancets(b)
    pics = [plain, a, b]
    return fit(dict(name="snuffer's hall", back=[p.a for p in pics], backpal=[used(p, plain) for p in pics], rock=rocks(), side=sides(), deep=deeps(), pal=PAL), 124)


PAL = palettes((7, 7, 8), (4, 4, 5), (5, 5, 6), (8, 8, 9), (16, 15, 13), [(1, 1, 1), (6, 6, 7), (17, 16, 15), (26, 25, 22)])


def rock(p, up, down, side, second):
    """Black marble, carved: a bone-white slab on top, a string of eggs under it, a fine line at every edge."""
    if side: p.a[:, 0] = 2; p.a[:, 2] = 1
    if down: p.a[7] = 1; p.a[5, 2 if side else 0:] = 1
    if up:
        p.a[0] = 3
        p.a[1] = 2; p.a[2] = 0; p.a[3] = [2, 1, 1, 2, 2, 1, 1, 2]; p.a[4] = [1, 2, 2, 1, 1, 2, 2, 1]
        if side: p.a[1, 0] = 3; p.a[2, 0] = 2; p.a[2:5, 1] = 0
    if not up and not down and not side and second: p.text(0, 0, '______1_ _____1__ ____1___ ____1___ ___1____')


def rocks(): return rockset(rock)


def sides():
    p = Pic(8, 32)
    p.a[:, 7] = 2; p.a[:, 5] = 1; p.a[:, 2] = 1
    p.a[12:20, 6:] = 0; p.a[12, 3:] = 3; p.a[13:19, 6] = 2; p.a[19, 3:] = 2; p.a[20, 7] = 3; p.a[15:17, 3:5] = 1
    return strip(p)


def deeps():
    p = Pic(8, 32); p.a[:, 1] = 1; p.a[:, 6] = 1; p.a[12:20] = 0; p.a[12] = 1; p.a[19] = 1
    return strip(p)
