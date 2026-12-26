"""Wickfall's hero: a candle in a black suit whose boots are his gun. Every drawing of him, and the order they play in.

He faces right, (0, 0) is the middle under his feet, up is negative. Three layers: his head in WAX, his flame in FIRE (the game
turns that palette blue when the boots are empty) and his suit in SUIT, where 1 is the edge light, 2 white and 3 cloth."""
from kit import *

W, H, CX, GY = 56, 64, 28, 48
V = lambda x, y: np.array([x, y], float)
R = np.radians
down = lambda ang, n: V(np.sin(R(ang)) * n, np.cos(R(ang)) * n)
rows = lambda t: np.array([[0 if c == '.' else int(c) for c in r] for r in t.split()], np.uint8)


def dil(m):
    n = np.pad(m, 1)
    return m | n[:-2, 1:-1] | n[2:, 1:-1] | n[1:-1, :-2] | n[1:-1, 2:]


# ---- his boots: the soles are muzzles, and glow ----
# name: (picture, where the ankle goes in it)
BOOT = {
    'flat': (rows(".1111.. .13331. .133331 1333331 1222221"), (2.5, 0)),
    'toe_up': (rows(".....11 .111131 1333331 1333221 13221.. 121...."), (2.5, 1)),
    'toe_down': (rows(".1111.. .13331. 1133331 1233331 .122331 ...1221 .....1."), (2.5, 0)),
    'back': (rows("11111.. 2333311 2333331 2333331 2331111 111...."), (6, 2.5)),
}

# ---- his head: a stub of wax. 3 is the flame's light soaking into it ----
HEAD = {
    'open': rows("..1331.. .133331. 13322331 12222221 12212121 12212121 12222221 .111111."),
    'mean': rows("..1331.. .133331. 13322331 12122211 12212121 12212121 12222221 .111111."),
    'shut': rows("..1331.. .133331. 13322331 12222221 12222221 12112111 12222221 .111111."),
    'glad': rows("..1331.. .133331. 13322331 12212121 12222221 12211121 12222221 .111111."),
    'ouch': rows("..1331.. .133331. 13322331 12222221 12112111 12222221 12221121 .111111."),
    'dead': rows("...1.... ..111... .122211. 12222221 12112111 12222221 12222221 .111111."),
}


class Fig:
    def __init__(s):
        s.a = np.zeros((H, W), np.uint8)
        s.Y, s.X = np.mgrid[0:H, 0:W]
        s.X, s.Y = s.X + .5 - CX, s.Y + .5 - GY

    def limb(s, pts, r0, r1):
        m = np.zeros((H, W), bool); n = len(pts) - 1
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            d = b - a; t = np.clip(((s.X - a[0]) * d[0] + (s.Y - a[1]) * d[1]) / max(1e-6, d @ d), 0, 1)
            m |= (s.X - a[0] - t * d[0]) ** 2 + (s.Y - a[1] - t * d[1]) ** 2 < (r0 + (r1 - r0) * (i + t) / n) ** 2
        return m

    def poly(s, pts):
        im = Image.new('L', (W * 4, H * 4))
        ImageDraw.Draw(im).polygon([((x + CX) * 4, (y + GY) * 4) for x, y in pts], fill=255)
        return np.asarray(im).reshape(H, 4, W, 4).mean((1, 3)) > 127

    def put(s, m, c=3, over=True):
        e = dil(m) & ~m
        s.a[e if over else e & (s.a == 0)] = 1
        s.a[m] = c

    def melt(s):
        """The parts drawn so far become one black shape with one lit edge."""
        s.a[(s.a == 1) & ~dil(s.a == 0)] = 3

    def stamp(s, pic, at, anchor):
        x, y = int(np.floor(at[0] - anchor[0] + .5)) + CX, int(np.floor(at[1] - anchor[1] + .5)) + GY
        h, w = pic.shape; q = s.a[y:y + h, x:x + w]
        q[pic > 0] = pic[pic > 0]

    def clean(s):
        a = s.a
        for _ in range(2):
            b = np.pad(a, 1); n = [b[:-2, 1:-1], b[2:, 1:-1], b[1:-1, :-2], b[1:-1, 2:]]
            a[(a == 3) & (sum((q == 3).astype(int) for q in n) == 0)] = 1
            a[(a == 0) & (sum((q > 0).astype(int) for q in n) == 4)] = 1
        a[(a == 1) & ~dil(a > 1)] = 0


