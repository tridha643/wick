"""What his feet, his second jump and his wings leave behind: pictures of the world, not of him, small and gone in ten frames.
KICKS: name -> (screen frames each, rides with him, [pictures]). A picture is [(palette, pixels, x, y from the feet)]. Dust is STEEL, fire is FIRE. No dither, no outline:
they end by getting smaller. AGAIN: the ones that start over for as long as he goes on."""
import numpy as np
S = 64
Y, X = np.mgrid[0:2 * S, 0:2 * S] - S + .5
def done(a): ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()) - S, int(ys.min()) - S
def dust(*b):
    """Flat balls standing on the floor line, lit from above: (x, how high its middle is, radius)."""
    a = np.zeros(X.shape, np.uint8)
    for x, h, r in b: a[((X - x) / 1.25) ** 2 + (Y + h) ** 2 < r * r] = 2
    for x, h, r in b: a[(((X - x + .5) / 1.25) ** 2 + (Y + h + 1) ** 2 < (r - 1) ** 2) & (Y < -h)] = 3
    a[Y > 0] = 0; return done(a)
def hoop(rx, ry, th, cy=0, gaps=0, turn=0., low=1.):
    """A flat ring of fire seen from the side. `gaps` breaks it into arcs."""
    d = np.sqrt((X / rx) ** 2 + ((Y - cy) / ry) ** 2); g = np.degrees(np.arctan2((Y - cy) / ry, X / rx)) % 360; near = np.where(Y > cy, low, .6)
    a = np.zeros(X.shape, np.uint8); m = np.abs(d - 1) * ry < th * near
    if gaps: m &= (g + turn) % (360 / gaps) < 360 / gaps * .56
    a[m] = 1; a[m & (np.abs(d - 1) * ry < th * near - .55)] = 2
    if not gaps: a[m & (np.abs(d - 1) * ry < th * near - 1.) & (Y > cy)] = 3
    return a
def spurt():
    """The first of the ring's pictures: a splash of fire he kicks off from."""
    a = hoop(6.5, 2.4, 2.2); 
    for x, h, w in ((-5, 6, 1.6), (0, 9, 2.), (5, 6, 1.6)):
        t = np.clip(-Y / h, 0, 1); m = (Y < 0) & (Y > -h) & (np.abs(X - x * (1 + .5 * t)) < w * (1 - t) + .3); a[m] = np.maximum(a[m], 2)
    a[((X / 5) ** 2 + ((Y - .3) / 1.7) ** 2 < 1)] = 3; return done(a)
def wing(tips, deep=.6, core=.42):
    """One wing of flame from the shoulder: a fan with a feather at each (x, y) tip, the first its leading edge. Its mirror image is the other."""
    o = np.array([2.5, -20.]); T = [np.array(t, float) for t in tips]; a = np.zeros(X.shape, np.uint8)
    pts = [o] + [q for i, t in enumerate(T) for q in ([t] if i == len(T) - 1 else [t, o + deep * ((t + T[i + 1]) / 2 - o)])]
    def fill(k):
        m = np.zeros(X.shape, bool); P = [o + (p - o) * k for p in pts]
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            up = (y0 > Y) != (y1 > Y); m ^= up & (X < (x1 - x0) * (Y - y0) / (y1 - y0 if y1 != y0 else 1) + x0)
        return m
    m = fill(1.); i = np.pad(m, 1); inner = m & i[:-2, 1:-1] & i[2:, 1:-1] & i[1:-1, :-2] & i[1:-1, 2:]
    a[m] = 1; a[inner] = 2; a[fill(core) & inner] = 3
    a[:, X[0] < 2] = 0; a = np.maximum(a, a[:, ::-1]); return done(a)
def ghost(m, age):
    """What a pose leaves in the air when he dashes out of it: his shape in flat fire, two sprites wide. It thins to streaks, blows back, and its last embers rise clear of him."""
    up = lambda q, dy, dx: np.roll(np.roll(q, dy, 0), dx, 1)
    thin = m & up(m, 1, 0) & up(m, -1, 0) & up(m, 0, 1) & up(m, 0, -1); row = np.floor(Y).astype(int); a = np.zeros(X.shape, np.uint8)
    if age == 0: a[m] = 1; a[thin & up(thin, 1, 0) & up(thin, -1, 0) & up(thin, 0, 1)] = 2
    elif age == 1: a[up(m, 0, -2) & (row % 4 != 0)] = 1; a[up(thin, 0, -2) & (row % 4 == 2)] = 2
    elif age == 2: a[up(m, -1, -4) & (row % 4 == 2)] = 1; a[up(thin, -1, -4) & (row % 4 == 1)] = 2
    else:
        x = int(X[0][np.nonzero(m.any(0))[0][0]] - .5)
        for dx, y, w, c in ((-3, -27, 2, 2), (2, -30, 2, 1), (6, -26, 1, 2), (9, -33, 1, 1)): a[S + y, S + x + dx:S + x + dx + w] = c
    left = np.nonzero(a.any(0))[0][0]; a[:, left + 16:] = 0
    if age < 2: a[X < X[0][left] + np.array([0, 3, 1, 4, 2, 0, 4, 1])[row % 8]] = 0             # torn behind, not cut
    return a
