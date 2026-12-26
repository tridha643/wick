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
    p = Pic(); h = hand('pin_up'); x = h[0]; c = (-.5, -31); hurts = (-110, -70); shaft = lambda: p.line((x, -21), (x, h[1]), 2)
    if k == 0: p.moon(c, 20, 166, 374, 8, hurts, peak=.5); p.thing(pin(16), h, -90); shaft(); p.glint(x, -55, 5)
    if k == 1: p.moon(c, 20.5, 176, 380, 7, hurts, peak=.66, eaten=.12); p.thing(pin(17), h, -90); p.line((x, h[1] - 18), (x, h[1] - 32), 3, .8, True); shaft()
    if k == 2: p.thing(pin(16), h, -93); shaft(); fading(p, c, 21, 176, 384, .42)
    if k == 3: p.thing(pin(15), h, -98); fading(p, c, 21, 176, 384, .74, True)
    if k == 4: p.thing(pin(15), h, -102)
    return p
def pin_down(k):
    """All his weight on the point, and a bowl of silver under him."""
    p = Pic(); h = hand('pin_down'); x = h[0]; c = (-.5, -9); hurts = (66, 114)
    p.thing(pin(18), h, 90 if k < 3 else 86, faint=True)
    if k < 2: p.line((x, -2), (x, 10), 3)
    if k == 0: p.moon(c, 19, 186, -6, 8, hurts, peak=.5); p.glint(x, 14, 5)
    if k == 1: p.moon(c, 19.5, 182, -8, 7, hurts, peak=.62, eaten=.1); p.line((x, 12), (x, 26), 3, .8, True)
    if k == 2: fading(p, c, 20, 182, -12, .42)
    if k == 3: fading(p, c, 20, 182, -12, .74, True)
    return p
def pin_marks(p, k, a, b):
    """A thin straight cut with a point at both ends and a dark edge, then what's left of it, and three sparks flying on."""
    if k == 0: p.leaf(a, b, 3.6, 1, core=1.); p.edge()
    if k == 1: p.leaf(a, b, 2.4, 1, cut=(.4, 1.), core=1.); p.dots((b[0] - 1, b[1] - 6, 3), (b[0] - 6, b[1] - 1, 3), (b[0] - 11, b[1] - 9, 3), (b[0] - 4, b[1] - 10, 2)); p.edge()
MARKS = dict(pin=pin_marks)
def marks_of(blade):
    """Its five sprites side by side: a slanting mark and that breaking up, 16 by 16 each, and the left half of a level one."""
    out = np.zeros((16, 40), np.uint8)
    if isinstance(MARKS[blade], list):                 # or five pictures of its own, 8 by 16
        for i, f in enumerate(MARKS[blade]): p = f(); out[:, i * 8:i * 8 + 8] = np.where(p.steel, p.steel, p.steel_faint)[OY:OY + 16, OX:OX + 8]
        return out
    for i, (k, a, b) in enumerate(((0, (0, 1), (15, 14)), (1, (0, 1), (15, 14)), (0, (0, 7.5), (15.5, 7.5)))):
        p = Pic(); MARKS[blade](p, k, a, b); out[:, i * 16:i * 16 + (16 if i < 2 else 8)] = np.where(p.steel, p.steel, p.steel_faint)[OY:OY + 16, OX:OX + (16 if i < 2 else 8)]
    return out
PIN_BOX = (4, 26, -26, -4)
def burning(p, c, r, a, b, w, gone, n=2, k=0., back=.42, **q):
    """Where the silver has gone already, from the old end of the cut on, it burns: his flame eats it up."""
    d = b - a; p.tongues(c, r, a + d * (gone - back), a + d * (gone + .06), w, n, lean=10, k=k, **q)
def fading(p, c, r, a, b, gone, last=False):
    """The blow is over: one frame of a thin edge along the whole cut, its old end his flame, and one of a last hair of it."""
    on = lambda d, t, u, w, k, **q: p.arc(c, r - d, *sorted((a + (b - a) * t, a + (b - a) * u)), w, k, True, **q)
    if last: on(.5, gone, .97, .6, 3); return
    on(2.5, gone + .1, .86, .6, 2); on(1, gone, .97, 1.1, 3); on(2, gone - .16, gone, .6, 2, fire=True); on(.8, gone - .28, gone, .9, 3, fire=True)
def silver_down(k):
    """First: down from over his head, a fat crescent."""
    p = Pic(); h = hand('pin_a1'); c = (3.4, -15); hurts = (-26, 26); a, b = -92, 66
    if k == 0: p.moon(c, 25.4, a, b, 7.5, hurts, peak=.55); burning(p, c, 26, a, b, 7, .03, 1, back=.22); p.thing(pin(13), h, 2); p.glint(28, h[1] + 3, 4)
    if k == 1: p.moon(c, 25.4, a, 68, 7, hurts, eaten=.3, peak=.7); burning(p, c, 26, a, b, 9, .3); p.thing(pin(14), h, 26)
    if k == 2: fading(p, c, 25.4, a, 70, .44); p.thing(pin(14), h, 34)
    if k == 3: p.thing(pin(14), h, 32); fading(p, c, 25.4, a, 72, .6, True)
    if k == 4: p.thing(pin(14), h, 24)
    return p
def silver_up(k):
    """Second: back up across them, one long straight leaf."""
    p = Pic(); h = hand('pin_b1'); a, b = (0, -1), (33, -38)
    one = lambda w, gone=0., **q: p.leaf(a, b, w, -5, .5 + gone * .4, hurts=PIN_BOX, cut=(gone, 1.), **q)
    fire = lambda w, u, v: p.leaf(a, b, w, -5, u + (v - u) * .7, fire=True, faint=True, cut=(u, v))
    if k == 0: p.thing(pin(13), h, -2); one(10, core=.6); p.glint(30, h[1] - 6, 4)
    if k == 1: p.thing(pin(14), h, -26); one(8, .14, core=.65)
    if k == 2: p.thing(pin(14), h, -34); one(3.6, .5, core=.8); fire(4, .2, .52)
    if k == 3: p.thing(pin(14), h, -32); p.path([(24, -25), (29, -31), (33, -38)], 3, .6, True)
    if k == 4: p.thing(pin(14), h, -24)
    return p
def silver_through(k):
    """The last: he goes the whole way in behind the point, under a hood of silver that's thickest over his head, and it bursts where the two meet."""
    p = Pic(); h = hand('pin_c1'); y = h[1]; c = (3.6, -20); hurts = (-26, 34); a, b = -122, 48
    moon = lambda w, gone=0., **q: p.moon(c, 31, a, b, w, hurts, eaten=gone, tip=1.6, **q)
    if k == 0: moon(13, peak=.36); p.thing(pin(20, False), h, 0); p.glint(37, y, 6)
    if k == 1: moon(11, .1, peak=.42); p.thing(pin(20, False), h, 0); p.line((34, y), (46, y), 3, .8, True); p.glint(42, y, 5)
    if k == 2: fading(p, c, 31, a, b, .46); p.thing(pin(18, False), h, 0); p.glint(52, y, 4)
    if k == 3: p.thing(pin(17), h, 2); fading(p, c, 31, a, b, .64, True); p.glint(60, y, 3)
    if k == 4: p.thing(pin(17), h, 14)
    return p
pose('pin_up', torso=-6, near=(-26, -30), far=(22, -2), arm=(92, 170), off=(-52, -20), tail=((-22, 5), (-10, 5), (-2, 4)), look='mean', head=-6, foot=(55, 20))
pose('pin_down', torso=14, near=(40, -76), far=(74, -58), arm=(8, 24), off=(34, 8), y=14, tail=((-112, 5), (-130, 5), (-142, 4)), look='mean', foot=(40, 30))
MOVES['pin'] = dict(
    first=Stroke(0, run(silver_down, range(5), (2, 3, 1, 1, 2)), [('pin_a1', 3), ('pin_a2', 9)], 'swing', [('pin_air_a', 12)]),
    second=Stroke(0, run(silver_up, range(5), (2, 3, 1, 1, 3)), [('pin_b1', 3), ('pin_b2', 9)], 'swing', [('pin_air_b', 12)]),
    heavy=Stroke(0, run(silver_through, range(5), (2, 3, 1, 1, 4)), [('pin_c1', 5), ('pin_c2', 9)], 'flare'),
    up=Stroke(0, run(pin_up, range(5), (2, 3, 1, 1, 2)), [('pin_up', 9), ('up_3', 6)], 'rise'),
    down=Stroke(0, run(pin_down, range(5), (2, 3, 1, 1, 2)), [('pin_down', 12)], 'fall'))

# ==== the Twin needles: a storm of stabs from both hands, and the thread they leave in whoever they hit ====
def needle(n=21):
    def shape(u, v):
        a = np.zeros(u.shape, np.uint8); m = (u > 0) & (u < n) & (np.abs(v) < np.where(u < 7, 1.0, .55)); a[m] = np.where((v[m] < 0) | (u[m] > 9), 3, 2); a[(u > 1.4) & (u < 3.2) & (np.abs(v) < .5)] = 1; return a
    return shape
def thread(p, a, b, sag=0, wave=0, n=1.5, phase=0, dash=None, c=2):
    """Thread from a to b, always faint."""
    q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * math.sin(math.pi * t) + wave * math.sin(t * n * 2 * math.pi + phase)) for t in np.linspace(0, 1, 24)]; p.path(q, c, .5, True, dash=dash)

