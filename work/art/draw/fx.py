"""The eight parts every big moment is made of (FEEL.md, Effects), the finisher's and the boss's sets, and the eight signature endings.
Sprites: FIRE 1 burnt orange, 2 orange, 3 white-hot. HEAD 1 ink, 2 wax white, 3 orange (smoke). STEEL 1 ink, 2 body, 3 light: the blade's own tint. Nothing fades by dithering."""
from tempfile import gettempdir
from kit import np, Image, to8
from cuts import path, trail
import arms, bug_moves
FIRE_, HEAD_, STEEL_ = 2, 1, 3
def grid(w, h): y, x = np.mgrid[0:h, 0:w] + .5; return x - w / 2, y - h / 2
def crop(a): ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())
def mid(a): c, x, y = crop(a); return c, x - a.shape[1] // 2, y - a.shape[0] // 2          # placed round the middle
def low(a): c, x, y = crop(a); return c, x - a.shape[1] // 2, y - a.shape[0]               # placed on the floor
def spike(a, X, Y, ang, r0, r1, w, c):
    """A sliver from r0 out to r1, widest a third of the way."""
    t = np.radians(ang); u = X * np.cos(t) + Y * np.sin(t); v = np.abs(-X * np.sin(t) + Y * np.cos(t)); L = max(r1 - r0, .1); k = (u - r0) / L
    a[(k > 0) & (k < 1) & (v < np.maximum(w * np.where(k < .3, k / .3, (1 - k) / .7), .72))] = c
# ---- 1 tails: a level streak that the tail catches up with, for dashes, rolls and thrown bodies ----
def tail(w, th): q = path([(-w, 1), (-w / 2, -1), (0, 0)]); return [trail(q, t, 1, th * k, 1, True, lines=False, head=.12) for t, k in ((0, 1), (.4, .8), (.72, .6))]
# ---- 2 contact star ----
def star(R, f, n=4):
    """Long at once, then its points leave it, then only their tips."""
    X, Y = grid(R * 2 + 4, R * 2 + 4); a = np.zeros(X.shape, np.uint8); r0, r1, w, core = ((0, R, .30 * R, .42 * R), (0, R * .8, .2 * R, .26 * R), (R * .52, R, .13 * R, 0), (R * .8, R * 1.02, .08 * R, 0))[f]
    for c, g in ((2, 1), (3, .62)):
        for i in range(n): spike(a, X, Y, 90 * i, r0, r1 * (1 if c == 2 else .9), max(w * g, .8), c)
        if n and f < 3:
            for i in range(4): spike(a, X, Y, 45 + 90 * i, r0, r1 * (.62 if f < 2 else .85), max(w * g * .8, .7), c)
        if core: a[X * X + Y * Y < (core * (1.12 if c == 2 else .9)) ** 2] = c
    if f == 3: a[a == 3] = 2
    return mid(a)
# ---- 3 ring: whole, wider and thin, broken into arcs, arcs shrinking ----
def ring(R, f, pal=2):
    X, Y = grid(R * 2 + 4, R * 2 + 4); a = np.zeros(X.shape, np.uint8); d = np.hypot(X, Y); g = np.degrees(np.arctan2(Y, X)) % 360; r = R * (.5, .76, .92, 1)[f]; w = (R * .2, R * .13, R * .1, 1.6)[f]
    m = (d < r) & (d > r - max(w, 1.5)); gap = (0, 0, 16, 30)[f]; at = np.abs((g - 20) % 72 - 36)                                     # five breaks, never on the axes
    if gap: m &= at < 36 - gap
    a[m] = 2; a[m & (d > r - max(w * .5, 1))] = 3 if f < 3 else 2
    if f == 3: a[m & (at > 4)] = 1
    return mid(a)
# ---- 4 sparks: a dash of light that shortens and cools as it flies ----
def spark(ang, f):
    X, Y = grid(16, 16); a = np.zeros((16, 16), np.uint8); n = (7, 4.6, 2.6, 1.2)[f]; spike(a, X, Y, ang, -n, n * .7, 1.5, 2 if f < 2 else 1); spike(a, X, Y, ang, -n * .2, n * .7, 1.2, (3, 3, 2, 1)[f]); a[7:9, 7:9] = np.maximum(a[7:9, 7:9], (3, 3, 2, 1)[f]) if f < 3 else a[7:9, 7:9]
    if f == 3: a[8, 8] = 1
    return mid(a)