PUSH = [((-9, 1.6, 2.7), (-14, 1, 1.8), (-4, 1, 1.4)), ((-12, 2.8, 3.1), (-17, 1.6, 2.1), (-7, 1.2, 1.6)), ((-14, 4, 2.6), (-20, 2.8, 2), (-10, 2, 1.4)), ((-16, 5, 1.8), (-22, 3.8, 1.4), (-11, 3, 1.1)), ((-17, 5.8, 1.1), (-23, 4.6, 1))]
STEP = [((0, 1.2, 1.9),), ((-3, 2, 2.2), (2, 1, 1.4)), ((-5, 3, 1.7), (1, 1.6, 1.2)), ((-7, 4, 1.1),)]      # what one foot throws up
def dash_kicks(shapes, more):
    """The ground's dash, the air's and what follows when he holds on: ghosts of him, each where he was, and on the ground the dust of his feet. `shapes`: (mask, how far along, the picture it starts on)."""
    trail = lambda shapes, n: [[('FIRE', *done(a))] if a.any() else [] for a in (np.maximum.reduce([np.zeros(X.shape, np.uint8)] + [np.roll(ghost(m, i - at), x, 1) for m, x, at in shapes if 0 <= i - at < 4]) for i in range(n))]
    air = trail(shapes, 10); feet = lambda i: [('STEEL', *dust(*((x + far, h, r) for x, h, r in STEP[i - at]))) for far, at in ((-4, 0), (26, 4), (48, 8)) if 0 <= i - at < 4]
    return dict(bolt=(2, False, [q + ([('STEEL', *dust(*PUSH[i]))] if i < len(PUSH) else []) for i, q in enumerate(air)]), gust=(2, False, air),
                blaze=(2, False, [q + feet(i) for i, q in enumerate(trail(more, 12))]))
def on_wall(at, *b):
    """Balls of dust against a wall whose face is at x = at, in front of him or behind: (how far out from it, y, radius)."""
    a = np.zeros(X.shape, np.uint8); out = 1 if at < 0 else -1
    for d, y, r in b: a[(X - at - out * d) ** 2 + ((Y - y) / 1.25) ** 2 < r * r] = 2
    for d, y, r in b: a[(X - at - out * d) ** 2 + ((Y - y + 1) / 1.25) ** 2 < (r - 1) ** 2] = 3
    a[(X - at) * out < 0] = 0; return done(a)
def sparks(*b):
    """Short level streaks: (x, y, length, colour)."""
    a = np.zeros(X.shape, np.uint8)
    for x, y, w, c in b: a[S + y, S + x:S + x + w] = c
    return done(a)
