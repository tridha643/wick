"""The first five weapons: Pin, Match spear, Twin needles, Spark, Scatter. Each has an icon, a held sprite if it is a blade,
its arc or shot, and an impact. Drawn facing right."""
from tempfile import gettempdir
from hero_round import *


def outlined(p, c=1):
    n = p.a > 0; q = dil2(n); p.a[q & ~n] = c
    return p


def dil2(m):
    n = m.copy()
    n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    return n


def arc(w, h, cx, cy, rx, ry, thick, a0, a1, broken=0):
    """A crescent swept from angle a0 to a1 (degrees, 0 right, 90 down). It is thickest near the leading end a1."""
    p = Pic(w, h, 0)
    ang = np.degrees(np.arctan2((p.Y - cy) / ry, (p.X - cx) / rx))
    d = np.sqrt(((p.X - cx) / rx) ** 2 + ((p.Y - cy) / ry) ** 2)
    t = (ang - a0) / (a1 - a0)
    ok = (t > 0) & (t < 1)
    prof = np.where(ok, np.clip(np.clip(t, 0, 1) ** .7 * np.clip((1 - t) * 7, 0, 1), 0, 1), 0) * thick / rx
    m = ok & (d < 1) & (d > 1 - prof)
    core = m & (d < 1 - prof * .22) & (d > 1 - prof * .72)
    p.a[m] = 2
    p.a[core] = 3
    p.a[m & (d < 1 - prof * .84)] = 1
    p.a[m & (t < .3)] = 1
    if broken:
        k = ((p.X * 3 + p.Y * 5).astype(int) % 7) < broken
        p.a[k] = 0; p.a[p.a == 3] = 2
    return p


W2 = {}
# --- blades: arc frames sit relative to the body box; (picture, x, y) ---
q = [arc(16, 32, -6, 16, 22, 17, 9, -80, 52), arc(16, 32, -6, 16, 22, 17, 6, -30, 66), arc(16, 32, -6, 16, 22, 17, 4, 5, 74, 3)]
def vf(p): r = Pic(p.w, p.h, 0); r.a[:] = p.a[::-1]; return r
W2['pin'] = dict(pal=FIRE, held=PIN, a=[(p, 14, -8) for p in q], b=[(vf(p), 14, -8) for p in q],
                 heavy=[(arc(24, 40, -4, 20, 27, 20, 15, -88, 62), 12, -14), (arc(24, 40, -4, 20, 27, 20, 10, -30, 74), 12, -14), (arc(24, 40, -4, 20, 27, 20, 6, 15, 82, 3), 12, -14)])
u = [arc(24, 16, 12, 18, 12.5, 17, 9, -172, -28), arc(24, 16, 12, 18, 12.5, 17, 6, -130, -14), arc(24, 16, 12, 18, 12.5, 17, 4, -90, -6, 3)]
W2['pin']['up'] = [(p, -4, -14) for p in u]
W2['pin']['down'] = [(vf(p), -4, 14) for p in u]


def streak(w, h, tip, thick, fade, flames=0):
    """A thrust: a long tapering smear with a hot point."""
    p = Pic(w, h, 0)
    c = h / 2
    t = np.clip(p.X / tip, 0, 1)
    half = thick * t ** .8 * np.clip((tip + 1 - p.X) / 5, 0, 1)
    m = (np.abs(p.Y - c) < half) & (p.X < tip) & (p.X > fade)
    p.a[m] = 1
    p.a[m & (np.abs(p.Y - c) < half * .72)] = 2
    p.a[m & (np.abs(p.Y - c) < half * .36)] = 3
    if flames:
        for k in range(flames):
            x = tip - 5 - k * 6
            p.a[(p.ell(x, c - 4 - k % 2, 2.4, 3.6) | p.poly([(x - 2, c - 5), (x + 2, c - 5), (x - 3, c - 9)])) & (p.a == 0)] = 2
            p.a[p.ell(x + .5, c - 3.5, 1.2, 2)] = 3
    return p


