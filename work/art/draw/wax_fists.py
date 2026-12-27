"""The wax fists: two gauntlets nearly as big as he is, the sweep of every punch, and the ring a punch opens on the wall.

    python3 wax_fists.py --write           puts the art into knight_fists.blood at the root

Coordinates are pixels from his feet, x forward and y down, so the floor is y = 0. The fists wear STEEL, which they tint,
and the sweeps wear FIRE. The rings are background tiles: a quarter of each, turned over for the other three."""
import math, os, sys
import numpy as np
from giant_match import Pic, strips, line, W, H, OX, OY, X, Y, ROOT
from ui import slope

# ---- a fist ----
def local(x, y, ang):
    a = math.radians(ang); dx, dy = X - x, Y - y
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
def slab(u, v, u0, u1, r, c=2.2):
    """A block with cut corners, r either side of the arm."""
    w = np.abs(v); e = np.minimum(u - u0, u1 - u); return (e >= 0) & (w <= r) & (e + (r - w) >= c)
def edge(m):
    o = np.zeros_like(m)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o & ~m

def fist(p, x, y, ang, arm=0, heat=1, far=False):
    """The middle of the hand at (x, y), knuckles towards `ang`. `arm` bands of wax reach back up the arm."""
    u, v = local(x, y, ang); s = -1 if math.cos(math.radians(ang)) < -.01 else 1; v = v * s                      # thumb and light stay on top
    hand = slab(u, v, -4, 7.4, 6.6, 3.2); cuff = slab(u, v, -8, -4, 5.2, 1.4); shapes = [cuff, hand]
    for k in range(arm): shapes.insert(0, slab(u, v, -13.4 - 5 * k, -8.6 - 5 * k, 4.4 - .7 * k, 1.4))
    whole = np.zeros((H, W), bool)
    for m in shapes: whole |= m
    p.wood[edge(whole)] = 1
    for m in shapes:
        p.wood[m] = 2
        inner = m & ~np.roll(m, 1, 0) if abs(math.sin(math.radians(ang))) < .8 else m & ~np.roll(m, 1, 1)
        if not far: p.wood[inner & (v < 0) | (m & (v < -2.6) & (v > -4) & (u < -4.8))] = 3
    for k in range(arm + 1): p.wood[whole & (np.abs(u + 4 + 5 * k - (0 if k == 0 else .6)) < .55)] = 1                     # the gaps between the bands
    p.wood[hand & (u > 2.4) & (np.abs(np.abs(v) - 2.1) < .5)] = 1                                            # fingers
    p.wood[hand & (u > 1.2) & (u < 2.3) & (np.abs(v) < 5.6)] = 1
    glow = hand & (u > 3.4) & (np.abs(np.abs(v) - 2.1) >= .5)
    if heat == 1 and not far: p.wood[glow & (u > 4.8) & (u < 6.9)] = 3
    if heat == 2: p.wood[glow | (hand & (u > -1.5) & (np.abs(v) < 4))] = 3
    if far: p.wood[p.wood == 3] = 2
    return p

# ---- a sweep: a fat lens between two arcs, white, with the fire it drags along its outer edge ----
def sweep(p, cx, cy, r, a0, a1, fat, ry=None, tail=.35, streaks=1):
    """From angle a0, where it began, to a1, where the fist is. `fat` its greatest width, nearest the fist."""
    ry = ry or r; dx, dy = X - cx, (Y - cy) * r / ry; q = np.hypot(dx, dy); a = np.degrees(np.arctan2(dy, dx))
    t = (a - a0) / (a1 - a0) if a1 > a0 else (a0 - a) / (a0 - a1)
    for w in (-360, 360): t = np.where((t < 0) | (t > 1), ((a + w - a0) if a1 > a0 else (a0 - a - w)) / abs(a1 - a0), t)
    on = (t >= 0) & (t <= 1); f = np.clip(np.where(t < .72, t / .72, (1 - t) / .28 + .25), 0, 1) ** .8 * fat
    p.fire[on & (q <= r + 1.2) & (q >= r - f - 1.2)] = 2
    p.fire[on & (q <= r) & (q >= r - f)] = 3
    for k in range(streaks):
        rr = r - fat - 3 - 3 * k; p.fire[on & (np.abs(q - rr) < .55) & (t > .3 + .1 * k) & (t < .85 - .1 * k)] = 2
    return p

