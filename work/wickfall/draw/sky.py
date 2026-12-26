"""Below depth 10, the night: the well has no bottom, and he falls out of it into the sky. Blue that is almost black, and silver.

Colour 3 is the only one that changes between the two palettes: in the wall's it is the aurora and the stars, in the prop's the moon.
The first and last 8 lines of every wall are empty sky, so any of the three can follow any other.
In the rock's palette colour 1 is the sky itself: the last bricks have gaps, and the night shows through them."""
from kit import *
from roots import palettes, rockset, strip, fit


def moon(p):
    """The moon, so near that the shaft can't hold it. Its quarters are one quarter turned round."""
    cx, cy, r = 80, 64, 46
    p.put(p.ell(cx, cy, r + 9), 2)
    disc = p.ell(cx, cy, r); p.put(disc, 3)
    for q in ([(48, 45), (55, 33), (66, 30), (74, 35), (84, 34), (88, 41), (81, 48), (77, 57), (67, 60), (60, 53), (52, 54)],
              [(100, 50), (108, 46), (115, 55), (114, 68), (107, 73), (102, 65)]):
        p.put(p.poly(smooth(q + q[:1], 8)) & disc, 2)
    stars(p, (12, 20), (19, 100), (28, 60), (11, 75), (43, 12), (60, 116))


def ribbon(p, y0, start):
    """A band of light as long as the sky, twisted once in the middle: its bright hem is below on one side and above on the other.
    Turned half round about its middle it's the same. `start` is where along it the wall begins, so a second one costs nothing."""
    q = Pic(128, 128)
    u = q.X / 128 * 2 * np.pi
    c = y0 + 10 * np.sin(u) - 4 * np.sin(2 * u); w = 2.5 + 10 * np.sin(u) ** 2
    d = q.Y - c
    q.put(np.abs(d) < w, 2)
    q.put((np.abs(d) < w) & (np.where(q.X < 64, w - d, w + d) < 1.4 + 3.6 * np.sin(u) ** 2), 3)
    a = np.roll(q.a, -start, 1)
    p.a[a > 0] = a[a > 0]


def aurora(p):
    ribbon(p, 32, 0); ribbon(p, 88, 64)
    stars(p, (20, 11), (75, 59), (36, 60), (108, 60), (11, 116), (84, 116))


def stars(p, *at):
    """Single far ones, all at the same place in their tile or mirrored, so they're one tile."""
    for x, y in at:
        assert x % 8 in (3, 4) and y % 8 in (3, 4)
        p.a[y, x] = 3