def flame(spine, fat=3.2, core=.5, sparks=()):
    """A flame along a line of points from the wick, (0, 0). Returns pixels and their corner."""
    X, Y = np.meshgrid(np.arange(-20, 20) + .5, np.arange(-24, 10) + .5)
    pts = smooth([(0, .5)] + list(spine), 10); a = np.zeros(X.shape, np.uint8)
    d = [np.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:])]; L = sum(d); t = 0
    best = np.full(X.shape, 9.); at = np.zeros(X.shape)
    for (x, y), step in zip(pts, d + [0]):
        w = max(.62, fat * np.sin(np.pi * ((t / L + .13) / 1.13) ** .62) ** (1. if t / L < .35 else 1.2))
        k = np.hypot(X - x, Y - y) / w
        at = np.where(k < best, t / L, at); best = np.minimum(best, k); t += step
    a[best < 1] = 1; a[best < .74] = 2; a[(best < .5) & (at < core)] = 3
    a[(best < 1) & (at < .1) & (a == 1)] = 2
    for x, y, c in sparks: a[y + 24, x + 20] = c
    return a, -20, -24


def pose(hip=(0, -6), lean=4, near=(-3, 0), far=(3, 0), boots='flat flat', arm=(-25, -5), off=(20, 45), tail=((-25, 3), (-10, 3)), look='open',
         fire=((0, -6), (0, -14)), fat=3.2, core=.5, sparks=(), torso=4.6, nod=(0, 0), knee=(1, 1.2), fix=()):
    """hip: where the legs meet. near, far: where each boot's sole is. arm, off: the near and the far arm, upper and lower, in degrees
    from straight down, positive forward. tail: the coat's links the same way. fire: the flame's line from the wick."""
    f = Fig(); P = V(*hip); up = V(np.sin(R(lean)), -np.cos(R(lean))); fwd = V(-up[1], up[0]); neck = P + up * torso
    kinds = boots.split()

    def arm_(q, dx):
        s = neck - up * .9 + fwd * dx; e = s + down(q[0], 2.3); h = e + down(q[1], 2.1)
        f.put(f.limb([s, e, h], .95, .8))
        g = h + down(q[1], .9); f.put(f.limb([g, g + V(.01, 0)], .95, .95), 2)

    def leg(foot, kind, dx, bend):
        pic, an = BOOT[kind]; sole = V(*foot); h = P + fwd * dx
        drop = pic.shape[0] - an[1] if kind != 'back' else 2.5
        ankle = sole + V(-.5, -drop)
        k = (h + ankle) / 2 + V(bend, -bend * .3)
        f.put(f.limb([h, k, ankle + V(.5, .4)], 1.35, 1.05)); return pic, ankle, an

    arm_(off, 2.1)
    b1 = leg(far, kinds[1], 1.2, knee[1])
    if tail:
        for k in (0, 1):
            q = [P + up * 1.6 - fwd * (1.2 - 1.1 * k)]
            for i, (a, n) in enumerate(tail): q.append(q[-1] + down(a + (9 + 12 * i if k else -5), n * (.8 if k else 1)))
            f.put(f.limb(q, 1.35, .75), 3, k == 1)
    b0 = leg(near, kinds[0], -1.1, knee[0])
    waist = P + up * 1.6
    f.put(f.poly([neck - fwd * 3 - up * .4, neck - fwd * 2 + up * .4, neck + fwd * 2.2 + up * .4, neck + fwd * 3 - up * .4, waist + fwd * 2.2, P + fwd * 2.4 - up * .8,
                  P - fwd * 2.5 - up * .8, waist - fwd * 2.2]))
    f.melt(); f.stamp(*b1); f.stamp(*b0)
    for n, line in enumerate(('22', '232', '.2')):                         # shirt and tie
        c = neck - up * (n + .1) + fwd * .6; x, y = int(np.floor(c[0])) + CX, int(np.floor(c[1])) + GY
        for i, v in enumerate(line):
            if v != '.': f.a[y, x + i] = int(v)
    arm_(arm, -2.1)
    f.clean()
    for x, y, c in fix: f.a[y + GY, x + CX] = c
    c = neck + up * 3.7 + V(*nod); hx, hy = int(np.floor(c[0] + .5)) - 4, int(np.floor(c[1] + .5)) - 4
    f.a[GY:] = 0
    head = (WAX, HEAD[look], hx, hy); light = None
    if fire:
        a, x, y = flame(fire, fat, core, sparks); a[:max(0, -34 - (hy + 1 + y))] = 0; light = trim(FIRE, a[:24], hx + 4 + x, hy + 1 + y)      # the head hides the rest
    return pack(head, light, trim(SUIT, f.a, -CX, -GY))