# ---- rings: 40x40 pixels, one quarter, the middle at its top left corner ----
def ring(r, thick, ticks, inner, hot, gaps=0, size=40):
    """Colour 1 the ring and 3 its white-hot line. `ticks` = (from, to) or None, every 30 degrees. `gaps` breaks it into arcs."""
    y, x = np.mgrid[0:size, 0:size] + .5; q = np.hypot(x, y); a = np.degrees(np.arctan2(y, x)); g = np.zeros((size, size), np.uint8)
    on = np.abs(q - r) <= thick / 2
    if gaps: on &= np.abs((a + 15) % 30 - 15) > gaps
    g[on] = 1
    if hot: g[on & (np.abs(q - r + inner) <= hot / 2)] = 3
    if ticks:
        for k in range(4):
            t = math.radians(30 * k); d = np.abs(-x * math.sin(t) + y * math.cos(t)); l = x * math.cos(t) + y * math.sin(t)
            g[(d <= 1.05) & (l >= ticks[0]) & (l <= ticks[1])] = 1
            if hot: g[(d <= .6) & (l >= ticks[0] + 1) & (l <= ticks[1] - 2)] = 3
    return g

# ---- pictures: a fist by itself is drawn round (0, 0), what belongs to one moment of a punch from his feet ----
TURNS = [0, 45, 90, 135, 180, 225, 270, 315]
def cut(p):
    """A lone fist on three sprites, wherever each has to stand. A corner of a slanted one's cuff may be left out."""
    m = p.wood > 0; ys, xs = np.nonzero(m); s = np.pad(m.astype(int), ((1, 0), (1, 0))).cumsum(0).cumsum(1); best = (0, None)
    at = [(x, y) for x in range(xs.min() - 7, xs.max() + 1) for y in range(ys.min() - 15, ys.max() + 1)]
    n = {(x, y): s[y + 16, x + 8] - s[y, x + 8] - s[y + 16, x] + s[y, x] for x, y in at}
    at = sorted([q for q in at if n[q] > 24], key=lambda q: -n[q])
    def both(q, r):
        x0, x1, y0, y1 = max(q[0], r[0]), min(q[0], r[0]) + 8, max(q[1], r[1]), min(q[1], r[1]) + 16
        return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0] if x0 < x1 and y0 < y1 else 0
    for i, a in enumerate(at):
        if n[a] * 3 <= best[0]: break
        for j in range(i + 1, len(at)):
            b = at[j]
            if n[a] + 2 * n[b] <= best[0]: break
            two = n[a] + n[b] - both(a, b)
            for c in at[j + 1:]:
                if two + n[c] <= best[0]: break
                t = two + n[c] - both(a, c) - both(b, c)
                if t > best[0] and (both(a, b) == 0 or both(a, c) == 0 or both(b, c) == 0): best = (t, [a, b, c])
    keep = np.zeros_like(m)
    for x, y in best[1]: keep[y:y + 16, x:x + 8] = True
    p.wood[~keep] = 0; return best[1], best[0] / m.sum()

def lone(ang, heat=1, far=False):
    p = fist(Pic(), 0, 0, ang, heat=heat, far=far); s, kept = cut(p); assert kept > .9, (ang, kept)
    return p.wood, [(x - OX, y - OY) for x, y in s], 0