# ---- 5 embers: two pixels, white to orange to burnt to gone ----
def ember(f): a = np.zeros((16, 8), np.uint8); a[7:9, 3:5] = [[[3, 3], [3, 2]], [[2, 3], [2, 2]], [[0, 2], [2, 1]], [[0, 1], [0, 0]]][f]; return mid(a)
# ---- 6 smoke: solid balls, lit from below while hot, rising in fewer and smaller ones ----
def balls(size, bs, hot=0):
    X, Y = grid(size, size); a = np.zeros(X.shape, np.uint8)
    for x, y, r in bs: a[(X - x) ** 2 + (Y - y) ** 2 < (r + .9) ** 2] = 1
    for x, y, r in bs:
        m = (X - x) ** 2 + (Y - y) ** 2 < r * r; a[m] = 2; k = m & ((X - x - r * .3) ** 2 + (Y - y + r * .42) ** 2 > (r * .98) ** 2)
        a[k] = 3 if hot else 2
    return mid(a)
SMOKE = dict(
    puff_small=[(16, [(0, 2, 2.6)], 1), (16, [(-1, 0, 3), (2.4, 2, 1.8)], 0), (16, [(0, -3, 2), (3, 0, 1.2)], 0), (16, [(1, -5, 1.1)], 0)],
    puff=[(24, [(-3, 3, 3.6), (3, 3, 3.2)], 1), (24, [(-4, 1, 4.2), (3, 0, 4.4), (0, 4, 3)], 1), (24, [(-4, -3, 3.4), (4, -2, 3.6)], 0), (24, [(-3, -6, 2.2), (5, -5, 1.6)], 0), (24, [(-2, -8, 1)], 0)],
    puff_big=[(40, [(-6, 6, 6), (5, 7, 5.6), (0, 1, 5)], 1), (40, [(-8, 4, 6.4), (6, 5, 6.8), (-1, -3, 6.6)], 1), (40, [(-9, -1, 5.4), (7, 0, 6), (-1, -8, 5)], 0), (40, [(-8, -7, 3.8), (8, -6, 4.4)], 0), (40, [(-6, -12, 2.2), (9, -11, 2.4)], 0)])
def smoke(n): return [balls(*q) for q in SMOKE[n]]
# ---- 8 ghosts: his silhouette in one flat colour, burnt orange, so it wears FIRE and no palette of its own ----
def ghost(n):
    from fighter import parts
    a = np.zeros((64, 96), bool)
    for k, p, x, y, _ in parts(n, None):
        if k in ('body', 'head', 'blade', 'iron'):
            for j, i in np.argwhere(p): a[56 + y + j, 48 + x + i] = 1
    c, x, y = crop(a.astype(np.uint8)); return c, x - 48, y - 56
GHOSTS = ['through', 'coil', 'dash_2', 'roll_2', 'roll_3', 'roll_4', 'roll_5', 'slash_c2', 'thrust_2', 'air_a1']
# ---- the finisher and the boss's last blow ----
def through(big):
    """From under the target's feet to the blade he holds high on its far side; his feet are the middle."""
    q = path([(-76, -1), (-44, -14), (-14, -32), (6, -39), (28, -31)] if big else [(-46, -1), (-28, -10), (-12, -30), (9, -34), (28, -31)])
    return [trail(q, t, 1, (8 if not big else 13) * w, -1, True, white=.5, head=.5, lines=False) for t, w in ((0, 1), (0, .7), (.34, .55), (.68, .45))]
def burst(f):
    """A boss coming apart: a white ball, a ragged one with fire in it, then smoke that opens."""
    X, Y = grid(64, 64); a = np.zeros((64, 64), np.uint8); d = np.hypot(X, Y); g = np.arctan2(Y, X)
    if f < 3:
        r = (17, 26, 30)[f] + (1.5, 3.5, 4)[f] * np.sin(g * 5 + f) + (1, 2, 2)[f] * np.sin(g * 9 + 1); a[d < r] = 1; a[d < r * (.94, .86, .78)[f]] = 2; a[d < r * (.88, .66, .3)[f]] = 3
        if f == 2:
            for x, y, q in ((-9, -4, 7), (10, 5, 8), (2, -14, 5), (-4, 14, 6)): a[np.hypot(X - x, Y - y) < q] = 0
        return mid(a)
    for i, (x, y, q) in enumerate(((-18, -8, 7), (17, 2, 8), (3, -20, 6), (-6, 15, 6))): 
        q = q * (.8, .45)[f - 3]; x, y = x * 1.15, y * 1.15 - 3 * (f - 3); m = np.hypot(X - x, Y - y) < q; a[m] = 1; a[np.hypot(X - x, Y - y - .5) < q - 2] = 2 if f == 3 else 0
    return mid(a)
