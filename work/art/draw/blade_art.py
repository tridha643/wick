# Read by blade_moves.py. One part for each blade: its shape, his poses, its strokes.

def hand(n): return F[n].hand
def POSE_AT(n): return F[n].hand, F[n].palm
def run(f, ks, holds, *more): return [(lambda k=k: f(k, *more), n) for k, n in zip(ks, holds)]

# ==== the Pin: a fencer's. Thin silver lines, one hand up behind him ====
def pin(n=17, head=True):
    def shape(u, v):
        a = np.zeros(u.shape, np.uint8)
        m = (u > .5) & (u < n) & (np.abs(v) < np.where(u < n * .55, 1.05, .6)); a[m] = np.where(v[m] < -.05, 3, 2); a[m & (u > n - 2)] = 3
        b = ((u + 2.4) ** 2 + v * v < 2.6) & head; a[b] = np.where(v[b] < .4, 3, 2); return a
    return shape

pose('pin_a1', torso=16, near=(-58, -66), far=(84, 0), arm=(14, 92), off=(-104, -164), x=1, tail=((-92, 4), (-100, 4), (-106, 4)), look='mean')
pose('pin_a2', torso=20, near=(-52, -62), far=(80, -4), arm=(10, 78), off=(-96, -150), x=1, tail=((-70, 4), (-58, 4), (-48, 4)), look='mean')
pose('pin_b1', torso=2, near=(-48, -58), far=(66, 6), arm=(16, 104), off=(-112, -172), x=1, tail=((-48, 4), (-66, 4), (-84, 4)), look='mean')
pose('pin_b2', torso=-4, near=(-40, -52), far=(56, 6), arm=(24, 124), off=(-84, -140), x=1, tail=((-34, 4), (-40, 4), (-46, 4)), look='mean')
pose('pin_c1', torso=46, near=(-66, -72), far=(92, 2), arm=(58, 84), off=(-84, -96), x=2, tail=((-104, 4), (-112, 4), (-116, 4)), look='mean')
pose('pin_c2', torso=36, near=(-60, -68), far=(88, -2), arm=(62, 84), off=(-98, -140), x=2, tail=((-80, 4), (-70, 4), (-60, 4)), look='shut')
airborne('pin_air_a', 'pin_a1'); airborne('pin_air_b', 'pin_b1')

def pin_up(k):
    """Straight over his head: a cap of silver, and the point goes on through it."""
    p = Pic(); h = hand('pin_up'); x = h[0]; c = (-.5, -31); hurts = (-110, -70)
    if k == 0: p.moon(c, 20, 166, 374, 8, hurts, peak=.5); p.thing(pin(16), h, -90); p.line((x, -21), (x, h[1]), 2); p.glint(x, -55, 5)
    if k == 1: p.moon(c, 20.5, 176, 380, 7, hurts, peak=.66, eaten=.12); p.thing(pin(17), h, -90); p.line((x, h[1] - 18), (x, h[1] - 32), 3, .8, True); p.line((x, -21), (x, h[1]), 2)
    if k == 2: p.thing(pin(16), h, -93); p.line((x, -21), (x, h[1]), 2); p.moon(c, 21, 176, 384, 5, hurts, peak=.8, eaten=.5); burning(p, c, 21.5, 176, 384, 7, .5, 2, .3); p.line((x, h[1] - 18), (x, h[1] - 34), 2, .5, True, dash=(4, 3))
    if k == 3: p.thing(pin(15), h, -98); burning(p, c, 21.5, 176, 384, 6, .86, 2, .6); p.dots((x, h[1] - 24, 2), (x, h[1] - 32, 2))
    if k == 4: p.thing(pin(15), h, -102)
    return p

