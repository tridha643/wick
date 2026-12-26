"""What his feet, his second jump and his wings leave behind: pictures of the world, not of him, small and gone in ten frames.
KICKS: name -> (palette, screen frames each, rides with him, [(picture, x, y from the feet)]). Dust is STEEL, fire is FIRE. No dither, no outline: they end by getting smaller."""
import numpy as np
S = 40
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
KICKS = dict(
    take_off=('STEEL', 4, False, [dust((-4, 1.6, 2.4), (-8, 1, 1.8), (4, 1, 1.7)), dust((-7, 2.4, 2.2), (-12, 1.2, 1.6), (7, 1.2, 1.4)), dust((-9, 4, 1.4), (-15, 2, 1.1))]),
    ring=('FIRE', 4, False, [spurt(), done(hoop(10.5, 3, 1.5)), done(hoop(13, 3.6, 1.1, gaps=4, turn=66))]),
    beat=('FIRE', 4, True, [wing([(11, -44), (16.6, -39), (17.4, -31), (13, -24)], .74, .55), wing([(17.4, -31), (17.4, -23), (14, -17), (9, -15)], .76, .55), wing([(17.4, -14), (14, -6), (8, -1)], .62, 0)]),
    land=('STEEL', 4, False, [dust((-7, 1.4, 2.2), (7, 1.4, 2.2)), dust((-11, 2, 2.1), (11, 2, 2.1), (-7, 1, 1.3), (7, 1, 1.3)), dust((-15, 3, 1.4), (15, 3, 1.4))]),
    skim=('STEEL', 4, False, [dust((-6, 1.6, 2.6), (5, 1, 1.6)), dust((-8, 2.4, 2.6), (-3, 1.2, 1.7)), dust((-9, 4, 1.7), (-4, 2, 1.1))]),
    slam=('STEEL', 5, False, [dust((-9, 1.8, 3), (9, 1.8, 3), (-13, 1, 1.8), (13, 1, 1.8)), dust((-14, 3, 3), (14, 3, 3), (-9, 1.4, 1.9), (9, 1.4, 1.9)), dust((-18, 4.6, 2.2), (18, 4.6, 2.2), (-12, 2.6, 1.3), (12, 2.6, 1.3))]),
    bolt=('STEEL', 4, False, [dust((-7, 1.8, 2.8), (-12, 1, 1.8)), dust((-11, 2.8, 2.7), (-17, 1.4, 1.8), (-5, 1, 1.4)), dust((-14, 4.4, 1.8), (-20, 2.2, 1.2), (-8, 1.8, 1))]),
    plough=('STEEL', 5, False, [dust((-7, 2, 3.2), (-13, 1.2, 2)), dust((-10, 3.2, 3.2), (-16, 1.6, 2), (-4, 1.2, 1.7)), dust((-12, 5, 2.2), (-18, 2.6, 1.3), (-5, 2, 1.1))]))
# animation: the kick its first frame sets off
KICK_OF = dict(take_off='take_off', flip='ring', wings='beat', land='land', skim='skim', slam='slam', bolt='bolt')
def risen(kick, t):
    """How far above a kick he is at least, t frames after it, for counting sprites on a line."""
    v = dict(take_off=56, ring=45).get(kick, 0); return max(0, (v * (t + 1) - 2.5 * t * (t + 1)) // 16) if v else 0