HUGE = 1.42
def huge(p, x, y, arm=1):
    """The fist of the big one, half as large again: only while it hits."""
    q = fist(Pic(), 0, 0, 0, arm, 2); ys, xs = np.nonzero(q.wood)
    for v in range(H):
        for u in range(W):
            a = int(round((u - OX - x) / HUGE)) + OX; b = int(round((v - OY - y) / HUGE)) + OY
            if 0 <= a < W and 0 <= b < H and q.wood[b, a]: p.wood[v, u] = q.wood[b, a]
    return p
def arm(p, x, y, ang, n):
    """Only the bands that reach back from a fist at (x, y): the fist itself is another picture."""
    q = fist(Pic(), x, y, ang, n); one = fist(Pic(), x, y, ang); m = (q.wood > 0) & (one.wood == 0); p.wood[m] = q.wood[m]; return p
def upright(size, *spots):
    """Fists with their knuckles up on a square of its own, each at (x, y) and so many times as large."""
    global X, Y
    out = np.zeros((size, size), np.uint8); keep = X, Y
    for x, y, k in spots:
        X, Y = (keep[0] - x) / k, (keep[1] - y) / k
        q = fist(Pic(), 0, 0, -90).wood[OY:OY + size, OX:OX + size]; out[q > 0] = q[q > 0]
    X, Y = keep; return out
def wire(p, x0, x1, y, k):
    """Molten wax between his hand and the fist that got away: it sags, and beads run along it."""
    for x in range(x0, x1):
        t = (x - x0) / max(1, x1 - x0); yy = y + math.sin(t * math.pi) * 1.6 * (1, -.4)[k % 2]; r = .9 + 1.1 * math.cos((x - 7 * k) * .9) ** 4 + 1.6 * max(0, 1 - (x - x0) / 5) + 1.6 * max(0, 1 - (x1 - x) / 5)
        c = np.abs(Y - yy); on = np.abs(X - x - .5) < .5
        p.fire[on & (c <= r + 1)] = 2; p.fire[on & (c <= r - .3)] = 3
    return p
def wake(p, x, y, n, k):
    """Streaks behind a flying fist."""
    for i, (dy, l) in enumerate(((-9, 22), (8, 26), (-5, 12), (5, 15))[:n]):
        p.streak(max(9, int(x - 10 - l + (k * 5 + i * 3) % 7)), int(x - 10), int(y + dy), 3 if i % 2 == k % 2 else 2)
    return p

def big(k):
    """The crescent of the big one, and what shows of his arm. The fist itself is in his two hands' sprites."""
    p = Pic()
    if k < 2:
        sweep(p, 2, -21, 40, (-97, -84)[k], (2, 2)[k], (18, 9)[k], ry=22, streaks=0); q = huge(Pic(), 36 + k, -14).wood; m = q > 0; p.fire[m] = 0
        m &= X < 24 + k; p.wood[m] = q[m]
    else: sweep(p, 2, -21, 40, -70, 10, 4, ry=22, streaks=0); arm(p, 33, -11, 0, 2)
    return p
STROKES = {
    'LEFT_1': lambda: arm(sweep(Pic(), 6, -20, 28, 140, -4, 9, ry=20, streaks=0), 28, HIGH, 0, 1),
    'LEFT_2': lambda: arm(sweep(Pic(), 6, -20, 28, 80, -4, 5, ry=20, streaks=0), 28, HIGH, 0, 1),
    'RIGHT_1': lambda: arm(sweep(Pic(), 5, -14, 30, -84, -18, 9, ry=24, streaks=0), 28, -10, 0, 1),
    'RIGHT_2': lambda: arm(sweep(Pic(), 5, -14, 30, -62, -18, 5, ry=24, streaks=0), 28, -10, 0, 1),
    'BIG_1': lambda: big(0), 'BIG_2': lambda: big(1), 'BIG_3': lambda: big(2),
    'UP_1': lambda: arm(sweep(Pic(), -2, -19, 25, 52, -72, 11, ry=36, streaks=0), 7, -44, -90, 2),
    'UP_2': lambda: arm(sweep(Pic(), -2, -24, 25, 10, -72, 5, ry=28, streaks=0), 7, -44, -90, 2),
    'UP_3': lambda: arm(Pic(), 7, -40, -90, 1),
    'DOWN_1': lambda: arm(sweep(Pic(), -3, -14, 22, -105, 62, 8, ry=22), 4, 0, 90, 1),
    'FALL_1': lambda: fall(0), 'FALL_2': lambda: fall(1),
    'WIRE_1': lambda: wake(wire(Pic(), 12, 35, -11, 0), 42, -11, 4, 0), 'WIRE_2': lambda: wake(wire(Pic(), 12, 35, -11, 1), 42, -11, 4, 1),
    'WIND_1': lambda: arm(Pic(), -18, -11, 180, 1), 'WIND_2': lambda: arm(Pic(), -23, -11, 180, 2),
}
def fall(k):
    """The dive: he and the fist come down so fast that the air burns round it."""
    p = arm(Pic(), 4, 0, 90, 1); s = 1 if k else -1
    for x0, x1, r in ((-6, -9, 2.6), (14, 17, 2.6)): p.tongue(x0, 2, x1 + s, -26 - 4 * k, r, s)
    p.streak(-3, -2, -30 - k, 2); p.streak(10, 11, -34 + 3 * k, 2); return p