def pin_down(k):
    """All his weight on the point, and a bowl of silver under him."""
    p = Pic(); h = hand('pin_down'); x = h[0]; c = (-.5, -9); hurts = (66, 114)
    p.thing(pin(18), h, 90 if k < 3 else 86, faint=True)
    if k < 2: p.line((x, -2), (x, 10), 3)
    if k == 0: p.moon(c, 19, 186, -6, 8, hurts, peak=.5); p.glint(x, 14, 5)
    if k == 1: p.moon(c, 19.5, 182, -8, 7, hurts, peak=.62, eaten=.1); p.line((x, 12), (x, 26), 3, .8, True)
    if k == 2: p.moon(c, 20, 182, -12, 5, hurts, peak=.8, eaten=.5); burning(p, c, 20.5, 182, -12, 7, .5, 2, .3); p.line((x, 13), (x, 28), 2, .5, True, dash=(4, 3))
    if k == 3: burning(p, c, 20.5, 182, -12, 6, .86, 2, .6); p.dots((x, 18, 2), (x, 27, 2))
    return p
def pin_marks(p, k, a, b):
    """A thin straight cut with a point at both ends and a dark edge, then what's left of it, and three sparks flying on."""
    if k == 0: p.leaf(a, b, 3.6, 1, core=1.); p.edge()
    if k == 1: p.leaf(a, b, 2.4, 1, cut=(.4, 1.), core=1.); p.dots((b[0] - 1, b[1] - 6, 3), (b[0] - 6, b[1] - 1, 3), (b[0] - 11, b[1] - 9, 3), (b[0] - 4, b[1] - 10, 2)); p.edge()
MARKS = dict(pin=pin_marks)
def marks_of(blade):
    """Its five sprites side by side: a slanting mark and that breaking up, 16 by 16 each, and the left half of a level one."""
    out = np.zeros((16, 40), np.uint8)
    for i, (k, a, b) in enumerate(((0, (0, 1), (15, 14)), (1, (0, 1), (15, 14)), (0, (0, 7.5), (15.5, 7.5)))):
        p = Pic(); MARKS[blade](p, k, a, b); out[:, i * 16:i * 16 + (16 if i < 2 else 8)] = np.where(p.steel, p.steel, p.steel_faint)[OY:OY + 16, OX:OX + (16 if i < 2 else 8)]
    return out
PIN_BOX = (4, 26, -26, -4)
def burning(p, c, r, a, b, w, gone, n=2, k=0., back=.42, **q):
    """Where the silver has gone already, from the old end of the cut on, it burns: his flame eats it up."""
    d = b - a; p.tongues(c, r, a + d * (gone - back), a + d * (gone + .06), w, n, lean=10, k=k, **q)
def silver_down(k):
    """First: down from over his head, a fat crescent."""
    p = Pic(); h = hand('pin_a1'); c = (3.4, -15); hurts = (-26, 26); a, b = -92, 66
    if k == 0: p.moon(c, 25.4, a, b, 7.5, hurts, peak=.55); burning(p, c, 26, a, b, 7, .03, 1, back=.22); p.thing(pin(13), h, 2); p.glint(28, h[1] + 3, 4)
    if k == 1: p.moon(c, 25.4, a, 68, 7, hurts, eaten=.3, peak=.7); burning(p, c, 26, a, b, 9, .3); p.thing(pin(14), h, 26)
    if k == 2: p.moon(c, 25.4, a, 70, 5, hurts, eaten=.52, peak=.8); burning(p, c, 26, a, b, 7, .52, k=.35); p.thing(pin(14), h, 34); p.glint(*at(h, 34, 14), 2)
    if k == 3: p.thing(pin(14), h, 30); p.moon(c, 25.4, a, 72, 3, hurts, eaten=.74, peak=.88); burning(p, c, 26, a, b, 6, .74, k=.7)
    if k == 4: p.thing(pin(14), h, 24); p.arc(c, 25, 40, 70, .5, 2, True, dash=(3, 9))
    return p