# ---- the eight signature endings, in the blade's own tint unless they burn ----
def spin(f):
    """Twin needles: two blades of light chasing each other all the way round him."""
    X, Y = grid(72, 56); a = np.zeros(X.shape, np.uint8); e = np.hypot(X / 33, Y / 24); g = np.degrees(np.arctan2(Y / 24, X / 33))
    for s in (0, 180):
        t = ((40 + s + f * 62) - g) % 360 / ((130, 130, 100, 60)[f]); w = np.clip(1 - t, 0, 1) ** .8 * np.clip(t * 9, 0, 1) * (.3, .3, .22, .14)[f]; m = (t < 1) & (e < 1) & (e > 1 - w); a[m] = 2; a[m & (e > 1 - w * .55) & (t < .7)] = 3
    c, x, y = crop(a); return c, x - 36, y - 46
def flame_line(f):
    """Match spear: one tongue of the fire that runs along the floor."""
    X, Y = grid(16, 16); a = np.zeros((16, 16), np.uint8); h, w, lean = [(6, 2.4, 0), (14, 3.6, 1), (12, 3.8, -1.5), (13, 3.2, 1.5), (6, 2.6, -1), (3, 1.8, 0)][f]; t = (8 - Y) / h
    for c, k, u in ((1, 1, 1), (2, .72, .8), (3, .4, .5)): m = (t >= 0) & (t < u) & (np.abs(X - lean * t * t * 2) < w * k * np.sqrt(np.clip(1 - t / u, 0, 1)) * (1 + .5 * np.sin(t * 3))); a[m] = c if f < 4 or c < 3 else 2
    return low(a)
def snip(f):
    """Scissors: two great blades come together, meet in a line, and the line parts."""
    X, Y = grid(48, 48); X = X * 1.35; a = np.zeros(X.shape, np.uint8)
    if f < 2:
        gap = (15, 5)[f]
        for s in (-1, 1): t = np.clip((X + 26) / 52, 0, 1); c = s * gap * np.sin(t * np.pi * .8 + .5); w = 5.4 * np.sin(np.pi * t) ** .7; v = (Y - c) * s; m = (np.abs(v) < w) & (X > -26) & (X < 26); a[m] = 2; a[m & (v < w * .1)] = 3; a[m & (v > w - 1.2) & (w > 3)] = 1
    else: spike(a, X, Y, 0, -27 if f == 2 else 4, 27, (2.6, 1.6)[f - 2], 3); spike(a, X, Y, 180, 4, 27, 1.6, 3) if f == 3 else None
    return mid(a)
def catch(f):
    """Fishhook: what he caught bursts, and eight barbs fly out over the rest."""
    X, Y = grid(64, 64); a = np.zeros(X.shape, np.uint8); r = (9, 18, 26, 30)[f]
    if f == 0: a[np.hypot(X, Y) < 7] = 3
    for i in range(8):
        t = np.radians(22.5 + 45 * i); x, y = np.cos(t) * r, np.sin(t) * r; u = (X - x) * np.cos(t) + (Y - y) * np.sin(t); v = -(X - x) * np.sin(t) + (Y - y) * np.cos(t); n = (7, 6, 4.5, 2.5)[f]
        a[(np.abs(v) < 1) & (u > -n) & (u < 1)] = 2 if f else 3; a[(u > -n * .4) & (u < 1.6) & (np.abs(v) < 1.6 - u * .8)] = 3; a[(np.abs(v - 2) < .8) & (np.abs(u + n * .35) < 1.4)] = 2 if f < 3 else 0
    return mid(a)
def thorns(f):
    """Thorn whip: a bramble 24 wide that grows, stands two seconds and sinks. Its own green; it only hurts them."""
    X, Y = grid(24, 16); a = np.zeros((16, 24), np.uint8); h = (.35, .75, 1, .55)[f]
    for x, t, lean in ((-9, 7, -2), (-5, 12, 1.5), (0, 9, -1), (5, 14, 2), (9.5, 8, 2)):
        H = t * h; k = (8 - Y) / H; c = x + lean * k; w = 1.9 * (1 - k); m = (k >= 0) & (k < 1) & (np.abs(X - c) < np.maximum(w, .5)); a[m] = 2; a[m & (X < c)] = 3
    from bugs import grow
    m = grow(a > 0) & (a == 0); a[m] = 1; return low(a)