def ruin(p):
    """A length of the shaft itself, broken off and drifting, and over it a candle in the stars.
    The courses are 8 high and bow with the shaft, so every course is made of the same few tiles."""
    cx, cy, rx, ry = 40, 64, 32, 8
    u, v = p.X - cx, p.Y - cy
    bow = np.sqrt(np.clip(1 - (u / rx) ** 2, 0, 1)) * ry
    n = np.array([5, 5, 4, 5, 3, 2, 2, 1])[np.clip((u + rx) // 8, 0, 7).astype(int)]            # courses left, from left to right
    top = (np.abs(u) < rx) & (np.abs(v) < bow)
    m = top | (np.abs(u) < rx) & (v > 0) & (v < bow + n * 8)
    hole = (u / (rx - 5)) ** 2 + (v / (ry - 2.6)) ** 2 < 1
    p.put(m, 1); p.put(hole & (v > -1), 0)
    k = np.floor((v - bow) / 8)
    body = m & (v > bow)
    p.put(body & (((v - bow) % 8 < 1) & (k > 0) | (np.floor(np.abs(u)) == np.where(k % 2 == 0, 13, 5)) | (np.floor(np.abs(u)) == np.where(k % 2 == 0, 27, 21))), 2)
    p.put(p.edge(m, 0, -1) | top & ~hole & p.shift(hole, 0, 1), 2)
    bit = art('........ ....22.. .2221122 11111111 .1111111 .11111.. .11..... ........')     # one lost brick
    for x, y, t in ((72, 104, bit), (56, 112, bit[:, ::-1]), (96, 88, bit[:, ::-1])): p.a[y:y + 8, x:x + 8] = t
    candle(p)


def candle(p):
    """The only sign up here that anybody knows: stars, and the lines between them. Its stars sit alike in their tiles."""
    def star(x, y, big=1):
        p.a[y, x] = 3
        if big: p.a[y, x - 1:x + 2] = 3; p.a[y - 1:y + 2, x] = 3
    p.put(p.rect(84, 48, 1, 24) | p.rect(88, 44, 8, 1) | p.rect(88, 75, 8, 1), 2)
    p.put(p.stroke([(94.5, 15), (90.5, 24)], .55) | p.stroke([(90.5, 29), (94.5, 36)], .55), 2)
    star(84, 44); star(84, 75); star(90, 26, 0)
    p.a[11:13, 95] = 3; p.a[37, 95] = 3
    p.a[:80, 96:112] = p.a[:80, 80:96][:, ::-1]
    stars(p, (20, 19), (43, 43), (116, 91), (28, 60), (59, 11), (116, 20))


def place():
    pics = [Pic(128, 128) for _ in range(3)]
    moon(pics[0]); aurora(pics[1]); ruin(pics[2])
    # fit() never touches the first wall: a circle shows every wrong pixel, old masonry shows none.
    pals = [np.full((16, 16), WALL) for _ in pics]
    pals[0][:] = PROP
    assert not any(p.a[:8].any() or p.a[120:].any() for p in pics)
    d = dict(name='the night', back=[p.a for p in pics], backpal=pals, rock=rocks(), side=sides(), deep=deeps(), pal=PAL)
    if __name__ == '__main__':
        e = np.zeros((128, 128), np.uint8)
        print(count(d), 'before', [count(dict(d, back=[q] if k < 3 else [e])) for k, q in enumerate(d['back'] + [e])])
    d = fit(d)
    for k in ('back', 'backpal'): d[k] = d[k][2:] + d[k][:2]              # the first one is also behind the camp's lamps: the quiet one
    return d


SKY = (1, 2, 7)
PAL = palettes(SKY, (1, 1, 4), (3, 5, 11), (4, 9, 14), (8, 11, 17), [(0, 0, 1), SKY, (13, 16, 22), (30, 31, 31)])


def rock(p, up, down, side, second):
    """The last black stones. A lip of silver two lines thick, and an underside that has begun to fall away."""
    if side: p.a[:, 0] = 2
    if down:
        for x, n in enumerate([1, 0, 0, 1, 2, 2, 1, 0] if second else [0, 1, 2, 1, 0, 0, 0, 1]):
            if n: p.a[8 - n:, x] = 1
            p.a[7 - n, x] = 2
    if up:
        p.a[0] = 3; p.a[1] = 3; p.a[2] = [2, 0, 0, 2, 2, 2, 0, 2] if second else [2, 2, 2, 0, 0, 2, 2, 0]
    if not up and not down and not side and second: p.text(0, 0, '________ _11111__ _1______ _1______')


def rocks(): return rockset(rock)


def sides():
    """Bricks, and gaps where bricks were."""
    return strip(Pic(8, 32).text(0, 0, SIDE.replace('0', '.')))


SIDE = """
11111111 00022333 00000002 00000000 00000000 00000000 00000002 00000022
11111111 00002211 00000021 00000021 00000021 00000021 00000211 00002211
11111111 00022222 00000002 00000000 00000000 00000000 00000000 00000002
11111111 00221111 00021111 00002111 00002111 00021111 00211111 02211111
"""


def deeps():
    p = Pic(8, 32); p.a[::8] = 1; p.a[1:8, 5] = 1; p.a[9:16, 1] = 1; p.a[16:] = p.a[:16]
    return strip(p)


if __name__ == '__main__': place()
