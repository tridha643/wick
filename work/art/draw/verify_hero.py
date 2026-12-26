"""Plays knight_hero's compiled tables the way the engine will, both ways round, and compares every picture with the drawings."""
from fighter import *
import export_hero as E
rom = open('../build/hero.rom', 'rb').read(); T = {}
for l in open('../build/hero.txt'):
    w = l.split()
    if w[0].startswith('hero_'): T[w[0]] = (int(w[1]), int(w[2]))
tb = T['hero_frames'][1]
rd = lambda at, n, bank=tb: rom[bank * 0x4000 + at - 0x4000:][:n]
sg = lambda b: b - 256 if b > 127 else b
def put(c, row, ox, oy, left):
    """Front to back: the first sprite to colour a pixel keeps it."""
    bank, lo, hi, n, sl, sh = row[:6]; n &= 15;  # the top half says how many can wait
    tiles = rd(lo | hi << 8, n * 32, bank); assert (lo | hi << 8) % 16 == 0
    for k in range(n):
        y, x, t, a = rd((sl | sh << 8) + k * 4, 4, T['hero_lists'][1]); y = (y + oy) & 255; x = (x + ox) & 255
        if left: x = (248 - x) & 255
        for r in range(16):
            b0, b1 = tiles[t * 16 + r * 2], tiles[t * 16 + r * 2 + 1]
            for i in range(8):
                q = i if left else 7 - i; v = (b0 >> q & 1) | (b1 >> q & 1) << 1
                p = (sg((y + r) & 255), sg((x + i) & 255))
                if v and p not in c: c[p] = (a, v)
def want(n, mood, i, size, arc_):
    c = {}
    def lay(a, x, y, pal):
        for yy, xx in zip(*np.nonzero(a)): c.setdefault((int(yy) + y, int(xx) + x), (pal, int(a[yy, xx])))
    held = E.held_of(n)
    if arc_: a, x, y, _ = E.arcs[arc_]; lay(a, x, y, 2)
    else:
        for k, (_, at, row) in zip(E.grips(n) or [None], held):
            a, x, y, _ = E.guns[E.GUNN[row - 32]] if row >= 32 else E.blades[k[0]]; lay(a, x + at[0], y + at[1], 3)
    for k, a, x, y, _ in parts(n, None):
        if k in ('head', 'body', 'iron'): lay(a, x, y, {'head': 1, 'body': 0, 'iron': 3}.get(k, 2))
    if mood and E.flame_at(n): a, x, y, _ = E.flames[mood, i, size]; f = E.flame_at(n); lay(a, x + f[0], y + f[1], 2)
    return c
checked = worst = 0; vram = 0
for ai, (name, (mood, loops, st)) in enumerate(A.items()):
    s0, s1, n, lp, md, arc_, strike, long = rd(T['hero_animations'][0] + ai * 8, 8); steps = rd(s0 | s1 << 8, n * 3)
    assert n == len(st) and lp == loops and long == sum(h for _, h in st)
    t = 0
    for j, (fn, h) in enumerate(st):
        lo, hi, hold = steps[j * 3:j * 3 + 3]
        assert hold == h; row = rd(T['hero_frames'][0] + (lo | hi << 8) * 16, 16)
        for tick in range(t, t + h):
            q = (tick - strike) // 3 if arc_ != 255 and tick >= strike else 9
            for left in (0, 1):
                size = tick % 3; c = {}; fl = None; i = 0
                if q < 3: put(c, rd(T['hero_arcs'][0] + (arc_ + q) * 8, 8), 0, 0, left)
                else:
                    for hx, hy, holds in ((row[8], row[9], row[10]), (row[11], row[12], row[13])):
                        if holds != 255: put(c, rd(T['hero_guns' if holds >= 32 else 'hero_blades'][0] + (holds & 31) * 8, 8), hx, hy, left)
                put(c, row, 0, 0, left)
                if md != 255:
                    first, ns, hold, _ = rd(T['hero_moods'][0] + md * 4, 4); i = tick // hold % ns
                    if row[7] != 128: put(c, rd(T['hero_flames'][0] + ((first + i) * 3 + size) * 8, 8), row[6], row[7], left)
                w = want(fn, mood, i, size + 1, (name, q) if q < 3 else None)
                if left: w = {(y, -1 - x): v for (y, x), v in w.items()}
                assert c == w, (name, fn, tick, left, len(set(c.items()) ^ set(w.items())))
                checked += 1
        t += h
for name, (hold, rides, pics) in KICKS.items():
    for i, pic in enumerate(pics):
        row = rd(T['hero_kicks'][0] + (kick_row(name) + i) * 8, 8); assert row[6] == hold and row[7] == (i < len(pics) - 1) + 2 * rides + 4 * (name in AGAIN), name
        for left in (0, 1):
            c = {}; put(c, row, 0, 0, left); w = {(int(yy) + y, int(xx) + x): ({'STEEL': 3, 'FIRE': 2}[pal], int(a[yy, xx])) for pal, a, x, y in reversed(pic) for yy, xx in zip(*np.nonzero(a))}
            assert c == ({(yy, -1 - xx): v for (yy, xx), v in w.items()} if left else w), (name, i, left); checked += 1
assert list(rd(T['hero_kick_of'][0], len(A))) == [kick_row(KICK_OF[n]) if n in KICK_OF else 255 for n in A]
print('pictures compared', checked, '| frames', len(E.order), '| animations', len(A), '| tile bytes', sum(rd(T[k][0] + i * s, 6)[3] % 16 * 32 for k, n_, s in (('hero_frames', len(E.order), 16), ('hero_flames', len(E.flames), 8), ('hero_blades', len(E.blades), 8), ('hero_guns', 3, 8), ('hero_arcs', len(E.arcs), 8)) for i in range(n_)))
