"""The toy each area is built round, as background tiles in the areas' own palettes. PICS: name -> (drawing, palette, in front of sprites). TOYS: name -> frames (picture, hold, mirrored), loops."""
from tempfile import gettempdir
import importlib
from big import Big, np
from kit import *
AREAS = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']; CELLS = {n: importlib.import_module(n).area() for n in AREAS}
PICS = {}; TOYS = {}
def add(name, a, pal, front=0): PICS[name] = (np.asarray(a, np.uint8), pal, front)
# ---- the bell: gold in the dark, so you know it is for hitting ----
def bell(rot, clap):
    b = Big()
    with b.at(rot=rot):
        b.limb([(0, 0), (0, 4)], 1.4, None, 2)
        with b.at(y=24, rot=clap): b.limb([(0, -6), (0, 4)], 1, None, 3); b.ell(0, 5.4, 2.8, 2.8, 2); b.dot((-1, 4), c=3)
        m = b.poly([(-3, 4), (3, 4), (7, 8), (8.4, 16), (9.4, 21), (13, 25), (13, 27.4), (-13, 27.4), (-13, 25), (-9.4, 21), (-8.4, 16), (-7, 8)]); b.shade(m, 2, 3, 2); b.line([(-12, 25), (11, 25)], 3, on=m); b.line([(-12, 26.4), (12, 26.4)], 1, on=m); b.line([(-8.6, 18), (8.6, 18)], 1, on=m); b.line([(-8, 19.4), (3, 19.4)], 3, on=m)
    b.dot((0, 0), c=3); a, x, y = b.done(); p = np.zeros((48, 48), np.uint8); p[2 + y + 1:2 + y + 1 + a.shape[0], 24 + x:24 + x + a.shape[1]] = a; return np.array([0, 2, 1, 3], np.uint8)[p][:40]
for i, (r, c) in enumerate(((0, 0), (9, 14), (18, 22))): add(f'bell_{i + 1}', bell(-r, c), GLOW)
TOYS['bell'] = ([(0, 60, 0)], 1); TOYS['bell_hit'] = ([(1, 3, 0), (2, 7, 0), (1, 4, 0), (0, 4, 0), (1, 4, 1), (2, 7, 1), (1, 4, 1), (0, 4, 0), (1, 5, 0), (0, 6, 0), (1, 5, 1), (0, 6, 0)], 0)
# ---- black water: one cell of surface, one of depth; it falls a quarter of a cell at a time ----
def water(t, low=0):
    a = np.zeros((16, 16), np.uint8); X = np.arange(16); top = (3 + low + np.round(1.3 * np.sin(2 * np.pi * (X / 16 + t / 4)))).astype(int); bay = np.tile(BAYER, (4, 4))
    for x in range(16):
        y = min(15, top[x]); a[y:, x] = 1; a[y, x] = 3 if (x + t * 4) % 16 < 11 else 2
        if y + 1 < 16 and (x + t * 4) % 16 in (2, 3, 4, 5): a[y + 1, x] = 2
        a[y + 2:, x][(bay[y + 2:, x] < .13)] = 0                          # the hero shows through, just
    for y, x, n in ((9, 3, 4), (13, 10, 3)):
        if y + low < 16 and top.max() + 2 < y + low: a[y + low, [(x + k + t) % 16 for k in range(n)]] = 2
    return a
