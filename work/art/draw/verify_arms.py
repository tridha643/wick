"""Reads knight_weapons' compiled tables the way the engine will, compares every picture with the drawings, and counts sprites a line with the hero's."""
from export_arms import *
rom = open('../build/arms.rom', 'rb').read(); T = {l.split()[0]: tuple(map(int, l.split()[1:])) for l in open('../build/arms.txt') if l.startswith('weapon')}
tb = T['weapon_arcs'][1]; rd = lambda at, n, bank=tb: rom[bank * 0x4000 + at - 0x4000:][:n]; sg = lambda b: b - 256 if b > 127 else b
def tile16(t):
    return np.array([[(t[y * 2] >> 7 - x & 1) | (t[y * 2 + 1] >> 7 - x & 1) << 1 for x in range(8)] for y in range(16)], np.uint8)
def row(name, i):
    """{(y, x): (palette, colour)} and where the sprites sit."""
    b, lo, hi, n, sl, sh, _, _ = rd(T[name][0] + i * 8, 8); at = lo | hi << 8; assert at % 16 == 0 and at + n * 32 <= 0x8000; c = {}; sp = []
    for k in range(n):
        y, x, t, pal = rd((sl | sh << 8) + k * 4, 4); y, x = sg(y), sg(x); sp.append((x, y)); q = tile16(rd(at + t * 16, 32, b))
        for yy, xx in np.argwhere(q): c.setdefault((y + int(yy), x + int(xx)), (pal, int(q[yy, xx])))
    return c, sp
def want(a, x, y, pal): return {(int(j) + y, int(i) + x): (pal, int(a[j, i])) for j, i in np.argwhere(a)}
n = 0; S = {}
def same(name, i, q, pal):
    global n
    c, sp = row(name, i); assert c == want(q[0], q[1], q[2], pal), (name, i); S[name, i] = sp; n += 1
for b in range(8):
    for r in range(NR): same('weapon_held', b * NR + r, held_[b, r], 3)
    for r in range(3): same('weapon_guns', b * 3 + r, guns_[b, r], 3)
    for m in range(5):
        for i in range(3): same('weapon_arcs', (b * 5 + m) * 3 + i, arcs[b, m, i], 2 if b in HOT else 3)
        mv = rd(T['weapon_moves'][0] + (b * 5 + m) * 8, 8); l, t, w, h = box(b, m)
        assert (mv[0], mv[1], sg(mv[2]), sg(mv[3]), mv[4], mv[5]) == (list(A).index(MOVES[b][m]), STARTS[MOVES[b][m]], l, t, w, h)
for i, f in enumerate(fx): same('weapon_effects', i, f[2:], 2)
for w in range(16):
    for hot in (0, 1):
        t = rd(T['weapon_icons'][0] + w * 128 + hot * 64, 64, T['weapon_icons'][1]); g = np.hstack([tile16(t[:32]), tile16(t[32:])]); a = icon(w)
        assert (g == (np.where(a == 2, 3, a) if hot else a)).all(); n += 1
pal = open('../build/arms.pal', 'rb').read(); assert [(v & 31, v >> 5 & 31, v >> 10) for i in range(32) if i % 4 for v in [pal[i * 2] | pal[i * 2 + 1] << 8]] == [tuple(c) for t in TINTS for c in t]
# sprites on a line, tick by tick
top = {}
for b in range(8):
    on = {MOVES[b][m]: m for m in range(5)}
    for an, (mood, _, st) in A.items():
        if an in MINE[b]: continue
        for t in range(sum(h for _, h in st)):
            f = seen(an, t); l = under_it(f, mood); m = on.get(an, {'air_a': 0, 'air_b': 1}.get(an)); q = (t - STARTS.get(an, 0)) // 3 if m is not None and t >= STARTS.get(an, 0) else 9
            if q < 3: l = l + E.line_of(S['weapon_arcs', (b * 5 + m) * 3 + q]); key = 'slash'
            else:
                key = 'held'
                for k, at in E.grips(f): l = l + E.line_of(S['weapon_held', b * NR + ROWS.index(k)], at[1])
            top.setdefault((key, int(l.max())), set()).add((BLADES[b], an))
print('pictures compared', n, '| tile bytes', rom[:tb * 0x4000].__len__() - 0x4000)
for k in sorted(top): print(k, len(top[k]), sorted(top[k])[:12] if k[1] > 6 else '')