def trim(pal, a, x, y):
    ys, xs = np.nonzero(a)
    return pal, a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], x + xs.min(), y + ys.min()


def load(sprites):
    n = np.zeros(160, int)
    for _, y, _, _ in sprites: n[y + 80:y + 96] += 1
    return n


def cuts(pal, a, x, y):
    """Ways to lay sprites over a picture: cut across at a line or not, and the first column of either part starting early or not."""
    h, w = a.shape
    def part(y0, y1):
        out = []
        for o in range(8):
            q = [(pal, a[y0:y1, c0:c1], x + c0, y + y0) for c0, c1 in ((0, o), (o, w)) if a[y0:y1, c0:c1].any()]
            n = Frame(*q).sprites(); out.append((q, load(n), len(n)))
        return out
    yield from part(0, h)
    for r in range(2, h - 1):
        for t in part(0, r):
            for u in part(r, h): yield t[0] + u[0], t[1] + u[1], t[2] + u[2]


def lifted(fire):
    """The flame with a loose spark or two over it. A sprite hangs down from its first pixel, so a spark also keeps it off the lines below."""
    pal, a, x, y = fire
    for o in range(8):
        for up in range(1, 6):
            if y - up < -34: break
            q = []
            for c0, c1 in ((0, o), (o, a.shape[1])):
                part = a[:, c0:c1]
                if not part.any(): continue
                r, c = np.argwhere(part)[0]; tall = np.zeros((part.shape[0] + up, part.shape[1]), np.uint8)
                tall[up:] = part; tall[r, max(0, c - up % 2)] = 1
                q.append((pal, tall, x + c0, y - up))
            n = Frame(*q).sprites()
            if len(n) <= 2: yield q, load(n), len(n) + .1 * up


def pack(head, fire, cloth):
    """The three layers as a Frame, cut so that the fullest line has as few sprites as can be, then so that there are few in all."""
    base = load(Frame(head).sprites()); best = None; seen = {}
    fires = sorted(cuts(*fire), key=lambda c: (c[2], c[1][60:].sum()))[:12] if fire else [([], 0, 0)]
    for u in cuts(*cloth): seen.setdefault(u[1].tobytes(), u)
    for more in (0, 1):
        for u, un, uk in seen.values():
            for t, tn, tk in fires:
                n = base + un + tn; k = (max(n.max(), 4), uk + tk, (n > 3).sum())
                if best is None or k < best[0]: best = k, t + u
        if best[0][0] < 5 or not fire: break
        fires = list(lifted(fire))
    return Frame(head, *best[1])