def silver_up(k):
    """Second: back up across them, one long straight leaf."""
    p = Pic(); h = hand('pin_b1'); a, b = (0, -1), (33, -38)
    one = lambda w, gone=0., **q: p.leaf(a, b, w, -5, .5 + gone * .4, hurts=PIN_BOX, cut=(gone, 1.), **q)
    fire = lambda w, u, v: p.leaf((a[0] - 7, a[1] - 5), (b[0] - 7, b[1] - 5), w, -5, (u + v) / 2, fire=True, faint=True, cut=(u, v))
    if k == 0: p.thing(pin(13), h, -2); one(10, core=.6); p.glint(30, h[1] - 6, 4)
    if k == 1: p.thing(pin(14), h, -26); one(8, .14, core=.65); fire(6, .1, .75)
    if k == 2: p.thing(pin(14), h, -34); one(6, .45, core=.7); fire(5, .3, .85); p.glint(*at(h, -34, 14), 2)
    if k == 3: p.thing(pin(14), h, -30); one(4, .65, core=.7); fire(4, .5, .9)
    if k == 4: p.thing(pin(14), h, -24); one(2, .86); fire(3, .75, .95)
    return p
def silver_through(k):
    """The last: he goes the whole way in behind the point, under a hood of silver that's thickest over his head, and it bursts where the two meet."""
    p = Pic(); h = hand('pin_c1'); y = h[1]; c = (3.6, -20); hurts = (-26, 34); a, b = -122, 48
    moon = lambda w, gone=0., **q: p.moon(c, 31, a, b, w, hurts, eaten=gone, tip=1.6, **q)
    if k == 0: moon(13, peak=.36); p.thing(pin(20, False), h, 0); p.glint(37, y, 6)
    if k == 1: moon(11, .1, peak=.42); p.thing(pin(20, False), h, 0); p.line((34, y), (46, y), 3, .8, True); p.glint(42, y, 5)
    if k == 2: moon(8, .36, peak=.6); burning(p, c, 32, a, b, 11, .36, 2, .3); p.thing(pin(18, False), h, 0); p.line((40, y), (54, y), 3, .5, True); p.glint(52, y, 4)
    if k == 3: p.thing(pin(17), h, 2); moon(5, .6, peak=.8); burning(p, c, 32, a, b, 9, .6, 2, .5); p.line((48, y), (62, y), 2, .5, True, dash=(6, 2)); p.glint(60, y, 3)
    if k == 4: p.thing(pin(17), h, 8); burning(p, c, 32, a, b, 7, .84, 2, .7); p.line((55, y), (68, y), 2, .5, True, dash=(3, 4))
    if k == 5: p.thing(pin(17), h, 14); p.dots((66, y, 2), (71, y, 2))
    return p
pose('pin_up', torso=-6, near=(-26, -30), far=(22, -2), arm=(152, 178), off=(-52, -20), tail=((-22, 5), (-10, 5), (-2, 4)), look='mean', head=-6, foot=(55, 20))
pose('pin_down', torso=14, near=(40, -76), far=(74, -58), arm=(8, 24), off=(34, 8), y=14, tail=((-112, 5), (-130, 5), (-142, 4)), look='mean', foot=(40, 30))
MOVES['pin'] = dict(
    first=Stroke(0, run(silver_down, range(5), (2, 2, 2, 2, 1)), [('pin_a1', 3), ('pin_a2', 9)], 'swing', [('pin_air_a', 12)]),
    second=Stroke(0, run(silver_up, range(5), (2, 3, 2, 2, 1)), [('pin_b1', 3), ('pin_b2', 9)], 'swing', [('pin_air_b', 12)]),
    heavy=Stroke(0, run(silver_through, range(6), (2, 2, 2, 2, 2, 1)), [('pin_c1', 5), ('pin_c2', 9)], 'flare'),
    up=Stroke(0, run(pin_up, range(5), (2, 2, 2, 2, 1)), [('pin_up', 9), ('up_3', 6)], 'rise'),
    down=Stroke(0, run(pin_down, range(5), (2, 2, 2, 2, 1)), [('pin_down', 12)], 'fall'))