pose('ned_a1', torso=30, near=(-50, -58), far=(74, 2), arm=(58, 88), off=(-76, -20), x=0, tail=((-84, 4), (-96, 4), (-108, 4)), look='mean')
pose('ned_b1', torso=36, near=(-46, -58), far=(70, 0), arm=(-88, -40), off=(62, 88), x=1, tail=((-74, 4), (-94, 4), (-114, 4)), look='mean')
pose('ned_d1', torso=20, near=(-54, -62), far=(78, 0), arm=(70, 80), off=(-60, 20), x=1, tail=((-100, 4), (-112, 4), (-120, 4)), look='mean')
pose('ned_e1', torso=44, near=(-60, -70), far=(84, 0), arm=(-70, -110), off=(74, 92), x=2, tail=((-96, 4), (-88, 4), (-80, 4)), look='shut')
pose('ned_w', torso=-10, near=(-10, -40), far=(40, -34), arm=(-70, 40), off=(-30, 96), x=-2, tail=((-10, 4), (0, 4), (10, 4)), look='mean')
pose('ned_c1', torso=42, near=(-60, -68), far=(88, 2), arm=(84, 98), off=(66, 80), x=2, tail=((-100, 4), (-110, 4), (-118, 4)), look='shut')
pose('ned_c2', torso=16, near=(-46, -56), far=(66, -2), arm=(116, 124), off=(20, 44), x=2, tail=((-70, 4), (-58, 4), (-46, 4)), look='mean')
pose('ned_p1', torso=-22, near=(-20, -44), far=(56, 6), arm=(150, 196), off=(130, 168), x=-1, tail=((20, 4), (36, 4), (48, 4)), look='shut', head=6)
pose('ned_p2', torso=-30, near=(-14, -44), far=(60, 8), arm=(176, 236), off=(158, 206), x=-2, tail=((34, 4), (48, 4), (60, 4)), look='shut', head=8)
pose('ned_x1', torso=-6, near=(-40, -50), far=(50, 0), arm=(-96, -112), off=(96, 112), x=0, tail=((-30, 5), (-14, 5), (6, 4)), look='mean')
airborne('ned_air_a', 'ned_a1'); airborne('ned_air_b', 'ned_b1'); airborne('ned_air_d', 'ned_d1'); airborne('ned_air_e', 'ned_e1'); airborne('ned_air_c', 'ned_c1')
pose('ned_up', torso=-2, near=(-30, -34), far=(26, 0), arm=(172, 182), off=(156, 172), tail=((-20, 5), (-10, 5), (-2, 4)), look='mean', head=-6, foot=(55, 20))
pose('ned_down', torso=18, near=(30, -70), far=(78, -50), arm=(20, 4), off=(26, 6), y=14, tail=((-108, 5), (-126, 5), (-140, 4)), look='mean', foot=(40, 30))
pose('ned_dash', torso=66, near=(-70, -80), far=(-40, -96), arm=(84, 90), off=(74, 88), y=6, tail=((-150, 5), (-164, 5), (-176, 4)), look='mean', foot=(-60, -90))
pose('ned_skid', torso=4, near=(-30, -84), far=(76, 14), arm=(86, 100), off=(70, 84), x=2, y=5, tail=((60, 4), (50, 4), (40, 4)), look='mean')

def lance(p, a, b, w, hurts, **q): p.leaf(a, b, w, 0, peak=.66, hurts=hurts, core=.62, **q)
STABS = dict(first=('ned_a1', False, (5, -21), (45, -8)), second=('ned_b1', True, (5, -6), (45, -20)), third=('ned_d1', False, (6, -14.5), (44, -13.5)), fourth=('ned_e1', True, (5, -17), (46, -5)))
def ned_stab(k, name):
    """A stab too quick to follow: a sliver of light as long as he is, and the thread whipping after the eye."""
    pose_, far, a, b = STABS[name]; p = Pic(); h = F[pose_].palm if far else hand(pose_); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); at_ = lambda t, d=0: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + d); s = 1 if b[1] > a[1] else -1
    box = (5, 45, -21, -6)
    if k == 0: lance(p, a, b, 7 if name == 'third' else 6, box); name != 'third' and thread(p, at_(.1), (-9, a[1] - 5 * s), wave=4 * s, n=1); name != 'third' and p.glint(*b, 3)
    if k == 1: lance(p, at_(.1), at_(1.06), 4, box, cut=(.2, 1.)); thread(p, at_(.12), (-10, a[1] - 3 * s), wave=5 * s, n=1, phase=1); p.glint(*at_(1.06), 4)
    if k == 2: p.thing(needle(19), h, ang); p.line(at_(.5), at_(1.1), 2, .5, True, dash=(7, 3)); thread(p, h, (-8, h[1] - 2 * s), wave=4 * s, n=1.5, phase=2)
    if k == 3: p.thing(needle(17), h, ang * .5); p.line(at_(.62), at_(1.12), 2, .5, True, dash=(3, 6)); thread(p, h, (-5, h[1] + 3), wave=3, n=1.5, phase=3, dash=(3, 3))
    if k == 4: p.thing(needle(16), h, 0)
    return p
def ned_cross(k):
    """Both at once: the needles cross in front of him, and whoever hangs on the thread is caught in it."""
    p = Pic(); a, b = hand('ned_c1'), F['ned_c1'].palm; box = (5, 48, -25, -3)
    if k == 0: w = POSE_AT('ned_w'); p.thing(needle(16), w[0], 24); p.thing(needle(16), w[1], -14); thread(p, w[0], w[1], sag=7, c=3)
    if k == 1: w = POSE_AT('ned_w'); p.thing(needle(16), w[0], 14); p.thing(needle(16), w[1], -8); thread(p, w[0], w[1], sag=1, c=3); p.glint(w[1][0] + 15, w[1][1] - 2, 4)
    if k == 2: lance(p, (4, -25), (49, -4), 8, box); lance(p, (4, -4), (49, -25), 8, box); p.glint(26, -15, 5, False)
    if k == 3: lance(p, (4, -25), (50, -4), 5, None, cut=(.3, 1.)); lance(p, (4, -4), (50, -25), 5, None, cut=(.3, 1.)); p.glint(49, -14, 4)
    if k == 4: p.thing(needle(17), a, -14); p.thing(needle(17), b, 14); [p.line((x, y0), (x + 14, y1), 2, .5, True, dash=(4, 3)) for x, y0, y1 in ((34, -20, -26), (34, -8, -2))]
    if k == 5: q = POSE_AT('ned_c2'); p.thing(needle(17), q[0], -30); p.thing(needle(17), q[1], 26); p.dots((38, -20, 2), (44, -23, 2), (40, -7, 2), (47, -4, 2))
    if k == 6: q = POSE_AT('ned_c2'); p.thing(needle(17), q[0], -24); p.thing(needle(17), q[1], 32)
    return p
def ned_pole(k, down):
    """Both together, straight up or straight down, the threads winding round each other after them."""
    p = Pic(); s = 1 if down else -1; y0, y1 = (-9, 13) if down else (-26, -54); x = (1, 7) if down else (0, 6); n = abs(y1 - y0) + 1
    twist = lambda c, a, b, ph, dash=None: [p.path([(3.5 + c * math.sin(t * 7 + ph + j * math.pi), a + (b - a) * t) for t in np.linspace(0, 1, 20)], 2 + j, .5, True, dash=dash) for j in (0, 1)]
    if k < 2: [p.leaf((q + (-2.5 if j == 0 else 2.5), y0), (q + (-1 if j == 0 else 1), y1 + (3 * k) * s), 5 - 2 * k, 0, peak=.6, core=.62, cut=(.25 * k, 1.)) for j, q in enumerate(x)]; twist(7, y0 - 3 * s, y1 - 4 * s + 5 * k * s, 1.5 * k); p.glint(3.5, y1 + (1 + 4 * k) * s, 3 + k)
    if k == 2: [p.thing(needle(n - 6), (q, y0 - 2 * s), 90 * s + d) for q, d in zip(x, (-6, 6) if not down else (6, -6))]; twist(5, y0 + 10 * s, y1 + 9 * s, 3, (4, 3))
    if k == 3: [p.thing(needle(n - 9), (q, y0 - 2 * s), 90 * s + d) for q, d in zip(x, (-12, 12) if not down else (12, -12))]; twist(4, y0 + 18 * s, y1 + 12 * s, 4, (1, 5))
    return p
def ned_pull(k):
    """He throws himself back and the threads go tight: both needles high behind him, singing."""
    p = Pic(); q = POSE_AT('ned_p1' if k < 1 else 'ned_p2'); a, b = (-30, -60) if k < 1 else (-150, -128)
    p.thing(needle(17), q[0], a if k < 1 else -146 - 4 * k); p.thing(needle(17), q[1], b if k < 1 else -122 - 4 * k)
    if k in (1, 3): p.glint(*q[0], 3 + (k == 1))
    return p