def animations():
    A = {}
    # Standing: he breathes, and the coat and the flame come after him.
    calm = [((0, -6), (0, -12)), ((.6, -6), (1.4, -13)), ((.3, -6), (-.3, -12)), ((-.6, -6), (-1.4, -13))]
    A['idle'] = (0, [(pose(hip=(0, -7 + (.6 if i in (1, 2) else 0)), arm=(-28 - 4 * (i in (2, 3)), 0), off=(24, 20), tail=((-34 - 6 * (i in (1, 2)), 3), (-16 - 8 * (i in (2, 3)), 3)), fire=calm[i]), 12) for i in range(4)])
    blow = lambda k: ((k, -6), (-k * 1.2, -11), (k * .6, -15))
    A['fall'] = (0, [(pose(hip=(0, -8), lean=6, near=(-3.6, -.6), far=(3.6, -2), arm=(-122 - 6 * i, -160 + 8 * i), off=(118 + 5 * i, 156 - 6 * i),
                          tail=((-100 - 6 * i, 6), (-128 + 16 * (i % 2), 5)), fire=blow((1, -1, .2)[i]), fat=2.9), 4) for i in range(3)])
    A['shoot'] = (None, [
        (pose(hip=(0, -9.5), lean=16, near=(-3.6, -3.6), far=(4, -5.4), arm=(-95, -80), off=(80, 70), tail=((-116, 6), (-150, 5)), look='mean', fire=((0, -4), (1.5, -8)), fat=3.9, core=.7), 2),
        (pose(hip=(0, -8.8), lean=11, near=(-3.5, -1.8), far=(3.7, -3), arm=(-108, -120), off=(96, 110), tail=((-108, 6), (-140, 5)), look='mean', fire=((0, -6), (-1, -11)), fat=3.4), 3),
        (pose(hip=(0, -8), lean=6, near=(-3.6, -.4), far=(3.6, -1.8), arm=(-116, -150), off=(108, 148), tail=((-104, 6), (-126, 5)), look='mean', fire=((.6, -6), (-.6, -13)), fat=3), 3)])

    # Running: one step goes round in six drawings, and the far leg is half a turn behind.
    step = [((5.6, -.4), 'toe_up'), ((1.6, 0), 'flat'), ((-3.4, 0), 'toe_down'), ((-6.4, -3.2), 'back'), ((-3.6, -2.6), 'back'), ((3.8, -3), 'toe_up')]
    A['run'] = (0, [])
    for i in range(6):
        (n, nb), (r, fb) = step[i], step[(i + 3) % 6]; sw = np.cos(i / 3 * np.pi)
        A['run'][1].append((pose(hip=(-.5, -7.2 - (.2, -.5, .4)[i % 3]), lean=24, near=n, far=r, boots=f'{nb} {fb}', arm=(-20 - 55 * sw, 50 - 45 * sw), off=(10 + 60 * sw, 75 + 35 * sw), look='mean',
                                 tail=((-84 + 8 * np.sin(i * 2.1), 4.4), (-92 + 24 * np.sin(i * 2.1 - 1.4), 4)), fire=((-1.6, -4.6 - .5 * (i % 2)), (-5.4, -7.4 + (i % 3) * .8), (-9.6, -8 + (i * 2 % 3) * 1.1)), fat=3.1, core=.55), 3))
    # Up. The flame lags: it bends over behind him.
    A['launch'] = (None, [
        (pose(hip=(-.4, -8), lean=14, near=(-3.6, 0), far=(.8, 0), boots='toe_down toe_down', arm=(-40, -20), off=(140, 165), tail=((-24, 4), (-6, 4)), look='mean', fire=((-.8, -3.4), (-3.4, -5), (-6, -2.6)), fat=3.2, torso=4.9), 2),
        (pose(hip=(0, -8.6), lean=14, near=(-4, -.4), far=(3.4, -3.4), boots='toe_down toe_up', arm=(-46, -30), off=(136, 165), tail=((-24, 4.6), (-8, 4)), look='mean', fire=((-.6, -4.4), (-3.6, -7), (-7.4, -4.4)), fat=3.1, torso=5), 3)])
    A['rise'] = (0, [(pose(hip=(0, -8.4), lean=14, near=(-3.8, -1.4), far=(4, -4.2 + .5 * i), boots='toe_down flat', arm=(-54 + 8 * i, -34 + 12 * i), off=(132, 158 - 6 * i), tail=((-34 - 8 * i, 4.6), (-14 - 14 * i, 4.4)), look='open',
                           fire=((-.6, -5), (-3.4 - .6 * i, -8.4 + .5 * i), (-7.6, -7 + 2 * i)), fat=3.1), 4) for i in range(2)])
    # The top: for a moment he weighs nothing. Knees up, the coat floats past level, the flame swings over.
    A['over'] = (None, [
        (pose(hip=(0, -8.2), lean=18, near=(-2.4, -3), far=(4.2, -4.8), boots='toe_down toe_up', arm=(-74, -64), off=(96, 118), tail=((-66, 5), (-64, 4.6)), fire=((-.4, -5.6), (-2.6, -9.6), (-6.6, -10.4)), fat=3.1), 3),
        (pose(hip=(0, -8.2), lean=12, near=(-3, -3.4), far=(4, -4.4), arm=(-92, -92), off=(92, 100), tail=((-84, 5.4), (-92, 5)), fire=((0, -6), (-.8, -11), (-3, -14)), fat=3), 3),
        (pose(hip=(0, -8), lean=8, near=(-3.4, -2), far=(3.8, -3.2), arm=(-108, -126), off=(106, 128), tail=((-94, 5.8), (-112, 5)), fire=((.6, -6), (0, -11), (.8, -14.6)), fat=3), 3)])
    # A long drop: a dart, soles first, everything loose streaming up.
    A['plunge'] = (0, [(pose(hip=(0, -7.8), lean=2, near=(-3.2, 0), far=(2.8, -.6), arm=(-128 - 5 * i % 9, -158), off=(126 + 4 * i, 156), tail=((-122 - 9 * (i % 2), 6), (-162 + 18 * (i - 1), 6.4)), look='mean', torso=4.9,
                             fire=((.9 * s_, -5), (-1.4 * s_, -9), (1.5 * s_, -12.6), (-.4 * s_, -15)), fat=2.8, core=.62, sparks=((-3 if s_ > 0 else 2, -13 + i, 1),)), 3) for i, s_ in ((0, 1), (1, -1), (2, .4))])
    # Nothing in the boots: both legs kick at once and only his flame jumps.
    A['dry'] = (None, [
        (pose(hip=(0, -8.6), lean=-6, near=(-4.6, -3), far=(4.8, -3.4), boots='toe_down toe_up', arm=(-70, -40), off=(70, 40), tail=((-96, 5), (-120, 4.6)), look='ouch', fire=((0, -3.4), (.8, -6.4)), fat=3.4), 3),
        (pose(hip=(0, -8), lean=4, near=(-3, -.8), far=(3.2, -1.2), arm=(-96, -120), off=(92, 118), tail=((-100, 5.6), (-126, 5)), look='shut', fire=((.5, -5), (-.6, -10.6)), fat=3), 4)])
    # Flat on a creature's back, then thrown off it like a spring.
    A['stomp'] = (None, [
        (pose(hip=(0, -5), lean=8, near=(-4.4, 0), far=(4.4, 0), arm=(-84, -50), off=(84, 50), tail=((-116, 5), (-150, 5)), look='shut', fire=((0, -2.4), (0, -4.6)), fat=3.95, core=.85, torso=3.2, nod=(0, .6)), 3),
        (pose(hip=(0, -5.8), lean=10, near=(-3.8, 0), far=(4, 0), arm=(-60, -20), off=(66, 30), tail=((-96, 5), (-110, 4.6)), look='mean', fire=((0, -4), (0, -7.6)), fat=3.9, core=.7, torso=3.8), 2),
        (pose(hip=(0, -9.6), lean=4, near=(-3, -.4), far=(2.6, 0), boots='toe_down toe_down', arm=(-142, -165), off=(142, 165), tail=((-30, 5), (-6, 5)), look='glad', fire=((0, -5), (-1, -9), (-3, -11)), fat=2.9, torso=5.6), 3),
        (pose(hip=(0, -8.8), lean=10, near=(-3.8, -1), far=(3.8, -3.6), boots='toe_down flat', arm=(-110, -135), off=(124, 150), tail=((-40, 5), (-20, 4.6)), look='glad', fire=((-.4, -5), (-2.6, -9), (-6, -9.6)), fat=3), 4)])
    A['land'] = (None, [
        (pose(hip=(0, -5.2), lean=22, near=(-4, 0), far=(4.2, 0), arm=(-74, -84), off=(40, 14), tail=((-116, 5), (-140, 4.6)), look='shut', fire=((0, -2.6), (0, -5)), fat=3.95, core=.8, torso=3.6), 3),
        (pose(hip=(0, -6), lean=16, near=(-3.8, 0), far=(4, 0), arm=(-54, -40), off=(34, 30), tail=((-92, 4.6), (-90, 4)), fire=((0, -4), (0, -8.4)), fat=3.6, torso=4), 3),
        (pose(hip=(0, -6.8), lean=8, near=(-3.4, 0), far=(3.4, 0), arm=(-36, -12), off=(28, 28), tail=((-56, 3.6), (-36, 3.4)), fire=((0, -7), (.6, -14)), fat=2.9), 2)])
    A['slam'] = (None, [
        (pose(hip=(-1.6, -4.6), lean=38, near=(-5, 0), far=(4.6, 0), arm=(-108, -130), off=(30, 10), tail=((-128, 6), (-160, 5.4)), look='shut', fire=((0, -2), (0, -4)), fat=3.95, core=.95, torso=4), 3),
        (pose(hip=(-1.6, -4.8), lean=36, near=(-5, 0), far=(4.6, 0), arm=(-96, -108), off=(28, 10), tail=((-108, 6), (-126, 5)), look='mean', fire=((0, -3), (-.4, -6)), fat=4, core=.7, torso=4), 3),
        (pose(hip=(-.8, -5.4), lean=30, near=(-4.6, 0), far=(4.2, 0), arm=(-70, -50), off=(24, 8), tail=((-84, 5), (-76, 4)), look='mean', fire=((0, -5), (.6, -10)), fat=3.4, torso=4.2), 3),
        (pose(hip=(0, -6.6), lean=14, near=(-3.6, 0), far=(3.6, 0), arm=(-40, -16), off=(28, 34), tail=((-54, 4), (-36, 3.4)), fire=((0, -7), (-.8, -14)), fat=2.9), 3)])
    A['hurt'] = (None, [
        (pose(hip=(1, -7.4), lean=-34, near=(1.6, -.4), far=(7.6, -5), boots='flat toe_up', arm=(-140, -110), off=(96, 124), tail=None, look='ouch', fire=((1.4, -4), (3.6, -8)), fat=3.6, core=.8, knee=(0, 0)), 3),
        (pose(hip=(.6, -7.8), lean=-24, near=(0, -1), far=(6.6, -4), boots='flat toe_up', arm=(-120, -100), off=(104, 124), tail=((-70, 4), (-100, 4)), look='ouch', fire=((1.2, -5), (3.4, -9.6)), fat=3.2), 3),
        (pose(hip=(.2, -8), lean=-10, near=(-2, -1), far=(4.8, -2.4), arm=(-86, -60), off=(92, 110), tail=((-60, 4.4), (-50, 4)), look='shut', fire=((.6, -5), (1.8, -10)), fat=3), 4)])
    A['cheer'] = (None, [
        (pose(hip=(0, -6), lean=8, near=(-3.6, 0), far=(3.8, 0), arm=(-44, 10), off=(50, 100), tail=((-60, 4), (-50, 4)), look='glad', fire=((0, -4), (0, -8)), fat=3.9, core=.7, torso=4.2), 3),
        (pose(hip=(0, -7.8), lean=-3, near=(-3.2, 0), far=(3.2, 0), arm=(-150, -172), off=(150, 172), tail=((-32, 4.6), (-10, 4)), look='glad', fire=((0, -7), (0, -14)), fat=3.7, core=.7, torso=5.2), 5),
        (pose(hip=(0, -7.4), lean=-2, near=(-3.4, 0), far=(3.4, 0), arm=(-142, -164), off=(142, 164), tail=((-48, 4.4), (-30, 4)), look='glad', fire=((1, -6), (-1, -14)), fat=3.5, core=.65, torso=5), 5),
        (pose(hip=(0, -7), lean=2, near=(-3.4, 0), far=(3.4, 0), arm=(-100, -110), off=(96, 118), tail=((-40, 3.6), (-24, 3.4)), look='glad', fire=((-.8, -6), (.8, -13)), fat=3.2), 4)])
    A['death'] = (None, death())
    return A


