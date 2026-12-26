"""Depth 1, the old well: a round brick shaft by moonlight, in the game's own indigo."""
from kit import *


def curve(p, x): return 9 * (1 - ((x - 64) / 64) ** 2)


def courses(p, hi=3, lo=1):
    """Rings of big stones round the inside of the shaft. They bend, and the stones narrow to the sides, so the wall is round."""
    c = curve(p, p.X)
    y = p.Y - c
    k = np.floor(y / 32).astype(int)
    f = y - k * 32
    p.put(f < 1, lo)
    ang = np.arcsin(np.clip((p.X - 64) / 66, -1, 1))
    for odd in (0, 1):
        for j in range(-4, 5):
            a = (j + .5 * odd) * .5
            x = 64 + 66 * np.sin(a)
            p.put((np.abs(p.X - x) < .55) & (k % 2 == odd) & (f > 1), lo)
    # The middle of the shaft catches the moon, the sides fall away.
    side = np.clip((np.abs(p.X - 64) - 38) / 26, 0, 1)
    p.a[(p.a == 0) & (p.bay < side * .8)] = 2


def arch(p, x, y, w, h):
    m = p.rect(x, y + w / 2, w, h - w / 2) | p.ell(x + w / 2, y + w / 2, w / 2)
    return m


def place():
    pics, pals = [], []
    for n in range(3):
        p = Pic(128, 128)
        courses(p)
        g = np.zeros((16, 16), int)
        if n == 1: g[2:13, 5:11] = PROP
        if n == 2: g[0:14, 3:6] = PROP; g[:, 11] = PROP
        # A prop's colours have no soft shade for the wall.
        p.a[(g.repeat(8, 0).repeat(8, 1) == PROP) & (p.a == 2)] = 0
        if n == 1:
            # A tall window on the night. It is far away: no sill, no handle.
            f, m = arch(p, 40, 16, 48, 88), arch(p, 45, 21, 38, 78)
            p.put(f, 1); p.put(p.edge(f, 0, -1) | p.edge(f, -1, 0) , 2)
            p.put(m, 2)
            moon = p.ell(70, 46, 8.5)
            p.put(moon, 3)
            for x, y in ((52, 40), (56, 62), (76, 66), (50, 74), (62, 30), (73, 83)): p.a[y, x] = 3
            hill = m & (p.Y > 86 + 3 * np.sin(p.X / 5))
            p.put(hill, 1)
            p.put((p.rect(62.5, 21, 3, 80) | p.rect(45, 56, 38, 3)) & m, 1)
        if n == 2:
            # Chains, and the bucket that hasn't been wound up for years.
            for x, top, end in ((36, 0, 74), (92, 0, 128)):
                for y in range(top, end, 8):
                    m = p.ell(x + .5, y + 2.5, 2.3, 3) & ~p.ell(x + .5, y + 2.5, .9, 1.6)
                    p.put(m, 1); p.put(p.rect(x, y + 5, 1, 4), 1)
            b = p.poly([(24, 82), (48, 82), (45, 106), (27, 106)])
            p.put(b, 1); p.put(p.ring(36, 84, 10, 1.6) & (p.Y < 84), 1)
            p.put(p.edge(b, 0, -1) | p.edge(b, -1, 0), 2); p.put(b & ((p.Y > 88) & (p.Y < 89) | (p.Y > 100) & (p.Y < 101)), 2)
        pics.append(p.a); pals.append(g)
    return dict(name='old well', back=pics, backpal=pals, rock=rocks(), side=sides(), deep=deeps(), pal=PAL)


INK, STONE, RIM = (1, 1, 3), (5, 5, 12), (19, 20, 31)
PAL = [
    [(4, 4, 11), (2, 3, 8), (3, 3, 9), (7, 8, 16)],
    [(2, 2, 7), (1, 1, 5), (2, 2, 6), (4, 4, 10)],
    [INK, STONE, (10, 10, 20), RIM],
    None,
    [(4, 4, 11), (2, 2, 6), (5, 6, 14), (14, 16, 25)],
    [(2, 2, 7), (1, 1, 4), (3, 4, 9), (8, 9, 15)],
    [(4, 4, 11), (12, 6, 4), (31, 18, 5), (31, 29, 18)],
    [(1, 1, 3), (16, 4, 5), (31, 15, 6), (31, 30, 25)],
]


def rock(e, second):
    """Black stone. Only its edges show: a bright lip above, drips below."""
    up, down, left, right = (e >> i & 1 for i in range(4))
    p = Pic(8, 8)
    if left: p.a[:, 0] = 2
    if right: p.a[:, 7] = 2
    if down:
        p.a[7] = 1
        for x, n in ((1, 1), (4, 2), (6, 1)) if not second else ((2, 2), (5, 1)): p.a[7 - n:7, x] = 1
    if up:
        p.a[0] = 3; p.a[1] = 2 if not second else [2, 2, 1, 2, 2, 2, 1, 2]
        for x, n in ((1, 2), (2, 4), (5, 1), (6, 3)) if not second else ((0, 1), (3, 3), (4, 2), (7, 1)): p.a[2:2 + n, x] = 1
        if left: p.a[0, 0] = 2
        if right: p.a[0, 7] = 2
    if not e and second: p.a[2, 1:6] = 1; p.a[3:5, 1] = 1
    return p.a


def rocks(): return [rock(e, s) for s in (0, 1) for e in range(16)]


def sides():
    """The left wall's face, 64 pixels of it: big blocks with a lit corner."""
    p = Pic(8, 64)
    for y in range(64):
        k = y % 32
        w = 7 if k not in (0, 31) else 5
        p.a[y, w] = 2 if k > 3 else 3
        p.a[y, w + 1:] = 0
        if k in (1, 2): p.a[y, 7] = 3
    p.a[1::32, 2:7] = 2; p.a[1::32, 5:7] = 3
    p.a[20, 0:4] = 1; p.a[44, 1:5] = 1
    return [p.a[i * 8:i * 8 + 8] for i in range(8)]


def deeps():
    p = Pic(8, 64)
    p.a[1::32, 4:] = 1; p.a[17::32, :5] = 1; p.a[17:25, 4] = 1; p.a[49:57, 4] = 1
    return [p.a[i * 8:i * 8 + 8] for i in range(8)]
