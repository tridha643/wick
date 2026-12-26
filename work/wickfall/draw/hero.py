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
    'kick': (rows(".11111. 133331. 2333331 .233331 ..22331 ....11."), (3, 0)),
}

# ---- his head: a stub of wax. 3 is the flame's light soaking into it ----
HEAD = {
    'open': rows("..1331.. .133331. 13322331 12222221 12212121 12212121 12222221 .111111."),
    'mean': rows("..1331.. .133331. 13322331 12122211 12212121 12212121 12222221 .111111."),
    'shut': rows("..1331.. .133331. 13322331 12222221 12222221 12112111 12222221 .111111."),
    'glad': rows("..1331.. .133331. 13322331 12212121 12111111 12222221 12222221 .111111."),
    'ouch': rows("..1331.. .133331. 13322331 12122221 12212111 12122221 12222111 .111111."),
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
         fire=((0, -6), (0, -14)), fat=3.2, core=.5, sparks=(), torso=4.6, nod=(0, 0), knee=(1, 1.2), fix=(), hands=True, front=False):
    """hip: where the legs meet. near, far: where each boot's sole is. arm, off: the near and the far arm, upper and lower, in degrees
    from straight down, positive forward. tail: the coat's links the same way. fire: the flame's line from the wick."""
    f = Fig(); P = V(*hip); up = V(np.sin(R(lean)), -np.cos(R(lean))); fwd = V(-up[1], up[0]); neck = P + up * torso
    kinds = boots.split()

    def arm_(q, dx):
        s = neck - up * .9 + fwd * dx; e = s + down(q[0], 2.3); h = e + down(q[1], 2.1)
        f.put(f.limb([s, e, h], .95, .8))
        if hands:
            g = h + down(q[1], .9); f.put(f.limb([g, g + V(.01, 0)], .95, .95), 2)

    def leg(foot, kind, dx, bend):
        pic, an = BOOT[kind]; sole = V(*foot); h = P + fwd * dx
        drop = pic.shape[0] - an[1] if kind != 'back' else 2.5
        ankle = sole + V(-.5, -drop)
        k = (h + ankle) / 2 + V(bend, -bend * .3)
        f.put(f.limb([h, k, ankle + V(.5, .4)], 1.35, 1.05)); return pic, ankle, an

    if not front: arm_(off, 2.1)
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
    if front: arm_(off, 2.1)
    arm_(arm, -2.1)
    f.clean()
    for x, y, c in fix: f.a[y + GY, x + CX] = c
    c = neck + up * 3.7 + V(*nod); hx, hy = int(np.floor(c[0] + .5)) - 4, int(np.floor(c[1] + .5)) - 4
    out = Frame().add(WAX, HEAD[look], hx, hy)
    if fire:
        a, x, y = flame(fire, fat, core, sparks); add(out, FIRE, a[:24], hx + 4 + x, hy + 1 + y)      # the head hides the rest
    return suit(out, f.a, -CX, -GY)


def line_load(frame):
    n = np.zeros(200, int)
    for _, y, _, _ in frame.sprites(): n[y + 100:y + 116] += 1
    return n.max()


def suit(frame, a, x, y):
    """Adds the suit, cut across where that saves sprites on a line."""
    best = None
    for r in [0] + list(range(GY - 20, GY - 1)):
        f = Frame(*frame.layers)
        for y0, y1 in ((0, r), (r, H)):
            if a[y0:y1].any(): add(f, SUIT, a[y0:y1], x, y + y0)
        k = (max(line_load(f), 3), len(f.sprites()), len(f.layers))
        if best is None or k < best[0]: best = k, f
    return best[1]


def add(frame, pal, a, x, y):
    ys, xs = np.nonzero(a)
    return frame.add(pal, a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], x + xs.min(), y + ys.min())


def animations():
    A = {}
    # Standing: he breathes, and the coat and the flame come after him.
    calm = [((0, -6), (0, -12)), ((.6, -6), (1.4, -13)), ((.3, -6), (-.3, -12)), ((-.6, -6), (-1.4, -13))]
    A['idle'] = (0, [(pose(hip=(0, -7 + (.6 if i in (1, 2) else 0)), arm=(-28 - 4 * (i in (2, 3)), 0), off=(24, 20), tail=((-34 - 6 * (i in (1, 2)), 3), (-16 - 8 * (i in (2, 3)), 3)), fire=calm[i]), 12) for i in range(4)])
    blow = lambda k: ((k, -6), (-k * 1.2, -11), (k * .6, -15))
    A['fall'] = (0, [(pose(hip=(0, -8), lean=6, near=(-3.6, -.6), far=(3.6, -2), arm=(-122 - 6 * i, -160 + 8 * i), off=(118 + 5 * i, 156 - 6 * i),
                          tail=((-100 - 6 * i, 6), (-128 + 16 * (i % 2), 5)), fire=blow((1, -1, .2)[i]), fat=2.9), 4) for i in range(3)])
    A['shoot'] = (None, [
        (pose(hip=(0, -9.5), lean=16, near=(-3.4, -3), far=(3.8, -4.4), arm=(-95, -80), off=(80, 70), tail=((-116, 6), (-150, 5)), look='mean', fire=((0, -4), (1.5, -8)), fat=3.9, core=.7), 2),
        (pose(hip=(0, -8.8), lean=11, near=(-3.5, -1.8), far=(3.7, -3), arm=(-108, -120), off=(96, 110), tail=((-108, 6), (-140, 5)), look='mean', fire=((0, -6), (-1, -11)), fat=3.4), 3),
        (pose(hip=(0, -8), lean=6, near=(-3.6, -.4), far=(3.6, -1.8), arm=(-116, -150), off=(108, 148), tail=((-104, 6), (-126, 5)), look='mean', fire=((.6, -6), (-.6, -13)), fat=3), 3)])
    return A