def ned_burst(k):
    """Everyone the threads held meets in the middle, and there it all bursts. Drawn from the floor under that spot."""
    p = Pic(); c = (0, -12); rays = ((180, 19), (212, 23), (242, 29), (270, 32), (298, 29), (328, 23), (0, 19)); out = lambda ang, d: (c[0] + d * math.cos(rad(ang)), c[1] + d * math.sin(rad(ang)))
    if k == 0:
        for ang, r in rays: p.leaf(out(ang, 1), out(ang, r), 6.5, 0, peak=.42, core=1.)
        p.arc(c, 4, 0, 359.9, 4.5, 3)
    if k == 1:
        for ang, r in rays: p.leaf(out(ang, 2), out(ang, r + 1), 5, 0, peak=.6, cut=(.34, 1.), core=.8, faint=True)
        p.arc(c, 10, 176, 364, .9, 3, True)
    if k == 2:
        for ang, r in rays: p.line(out(ang, r - 9), out(ang, r + 1), 3 if ang in (212, 270, 328) else 2, .6, True)
        p.arc(c, 15, 180, 360, .6, 2, True, dash=(16, 8))
    if k == 3:
        for ang, r in rays: p.line(out(ang, r - 3), out(ang, r + 1), 2, .5, True)
        p.arc(c, 19, 186, 354, .5, 2, True, dash=(6, 14))
    return p
def ned_dash(k):
    """Right through them, both points first."""
    p = Pic(); a, b = POSE_AT('ned_dash'); box = (2, 46, -22, -3)
    if k < 2: lance(p, (6, -18 - 2 * k), (45, -12 + 4 * k), 6, box); lance(p, (6, -5 + 2 * k), (45, -10 - 4 * k), 6, box); k and thread(p, (2, -14), (-18, -16), wave=4 if k else -4, n=1.5, phase=k)
    if k == 2: q = POSE_AT('ned_skid'); p.thing(needle(18), q[0], -10); p.thing(needle(18), q[1], 12); thread(p, q[0], (-14, -16), wave=5, n=1.5); p.line((30, -13), (46, -14), 2, .5, True, dash=(6, 3))
    if k == 3: q = POSE_AT('ned_skid'); p.thing(needle(17), q[0], -6); p.thing(needle(17), q[1], 16); thread(p, q[0], (-9, -14), wave=3, n=1.5, phase=2, dash=(3, 3))
    return p
def ned_marks(k):
    """The thread between his needles and whoever is on it: the ends of a slack one, its lowest part, a tight one running down, all at the foot
    of their sprites. Then the left half of the prick a stab leaves."""
    p = Pic()
    if k == 0: p.path([(7, 9), (5, 12), (2, 14), (0, 14)], 3, .5)
    if k == 1: p.path([(7, 14), (5, 14), (2, 12), (0, 9)], 3, .5)
    if k == 2: p.line((0, 15), (7, 15), 3, .5)
    if k == 3: p.line((0, 12), (7, 14.4), 3); p.line((0, 13), (7, 15.4), 2)
    if k == 4: p.line((2, 7), (7, 7), 3); p.line((5, 5), (7, 7), 3); p.line((5, 10), (7, 8), 3); p.line((7, 3), (7, 12), 3); p.edge()
    return p
MARKS['needles'] = [lambda k=k: ned_marks(k) for k in range(5)]
stab = lambda n, body, air: Stroke(0, run(ned_stab, range(5), (2, 1, 2, 2, 2), n), [(body, 9), ('ned_c2', 6)], 'swing', [(air, 12)])
MOVES['needles'] = dict(
    first=stab('first', 'ned_a1', 'ned_air_a'), second=stab('second', 'ned_b1', 'ned_air_b'), third=stab('third', 'ned_d1', 'ned_air_d'), fourth=stab('fourth', 'ned_e1', 'ned_air_e'),
    heavy=Stroke(5, run(ned_cross, range(7), (3, 2, 3, 2, 2, 2, 2)), [('ned_w', 5), ('ned_c1', 7), ('ned_c2', 8)], 'flare', [('ned_air_c', 14)]),
    up=Stroke(0, run(ned_pole, range(4), (2, 2, 2, 2), 0), [('ned_up', 9), ('up_3', 6)], 'rise'),
    down=Stroke(0, run(ned_pole, range(4), (2, 2, 2, 2), 1), [('ned_down', 12)], 'fall'),
    pull=Stroke(0, run(ned_pull, range(4), (2, 2, 2, 2)), [('ned_p1', 2), ('ned_p2', 9)], 'flare'),
    burst=Stroke(0, run(ned_burst, range(4), (2, 2, 2, 3)), [('ned_x1', 12)], 'flare'),
    dash=Stroke(0, run(ned_dash, range(2), (2, 2)), [('ned_dash', 12)], 'swing'),
    skid=Stroke(0, run(ned_dash, range(2, 4), (3, 3)), [('ned_skid', 12)], 'swing'))

# ==== the Fishhook: he casts it, it bites, and he hauls. A line that snaps taut and one enormous barb ====
pose('hook_w1', torso=-10, near=(-30, -46), far=(46, 4), arm=(-70, -118), off=(58, 92), x=-1, tail=((6, 4), (20, 4), (32, 4)), look='mean', head=4)
pose('hook_w2', torso=-24, near=(-18, -44), far=(62, 4), arm=(-138, -186), off=(74, 100), x=-3, tail=((22, 4), (40, 4), (56, 4)), look='shut', head=8)
pose('hook_a1', torso=44, near=(-62, -70), far=(90, 0), arm=(66, 94), off=(-88, -122), x=2, tail=((-108, 4), (-122, 4), (-130, 4)), look='mean')
pose('hook_a2', torso=-30, near=(-8, -40), far=(66, 12), arm=(40, 108), off=(56, 120), x=-3, tail=((34, 4), (50, 4), (64, 4)), look='shut', head=8)
pose('hook_a3', torso=-16, near=(-20, -44), far=(56, 6), arm=(4, 98), off=(18, 108), x=-1, tail=((10, 4), (22, 4), (30, 4)), look='mean', head=4)
pose('hook_c1', torso=26, near=(-52, -62), far=(82, -4), arm=(96, 126), off=(70, 116), x=2, tail=((-88, 4), (-104, 4), (-116, 4)), look='mean')
pose('hook_c2', torso=-20, near=(-30, -42), far=(44, 12), arm=(112, 142), off=(128, 160), x=1, tail=((-8, 4), (4, 4), (18, 4)), look='shut', head=-4, foot=(40, 0))
pose('hook_up', torso=-8, near=(-28, -36), far=(34, 4), arm=(92, 170), off=(-48, -24), tail=((-16, 5), (-4, 5), (6, 4)), look='mean', head=-8, foot=(50, 10))
pose('hook_down', torso=26, near=(56, -80), far=(86, -52), arm=(12, 6), off=(-120, -140), y=14, tail=((-118, 5), (-136, 5), (-150, 4)), look='mean', foot=(36, 30))
airborne('hook_air_a', 'hook_a1'); airborne('hook_air_c', 'hook_c1'); airborne('hook_air_d', 'hook_c2')

def barb(n=11, r=4.2, w=1.3):
    """The hook: eye, shank along u, the bend at its end and the point coming back under it, with its barb."""
    def shape(u, v):
        a = np.zeros(u.shape, np.uint8); d = np.hypot(u - n, v - r); shank = (u > 0) & (u <= n) & (np.abs(v) < w); bend = (np.abs(d - r) < w) & (u > n); point = (u <= n) & (u > n - 4.5) & (np.abs(v - 2 * r) < w * np.clip((u - n + 5) / 4, .3, 1))
        spur = (np.abs((u - n + 2.5) + (v - 2 * r + 1.8)) < .9) & (v > 2 * r - 3.4) & (v < 2 * r); a[shank | bend | point | spur] = 2; a[(shank & (v < 0)) | (bend & (d > r)) | (point & (v > 2 * r)) | spur] = 3
        eye = np.hypot(u + 1, v); a[eye < 2.1] = 3; a[eye < .8] = 1; return a
    return shape
def cord(p, a, b, wave=0, n=1.5, phase=0, c=3, solid=False):
    """The line: dead straight when he hauls, wavy when nothing pulls."""
    p.path([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + wave * math.sin(math.pi * t) * math.sin(t * n * 2 * math.pi + phase)) for t in np.linspace(0, 1, 30)], c, .5, not solid)
def ticks(p, x, y, n=3):
    """What a jerk shakes off the line."""
    for d in (-1, 1): p.line((x, y + 4 * d), (x + n, y + (4 + n) * d), 3, .5, True)
def cast(k):
    """The first: thrown from far behind him, it goes over whoever is there and closes behind them. Then he hauls."""
    p = Pic(); h, g = hand('hook_a1'), hand('hook_a2'); box = (22, 56, -29, -12)
    if k == 0: p.thing(barb(), hand('hook_w1'), 196, True)
    if k == 1: p.thing(barb(), hand('hook_w2'), 258, True); p.arc((-4, -24), 27, 176, 240, .6, 2, True)
    if k == 2: p.leaf((13, -20), (52, -25), 9, 4, peak=.7, core=.62, hurts=box); p.moon((48, -20.4), 7.4, -100, 165, 5, None, peak=.4, tip=1.6); p.line((41, -15), (44, -19), 3, .9); cord(p, h, (24, -21))
    if k == 3: p.arc((33, 12), 39.5, -108, -64, .8, 3, True); p.thing(barb(22, 4.2, 1.9), (28, -21.4), 0, sharp=True); cord(p, h, (26, -20)); ticks(p, 58, -17)
    if k == 4: p.thing(barb(), (25, -21), 0); cord(p, g, (23, -21)); cord(p, (g[0], g[1] + 1), (23, -20), c=2); ticks(p, 41, -17, 4)
    if k == 5: p.thing(barb(), (16, -19), 4); cord(p, g, (14, -19), 1.5, 1)
    if k == 6: p.thing(barb(), hand('hook_a3'), 24)
    return p