RINGS = [   # the big one, five stages; then the hooks' small one, four. All of one kind stay on the same tiles.
    [ring(31, 9, None, 0, 5.5), ring(33, 6.5, (27, 40), 1, 3), ring(34, 4.6, (28, 40), .8, 1.8), ring(35, 2.6, (31, 40), 0, 0), ring(36.4, 2.2, None, 0, 0, 7)],
    [ring(8.5, 8, None, 0, 5, size=16), ring(11.5, 4, (7, 16), .5, 1.8, size=16), ring(13, 2, (10, 16), 0, 0, size=16), ring(14, 1.8, None, 0, 0, 8, size=16)]]

# ---- every moment of every punch: how long, his pose, the stroke, the fist in front, the one behind, his lean ----
# Keep the cuff over the wrist. During a straight punch the other hand folds under his chest.
LOW, HIGH = -7, -25
RECOVER = (('F0', 20, -14), ('B135', -3, -8))
MOVES = {
    'left':  [(2, 'quick_3', None, ('F135', -3, LOW), ('B0', 21, -15), -1), (3, 'through', 'LEFT_1', ('H0', 28, HIGH), ('B180', -7, -10), 2), (3, 'through', 'LEFT_2', ('F0', 28, HIGH), ('B180', -7, -10), 2), (8, 'quick_4', None, *RECOVER, 0)],
    'right': [(2, 'settle', None, ('F180', -7, -11), ('B0', 13, -10), -1), (3, 'thrust_2', 'RIGHT_1', ('H0', 28, -10), ('B180', -5, LOW), 2), (3, 'thrust_3', 'RIGHT_2', ('F0', 28, -10), ('B180', -6, LOW), 2), (8, 'quick_4', None, *RECOVER, 0)],
    'big':   [(3, 'thrust_1', 'WIND_1', ('F180', -18, -11), ('B0', 15, -21), -1), (5, 'thrust_1', 'WIND_2', ('H180', -23, -11), ('B0', 16, -21), -3), (3, 'thrust_2', 'BIG_1', ('HUGE_A1', 0, 0), ('HUGE_B1', 0, 0), 3), (3, 'thrust_2', 'BIG_2', ('HUGE_A2', 0, 0), ('HUGE_B2', 0, 0), 3), (4, 'thrust_3', 'BIG_3', ('F0', 33, -11), ('B180', -6, LOW), 2), (10, 'quick_4', None, *RECOVER, 0)],
    'up':    [(2, 'coil', None, ('H45', 15, LOW), ('B180', -14, -11), 0), (3, 'up_1', 'UP_1', ('H270', 7, -44), ('B135', -9, LOW), 0), (3, 'up_1', 'UP_2', ('F270', 7, -44), ('B135', -9, LOW), 0), (6, 'up_1', 'UP_3', ('F270', 7, -40), ('B135', -9, LOW), 0)],
    'down':  [(2, 'air_a1', None, ('H270', 15, -21), ('B135', -9, LOW), 0), (2, 'down_2', 'DOWN_1', ('H90', 4, 0), ('B225', -10, -24), 0), (2, 'down_2', 'FALL_1', ('H90', 4, 0), ('B225', -10, -24), 0), (2, 'down_2', 'FALL_2', ('H90', 4, 0), ('B225', -10, -24), 0), (10, 'slam_3', None, ('H90', 13, LOW), ('B180', -12, -9), 0)],
    'rocket': [(2, 'dash_3', 'WIRE_1', ('H0', 42, -11), ('B180', -10, -11), 0), (2, 'dash_4', 'WIRE_2', ('H0', 42, -11), ('B180', -10, -11), 0), (3, 'skid_1', None, ('H0', 16, -16), ('B180', -20, -10), 0), (3, 'skid_2', None, ('F0', 17, -14), ('B180', -18, -9), 0), (1, 'settle', None, ('F0', 13, -11), ('B180', -7, -9), 0)],
}
# Poses whose hands say too little. The rest hold each fist a little further out than the hand.
BOB = [(0, 1), (1, 0), (2, 1), (1, 2)]       # standing, they rise with his breath, the far one a little later
HOLDS = {**{('idle_%d' % (k + 1),): (('F90', 13, LOW - a), ('B90', -13, LOW - b)) for k, (a, b) in enumerate(BOB)},
         ('tie_1', 'tie_2', 'tie_3', 'cuff_1', 'cuff_2'): (('F270', 14, -13), ('B90', -13, LOW)),      # he has a look at one of them
         ('melt_4',): (('F90', 15, LOW), ('B90', -15, LOW)), ('melt_5', 'melt_6'): (('F90', 16, LOW), ('B90', -16, LOW))}