SPEAR = {'right': (held("""
................ ............33.. .22222222222333.. ............33.. ................ ................ ................ ................
................ ................ ................ ................ ................ ................ ................ ................""".replace('333..','333.')), (5, 2)),
         'diag': (held("""
................ .2.............. ..2............. ...2............ ....2........... .....2.......... ......2......... .......2........
........2....... .........2...... ..........33.... ..........333... ...........33... ................ ................ ................"""), (5, 5)),
         'down': (held("""
........ ...2.... ...2.... ...2.... ...2.... ...2.... ...2.... ...2....
...2.... ...2.... ..333... ..333... ...3.... ........ ........ ........"""), (3, 5))}
MATCH = [(9, 3, 2), (28, 21, 11), (29, 6, 5)]
st = [streak(32, 16, 31, 5, 0), streak(32, 16, 31, 3.6, 10), streak(32, 16, 30, 2.4, 20)]
hot = [streak(32, 16, 31, 6, 0, 3), streak(32, 16, 31, 4.6, 6, 4), streak(32, 16, 31, 3, 16, 3)]
W2['match'] = dict(pal=FIRE, held=SPEAR, held_pal=MATCH, a=[(p, 14, 2) for p in st], b=[(p, 14, 0) for p in st], heavy=[(p, 14, 1) for p in hot],
                   up=[(None, 0, 0)] * 0, down=[])
NEEDLE = {'right': (held("""
................ .2222223........ ................ ..2222223....... ................ ................ ................ ................
................ ................ ................ ................ ................ ................ ................ ................"""), (2, 2)),
          'diag': (held("""
................ .2..2........... ..2..2.......... ...2..2......... ....2..2........ .....2..3....... ......3......... ................
................ ................ ................ ................ ................ ................ ................ ................"""), (2, 2)),
          'down': (held("""
........ .2..2... .2..2... .2..2... .2..2... .2..2... .3..2... ....3...
........ ........ ........ ........ ........ ........ ........ ........"""), (3, 2))}
def stab(y, f):
    p = Pic(16, 16, 0)
    L = (15, 14, 12)[f]; s0 = (0, 4, 9)[f]
    for x in range(s0, L):
        p.a[y, x] = 3; p.a[y + 1, x] = 2 if x < L - 1 else 0
        if f == 0 and x < L - 4: p.a[y - 1, x] = 1
        if f == 0 and x < L - 4: p.a[y + 2, x] = 1
    return p
W2['needles'] = dict(pal=STEEL, held=NEEDLE, held_pal=STEEL, a=[(stab(6, f), 12, 0) for f in range(3)], b=[(stab(10, f), 12, 0) for f in range(3)], c=[(stab(3, f), 12, 0) for f in range(3)])


def burst(size, r0, r1, n, w, turn=0., core=0):
    """A star of n spikes from r0 out to r1."""
    p = Pic(size, size, 0)
    x, y = p.X - size / 2, p.Y - size / 2
    d = np.hypot(x, y); a = np.arctan2(y, x) + turn
    k = np.abs(((a / (2 * np.pi) * n) % 1) - .5) * 2     # 1 on a spike, 0 between
    t = (d - r0) / (r1 - r0)
    m = (t > 0) & (t < 1) & ((1 - k) * np.pi / n * d < w * (1 - t) + .35)
    p.a[m] = 2
    p.a[m & ((1 - k) * np.pi / n * d < w * (1 - t) * .55)] = 3
    if core: p.a[d < core] = 3
    p.a[m & (t > .8)] = 2
    return p


# --- hits ---
HIT = [burst(16, 0, 8, 4, 2.6, core=3), burst(16, 2, 8, 8, 1.2, .39), burst(16, 5, 8, 8, .7, .39)]
CLASH = [burst(32, 0, 16, 4, 4, core=5), burst(32, 4, 16, 8, 2, .39), burst(32, 9, 16, 12, 1.1)]
def flaming(k):
    p = Pic(16, 16, 0)
    for x, h in ((4, 6 + k % 2 * 3), (8, 11 - k % 2 * 2), (12, 7 + (k + 1) % 2 * 2)):
        m = p.ell(x, 13, 2.6, 3) | p.poly([(x - 2.4, 13), (x + 2.4, 13), (x + (k - 1), 15 - h)])
        p.a[m] = 1; p.a[p.ell(x, 13.4, 1.7, 2) | p.poly([(x - 1.4, 13), (x + 1.4, 13), (x + (k - 1) * .5, 17 - h)])] = 2; p.a[p.ell(x, 14, .9, 1.3)] = 3
    return p