def rip(k):
    """The second: up from the floor through them, and the end of it curls over like the hook it is."""
    p = Pic(); h, g = hand('hook_c1'), hand('hook_c2'); c = (10.5, -17.5); hurts = (-76, 78); a, b = 92, -96; top = (9.5, -31)
    if k == 0: p.moon(c, 27, a, b, 13, hurts, peak=.55, tip=2, squash=.72); p.moon(top, 6, -60, -190, 4, (0, 0), peak=.4, tip=1.4); cord(p, h, (12, -24))
    if k == 1: p.moon(c, 27, a, b, 10, (-76, 8), peak=.68, tip=2, eaten=.24, squash=.72); p.moon(top, 6, -60, -200, 4, (0, 0), peak=.4, tip=1.4); cord(p, h, (12, -24))
    if k == 2: p.arc(c, 26, -96, 40, 1., 3, True, squash=.72); p.arc(c, 24, -80, 10, .6, 2, True, squash=.72); p.thing(barb(), g, -52, True)
    if k == 3: p.arc(c, 26, -96, -40, .6, 3, True, squash=.72); p.thing(barb(), g, -68, True)
    if k == 4: p.thing(barb(), g, -76, True)
    return p
def up(k):
    """Straight up on its line, and it catches on whatever is there."""
    p = Pic(); h = hand('hook_up'); x = h[0]
    if k == 0: p.leaf((2, -22), (1, -54), 7, -1, peak=.66, core=.62, hurts=(-9, 5, -58, -26)); p.moon((-3, -51), 6.8, 20, -185, 5, None, peak=.4, tip=1.5); p.line((-7, -44), (-4, -47), 3, .8); cord(p, h, (2, -30))
    if k == 1: p.thing(barb(16, 4, 1.8), (4, -38), -90, True, sharp=True); cord(p, h, (4, -37), solid=True); p.arc((-3, -51), 9.5, -150, -20, .6, 3, True)
    if k == 2: p.thing(barb(), (x + 2, -41), -90, True); cord(p, h, (x + 2, -40)); p.arc((-3, -51), 12, -120, -50, .5, 2, True)
    if k == 3: p.thing(barb(), (x + 1, -35), -94, True); cord(p, h, (x + 1, -34), 1, 1)
    if k == 4: p.thing(barb(), h, -98, True)
    return p
def drop(k):
    """Let go like an anchor."""
    p = Pic(); h = hand('hook_down'); x = h[0]
    if k == 0: p.leaf((11, -12), (12, 13), 7, 1, peak=.62, core=.62, hurts=(1, 15, -9, 18)); p.moon((8, 10.5), 6.8, -15, 185, 5, None, peak=.4, tip=1.5); p.line((2, 4), (5, 7), 3, .8); cord(p, h, (11, -6))
    if k == 1: p.thing(barb(12, 4, 1.8), (7, 1), 90, sharp=True); cord(p, (7, -9), (7, 0), solid=True); cord(p, h, (7, -9)); p.arc((3, 11), 10, 20, 160, .6, 3, True)
    if k == 2: p.thing(barb(), (6, 0), 90); cord(p, h, (6, -1)); p.arc((3, 11), 13, 50, 130, .5, 2, True)
    if k == 3: p.thing(barb(), ((x + 6) / 2, -4), 88); cord(p, h, ((x + 6) / 2, -5), 1, 1)
    if k == 4: p.thing(barb(), h, 84)
    return p
def hook_marks(p, k, a, b):
    """A gash that ends in the barb's own little curl, then only its two ends."""
    if k == 0: p.leaf((1, 1), (12, 11), 4, 1, core=1.); p.arc((9.5, 11), 3.6, -30, 150, .9); p.edge()
    if k == 1: p.leaf((1, 1), (12, 11), 2.6, 1, core=1., cut=(.5, 1.)); p.arc((9.5, 11), 3.6, 0, 120, .7); p.dots((13, 4, 3), (10, 2, 3), (15, 8, 2)); p.edge()
MARKS['hook'] = hook_marks
HOOK_CAST = run(cast, range(7), (2, 3, 3, 3, 2, 2, 4)); HOOK_BODY = [('hook_w1', 2), ('hook_w2', 3), ('hook_a1', 6), ('hook_a2', 4), ('hook_a3', 8)]
MOVES['hook'] = dict(first=Stroke(5, HOOK_CAST, HOOK_BODY, 'swing', [('hook_air_a', 12)]), second=Stroke(5, HOOK_CAST, HOOK_BODY, 'swing', [('hook_air_a', 12)]),
    heavy=Stroke(0, run(rip, range(5), (3, 3, 1, 1, 4)), [('hook_c1', 5), ('hook_c2', 10)], 'flare', [('hook_air_c', 5), ('hook_air_d', 7)]),
    up=Stroke(0, run(up, range(5), (3, 3, 1, 1, 2)), [('hook_up', 9), ('up_3', 6)], 'rise'),
    down=Stroke(0, run(drop, range(5), (3, 3, 1, 1, 2)), [('hook_down', 12)], 'fall'))

# ==== the Thorn whip: his whole arm throws a wave down it, and it cracks where the wave runs out ====
pose('whip_w1', torso=-26, near=(-14, -48), far=(66, 2), arm=(-104, -140), off=(70, 96), x=-3, tail=((26, 4), (44, 4), (60, 4)), look='shut', head=8)
pose('whip_w2', torso=-34, near=(-2, -40), far=(74, 8), arm=(-120, -160), off=(84, 104), x=-4, tail=((36, 4), (54, 4), (72, 4)), look='mean', head=10)
pose('whip_a1', torso=36, near=(-60, -66), far=(84, 0), arm=(84, 104), off=(-80, -110), x=2, tail=((-96, 4), (-112, 4), (-122, 4)), look='mean')
pose('whip_a2', torso=16, near=(-44, -56), far=(66, 2), arm=(50, 84), off=(-50, -76), x=1, tail=((-60, 4), (-80, 4), (-96, 4)), look='mean')
pose('whip_b1', torso=8, near=(-66, -86), far=(92, 14), arm=(100, 120), off=(-116, -150), y=3, tail=((-70, 5), (-96, 5), (-116, 4)), look='mean', head=-4)
pose('whip_b2', torso=-14, near=(-34, -46), far=(52, 4), arm=(104, 132), off=(-64, -96), x=1, tail=((-20, 4), (-6, 4), (10, 4)), look='mean', head=-2)
pose('whip_c1', torso=50, near=(-70, -76), far=(94, 2), arm=(72, 92), off=(-104, -140), x=3, tail=((-116, 4), (-130, 4), (-138, 4)), look='mean')
pose('whip_c2', torso=24, near=(-50, -60), far=(76, 0), arm=(40, 70), off=(-70, -90), x=2, tail=((-84, 4), (-98, 4), (-108, 4)), look='mean')
pose('whip_up', torso=-6, near=(-26, -34), far=(26, 0), arm=(92, 170), off=(-52, -24), tail=((-20, 5), (-8, 5), (0, 4)), look='mean', head=-6, foot=(52, 16))
pose('whip_down', torso=20, near=(48, -76), far=(80, -54), arm=(10, 14), off=(-110, -132), y=14, tail=((-114, 5), (-132, 5), (-146, 4)), look='mean', foot=(38, 30))
airborne('whip_air_a', 'whip_a1'); airborne('whip_air_b', 'whip_b1'); airborne('whip_air_c', 'whip_c1')

def curve(*pts):
    """A smooth line through points."""
    P = [np.array(q, float) for q in pts]; P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, 9)[:-1]: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]
def rope(p, pts, w=(1.6, .5), thorns=7, faint=False):
    """The whip through these points, thinner towards its tip, with a thorn every few pixels on alternate sides."""
    p.path(pts, 2, w, faint); p.path(pts, 3, (.6, .5), faint); gone = 0; n = 0
    for a, b in zip(pts, pts[1:]):
        d = b - a; L = np.hypot(*d); gone += L
        if gone < thorns or not L: continue
        gone = 0; n += 1; u = np.array([d[1], -d[0]]) / L * (1 if n % 2 else -1); p.line(b + u * 1.5, b + u * 3.2 + d / L * 1.5, 3, .5, faint)
def sparks(p, x, y, r, n=3):
    """What flies off a crack of the tip: short rays around it. Only once the stroke is over, for anything bright counts as its reach."""
    for q in (-52, -14, 28, 66, 128, 196, 232): a = rad(q); p.line((x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a) * (r + n), y + math.sin(a) * (r + n)), 3, .5, True)
def lash(k):
    """First: over the top. The wave starts at his fist, runs out along the whip and cracks at its end."""
    p = Pic(); g = hand('whip_a2')
    if k == 0: p.leaf((6, -11), (51, -12), 12, 27, peak=.66, core=.55); [p.line((x, y), (x + 2, y - 3), 3, .6, True) for x, y in ((16, -31), (24, -39), (33, -42), (42, -38))]
    if k == 1: rope(p, curve((8, -14), (18, -30), (32, -37), (42, -34))); p.leaf((30, -36), (65, -7), 10, 5, peak=.6, core=.6); p.glint(65, -7, 4)
    if k == 2: rope(p, curve(g, (28, -30), (42, -27), (51, -17)), faint=True); sparks(p, 64, -10, 4, 5)
    if k == 3: rope(p, curve(g, (24, -20), (38, -12), (46, -5)))
    if k == 4: rope(p, curve(g, (20, -12), (28, -4), (38, -2)))
    return p