# Long recoveries may outlast the last cel, with the same arms still out.
HOLDS[('quick_4',)] = RECOVER
HOLDS[('settle',)] = (('F0', 13, -11), ('B180', -7, -9))
# With a creature about he brings the far fist up to his side.
GUARD = [(('F90', 13, LOW - a), ('B180', -11, -11 - b)) for a, b in BOB]
# The hands trade places on the run. The one further forward holds the upper glove.
for k, (x, y, b) in enumerate([(20, -15, -6), (20, -14, -4), (18, -11, 0), (17, -15, 0), (18, -15, -1), (18, -14, 1), (18, -11, 0), (20, -16, -5)]):
    HOLDS[('run_%d' % (k + 1), 'run_fire_%d' % (k + 1))] = (('F0', x, y), ('B180', b, -9))
def round_him(name, count, cy, first, r=13):
    """Turning over, his fists go round him, always across from each other."""
    for k in range(count):
        a = first + 360 * k // count; t = round(a / 45) % 8; q = [(round(s * r * math.cos(math.radians(a))), min(-8, round(cy + s * r * .8 * math.sin(math.radians(a))))) for s in (1, -1)]
        HOLDS[('%s_%d' % (name, k + 1),)] = (('F%d' % (t * 45), *q[0]), ('B%d' % ((t + 4) % 8 * 45), *q[1]))
round_him('roll', 6, -11, 0); round_him('flip', 4, -16, -45)
def grip(x, y, *names, back=('B90', -13, LOW)):
    """On the move one fist holds a creature up: `x` and `y` are its middle, and it has the creature's front half. The other
    stays by his legs, for the flame streams behind him up there and leaves no room on a line."""
    HOLDS[names] = (('F270', x, y), back)
def between(x, y, *names):
    """Standing, and when he winds up, he has both on it."""
    grip(x + 12, y, *names, back=('B270', x - 12, y))