PUFF = [burst(16, 0, 6, 6, 3, core=3), burst(16, 2, 8, 6, 1.8, .5), burst(16, 6, 8, 6, .9, .5)]
# --- embers ---
def shot(l, h, tail):
    p = Pic(16, 16, 0); c = 8
    m = p.ell(11, c, l, h) | p.poly([(11, c - h), (11, c + h), (11 - l - tail, c)])
    p.a[m] = 1
    p.a[p.ell(11, c, l - 1, h - 1) | p.poly([(11, c - h + 1), (11, c + h - 1), (13 - l - tail, c)])] = 2
    p.a[p.ell(11.6, c, l - 2 + .4, h - 2 + .4)] = 3
    return p
SPARK = [shot(3.2, 3.2, 4), shot(3.2, 2.6, 7)]
SPARK_BIG = [shot(4.6, 5, 5), shot(4.4, 4.2, 6)]
def upward(p): r = Pic(p.w, p.h, 0); r.a[:] = np.rot90(p.a); return r
MUZZLE = [burst(16, 0, 8, 6, 2.6, .5, core=3.4), burst(16, 3, 8, 6, 1.2)]
def cone(f):
    p = Pic(32, 32, 0)
    x, y = p.X, p.Y - 16
    d = np.hypot(x, y); a = np.degrees(np.arctan2(y, x))
    r = (22, 31, 32)[f]; r0 = (0, 6, 20)[f]
    ray = np.abs(((a + 45) / 15) % 1 - .5) * 2
    m = (np.abs(a) < 34) & (d < r - 7 * (1 - ray)) & (d > r0 + 5 * (1 - ray))
    p.a[m] = 2 if f < 2 else 1
    p.a[m & (d < r * (.72, .6, 0)[f]) & (ray > .25)] = 3
    p.a[m & (d > r - 6)] = 1
    return p
SCATTER = [cone(0), cone(1), cone(2)]
PELLET = pic(0, "........ ..11.... .1221... 123321.. 123321.. .1221... ..11.... ........ " + "........ " * 8)


def icon(rows): return outlined(pic(0, rows))
ICONS = {
    'pin': (STEEL, icon("""
................ ................ ..........333... .........32233.. .........32222.. .........22222.. ........2.222... .......2........
......2......... .....2.......... ....2........... ...2............ ..3............. ................ ................ ................""")),
    'match': (MATCH, icon("""
................ ..........33.... .........3333... .........3333... .........333.... ........2....... .......22....... .......2........
......2......... .....22......... .....2.......... ....2........... ...22........... ...2............ ................ ................""")),
    'needles': (STEEL, icon("""
................ ...........3.... ..3........2.... ..2.......2..... ...2......2..... ...2.....2...... ....2....2...... ....2...2.......
.....2.2........ .....2.2........ ......2......... .....2.2........ ....22.22....... ....2...2....... ................ ................""")),
    'spark': (FIRE, icon("""
................ .......2........ .......22....... ......222....... .....2232....... ....223322...... ...2233332..2... ...2333333.22...
..223333332222.. ..223333333322.. ..22333333332... ...223333332.... ....2222222..... ................ ................ ................""")),
    'scatter': (FIRE, icon("""
................ ............3... ..........32.... ......2...2..3.. ....2..22...22.. ..2..23.....2... ...233..2....... ..23332....3322.
..23332....3322. ...233..2....... ..2..23.....2... ....2..22...22.. ......2...2..3.. ..........32.... ............3... ................""")),
}
if __name__ == '__main__':
    bg = [(2, 7, 9), (21, 12, 2), (3, 4, 10), (24, 17, 6)]
    row = [[(p, W2[w]['pal']) for k in ('a', 'b', 'c', 'heavy', 'up', 'down') if k in W2[w] for p, _, _ in W2[w][k]] for w in ('pin', 'match', 'needles')]
    row.append([(p, FIRE) for p in SPARK + SPARK_BIG + MUZZLE + HIT + PUFF + SCATTER + [PELLET]])
    row.append([(p, STEEL) for p in CLASH + HIT] + [(flaming(k), FIRE) for k in range(3)] + [(p, pl) for pl, p in ICONS.values()])
    im = Image.new('RGB', (15 * 36, len(row) * 44))
    for j, r in enumerate(row):
        for i, (p, pl) in enumerate(r):
            c = Image.new('RGB', (36, 44), to8(bg[(i // 3 + j) % 4])); paint(c, p.a, 2, 2, pl); im.paste(c, (i * 36, j * 44))
    im.resize((im.width * 4, im.height * 4), 0).save(f'{gettempdir()}/weapons.png')