def scythe(k):
    """Second: low from behind him along the floor, and the end of it flicks up."""
    p = Pic(); h, g = hand('whip_b1'), hand('whip_b2')
    if k == 0: p.sinks = 1; p.leaf((47, -30), (5, -20), 11, 23, peak=.3, core=.55)
    if k == 1: rope(p, curve((h[0] - 2, h[1]), (18, -26), (29, -18)), (1.6, 1.6)); p.leaf((63, -34), (28, -19), 12, 24, peak=.45, core=.6); p.glint(62, -33, 5)
    if k == 2: rope(p, curve(g, (22, -18), (38, -17), (51, -24)), faint=True); sparks(p, 61, -32, 4, 5)
    if k == 3: rope(p, curve(g, (26, -14), (38, -18), (48, -28)))
    if k == 4: rope(p, curve(g, (24, -20), (32, -14), (36, -6)))
    return p
def loop(p, x, y, r, w, tall):
    """The wave has run on so hard that it stands up: a loop rolls out along the whip."""
    p.moon((x, y), r, -200, 150, w, None, tall, peak=.55, tip=1.8, white=.5)
    for q in (-150, -95, -45, 5):
        u, v = math.cos(rad(q)), math.sin(rad(q)) * tall; p.line((x + u * r, y + v * r), (x + u * (r + 3) - v * 1.5, y + v * (r + 3) + u * 1.5), 3, .5, True)
def storm(k):
    """The last: round behind him with his whole back, and the wave stands up into a loop that snaps straight at the end of the whip."""
    p = Pic(); w1, w2, g = [hand(n) for n in ('whip_w1', 'whip_w2', 'whip_c2')]
    if k == 0: rope(p, curve(w1, (w1[0] - 6, -42), (-28, -36), (-34, -20)))
    if k == 1: rope(p, curve(w2, (-20, -36), (-34, -40), (-44, -30)))
    if k == 2: rope(p, curve((9, -14), (14, -23), (21, -30), (30, -38)), (1.8, 1.2)); loop(p, 42, -26.5, 13, 12.5, 1.35)
    if k == 3: rope(p, curve((10, -8), (18, -8), (21, -28), (34, -37), (42, -34)), (1.6, .8)); p.leaf((28, -36), (67, -6), 12.5, 5, peak=.6, core=.6); p.glint(66, -7, 5)
    if k == 4: rope(p, curve(g, (30, -32), (44, -28), (53, -18)), faint=True); sparks(p, 66, -11, 4, 6)
    if k == 5: rope(p, curve(g, (28, -22), (44, -14), (54, -4)))
    if k == 6: rope(p, curve(g, (22, -10), (32, -3), (44, -2)))
    return p
def up(k):
    """Straight up past his flame, and the tip whips over."""
    p = Pic(); h = hand('whip_up')
    if k == 0: p.leaf((-1, -23), (0, -57), 11, 3, peak=.6, core=.55)
    if k == 1: rope(p, curve((3, -24), (10, -36), (2, -48))); p.leaf((-4, -36), (9, -62), 8, 5, peak=.6, core=.6); p.glint(8, -61, 5)
    if k == 2: rope(p, curve(h, (9, -36), (1, -46), (6, -56)), faint=True); sparks(p, 8, -60, 4, 5)
    if k == 3: rope(p, curve(h, (8, -34), (14, -36), (18, -26)))
    return p
def down(k):
    """Straight down between his feet, and the tip whips under."""
    p = Pic(); h = hand('whip_down')
    if k == 0: p.leaf((-4, -10), (-2, 16), 13, 3, peak=.5, core=.55)
    if k == 1: rope(p, curve((2, -8), (-3, 2), (5, 12))); p.leaf((0, 4), (8, 21), 8, 4, peak=.6, core=.6); p.glint(8, 20, 5)
    if k == 2: rope(p, curve(h, (-2, 4), (6, 10), (4, 18)), faint=True); sparks(p, 8, 19, 4, 5)
    if k == 3: rope(p, curve(h, (8, 0), (14, 0), (18, 6)))
    return p
def whip_marks(p, k, a, b):
    """A torn line with thorns' scratches along it."""
    if k == 0: p.path(curve((1, 2), (5, 4), (8, 9), (13, 12)), 3, 1.1); p.line((4, 7), (2, 10), 3, .5); p.line((10, 6), (13, 4), 3, .5); p.edge()
    if k == 1: p.path(curve((5, 4), (8, 9), (13, 12)), 3, .7); p.dots((2, 11, 2), (13, 3, 3), (15, 6, 2)); p.edge()
MARKS['whip'] = whip_marks
MOVES['whip'] = dict(
    first=Stroke(0, run(lash, range(5), (3, 3, 2, 2, 4)), [('whip_a1', 6), ('whip_a2', 10)], 'swing', [('whip_air_a', 13)]),
    second=Stroke(0, run(scythe, range(5), (3, 3, 2, 2, 4)), [('whip_b1', 6), ('whip_b2', 10)], 'swing', [('whip_air_b', 13)]),
    heavy=Stroke(7, run(storm, range(7), (4, 3, 3, 3, 2, 2, 4)), [('whip_w1', 4), ('whip_w2', 3), ('whip_c1', 6), ('whip_c2', 10)], 'flare', [('whip_air_c', 13)]),
    up=Stroke(0, run(up, range(4), (3, 3, 2, 3)), [('whip_up', 10), ('up_3', 6)], 'rise'),
    down=Stroke(0, run(down, range(4), (3, 3, 2, 3)), [('whip_down', 12)], 'fall'))

# ==== the Bell hammer: it's heavier than he is. He drags it, it drags him, and it rings ====
def bell(n=17, r=7.5, stick=True):
    """A brass bell on a stick, its mouth on the side that hits (across, v > 0)."""
    def shape(u, v):
        a = np.zeros(u.shape, np.uint8); m = (u > -1.5) & (u < n) & (np.abs(v) < 1.1) & stick; a[m] = np.where(v[m] < 0, 3, 2)
        w = np.where(v < -r + 2, r * .42, np.where(v < r - 3.2, r * (.58 + .16 * (v + r) / (2 * r)), r * .98)); m = (np.abs(v) < r) & (np.abs(u - n) < w)
        a[m] = 2; a[m & (v > r - 1.3)] = 3; a[m & (v < r - 3.2) & (np.abs(u - n + w * .5) < .9)] = 3; a[m & (np.abs(v - r + 3.3) < .55)] = 1; a[m & (np.abs(v + r - 2.2) < .5) & (np.abs(u - n) > 1)] = 1
        return a
    return shape
def swing_bell(p, n, r, at_, ang, flip=False, past=0):
    """The bell hits, its stick doesn't, nor what's nearer to him than `past`. A dark line all round and a shadow under it keep it apart from
    the brass it leaves in the air."""
    p.thing(bell(n, r), at_, ang, flip, faint=True); had = p.blade; p.blade = blank() > 0
    p.thing(lambda u, v: bell(n, r, False)(u, v) * (u > past), at_, ang, flip, sharp=True); m = p.blade; p.blade = m | had
    deep = np.zeros_like(m); deep[:-3, :-3] = m[3:, 3:]; p.steel[m & ~deep & CHECK & (p.steel == 2)] = 1
def rings(p, x, y, *r, c=3, w=.8, dash=None):
    """What's heard of it: pieces of rings going out from the bell at (x, y), forwards and over the heads of whoever is there."""
    for q in r: p.arc((x, y), q, 284, 326, w, c, True, dash=dash)

pose('ham_w1', torso=-8, near=(-26, -46), far=(48, 2), arm=(-66, -72), off=(-30, 40), x=-1, tail=((8, 4), (24, 4), (36, 4)), look='mean', head=8, foot=(20, 0))
pose('ham_w2', torso=-20, near=(-16, -40), far=(56, 0), arm=(-128, -150), off=(60, 84), x=-2, tail=((14, 4), (30, 4), (42, 4)), look='mean', head=10, foot=(0, -18))
pose('ham_w3', torso=-24, near=(-4, -30), far=(46, -14), arm=(-168, 172), off=(-160, 168), x=-2, tail=((22, 4), (36, 4), (46, 4)), look='shut', head=8, foot=(-4, -30))
pose('ham_a1', torso=50, near=(-58, -66), far=(94, -4), arm=(74, 88), off=(-96, -110), x=2, tail=((-116, 4), (-134, 4), (-148, 4)), look='shut')
pose('ham_a2', torso=30, near=(-50, -62), far=(88, -8), arm=(66, 80), off=(-40, -20), x=2, tail=((-96, 4), (-86, 4), (-72, 4)), look='mean')
pose('ham_b1', torso=-14, near=(-36, -40), far=(34, 14), arm=(122, 128), off=(-70, -52), x=3, tail=((-18, 4), (-34, 4), (-48, 4)), look='mean', head=-4, foot=(55, 10))
pose('ham_b2', torso=-20, near=(-30, -40), far=(40, 10), arm=(140, 152), off=(-40, -30), x=1, tail=((-6, 4), (4, 4), (12, 4)), look='mean', head=2, foot=(40, 0))
pose('ham_c1', torso=72, near=(-34, -76), far=(108, 6), arm=(68, 70), off=(62, 66), x=3, tail=((-128, 4), (-150, 4), (-168, 4)), look='shut')
pose('ham_c2', torso=62, near=(-34, -72), far=(104, 4), arm=(66, 72), off=(60, 68), x=2, tail=((-112, 4), (-104, 4), (-92, 4)), look='mean')
pose('ham_up', torso=-16, near=(-34, -44), far=(40, 6), arm=(-172, -150), off=(-60, -30), tail=((-6, 4), (8, 4), (18, 4)), look='mean', head=-2, foot=(40, 0))
pose('ham_down', torso=40, near=(52, -70), far=(88, -50), arm=(16, 2), off=(12, 0), y=14, tail=((-120, 5), (-140, 5), (-156, 4)), look='shut', foot=(30, 20))
airborne('ham_air_a', 'ham_a1'); airborne('ham_air_b', 'ham_b1'); airborne('ham_air_c', 'ham_c1')

