"""Wickfall's five creatures. creatures() returns {name: {animation: (loops, [(Frame, ticks), ...])}}.

They face right and stand on (0, 0). The shape says what your boots will find:
  a broad smooth top   land on it: the crawler, the moth, the shell, the eye
  spikes upwards       never: the urchin, and nothing else has a point on top
Each is a function that poses its parts, so every drawing keeps the same anatomy. Colours: 1 ink, 2 body, 3 light.
"""
from kit import *

L, T, W, H = 20, 32, 40, 40     # where (0, 0) is on the canvas, and its size


def grow(m):
    n = m.copy()
    n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    return n


class Doll:
    """A canvas measured from the feet. Parts go on from back to front; `over` keeps an ink line round a part in front."""
    def __init__(s, pal):
        s.pal = pal; s.a = np.zeros((H, W), np.uint8)
        s.Y, s.X = np.mgrid[0:H, 0:W] + .5; s.X -= L; s.Y -= T

    def put(s, m, c=2, over=False):
        if over: s.a[grow(m) & ~m & (s.a > 0)] = 1
        s.a[m] = c
        return m

    def ell(s, x, y, rx, ry=None, c=2, over=False): return s.put(s.oval(x, y, rx, ry or rx), c, over)
    def oval(s, x, y, rx, ry): return ((s.X - x) / rx) ** 2 + ((s.Y - y) / ry) ** 2 < 1

    def area(s, pts):
        im = Image.new('L', (W * 4, H * 4))
        ImageDraw.Draw(im).polygon([((x + L) * 4, (y + T) * 4) for x, y in pts], fill=255)
        return np.asarray(im).reshape(H, 4, W, 4).mean((1, 3)) > 127

    def poly(s, pts, c=2, over=False): return s.put(s.area(pts), c, over)

    def line(s, pts, c=1, over=False):
        """One pixel wide, through whole pixels."""
        m = np.zeros((H, W), bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] or pts):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(int(n) + 1): m[round(y0 + (y1 - y0) * i / n) + T, round(x0 + (x1 - x0) * i / n) + L] = True
        return s.put(m, c, over)

    def dot(s, c, *pts):
        for x, y in pts: s.a[y + T, x + L] = c

    def rows(s, x, y, text):
        """Typed pixels: . leaves what's there, 0 clears."""
        for j, r in enumerate(text.split()):
            for i, c in enumerate(r):
                if c != '.': s.a[y + j + T, x + i + L] = int(c)

    def shine(s, m, depth=1, n=99):
        """Light from above on a part's upper edge, `n` pixels of it from the left."""
        k = 0
        for x in range(W):
            ys = np.nonzero(m[:, x])[0]
            if len(ys) and k < n:
                for y in ys[:depth]:
                    if s.a[y, x] == 2: s.a[y, x] = 3
                k += 1

    def shift(s, m, dy):
        n = np.zeros_like(m); n[dy:] = m[:-dy]
        return n

    def ink(s):
        """The outline."""
        m = s.a > 0
        s.a[grow(m) & ~m] = 1
        return s

    def frame(s, *more):
        s.a[T:] = 0                                                          # nothing under the floor
        ys, xs = np.nonzero(s.a)
        f = Frame((s.pal, s.a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], xs.min() - L, ys.min() - T))
        for d in more: f.layers += d.frame().layers
        return f


def typed(pal, x, y, text):
    """A drawing typed out without its outline, top left corner at (x, y)."""
    d = Doll(pal)
    d.rows(x, y, text)
    return d.ink()


def pair(d, *more):
    """The left half of something that flies apart, and its mirror image: 8 wide, so it's one sprite twice."""
    d.ink(); d.a[:, :L - 12] = 0; d.a[:, L - 4:] = 0
    f = d.frame()
    pal, a, x, y = f.layers[0]
    assert a.shape[1] == 8 and a.shape[0] <= 16, a.shape
    f.add(pal, a[:, ::-1], -x - 8, y)
    for m in more: f.layers += m.layers
    return f