# What he scrapes off a wall. The dust of his hand stays where it was, so it goes up past him; the sparks fly from his foot.
PUFF = [(1, -22, 1.7), (1.4, -25, 2.3), (2.2, -28, 2.3), (3, -31.5, 1.9), (3.6, -35, 1.4), (4, -38, 1)]
FLY = [((1, -3, 3, 3), (-2, -1, 2, 2)), ((-1, -2, 3, 3), (-5, 0, 2, 2), (2, -1, 1, 3)), ((-4, -1, 3, 2), (-8, 1, 2, 1), (1, -3, 2, 3)), ((-7, 0, 2, 1), (0, -2, 3, 3), (-3, 1, 1, 2)), ((-2, -1, 3, 3), (-6, -1, 2, 2)), ((-5, 0, 3, 2), (2, -3, 2, 3), (-9, 2, 1, 1))]
one = lambda pal, *pics: [[(pal, *q)] for q in pics]
KICKS = dict(
    take_off=(4, False, one('STEEL', dust((-4, 1.6, 2.4), (-8, 1, 1.8), (4, 1, 1.7)), dust((-7, 2.4, 2.2), (-12, 1.2, 1.6), (7, 1.2, 1.4)), dust((-9, 4, 1.4), (-15, 2, 1.1)))),
    ring=(4, False, one('FIRE', spurt(), done(hoop(10.5, 3, 1.5)), done(hoop(13, 3.6, 1.1, gaps=4, turn=66)))),
    beat=(4, True, one('FIRE', wing([(11, -44), (16.6, -39), (17.4, -31), (13, -24)], .74, .55), wing([(17.4, -31), (17.4, -23), (14, -17), (9, -15)], .76, .55), wing([(17.4, -14), (14, -6), (8, -1)], .62, 0))),
    land=(4, False, one('STEEL', dust((-7, 1.4, 2.2), (7, 1.4, 2.2)), dust((-11, 2, 2.1), (11, 2, 2.1), (-7, 1, 1.3), (7, 1, 1.3)), dust((-15, 3, 1.4), (15, 3, 1.4)))),
    skim=(4, False, one('STEEL', dust((-6, 1.6, 2.6), (5, 1, 1.6)), dust((-8, 2.4, 2.6), (-3, 1.2, 1.7)), dust((-9, 4, 1.7), (-4, 2, 1.1)))),
    slam=(5, False, one('STEEL', dust((-9, 1.8, 3), (9, 1.8, 3), (-13, 1, 1.8), (13, 1, 1.8)), dust((-14, 3, 3), (14, 3, 3), (-9, 1.4, 1.9), (9, 1.4, 1.9)), dust((-18, 4.6, 2.2), (18, 4.6, 2.2), (-12, 2.6, 1.3), (12, 2.6, 1.3)))),
    skid=(3, False, one('STEEL', dust((10, 1.4, 2.1), (15, 1, 1.5)), dust((13, 2.4, 2.5), (19, 1.4, 1.8), (8, 1, 1.3)), dust((15, 3.8, 1.9), (22, 2.6, 1.4)), dust((16, 5, 1.1), (23, 3.6, 1)))),
    slap=(3, False, one('STEEL', on_wall(5, (1.2, -23, 2.6), (.8, -28, 1.7), (.8, -18, 1.7)), on_wall(5, (2.8, -24, 2.8), (1.4, -31, 1.9), (1.4, -16, 1.9)), on_wall(5, (4.6, -26, 1.7), (2.4, -34, 1.3), (2.4, -14, 1.3)))),
    scrape=(3, True, [[('STEEL', *on_wall(5, PUFF[i], PUFF[(i + 3) % 6])), ('FIRE', *sparks(*FLY[i]))] for i in range(6)]),
    shove=(3, False, one('STEEL', on_wall(-6, (1.2, -7, 3.4), (.8, -13, 2), (.8, -1, 2)), on_wall(-6, (3, -7, 3.3), (1.8, -16, 2.2), (1.8, 2, 2.2)), on_wall(-6, (5, -8, 2.4), (3, -19, 1.7), (3, 5, 1.7)), on_wall(-6, (7, -9, 1.3), (4, -21, 1.1), (4, 7, 1.1)))),
    plough=(5, False, one('STEEL', dust((-7, 2, 3.2), (-13, 1.2, 2)), dust((-10, 3.2, 3.2), (-16, 1.6, 2), (-4, 1.2, 1.7)), dust((-12, 5, 2.2), (-18, 2.6, 1.3), (-5, 2, 1.1)))))
KICKS['leap'] = (2, False, one('STEEL', *(dust(*PUSH[i], (4 + i, 1 + i * .5, 1.8 - i * .25)) for i in range(5))))      # where he left the floor: twice the dust
# animation: the kick its first frame sets off
KICK_OF = dict(take_off='take_off', flip='ring', wings='beat', land='land', skim='skim', slam='slam', bolt='bolt', dash='gust', skid='skid', grip='slap', cling='scrape', kick_off='shove', blaze='blaze', veer='skid', brake='skid', leap='leap')
AGAIN = {'scrape'}
def kick_row(name):
    """Its first row in the table."""
    return sum(len(v[2]) for v in list(KICKS.values())[:list(KICKS).index(name)])
def risen(kick, t):
    """How far above a kick he is at least, t frames after it, for counting sprites on a line."""
    v = dict(take_off=56, ring=45, shove=45, leap=52).get(kick, 0); return max(0, (v * (t + 1) - 2.5 * t * (t + 1)) // 16) if v else 0