def heft(p, c, r, a, b, w, gone=0., hurts=None, **q):
    """What the bell leaves in the air: a wedge of brass, thickest close behind it, that rings itself apart from its old end on."""
    p.moon(c, r, a, b, w, hurts, eaten=gone, **{**dict(peak=.74 + gone * .2, tip=1.6), **q})
    if gone: hum(p, c, r, a, b, w, gone)
def hum(p, c, r, a, b, w, gone, back=.5):
    """Where the wedge has gone already it's three thin rings, one inside the other."""
    d = b - a; lo, hi = sorted((a + d * max(0, gone - back), a + d * min(1, gone + .08)))
    for n, (at_, t) in enumerate(((0, .8), (w * .45 + 1, .6), (w * .9 + 2, .5))): p.arc(c, r - .5 - at_, lo + 5 * n, hi - 4 * n, t, 3 if n == 0 else 2, True)
def ringing(p, c, r, a, b, last=False):
    """The blow is over: one frame of a thin edge along the wedge with one ring inside it, and one of the last of that edge."""
    on = lambda d, t, u, w, k: p.arc(c, r - d, *sorted((a + (b - a) * t, a + (b - a) * u)), w, k, True)
    if last: on(.5, .72, .97, .6, 3); return
    on(5, .4, .8, .5, 2); on(2.5, .55, .92, .6, 2); on(1, .3, .97, 1., 3)
def ham_over(k):
    """Dragged up from behind him, over, and into the floor."""
    p = Pic(); w1, w2, w3, h = [hand(n) for n in ('ham_w1', 'ham_w2', 'ham_w3', 'ham_a1')]; c = (12.5, -20.5); g = hand('ham_a2'); a, b = -134, 36; hurts = (-133, 46); late = (-60, 46)
    if k == 0: p.thing(bell(14), w1, 158, True); p.line((-34, -1), (-28, -1), 2, .5, True, dash=(2, 1))
    if k == 1: p.thing(bell(14), w2, 212, True); p.arc((-3, -20), 26, 140, 196, .5, 2, True, dash=(8, 5))
    if k == 2: p.thing(bell(13), w3, 252, True); p.arc((-3, -22), 28, 178, 232, .5, 2, True, dash=(8, 5))
    if k == 3: p.sweep(c, 27.5, -150, -62, 7, .4, faint=True, core=False); p.thing(bell(16), h, -52)
    if k == 4: heft(p, c, 27.5, a, b, 9.5, 0, hurts, peak=.72, white=.66); swing_bell(p, 13, 7, h, 26)
    if k == 5: heft(p, c, 27.5, a, b, 8, .3, late); swing_bell(p, 10, 7, h, 22, past=6)
    if k == 6: ringing(p, c, 27.5, a, 10); p.thing(bell(9, 7), g, 17)
    if k == 7: ringing(p, c, 27.5, a, 10, True); p.thing(bell(9, 7), g, 20)
    if k == 8: p.thing(bell(9, 7), g, 20)
    return p
def ham_under(k):
    """Back up out of the floor, and it takes him onto his toes."""
    p = Pic(); h = hand('ham_b1'); g = hand('ham_b2'); c = (12.5, -18.5); a, b = 106, -72; hurts = (-60, 90); late = (-60, 16)
    if k == 0: heft(p, c, 24, a, b, 12, 0, hurts, squash=.86); swing_bell(p, 14, 7.5, h, -16, True)
    if k == 1: p.moon(c, 24, a, b, 10, late, .86, peak=.8, tip=1.6, eaten=.2); swing_bell(p, 14, 7.5, h, -18, True)
    if k == 2: ringing(p, c, 23, a, -60); p.thing(bell(14), g, -36, True)
    if k == 3: ringing(p, c, 23, a, -76, True); p.thing(bell(14), g, -54, True)
    if k == 4: p.thing(bell(14), g, -68, True)
    if k == 5: p.thing(bell(14), g, -74, True)
    return p
def heave(p, h): swing_bell(p, 10.4, 8.4, h, 12); p.line((h[0] - 3, h[1] - 1), h, 2, .8, True)
def ham_big(k):
    """Both hands and all of him: it rings like a tower."""
    p = Pic(); w, h, g = hand('ham_w3'), hand('ham_c1'), hand('ham_c2'); c = (13.5, -20.5); big = bell(9, 8); f = (20, -6); a, b = -138, 40; hurts = (-133, 50)
    if k == 0: p.thing(bell(14, 8), hand('ham_w2'), 200, True)
    if k == 1: p.thing(bell(13, 8), w, 226, True); p.arc((-3, -22), 28, 150, 214, .5, 2, True, dash=(8, 5))
    if k == 2: p.thing(bell(12, 8), w, 262, True); p.arc((-3, -24), 28, 178, 240, .5, 2, True, dash=(8, 5)); p.glint(w[0] - 9, w[1] - 14, 3)
    if k == 3: p.sweep(c, 28.5, -150, -62, 9, .4, faint=True, core=False); p.thing(bell(15, 8), h, -56)
    if k == 4: heft(p, c, 28.5, a, b, 13.5, 0, hurts, peak=.88); swing_bell(p, 13, 7.5, h, 26)
    if k == 5: p.moon(c, 28.5, a, b, 13, (90, 91), eaten=.3, peak=.88, tip=1.6); heave(p, h)
    if k == 6: ringing(p, c, 28.5, a, 8); heave(p, h)
    if k == 7: heave(p, h); rings(p, *f, 28, w=1.1)
    if k == 8: p.thing(big, g, 10); rings(p, *f, 30, 40)
    if k == 9: p.thing(big, g, 14); rings(p, *f, 40, 50, w=.6)
    if k == 10: p.thing(big, g, 14)
    return p
def ham_up(k):
    p = Pic(); h = hand('ham_up'); c = (2.5, -27.5); a, b = 24, -176; hurts = (-170, 9); late = (-158, -62)
    if k == 0: heft(p, c, 22.5, a, b, 10.5, 0, hurts); swing_bell(p, 13, 7, h, -101, True)
    if k == 1: p.moon(c, 22.5, a, b, 9, late, peak=.8, tip=1.6, eaten=.24); swing_bell(p, 17, 6.5, h, -104, True)
    if k == 2: ringing(p, c, 22.5, a, b); p.thing(bell(14, 7), h, -112, True)
    if k == 3: p.thing(bell(13, 7), h, -118, True)
    return p
def ham_down(k):
    """It falls, and he falls after it, and the ring of it goes out under him."""
    p = Pic(); x, y = hand('ham_down'); drop = lambda y0: (p.line((x, y), (x, y0 - 6), 2, .8, True), p.thing(lambda u, v: bell(0, 7)(v, u), (x, y0), 90)); c = (5.5, -10); drop(2 - max(0, k - 2))
    if k == 0: p.moon(c, 19.5, 188, -8, 9, (57, 123), peak=.5)
    if k == 1: p.moon(c, 19.5, 188, -8, 10, (57, 123), peak=.5)
    if k == 2: p.moon(c, 19.5, 188, -8, 5, (0, 180), peak=.5); p.arc(c, 24, 40, 140, .8, 3, True)
    if k == 3: p.arc(c, 25, 24, 156, .8, 3, True); p.arc(c, 21, 44, 136, .5, 2, True)
    if k == 4: p.arc(c, 28, 40, 140, .5, 2, True)
    return p
def hammer_marks(p, k, a, b):
    """A dent and the ring round it, then only the ring, wider and in pieces. The level one is the ring itself: its two halves fly apart."""
    c = (7.5, 7.5)
    if a[1] == b[1]: p.arc(c, 7.4, 105, 255, 1.1); p.arc(c, 3.6, 120, 240, .8, 2); p.edge(); return
    if k == 0:
        for q in (25, 115, 205, 295): u, v = np.cos(np.radians(q)), np.sin(np.radians(q)); p.line((7 - u, 7 - v), (7 + 3.6 * u, 7 + 3.6 * v), 3, .9)
        p.arc(c, 6.9, 40, 399, .8, dash=(100, 20)); p.edge()
    if k == 1: p.arc(c, 7.2, 55, 414, .6, dash=(70, 50)); p.dots((7, 7, 2), (9, 6, 2), (6, 9, 2)); p.edge()