def death():
    """Hit, his flame is torn off, he looks up after it, and goes down as candles do. Only the boots stay standing."""
    curl = lambda x, y, n: [(x + d, y - k, 1) for k, d in enumerate((0, 0, 1, 1, 0, -1, -1, 0)[:n])]
    D = [(pose(hip=(1, -7.4), lean=-32, near=(1.2, 0), far=(7.4, -4), boots='flat toe_up', arm=(-140, -110), off=(96, 124), tail=None, look='ouch', fire=((1, -4), (2.4, -8.4)), fat=3.8, core=.9, knee=(0, 0)), 4),
         (pose(hip=(0, -7), lean=-14, near=(-2.6, 0), far=(4, 0), boots='flat toe_up', arm=(-70, -50), off=(70, 90), tail=((-20, 4), (0, 4)), look='dead', fire=None), 5),
         (pose(hip=(0, -7), lean=-2, near=(-3.2, 0), far=(3.4, 0), arm=(-16, 0), off=(16, 4), tail=((-26, 3), (-12, 3)), look='dead', fire=None, fix=curl(0, -23, 5)), 6),
         (pose(hip=(-.6, -5.8), lean=16, near=(-3.8, 0), far=(3.4, 0), arm=(-4, 0), off=(10, 0), tail=((-60, 3.4), (-40, 3)), look='dead', fire=None, torso=4, fix=curl(1, -20, 6)), 6)]
    spark, x, y = flame(((.6, -3), (0, -5.4)), 2.6, .5)
    D[1][0].layers.append(trim(FIRE, spark, x + 1, y - 22))
    f = (WAX, rows("...11.... ..1221... .122221.. 122222221 121121121 122222221 .12222321 ..111111."), -4, -13)
    D.append((pack(f, None, (SUIT, rows("...1111111...... ..133333331..... .13333333331.... .133333333311... 1333332333333111 1333333333133331 1223333331333331 1221111111222221"), -9, -8)), 6))
    g = (WAX, rows("....1111.... ..11222211.. .1222222221. 121122112221 122222222321 .1111111111."), -9, -6)
    D.append((pack(g, None, (SUIT, rows("..........1111.. ....111111133331 ..13333333133331 .133333331333331 1333333313333331 1111111112222221"), -9, -6)), 6))
    h = (WAX, rows("......111....... ...1112221111... .11222222222211. 1221122112222231 1222222222232221 .11111111111111."), -14, -6)
    D.append((pack(h, None, (SUIT, rows(".1111..1111... .13331.13331.. .1333311333311 13333313333331 12222211222221"), 0, -5)), 8))
    return D