for t in range(4): add(f'water_{t + 1}', water(t), ROCK, 1)
deep = np.ones((16, 16), np.uint8); deep[np.tile(BAYER, (4, 4)) < .13] = 0; deep[5, 2:6] = 2; deep[12, 9:12] = 2; add('water_deep', deep, ROCK, 1)
for i in range(3): add(f'water_low_{i + 1}', water(i, 4 * i + 3), ROCK, 1)
wet = np.zeros((16, 16), np.uint8); wet[15, 1:14] = 1; wet[14, 3:10] = 1; wet[14, 4:7] = 2; wet[15, 11] = 3; wet[13, 5] = 0; add('water_gone', wet, ROCK)
TOYS['water'] = ([('water_1', 11, 0), ('water_2', 11, 0), ('water_3', 11, 0), ('water_4', 11, 0)], 1); TOYS['water_drains'] = ([('water_low_1', 9, 0), ('water_low_2', 9, 0), ('water_low_3', 9, 0), ('water_gone', 9, 0)], 0); TOYS['water_rises'] = ([('water_low_3', 9, 0), ('water_low_2', 9, 0), ('water_low_1', 9, 0), ('water_1', 9, 0)], 0)
# ---- webs ----
def web(pull=0., wob=0):
    p = Pic(32, 32, ROCK); c = (16, 16)
    ends = [(0, 1), (9, 0), (23, 0), (32, 2), (32, 13), (32, 24), (31, 32), (20, 32), (8, 32), (0, 30), (0, 20), (0, 10)]; mid = lambda e, k: (lambda n: (c[0] + (e[0] - c[0]) / n * k * 16.6, c[1] + (e[1] - c[1]) / n * k * 16.6))(np.hypot(e[0] - c[0], e[1] - c[1]))
    for e in ends: p.a[p.stroke([c, e], .55)] = 2
    for r, k in enumerate((.3, .55, .8)):
        k2 = k * (1 - pull * .45); q = [mid(e, k2 + (.05 * (-1) ** i * wob)) for i, e in enumerate(ends)]
        for u, v in zip(q, q[1:] + q[:1]): s = ((u[0] + v[0]) / 2 + (c[0] - (u[0] + v[0]) / 2) * .14, (u[1] + v[1]) / 2 + (c[1] - (u[1] + v[1]) / 2) * .14); p.a[p.stroke([u, s, v], .6)] = 3
    if pull: p.a[p.ell(16, 16, 2.6)] = 3
    return p.a