MARKS['hammer'] = hammer_marks
MOVES['hammer'] = dict(
    first=Stroke(7, run(ham_over, range(8), (2, 2, 2, 1, 3, 3, 1, 1)), [('ham_w1', 2), ('ham_w2', 2), ('ham_w3', 2), ('ham_a1', 7), ('ham_a2', 9)], 'swing', [('ham_air_a', 12)], lambda: ham_over(8)),
    second=Stroke(0, run(ham_under, range(5), (3, 3, 1, 1, 2)), [('ham_b1', 6), ('ham_b2', 9)], 'swing', [('ham_air_b', 12)], lambda: ham_under(5)),
    heavy=Stroke(7, run(ham_big, range(10), (2, 2, 2, 1, 3, 1, 1, 1, 2, 2)), [('ham_w2', 2), ('ham_w3', 4), ('ham_c1', 7), ('ham_c2', 9)], 'flare', [('ham_air_c', 14)], lambda: ham_big(10)),
    up=Stroke(0, run(ham_up, range(4), (3, 3, 1, 3)), [('ham_up', 10), ('up_3', 6)], 'rise'),
    down=Stroke(0, run(ham_down, range(5), (1, 2, 3, 1, 1)), [('ham_down', 12)], 'fall'))

# ==== Scissors: the loops move apart, the edges pass one another at the rivet ====
pose('snip_a1', torso=24, near=(-46, -55), far=(79, 3), arm=(64, 111), off=(-105, -152), x=1, tail=((-94, 4), (-110, 4), (-120, 4)), look='mean')
pose('snip_a2', torso=38, near=(-63, -72), far=(96, -2), arm=(52, 83), off=(-104, -121), x=2, tail=((-84, 4), (-76, 4), (-58, 4)), look='shut')
pose('snip_b1', torso=6, near=(-54, -65), far=(70, 3), arm=(35, 80), off=(-84, -26), x=2, tail=((-56, 4), (-44, 4), (-28, 4)), look='mean')
pose('snip_b2', torso=-9, near=(-27, -44), far=(41, 13), arm=(75, 115), off=(-72, -48), x=1, tail=((-24, 4), (-12, 4), (6, 4)), head=-6, look='mean')
pose('snip_w1', torso=-20, near=(-25, -44), far=(56, 8), arm=(48, 156), off=(68, 114), x=-2, tail=((14, 4), (32, 4), (44, 4)), look='mean')
pose('snip_w2', torso=-6, near=(-52, -82), far=(86, 6), arm=(12, 132), off=(28, 88), x=-3, tail=((36, 4), (52, 4), (72, 4)), look='shut')
pose('snip_c1', torso=54, near=(-68, -75), far=(99, 4), arm=(106, 131), off=(83, 108), x=2, tail=((-118, 4), (-139, 4), (-154, 4)), look='mean')
pose('snip_c2', torso=65, near=(-56, -82), far=(104, -2), arm=(100, 118), off=(82, 110), x=3, tail=((-110, 4), (-96, 4), (-84, 4)), look='shut')
pose('snip_up', torso=-8, near=(-34, -49), far=(51, 6), arm=(150, 172), off=(-99, -60), tail=((-26, 5), (-16, 4), (4, 4)), head=-8, look='mean')
pose('snip_down', torso=18, near=(64, -98), far=(96, -40), arm=(-16, 12), off=(-140, -132), y=13, tail=((-122, 4), (-149, 4), (-166, 4)), foot=(24, 37), look='mean')
airborne('snip_air_a', 'snip_a1'); airborne('snip_air_b', 'snip_b1'); airborne('snip_air_c', 'snip_c1')

def shears(length, spread):
    """Two finger bows, a bright pin and a honed inside edge on each blade."""
    def shape(u, v):
        a = np.zeros(u.shape, np.uint8); x = u - 5; y = np.abs(v)
        r = np.hypot(u, y - 2.5 - spread / 22)
        a[(r < 2.7) & (r > 1.15)] = 2
        a[(x < 0) & (x > -4) & (np.abs(y + x * .58) < .85)] = 3
        t = x / length; d = y - (.8 + spread * t); m = (t >= 0) & (t <= 1) & (abs(d) < 2.25 - 1.62 * t)
        a[m] = np.where((d[m] < 0) | (t[m] > .81), 3, 2)
        a[x*x + v*v < 5] = 1; a[x*x + v*v <= 1] = 3
        return a
    return shape

def snip_wind(k):
    p = Pic(); h = hand('snip_w1' if k < 2 else 'snip_w2')
    angle = (-58, -34, -21, -17)[k]; width = (2, 6, 12, 18)[k]
    p.thing(shears(15, width), h, angle)
    if k >= 2: p.glint(*at(at(h, angle, 20), angle - 90, width), 3 if k == 2 else 5)
    return p

def snip(k, name, grip, tip, bend):
    """Two broad sweeps cross at the white bite. The last blow squeezes the two halves of a whole disc together."""
    p = Pic(); big = name == 'heavy'; vertical = name in ('up', 'down')
    h = hand('snip_' + grip + ('' if vertical else '1' if k < 2 else '2'))
    x, y = tip; a = math.degrees(math.atan2(y - h[1], x - h[0])); length = math.hypot(y - h[1], x - h[0]) - 5
    if k < 3:
        reach = (23 if big else 17) - (0, 2, 7)[k]
        for side in (-1, 1):
            start = at(at(tip, a, -length - (9 if big else 4) + 4*k), a + side*90, reach)
            end = at(at(tip, a, (4, 6, 8)[k]), a - side*90, (3, 5, 8)[k])
            if big:
                start = (10 + 5*k, -20 + side * (26, 23, 14)[k])
                end = (45 + k, -20 - side * (5, 8, 10)[k])
            p.leaf(start, end, ((15 if big else 9.5) + side*bend) * (1, .88, .63)[k], -side*(3-k), peak=.62, core=.67)
        p.leaf(at(h, a, 6), tip, (13 if big else 8) - 2*k, core=.8)
    if big and k >= 3:
        for side in (-1, 1):
            ray = a + side*38
            p.leaf(at(tip, ray, (k-3)*9), at(tip, ray, 14 + (k-3)*6), (7-k)*1.4, side*2, faint=True)
        if k == 3: p.glint(*at(tip, a, 5), 4)
    elif k == 3:
        p.glint(*at(tip, a, -4), 3)
        p.dots((*at(tip, a+32, 3), 3), (*at(tip, a-32, 3), 3))
    elif k == 4:
        p.dots((*at(tip, a+38, 3), 2), (*at(tip, a-38, 3), 3))
    width = (12 if big else 9, 4, 0, 0, 2, 5)[k]
    p.thing(shears(length - (0, 0, 0, 4, 6, 8)[k], width), h, a + (0, 0, 0, 6, 10, 15)[k] * bend, sharp=True)
    if k < 3: p.glint(*at(tip, a, 2), 6 if big else 4, False)
    # Only the bite hurts. The handles and the ends of the arcs give way first.
    l, r, t, b = boxes()[30 + 2*NAMES.index(name) + (k >= 2)]
    outside = (X < l) | (X > r+1) | (Y < t) | (Y > b+1)
    p.steel_faint[outside] = np.maximum(p.steel_faint[outside], p.steel[outside]); p.steel[outside] = 0
    return p

def snip_marks(p, k, a, b):
    """Two cuts through the same point. The longer one splits apart on a backstab."""
    if a[1] == b[1]:
        for y in (0, 15): p.path([(0, y), (7, 7.5)], 3, (.55, 2.4))
    elif not k:
        p.leaf(a, b, 4, core=1); p.leaf((2, 12), (13, 3), 3, core=1)
    else:
        for x, y in ((0, 0), (13, 1), (15, 15), (1, 14)): p.line((x, y), (x*.55+3, y*.55+3), 3, .95)
    p.edge()
MARKS['scissors'] = snip_marks
MOVES['scissors'] = dict(
    first=Stroke(0, run(snip, (0, 1, 2, 3, 5), (2, 1, 2, 3, 2), 'first', 'a', (37, -12), 1), [('snip_a1', 3), ('snip_a2', 7)], 'swing', [('snip_air_a', 10)]),
    second=Stroke(0, run(snip, (0, 1, 2, 3, 5), (2, 1, 2, 3, 2), 'second', 'b', (37, -17), -1), [('snip_b1', 3), ('snip_b2', 7)], 'swing', [('snip_air_b', 10)]),
    heavy=Stroke(7, run(snip_wind, range(4), (2, 2, 2, 1)) + run(snip, range(6), (2, 1, 2, 2, 2, 3), 'heavy', 'c', (41, -20), 0), [('snip_w1', 4), ('snip_w2', 3), ('snip_c1', 3), ('snip_c2', 9)], 'flare', [('snip_air_c', 12)]),
    up=Stroke(0, run(snip, range(5), (2, 1, 2, 2, 2), 'up', 'up', (0, -55), 1), [('snip_up', 9), ('up_3', 5)], 'rise'),
    down=Stroke(0, run(snip, range(5), (2, 1, 2, 2, 2), 'down', 'down', (2, 15), -1), [('snip_down', 12)], 'fall'))