def drops():
    """What's left at last: two drops a side."""
    d = Doll(SOFT)
    d.ell(-11, -9, 1.2, 1.2, 3); d.ell(-6.5, -13, 1.6, 1.6, 2); d.ell(-7, -4, 1.1, 1.1, 3)
    return pair(d)


# ---- the crawler: a fat grub, all rolls and one big head. A swell runs along it from tail to head ----

def grub(d, tail, mid, head, feet):
    """Each roll is (x, y, rx, ry)."""
    for i, f in enumerate((-5, -2, 1, 4)): d.poly([(f, -3), (f + 2, -3), (f + 2, -1 - (i % 2 == feet)), (f, -1 - (i % 2 == feet))])
    for i, r in enumerate((tail, mid, head)):
        m = d.ell(*r, over=True)
        d.shine(m, 2, 99 if i == 2 else 4)
    ex, ey = round(head[0]) + 1, round(head[1]) - 1
    d.dot(1, *[(ex + i, ey + j) for i in (0, 1) for j in (0, 1, 2)]); d.dot(3, (ex, ey))


def crawler_walk(k):
    d = Doll(SOFT)
    grub(d, *[((-4.5, -6.5, 2.5, 4), (-1, -7.5, 4, 5.5), (3, -8, 4, 5.5)),
              ((-4, -7.5, 3, 5), (-.5, -7.5, 4, 5), (3, -7, 4, 5)),
              ((-4, -7, 3, 4.5), (-1, -8.2, 4.2, 5.6), (3, -7.5, 4, 5)),
              ((-4.5, -6, 2.5, 3.5), (-1, -7.5, 4, 5), (3, -8.5, 4, 5.5))][k], k // 2)
    return d.ink().frame()


def crawler_flat():
    d = Doll(SOFT)
    for r in ((-5, -2.4, 2.4, 2.2), (-1.4, -2.8, 3.6, 2.6), (3, -2.8, 4.2, 2.6)): d.shine(d.ell(*r, over=True), 1)
    d.line([(3, -3), (5, -3)], 1)
    return d.ink().frame()


def crawler_split():
    d = Doll(SOFT)
    d.shine(d.ell(-8, -8, 3.4, 4.4), 2)
    d.dot(3, (-10, -2), (-9, -2), (-6, -14))
    return pair(d)


def crawler():
    return dict(walk=(True, [(crawler_walk(k), 6) for k in range(4)]),
                death=(False, [(crawler_flat(), 4), (crawler_split(), 4), (drops(), 4)]))


# ---- the moth: a ball of fluff between two broad wings, seen from the front ----

#         fore wing, then hind wing, both for the right side; the left is its mirror
WINGS = [([(1, -9), (4, -13.6), (7, -16), (10, -16.4), (11.4, -14.6), (11, -11), (8.4, -7.6), (2, -5)], [(2, -7), (7, -8), (8.6, -5.6), (7, -3.4), (2, -3)]),
         ([(1, -10), (5, -12.8), (10, -12.8), (11.6, -10.6), (11, -7.6), (7, -6), (2, -5)], [(2, -7), (8, -6.6), (8.6, -4), (6.4, -2), (2, -3)]),
         ([(1, -10.6), (5, -11), (9, -8.6), (11.4, -5), (11, -2.4), (8.6, -1.4), (5, -4), (2, -5)], [(2, -7), (5, -5), (6.6, -2), (4.4, -.6), (2, -2)]),
         ([(1, -9.6), (5, -11.6), (10, -10.4), (11.6, -7.6), (10.4, -5), (7, -4.6), (2, -5)], [(2, -7), (7, -5.4), (8, -3), (6, -1), (2, -2)])]


def moth_fly(k):
    d = Doll(SOFT)
    y = (1, 0, -1, 0)[k]
    for f in (-1, 1):
        reach = 11 / max(u for u, _ in WINGS[k][0])                          # 24 wide to the pixel, so both wings are one sprite
        fore, hind = ([(f * u * reach, v) for u, v in w] for w in WINGS[k])
        d.poly(hind)
        d.shine(d.poly(fore, 2, True), 2)
    fluff(d, y)
    for x in (-1, 2): d.dot(1, *[(x, -8 + y + j) for j in range(3)])
    return d.ink().frame()


def fluff(d, y):
    m = d.ell(0, -6.6 + y, 4, 5, 2, True)
    d.shine(m, 3)
    for x in (-3, 0, 2): d.dot(3, (x, -4 + y))
    for x, f in ((-2, -1), (1, 1)): d.line([(x, -12 + y), (x + f, -13 + y), (x + 3 * f, -13 + y), (x + 4 * f, -12 + y)], 3)


def moth_warn(k):
    """It spits too: the same glow as the eye's, over its head."""
    f = moth_fly(k + 1)
    f.layers += ember(k).layers
    return f


def moth_flat():
    d = Doll(SOFT)
    for f in (-1, 1): d.shine(d.poly([(f * u, v) for u, v in ((1, -6), (6, -7), (11, -5), (10, -1.6), (5, -1), (1, -1.4))]), 1); d.line([(f * 7 - (f > 0), -5), (f * 6 - (f > 0), -3)], 1)
    d.shine(d.ell(0, -4, 4, 3, 2, True), 2)
    d.line([(-2, -3), (-1, -3)], 1); d.line([(1, -3), (2, -3)], 1)
    return d.ink().frame()


def moth_split():
    d = Doll(SOFT)
    d.shine(d.poly([(-11.6, -13), (-9, -15), (-6, -14.6), (-5, -11), (-6.4, -6), (-9, -7), (-11.4, -10)]), 2)
    puff = Doll(SOFT)
    puff.shine(puff.ell(0, -6, 2.6, 2.4), 2)
    return pair(d, puff.ink().frame())


def moth():
    return dict(fly=(True, [(moth_fly(k), 4) for k in range(4)]),
                warn=(False, [(moth_warn(k), 8) for k in range(3)]),
                death=(False, [(moth_flat(), 4), (moth_split(), 4), (drops(), 4)]))


# ---- the urchin: spikes that roll as it paces, and grow as they come over the top ----

def spikes(d, cy, turn, up=13, side=8, down=5.6, n=10, wide=1.6):
    for i in sorted(range(n), key=lambda i: -np.cos(np.radians(i * 360 / n + turn))):
        a = np.radians(i * 360 / n + turn)
        u, v = np.sin(a), -np.cos(a)
        r = up + (side - up) * min(1, abs(np.degrees(np.arctan2(u, -v))) / 80) ** 1.7 if v < 0 else side + (down - side) * v
        tip = (u * r, cy + v * r)
        d.poly([(-v * wide, cy + u * wide), tip, (v * wide, cy - u * wide)], 2, True)
        if v < .3: d.line([(u * (r - 4) - .5, cy + v * (r - 4) - .5), (tip[0] - u - .5, tip[1] - v - .5)], 3)


def urchin_walk(k):
    d = Doll(DANGER)
    spikes(d, -6, k * 9)
    d.ell(0, -5.4, 4, 3.6, 2, True)
    d.rows(-2, -7, "31.13 331133")
    d.ink(); d.a[:, :L - 8] = 0; d.a[:, L + 8:] = 0                          # never wider than its two sprites
    return d.frame()


def urchin_death(k):
    d = Doll(DANGER)
    if k == 0:                                                               # the spikes go limp and the ball sags
        for f in (-1, 1):
            d.poly([(f * 1, -9), (f * 5, -12), (f * 3, -5)], 3, True); d.poly([(f * 2, -7), (f * 7, -6.4), (f * 3, -3)], 3, True); d.poly([(f * 2, -4), (f * 7, -1), (f * 2, -1.4)], 3, True)
        d.ell(0, -4.6, 4, 3.6, 2, True); d.line([(-2, -5), (-1, -5)], 1); d.line([(1, -5), (2, -5)], 1)
        return d.ink().frame()
    if k == 1: d.rows(-11, -15, "33.... 3333.. .33333 ...33. ...... ...... 333... 333333 333... ...... ...33. .33333 3333..")
    else: d.line([(-11, -15), (-10, -14)], 3); d.line([(-11, -6), (-10, -6)], 3); d.dot(3, (-5, -8)); d.dot(3, (-6, -3))
    return pair(d)


def urchin():
    return dict(walk=(True, [(urchin_walk(k), 6) for k in range(4)]),
                death=(False, [(urchin_death(k), 4) for k in range(3)]))


# ---- the shell: a crawler that found a helmet. All you see of it is two eyes under the brim ----

def turned(d, rot, px, py):
    c, s_ = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    return (d.X - px) * c + (d.Y - py) * s_ + px, -(d.X - px) * s_ + (d.Y - py) * c + py


def helmet(d, dy=0, rot=0, half=0, x=0):
    """A tin hat: a broad flat dome on a wide brim. `half` keeps only its left (-1) or right (1) half."""
    X, Y = turned(d, rot, x, -7 + dy)
    X = X - x; Y = Y - dy
    keep = (X * half > -.01) if half else True
    round_ = lambda x, y, rx, ry: np.abs((X - x) / rx) ** 2.6 + np.abs((Y - y) / ry) ** 2.6 < 1
    dome = round_(0, -6, 6.4, 7.6) & (Y < -6) & keep
    brim = (np.abs(X) < 7) & (Y > -7) & (Y < -5) & keep
    d.put(dome, 2, True); d.put(brim, 2, True)
    d.put(dome & ~round_(.7, -5, 5.9, 7.4) & (X < 4), 3)                      # the lit rim, then one glint
    d.put(dome & (X > -3.6) & (X < -2) & (Y < -8.4) & (Y > -10.6), 3)
    d.put(brim & (Y < -6), 3)
    d.put(dome & (Y > -8), 1)


def shell_pose(dy=0, rot=0, step=0, eyes=True, low=0):
    d = Doll(STEEL)
    for i, f in enumerate((-5, -1, 3)): up = (i + step) % 2; d.poly([(f, -3), (f + 3, -3), (f + 3, -1 - up), (f, -1 - up)])
    d.poly([(-6, -6), (6, -6), (6, -3), (4.6, -2), (-4.6, -2), (-6, -3)], 1)
    if eyes: d.dot(3, *[(x, y + dy) for x in (1, 4) for y in (-4, -3)])
    helmet(d, dy + low, rot)
    return d


def shell_death(k):
    if k == 0:
        d = Doll(STEEL)
        d.shine(d.ell(0, -2.4, 6.6, 2.2), 1)
        helmet(d, 2, -10, -1, -.6); helmet(d, 2, 10, 1, .6)
        d.line([(-1, -11), (0, -9), (-1, -7), (0, -5)], 1)
        return d.ink().frame()
    d = Doll(STEEL)
    if k == 1: helmet(d, -3, -24, -1, -4.6)
    else: d.poly([(-11, -5), (-9, -6), (-5, -2), (-6, -1), (-10, -2)], 2); d.line([(-10, -5), (-7, -3)], 3); d.dot(3, (-6, -11), (-10, -14))
    return pair(d)


def shell():
    return dict(walk=(True, [(shell_pose((0, -1, 0, -1)[k], (0, 4, 0, -4)[k], k // 2).ink().frame(), 6) for k in range(4)]),
                chip=(False, [(shell_pose(1, 0, 0, False, 1).ink().frame(), 3), (shell_pose(-1, -6, 1).ink().frame(), 3)]),
                death=(False, [(shell_death(k), 4) for k in range(3)]))


# ---- the eye: one big eye in a soft round head. Before it spits, it swells and looks up, and an ember grows on its crown ----

HEAD = """
....333333....
..3333333333..
.333222222233.
33222111112222
32211333331122
22133333333312
22133333333312
22133333333312
22133333333312
.2211333331122
.222211111222.
..2222222222..
""".split()
SHUT = """
...33333333...
.333333333333.
33322222222233
33222222222222
22111111111122
22211111111222
.222222222222.
..2222222222..
""".split()


def eye_pose(sway=0, tall=0, look=(7, 5), lid=0):
    """`tall` adds or takes rows of the eye, `look` is the pupil's corner, `lid` the rows the lid has come down."""
    d = Doll(SOFT)
    rows = SHUT if look is None else HEAD[:6] + [HEAD[6]] * (2 + tall) + HEAD[8:]
    top = -2 - len(rows)
    for i, x in enumerate((-4, -1, 2)):
        w = (0, 1, 0, -1)[(sway + i) % 4]
        d.line([(x, -4), (x, -3), (x + w, -2)], 2); d.line([(x + 1, -4), (x + 1, -3)], 2)
    top += tall > 0                                                          # swollen, it sinks on its threads: never over 16 high
    d.rows(-7, top - 1, ' '.join(rows))
    if look:
        white = np.zeros((H, W), bool); white[T + top + 3:T + top + len(rows) - 3, L - 5:L + 5] = True; white &= (d.a == 3) & (d.X > -4)
        x, y = look
        for j, r in enumerate(('.11.', '1311', '1111', '.11.')):
            for i, c in enumerate(r):
                v, u = T + top - 1 + y + j, L - 7 + x + i
                if c != '.' and white[v, u]: d.a[v, u] = int(c)
        if lid:
            n = white.any(1).nonzero()[0][0]
            d.a[n - 1:n + lid - 1][white[n - 1:n + lid - 1] | (d.a[n - 1:n + lid - 1] == 1)] = 2
            d.a[n + lid - 1][white[n + lid - 1]] = 1
    return d


def ember(k):
    """The glow over its crown, always 16 high with a spark at the top, so it never shares a line with the head."""
    d = Doll(DANGER)
    r = (1.6, 2.4, 3)[k]
    d.ell(0, -17.6 - r * .8, r, r, 2)
    if k: d.poly([(-r, -18.6 - r * .8), (-.6 + k % 2, -20 - r * 2.4), (r, -18.6 - r * .8)], 2)
    d.ell(0, -17.4 - r * .7, r * .62, r * .62, 3)
    d.ink(); d.a[T - 16:] = 0
    d.dot(3, *[((0, -32), (-2, -26)), ((-1, -32), (1, -28)), ((1, -32), (-2, -29))][k])
    return d.frame()


def eye_warn(k):
    f = eye_pose(k, (0, 1, 1)[k], ((6, 4), (5, 3), (5, 3))[k]).ink().frame()
    f.layers += ember(k).layers
    return f


def eye_death(k):
    d = Doll(SOFT)
    if k == 0:
        d.shine(d.ell(0, -3, 6.8, 2.6), 1); d.line([(-3, -4), (0, -3), (4, -4)], 1)
        return d.ink().frame()
    d.shine(d.poly([(-11, -8), (-9.6, -12), (-5, -14), (-5, -9), (-7, -6), (-10, -5)]), 2); d.dot(3, (-6, -2), (-7, -2))
    return pair(d)


def eye():
    return dict(float=(True, [(eye_pose(0).ink().frame(), 8), (eye_pose(1, 0, lid=1).ink().frame(), 8), (eye_pose(2, -1, (7, 4)).ink().frame(), 8), (eye_pose(3, -1, (7, 4), 1).ink().frame(), 8)]),
                warn=(False, [(eye_warn(k), 8) for k in range(3)]),
                spit=(False, [(eye_pose(1, look=None).ink().frame(), 4), (eye_pose(3, 0, (7, 5), 2).ink().frame(), 6)]),
                death=(False, [(eye_death(0), 4), (eye_death(1), 4), (drops(), 4)]))


def creatures():
    return dict(crawler=crawler(), moth=moth(), urchin=urchin(), shell=shell(), eye=eye())