def toll(f):
    """Bell hammer: one side of the sound going out. Mirror it for the other; it moves 6 pixels a frame."""
    X, Y = grid(24, 48); a = np.zeros((48, 24), np.uint8); w = (3.4, 2.8, 2.1, 1.5)[f]; H = (13, 18, 22, 18)[f]
    for k, off in enumerate((0, -7)):
        r = 30 - k * 6; d = np.hypot(X + 24 - off, Y) ; hh = H * (1 - .3 * k); m = (np.abs(d - r - 4) < w * (1 if k == 0 else .6) * np.sqrt(np.clip(1 - (np.abs(Y) / hh) ** 2, 0, 1))) & (np.abs(Y) < hh); a[m] = 2; a[m & (d > r + 4)] = 3
    if f == 3: a[np.abs(Y) < 5] = 0
    return mid(a)
def snuff(f):
    """Snuffer's cap: a cap as wide as three of them drops, sits, and lifts off nothing but smoke."""
    X, Y = grid(48, 48); a = np.zeros((48, 48), np.uint8); y = Y + 24 - (0, 14, 16)[f] if f < 3 else Y
    if f < 3:
        k = y / 28; w = 4 + 14 * np.clip(k, 0, 1) ** 1.2; m = (y > 0) & (y < 32) & (np.abs(X) < np.where(y > 27, 19.5, w)); a[m] = 2; a[m & (X < -w * .35) & (X > -w * .75)] = 3; a[m & (y > 27) & (y < 30)] = 3; a[m & (np.abs(X) > np.where(y > 27, 18.5, w - 1.2))] = 1; a[(np.abs(X) < 2.4) & (np.abs(y + 1) < 2)] = 3
        if f == 2: a[44:, :][(a[44:, :] > 0)] = 3
        return low(a)
    return low(np.where(a > 0, a, 0))
NAMES = {}
def add(n, hold, pal, pics, where='middle'): NAMES[n] = (hold, pal, pics, where)
add('tail', 3, 2, tail(24, 5), 'head'); add('tail_long', 3, 2, tail(38, 7), 'head')
for n, R in (('star_small', 7), ('star', 13)): add(n, 3, 2, [star(R, f) for f in range(4)])
for n, R in (('ring_small', 12), ('ring', 20)): add(n, 4, 2, [ring(R, f) for f in range(4)])
for n, g in (('spark', 0), ('spark_high', -45), ('spark_up', -90), ('spark_low', 45)): add(n, 4, 2, [spark(g, f) for f in range(4)])
add('ember', 8, 2, [ember(f) for f in range(4)])
for n, h in (('puff_small', 5), ('puff', 6)): add(n, h, 1, smoke(n))
add('through', 2, 2, through(False), 'feet')
add('spin', 3, 3, [spin(f) for f in range(4)], 'feet'); add('flame_line', 4, 2, [flame_line(f) for f in range(6)], 'floor'); add('snip', 4, 3, [snip(f) for f in range(4)]); add('catch', 3, 3, [catch(f) for f in range(4)])
add('thorns', 4, 3, [thorns(f) for f in range(4)], 'floor'); add('toll', 4, 2, [toll(f) for f in range(4)]); add('snuff', 5, 3, [snuff(f) for f in range(3)], 'floor')
for n in GHOSTS: add('ghost_' + n, 1, 2, [ghost(n)], 'feet')
# the boss's last blow, bigger and slower
add('through_big', 4, 2, through(True), 'feet'); add('star_big', 4, 2, [star(24, f) for f in range(4)]); add('ring_big', 5, 2, [ring(34, f) for f in range(4)]); add('puff_big', 7, 1, smoke('puff_big')); add('burst', 5, 2, [burst(f) for f in range(5)])
if __name__ == '__main__':
    F_ = [(19, 7, 1), (31, 19, 3), (31, 31, 24)]; PAL_ = {2: F_, 1: [(2, 2, 4), (31, 30, 24), (31, 21, 9)], 3: [(2, 2, 5), (18, 22, 27), (31, 31, 31)]}
    x = y = 2; hh = 0; o = Image.new('RGB', (480, 560), to8((3, 8, 11)))
    for n, (h, pal, ps, _) in NAMES.items():
        for a, _, _ in ps:
            if x + a.shape[1] > 478: x = 2; y += hh + 3; hh = 0
            for j, i in np.argwhere(a): o.putpixel((x + int(i), y + int(j)), to8(PAL_[pal][a[j, i] - 1]))
            x += a.shape[1] + 4; hh = max(hh, a.shape[0])
        x += 8
    o = o.crop((0, 0, 480, y + hh + 4)); o.save(f'{gettempdir()}/fx1.png'); o.resize((o.width * 3, o.height * 3), 0).save(f'{gettempdir()}/fx.png'); print(o.size)