# ==== The Snuffer's cap: a long pole, a deep brass cone and the smoke trapped under its rolled lip ====
pose('cap_a1', torso=43, near=(-60, -75), far=(86, -6), arm=(19, 102), off=(-35, 103), x=1, tail=((-106, 4), (-129, 4), (-149, 4)), look='mean')
pose('cap_a2', torso=55, near=(-58, -72), far=(96, -2), arm=(14, 80), off=(-5, 75), x=2, tail=((-92, 4), (-80, 4), (-68, 4)), look='shut')
pose('cap_b1', torso=7, near=(-49, -63), far=(70, 8), arm=(100, 128), off=(-104, -75), x=2, tail=((-50, 4), (-38, 4), (-16, 4)), look='mean')
pose('cap_b2', torso=-17, near=(-24, -42), far=(38, 4), arm=(132, 154), off=(-71, -24), tail=((-18, 4), (-2, 4), (22, 4)), look='mean', head=-6)
pose('cap_w1', torso=-26, near=(-31, -49), far=(46, 5), arm=(142, 176), off=(128, 168), x=-2, tail=((8, 4), (18, 4), (35, 4)), look='mean')
pose('cap_w2', torso=-18, near=(-55, -75), far=(84, 5), arm=(-58, -115), off=(-58, -115), x=-1, tail=((24, 4), (46, 4), (80, 4)), look='shut')
pose('cap_c1', torso=28, near=(-46, -62), far=(80, 3), arm=(115, 124), off=(102, 116), x=2, tail=((-116, 4), (-128, 4), (-128, 4)), look='mean')
pose('cap_c2', torso=63, near=(-34, -79), far=(108, 2), arm=(20, 92), off=(31, 86), x=1, tail=((-125, 4), (-151, 4), (-178, 4)), look='shut')
pose('cap_c3', torso=41, near=(-48, -70), far=(87, -3), arm=(49, 88), off=(38, 103), x=1, tail=((-89, 4), (-70, 4), (-53, 4)), look='mean')
pose('cap_up', torso=-14, near=(-26, -48), far=(48, 9), arm=(135, 174), off=(146, 176), tail=((-25, 4), (-8, 4), (8, 4)), head=-6, look='mean')
pose('cap_down', torso=36, near=(74, -92), far=(100, -47), arm=(0, 2), off=(5, -12), y=15, tail=((-131, 5), (-148, 5), (-165, 4)), foot=(26, 38), look='shut')
airborne('cap_air_a', 'cap_a1'); airborne('cap_air_b', 'cap_b1'); airborne('cap_air_c', 'cap_c2')

def snuffer(r):
    """The crown is at the pole. Brass flares out to a white lip with a black mouth inside."""
    def shape(u, v):
        x = abs(u)/r; y = v/r; a = np.zeros(u.shape, np.uint8)
        side = .22 + .72*np.clip((y+.26)/1.49, 0, 1)**1.4
        cone = (y > -.28) & (y < 1.17) & (x < side)
        a[cone] = 2; a[cone & (abs(u/r + .52*side) < .115)] = 3
        a[cone & (u > 0) & (x > side*.74)] = 1
        a[cone & (abs(y-.82) < .065)] = 1
        a[(x < .32) & (abs(y+.1) < .1)] = 3
        a[(x < 1) & (abs(y-1.15+.16*x*x) < .19)] = 3
        a[(x*x + ((y-1.25)/.15)**2 < .79)] = 1
        return a
    return shape

def cap_at(p, h, crown, angle=0, r=8):
    """The pole trails the cap as it rocks on its pin."""
    p.line(h, crown, 1, 1.85); p.line(h, crown, 2, 1.15); p.line(h, crown, 3)
    p.thing(snuffer(r), crown, angle, sharp=True)
    p.ang = math.degrees(math.atan2(crown[1]-h[1], crown[0]-h[0]))

def cap_ink(p, name, late):
    l, r, t, b = boxes()[70 + 2*NAMES.index(name) + late]
    outside = (X < l) | (X > r+1) | (Y < t) | (Y > b+1)
    p.steel_faint[outside] = np.maximum(p.steel_faint[outside], p.steel[outside]); p.steel[outside] = 0
    return p

def cap_swing(k, back):
    """A pendulum. The rim scuffs the ground, swings back up, then hangs ready to fall."""
    p = Pic(); name = 'second' if back else 'first'; h = hand('cap_' + ('b' if back else 'a') + ('1' if k < 2 else '2'))
    if back:
        if k < 3: p.moon((15, -20), 22, 92, -75, (15, 12, 8)[k], peak=.61, eaten=(0, .25, .49)[k], white=.7)
        if k in (2, 3): p.leaf((32, -18-5*k), (24, -36-4*k), 5, -4, faint=True)
        crown = ((26, -28), (24, -32), (19, -37), (16, -40), (14, -39), (14, -37))[k]
        angle = (-114, -132, -152, -178, -210, -234)[k]
    else:
        if k < 3: p.moon((10, -19), 24, -142, 46, (8.5, 8, 6)[k], peak=.52, eaten=(0, .38, .61)[k], white=.7)
        crown = ((23, -14), (24, -11), (23, -11), (24, -13), (26, -15), (26, -16))[k]
        angle = (-21, -7, 0, 9, 22, 34)[k]
        if k in (2, 3, 4): p.leaf((26+3*k, -1), (34+4*k, -3*k), 7-k, -2, faint=True)
    cap_at(p, h, crown, angle)
    return cap_ink(p, name, k > 0)

def cap_wind(k):
    p = Pic(); h = hand('cap_w2' if k == 2 else 'cap_w1')
    crown = ((6, -43), (-16, -39), (-23, -18), (13, -44))[k]
    if k == 0: p.moon((0, -21), 31, 10, -88, 10, peak=.75, white=.68)
    cap_at(p, h, crown, (146, 95, 20, -12)[k], 7.5 if k == 2 else 9)
    if k == 3: p.moon((0, -30), 26, -136, -52, 7, peak=.83)
    return p

def cap_smoke(p, x, y, k):
    """Smoke rolls out under the rim in a widening ring, then curls back on itself."""
    r = 12 + 2*k
    if k < 4: p.arc((x, y), r, 0, 359, 4.5-k, 3, True, squash=.22)
    for s in (-1, 1):
        u = x + s*(r-1); v = y-2-2*k
        pts = [(u-7*s, y+1), (u, v+2), (u+2*s, v-1), (u+s, v-4), (u-3*s, v-4), (u-4*s, v-2), (u-2*s, v)]
        p.path(pts[k:], 2, (2.6-.36*k, .7), True)
        p.path(pts[k:], 3, (1.6-.25*k, .5), True)

def cap_clap(k, name):
    """The great clap, or straight up and down. A column of light collapses into the lip."""
    p = Pic(); up = name == 'up'; big = name == 'heavy'
    x, y, s = (28, -3, 1) if big else (0, -62, -1) if up else (4, 18, 1)
    h = hand(('cap_c1' if k == 0 else 'cap_c2' if k < 5 else 'cap_c3') if big else 'cap_'+name)
    rim = y + s*((-7, -2, 0, -1, -2, -3, -5)[k] if big else (0, 5, 5, 4, 2, 0, -2)[k])
    if k < 3:
        height = (49, 33, 18)[k] if big else (38, 34, 19)[k]
        for side in (-1, 1):
            p.leaf((x+side*(6 if big else 3), y-s*height + (side*4 if big else 0)), (x+side*(12 if big else 14), rim+s*6), (21 if big else 17)-2*k, -s*side*((6 if big else 5)-k), peak=.53, core=.72)
        if big and k < 2: p.leaf((17, -52+13*k), (31, rim-10), 6, 5, core=.7)
        p.leaf((x, y-s*(height-4)), (x, rim+s*4), (19 if big else 16)-k*3, core=1)
    if big and k == 3:
        # The clap flattens it for a beat. The smoke squeezes out at floor level.
        p.arc((x, -4), 15, 0, 359, 2.5, 3, True, squash=.2)
        for side in (-1, 1): p.arc((x+side*15, -8), 2.5, -170, 170, 1, 3, True)
        cap_at(p, h, (x, -12), 0, 10)
        return cap_ink(p, name, True)
    if 1 <= k < 6: cap_smoke(p, x, -4 if big else y, k-1)
    cap_at(p, h, (x, rim-s*13), 180 if up else 0, 11)
    return cap_ink(p, name, k > 0)

def cap_marks(p, k, a, b):
    """The lip prints a ring. When a light goes out, the last curl lifts away."""
    if a[1] == b[1]:
        p.arc((8, 8), 7, 0, 359, 1.9, squash=.46); p.line((1, 5), (3, 2), 3); p.edge(); return
    path = [(7, 15), (10, 12), (10, 10), (5, 7), (5, 4), (8, 1), (11, 1), (13, 4), (12, 6), (10, 6)]
    p.path(path[k*3:], 2, (2.1-k*.8, 1)); p.path(path[k*3:], 3, (1.2-k*.5, .5)); p.edge()
MARKS['cap'] = cap_marks
MOVES['cap'] = dict(
    first=Stroke(0, run(cap_swing, range(6), (3, 2, 2, 2, 3, 3), False), [('cap_a1', 5), ('cap_a2', 12)], 'swing', [('cap_air_a', 15)]),
    second=Stroke(0, run(cap_swing, range(6), (3, 2, 2, 2, 3, 3), True), [('cap_b1', 5), ('cap_b2', 12)], 'swing', [('cap_air_b', 15)]),
    heavy=Stroke(7, run(cap_wind, range(4), (2, 2, 2, 1)) + run(cap_clap, range(7), (3, 2, 2, 2, 2, 2, 3), 'heavy'), [('cap_w1', 4), ('cap_w2', 2), ('cap_w1', 1), ('cap_c1', 3), ('cap_c2', 8), ('cap_c3', 5)], 'flare', [('cap_air_c', 16)]),
    up=Stroke(0, run(cap_clap, range(6), (3, 2, 2, 2, 2, 2), 'up'), [('cap_up', 13), ('up_3', 4)], 'rise'),
    down=Stroke(0, run(cap_clap, range(6), (3, 2, 2, 2, 2, 2), 'down'), [('cap_down', 13)], 'fall'))