grip(20, HIGH, 'scoop_2', back=('B180', -14, HIGH)); grip(12, -34, 'scoop_3'); grip(7, -37, 'scoop_4')
grip(9, -36, 'carry_run_3', 'carry_run_4', 'carry_run_7', 'carry_run_8'); grip(7, -36, 'carry_run_1', 'carry_run_2', 'carry_run_5', 'carry_run_6')
grip(5, -36, *('carry_dash_%d' % k for k in range(1, 5)), back=('B180', -16, LOW)); grip(6, -36, 'aloft_1', 'aloft_2', 'aloft_3')
grip(4, -35, 'loft_1'); grip(1, -32, 'loft_2')
between(0, -38, 'carry_1'); between(0, -39, 'carry_2'); between(-6, -37, 'heft_1'); between(-9, -34, 'heft_2'); between(0, -34, 'hoist_1'); between(0, -32, 'hoist_2'); between(0, -40, 'dunk_1')
# Then the one flies out after it, above the lines of whoever is there to be hit, and the other goes back.
HOLDS.update({('scoop_1',): (('F0', 16, HIGH), ('B180', -14, HIGH)),
    ('hurl_1',): (('F0', 24, HIGH), ('B180', -14, HIGH)), ('hurl_2',): (('F0', 27, HIGH), ('B180', -14, HIGH)), ('hurl_3',): (('F45', 19, HIGH), ('B225', -12, HIGH)),
    ('fling_1',): (('F0', 23, -15), ('B180', -14, HIGH - 5)), ('fling_2',): (('F45', 23, -9), ('B180', -14, HIGH - 5)), ('fling_3',): (('F45', 17, -20), ('B225', -12, HIGH - 3)),
    ('hoist_3',): (('F270', 10, -42), ('B270', -10, -42)), ('hoist_4',): (('F270', 11, -45), ('B270', -11, -45)), ('hoist_5',): (('F0', 17, HIGH), ('B180', -14, HIGH)),
    ('dunk_2',): (('F90', 13, HIGH), ('B225', -12, HIGH)), ('dunk_3',): (('F90', 12, HIGH), ('B225', -12, HIGH)),
    ('spike_1',): (('F90', 6, 1), ('B225', -12, -27)), ('spike_2',): (('F90', 9, -4), ('B225', -12, -25))})

def sort(p):
    """(pixels, spots, how many of them are wax). Wax and fire have sprites of their own, the wax in front."""
    p.fire[p.wood > 0] = 0; best = None; a = p.wood + p.fire
    for cold in strips(p.wood > 0):
        for hot in strips(p.fire > 0):
            key = (max(0, len(cold + hot) - 11), line(cold + hot), len(cold + hot))
            if best is None or key < best[0]: best = (key, cold, hot)
    _, cold, hot = best; hot.sort(key=lambda q: -q[0])          # nearest the fist first: a full line drops the tail
    assert len(cold + hot) <= 11; return p.wood, p.fire, [(x - OX, y - OY) for x, y in cold], [(x - OX, y - OY) for x, y in hot]

def pictures():
    """name -> (wax pixels, fire pixels, the wax's spots, the fire's)"""
    out = {}; none = np.zeros((H, W), np.uint8)
    for n, l in (('F', TURNS), ('B', TURNS), ('H', (0, 45, 90, 180, 270))):
        for a in l: q = lone(a, 2 if n == 'H' else 1, n == 'B'); out[n + str(a)] = (q[0], none, q[1], [])
    for k in (0, 1):
        q = huge(Pic(), 36 + k, -14).wood; q[X < 24 + k] = 0
        for i, y in enumerate((-25, -9)): out['HUGE_%s%d' % ('AB'[i], k + 1)] = (q, none, [(24 + k + 8 * j, y) for j in (2, 1, 0)], [])
    for n, f in STROKES.items():
        p = f()
        if n.startswith('WIRE'):
            # At full stretch the hand ends at x=17 and the cuff starts at 33. Only two sprites
            # may fit behind him on that line. Keep the whole link in those first two.
            out[n] = (p.wood, p.fire, [], [(25, -20), (17, -20), (9, -20), (33, -14), (24, -3), (16, -3), (8, -3)])
        else: out[n] = sort(p)
    return out

