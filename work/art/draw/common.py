"""Pieces every area shares, with small hooks for each area's own shape language."""
from kit import *


def halo(p, cx, cy, r, top=.45):
    """Glow in colour 1, which the dark palette hides."""
    d = np.sqrt((p.X - cx) ** 2 + (p.Y - cy) ** 2) / r
    lev = np.clip((1 - d) * 1.2, 0, 1) ** 1.1 * top
    p.a[(p.a == 0) & (p.bay < lev)] = 1


def _clear(p, flame, solid):
    """Leave a dark gap round a flame so it stands out from its own halo."""
    near = np.zeros_like(flame)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) < 4: near |= np.roll(np.roll(flame, dy, 0), dx, 1)
    p.a[near & ~solid] = 0


def lamps(body, draw):
    """The glow (64x64), the small lamp's body (64x56) and the Great Lamp's body (64x80). Both bodies share the glow's top edge.
    `body` is the left 16 columns of a 32-wide picture; `draw(p)` paints the left half of the Great Lamp."""
    glow = Pic(64, 64, LAMP)
    halo(glow, 32, 32, 33)
    glow.flipv().mirror()
    out, cover = [], []
    for h in (56, 80):
        b = Pic(64, h, LAMP)
        if h == 56:
            t = pic(LAMP, body)
            b.a[56 - t.h:, 16:32] = t.a
        else: draw(b)
        b.mirror()
        p = Pic(64, h, LAMP)
        n = min(h, 64)
        p.a[:n] = glow.a[:n]
        _clear(p, b.a == 1, b.a > 0)
        p.a[b.a > 0] = b.a[b.a > 0]
        full = np.zeros((10, 8), bool)
        for y in range(h // 8):
            for x in range(8):
                c = (slice(y * 8, y * 8 + 8), slice(x * 8, x * 8 + 8))
                full[y, x] = b.a[c].any()
                if not full[y, x]: p.a[c] = 0
        cover.append(full); out.append(p)
    for y in range(8):
        for x in range(8):
            if cover[0][y, x] and cover[1][y, x]: glow.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = 0
    return {'glow': glow, 'lamp': out[0], 'great': out[1]}


def rock(fn, seed=0):
    """64x16: cells closed, top+bottom open, sides open, all open. fn(p, x0, v, h) paints one cell."""
    p = Pic(64, 16, ROCK, 1)
    for i in range(4): fn(p, i * 16, i & 1, i >> 1)
    return p


def variant(fn, base):
    """A second rock picture that keeps the first one's side and corner cells, to save tiles."""
    p = rock(fn)
    p.a[:, 32:] = base.a[:, 32:]
    return p


LEVER = """
................
................
................
................
...33...........
..3223..........
..3223..........
...33...........
....12..........
.....12.........
......12........
.......12.......
.....111111.....
....12333321....
...1111111111...
...1111111111...
"""

LEVERGATE = """
1133113311331133
1132113211321132
2222222222222222
1111111111111111
1132113211321132
1132113211321132
1132113211321132
1132113211321132
1132113211321132
1132113211321132
2222222222222222
1111111111111111
1132113211321132
1132113211321132
1132113211321132
1132113211321132
"""

GATE = """
2222222222222222
2333333333333332
2322222222222232
2322222112222232
2322221111222232
2322221111222232
2322211111122232
2322111331112232
2322111331112232
2322111331112232
2322211331122232
2322221111222232
2322222222222232
2322222222222232
2333333333333332
2222222222222222
"""

WEB = """
3...2..33..2...3
.3..2.3..3.2..3.
..3.33....33.3..
.2.33......33.2.
2.3..3....3..3.2
..3...3223...3..
.3....2332....3.
3222223333222223
3222223333222223
.3....2332....3.
..3...3223...3..
2.3..3....3..3.2
.2.33......33.2.
..3.33....33.3..
.3..2.3..3.2..3.
3...2..33..2...3
"""

LANTERN = """
.......22.......
.......22.......
.....222222.....
....22333322....
...2222222222...
...2311111132...
...2111331112...
...2113333112...
...2113333112...
...2113333112...
...2111331112...
...2311111132...
...2222222222...
....22333322....
......2222......
.......22.......
"""

WAX = """
................ ................ ................ ................ .33333.......... 3333333...33333. 2222233333333333 2222222333322222
2222222222222222 2232222222322222 2322222223222222 2222222222222222 2222221222222212 2222222222222222 2222222222222222 2222222222222222
""" + "2222222222222222 " * 16


def shared():
    return {'lever': pic(SLICK, LEVER), 'levergate': pic(SLICK, LEVERGATE), 'gate': pic(LAMP, GATE), 'web': pic(ROCK, WEB),
            'lantern': pic(GLOW, LANTERN), 'wax': pic(DANGER, WAX)}


def finish(name, pics, props, dark, lit):
    b = pics['back']
    b.a, b.w, b.h = np.tile(b.a, (32 // b.h, 32 // b.w)), 32, 32
    return {'name': name, 'pics': pics, 'props': props, 'soft': ['back', 'glow', 'lamp', 'great', 'lantern', 'lever'] + props,
            'mid': ['ledge', 'spikes', 'wax'], 'hard': ['rock', 'rock2', 'slick', 'breakable', 'web', 'gate', 'levergate'], 'dark': dark, 'lit': lit}