add('hold', web(), ROCK, 1); add('hold_pull_1', web(1, 0), ROCK, 1); add('hold_pull_2', web(.75, 1), ROCK, 1)
def burn(src, t, big):
    """Fire eats a web from the middle: strands outside, a ragged ring of flame, nothing inside. In GLOW's colours: 1 orange, 2 ink, 3 yellow."""
    h = src.shape[0]; Y, X = np.mgrid[0:h, 0:h] + .5; q = np.random.default_rng(5); ang = np.arctan2(Y - h / 2, X - h / 2); d = np.hypot(X - h / 2, Y - h / 2) + 1.5 * np.sin(ang * 5 + t * 2) + (Y - h / 2) * .12
    r = (t + .6) / 4 * h * .78; a = np.zeros_like(src); a[(src > 0) & (d > r)] = 1; w = 5 if big else 3.4; near = grow8(src > 0)
    a[(abs(d - r) < w) & near & (np.tile(BAYER, (h // 4, h // 4)) < .85)] = 1; a[(abs(d - r) < w * .55) & near] = 3; a[(d < r - w * .4) & (d > r - w * 1.3) & (np.tile(BAYER, (h // 4, h // 4)) < .3)] = 2; return a
def grow8(m): return m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
small = CELLS['mothwood']['pics']['web'].a
for t in range(4): add(f'web_burn_{t + 1}', burn(small, t, 0), GLOW); add(f'hold_burn_{t + 1}', burn(web(), t, 1), GLOW)
TOYS['hold'] = ([('hold', 60, 0)], 1); TOYS['hold_catches'] = ([('hold_pull_1', 5, 0), ('hold_pull_2', 5, 0)], 1); TOYS['hold_burns'] = ([(f'hold_burn_{t + 1}', 5, 0) for t in range(4)], 0); TOYS['web_burns'] = ([(f'web_burn_{t + 1}', 5, 0) for t in range(4)], 0)
# ---- lever and its gate ----
import common
add('lever', CELLS['cistern']['pics']['lever'].a, SLICK)
up = pic(SLICK, """................ ................ .......33....... ......3223...... ......3223...... .......33....... .......12....... .......12.......
.......12....... .......12....... .......12....... .......12....... .....111111..... ....12333321.... ...1111111111... ...1111111111...""").a; add('lever_mid', up, SLICK)
TOYS['lever'] = ([('lever', 60, 0)], 1); TOYS['lever_pulled'] = ([('lever_mid', 4, 0), ('lever', 60, 1)], 0); TOYS['lever_back'] = ([('lever_mid', 4, 0), ('lever', 60, 0)], 0)
bars = CELLS['cistern']['pics']['levergate'].a
for i, k in enumerate((4, 8, 12)):
    a = np.zeros((16, 16), np.uint8); a[:16 - k] = bars[k:]; r = 16 - k - 1
    for x in range(16):                                                   # the bars end in points
        if bars[8, x] == 1 or bars[8, x] == 3: a[r, x] = 2
    add(f'levergate_{i + 1}', a, SLICK)
TOYS['levergate_opens'] = ([(f'levergate_{i}', 5, 0) for i in (1, 2, 3)], 0); TOYS['levergate_shuts'] = ([(f'levergate_{i}', 2, 0) for i in (3, 2, 1)], 0)
# ---- a breakable cell coming apart, in each area's own stone ----
def crumble(src, k, seed):
    q = np.random.default_rng(seed); Y, X = np.mgrid[0:16, 0:16] + .5; S = [(3, 3), (9, 2), (13, 6), (5, 8), (11, 11), (3, 13), (8, 14), (14, 14)]; S = [(x + q.uniform(-1, 1), y + q.uniform(-1, 1)) for x, y in S]; own = np.argmin([np.hypot(X - x, Y - y) for x, y in S], 0); out = np.zeros((16, 16), np.uint8)
    edge = np.zeros((16, 16), bool)
    for dy, dx in ((0, 1), (1, 0)): edge |= own != np.roll(own, (-dy, -dx), (0, 1))
    edge[:, 15] = edge[15] = False
    if k == 0: out = src.copy(); out[edge] = 1; return out
    for i, (x, y) in enumerate(S):
        size = [0, 1, .85, .6][k]; dx, dy = (x - 8) * [0, .16, .42, .6][k], (y - 8) * [0, .1, .2, .1][k] + [0, 1, 4, 8][k] * (.6 + (i * 5 % 4) * .22); m = (own == i) & ~edge & (np.hypot(X - x, Y - y) < 4.6 * size); ys, xs = np.nonzero(m)
        for v, u in zip(ys, xs):
            yy, xx = int(v + dy), int(u + dx)
            if 0 <= yy < 16 and 0 <= xx < 16: out[yy, xx] = 3 if not m[v - 1, u] and v else 1 if v < 15 and not m[v + 1, u] else 2
    return out
for i, n in enumerate(AREAS):
    for k in range(4): add(f'crumble_{n}_{k + 1}', crumble(CELLS[n]['pics']['breakable'].a, k, i + 2), ROCK)
    TOYS[f'crumble_{n}'] = ([(f'crumble_{n}_{k + 1}', h, 0) for k, h in enumerate((5, 4, 4, 5))], 0)
# ---- the wall of smoke: its edge is 8 wide; eight pictures creep it across the cell while it boils ----
def smoke(shift, t):
    Y, X = np.mgrid[0:32, 0:16] + .5; bay = np.tile(BAYER, (8, 4)); f = lambda y: 2.6 * np.sin(2 * np.pi * (y / 32 + t / 8)) + 1.5 * np.sin(2 * np.pi * (y / 16 - t / 4) + 1.3); e = shift + 4.3 + f(Y); d = e - X; a = np.zeros((32, 16), np.uint8)
    a[d > 0] = 1; a[(d > 0) & (d < 4.4) & (bay < .62 - d * .1)] = 2; a[(d > 0) & (d < 1.1)] = 2; a[(d > 0) & (d < 1.1) & (np.roll(e, 1, 0) < e)] = 3
    a[(d <= 0) & (d > -2.4) & (bay < .16)] = 2; return a
for i in range(8): add(f'smoke_{i + 1}', smoke(i % 4 * 2, i), ROCK, 1)
add('smoke_dark', np.ones((8, 8), np.uint8), ROCK, 1); TOYS['smoke_wall'] = ([(f'smoke_{i + 1}', 5, 0) for i in range(8)], 1)
# ---- the Crossing's own pieces and its people; new toys go after these, so that the numbers never move ----
import hall
for n, (a, pal) in hall.P.items(): add(n, a, pal)
TOYS.update(hall.M); COLOURS = hall.COLOURS; WARMTH = hall.warmth(CELLS['crossing']['dark'], CELLS['crossing']['lit'])
names = list(PICS); TOYS = {k: ([(names[p] if isinstance(p, int) else p, h, f) for p, h, f in v], l) for k, (v, l) in TOYS.items()}
if __name__ == '__main__':
    ims = []
    at = dict(bell='belfry', water='cistern', hold='mothwood', web='mothwood', lever='cistern', levergate='cistern', smoke='snuffer')
    for n, (a, pal, _) in list(PICS.items())[:-len(hall.P)]:
        area = n.split('_')[1] if n.startswith('crumble') else at[n.split('_')[0]]
        for m in ('dark', 'lit'): im = np.zeros((48, 48, 3), np.uint8) + np.array(to8(CELLS[area][m][0][0]), np.uint8); h, w = a.shape; im[:h, :w] = np.array([to8(c) for c in CELLS[area][m][pal]], np.uint8)[a]; ims.append(Image.fromarray(im))
    sheet(ims, 16, 2, 2).save(f'{gettempdir()}/toys.png'); print(len(PICS), len(TOYS))