# ---- into knight_fists.blood ----
MARK = '// ---- drawn by work/art/draw/wax_fists.py ----\n'
def both(wax, fire): return np.where(wax > 0, wax, np.where(fire > 0, fire + 3, 0))
def write():
    P = pictures(); names = list(P); cels, times, art, rows = [], [], '', ''
    for n, (wax, fire, cold, hot) in P.items():
        a = both(wax, fire); keep = np.zeros_like(a, bool)
        for x, y in cold + hot: keep[max(0, y + OY):y + OY + 16, max(0, x + OX):x + OX + 8] = True
        a = np.where(keep, a, 0); ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        art += 'const %s: str = """\n%s    """\n\n' % (n, ''.join('    ' + ''.join('.123abc'[c] for c in r) + '\n' for r in a[y0:y1, x0:x1]))
        spots = lambda l: '[%s]' % ', '.join('(%d, %d)' % (x, y) for x, y in l)
        rows += '        Picture { art: %s, wide: %d, x: %d, y: %d, wax: %s, fire: %s },\n' % (n, x1 - x0, x0 - OX, y0 - OY, spots(cold), spots(hot))
    for m, l in MOVES.items():
        t = []
        for n, pose, st, f, b, lean in l:
            t += [len(cels)] * n; cels.append([names.index(st) if st else 255, names.index(f[0]), f[1], f[2], names.index(b[0]), b[1], b[2], lean])
        times.append(t)
    out = MARK + '\n' + art
    out += '/// Fists by themselves: eight ways in front, eight behind, then five white hot. After those the great one, in halves, and the strokes.\n'
    out += 'fn pictures() -> Vec<Picture> {\n    [\n' + rows + '    ]\n}\n\n'
    out += '/// Every moment of a punch: its stroke, the fist in front and where it is, the one behind, and how far he leans.\n'
    out += 'const CELS: [[i64; 8]; %d] = [\n%s]\n\n' % (len(cels), ''.join('    %s,\n' % c for c in cels))
    out += '/// Which of them each frame of a move shows, from the press.\n'
    out += 'const TIMES: [[u8]; %d] = [\n%s]\n\n' % (len(times), ''.join('    %s,\n' % t for t in times))
    out += '/// Poses whose hands say too little: the fist in front, then the one behind.\nfn holds() -> Vec<(str, [i64; 6])> {\n    [\n'
    for k, (f, b) in [*HOLDS.items(), *((('guard',), g) for g in GUARD)]:
        for n in k: out += '        ("%s", [%d, %d, %d, %d, %d, %d]),\n' % (n, names.index(f[0]), f[1], f[2], names.index(b[0]), b[1], b[2])
    out += '    ]\n}\n\n/// A quarter of each ring, its middle at the top left: the great one and then the small one. One is its colour and two its white.\n'
    for i, l in enumerate(RINGS):
        for k, g in enumerate(l): out += 'const RING_%s_%d: str = """\n%s    """\n\n' % ('AB'[i], k + 1, ''.join('    ' + ''.join('.1.2'[c] for c in r) + '\n' for r in g))
    pair = upright(32, (9.5, 12, 1.3), (21, 18, 1.3)); under = slope(48, 48)[8:40, 8:40]
    for n, g in (('ICON', upright(16, (7.5, 8, .93))), ('SLAB', np.where(pair > 0, pair, under))):
        out += '%sconst %s: str = """\n%s    """\n\n' % ('/// The floor\'s, then the pages\' on a slab.\n' if n == 'ICON' else '', n, ''.join('    ' + ''.join('.123'[c] for c in r) + '\n' for r in g))
    path = os.path.join(ROOT, 'knight_fists.blood'); s = open(path).read(); open(path, 'w').write(s[:s.index(MARK)] + out.rstrip('\n') + '\n')

if __name__ == '__main__' and '--write' in sys.argv: write()
