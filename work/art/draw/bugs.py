"""The thirteen creatures of FULL.md and their tough versions. Each is a function that poses its parts, so every frame
keeps the same anatomy. They face right. y runs down to the floor at 16; a tall one may reach up to -16.
Colours: 1 ink, 2 body, 3 light. An ink outline goes round everything at the end."""
from tempfile import gettempdir
from kit import np, Image, ImageDraw, to8, smooth
POSES = ['move_1', 'move_2', 'wind_1', 'wind_2', 'hit_1', 'hit_2', 'tired', 'stun', 'body']


def grow(m):
    n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; return n


class Bug:
    def __init__(s, high=16):
        s.h = high; s.top = 16 - high; s.a = np.zeros((high, 32), np.uint8); s.bare = np.zeros((high, 32), bool); s.M = np.eye(3); s.stack = []
        s.Y, s.X = np.mgrid[0:high, 0:32] + .5; s.Y += s.top; s.X -= 8      # 8 spare columns each side

    def at(s, x=0, y=0, rot=0, sx=1, sy=1, px=8, py=16):
        """Everything inside turns and stretches about (px, py), then moves by (x, y)."""
        c, d = np.cos(np.radians(rot)), np.sin(np.radians(rot))
        T = lambda u, v: np.array([[1, 0, u], [0, 1, v], [0, 0, 1.]])
        s.stack.append(s.M); s.M = s.M @ T(px + x, py + y) @ np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.]]) @ np.diag([sx, sy, 1]) @ T(-px, -py)
        return s

    def __enter__(s): return s
    def __exit__(s, *_): s.M = s.stack.pop()
    def local(s): I = np.linalg.inv(s.M); return I[0, 0] * s.X + I[0, 1] * s.Y + I[0, 2], I[1, 0] * s.X + I[1, 1] * s.Y + I[1, 2]
    def to(s, x, y): v = s.M @ np.array([x, y, 1]); return v[0], v[1]

    def put(s, m, c, over=False):
        if over: s.a[grow(m) & ~m & (s.a > 0)] = 1                       # a part in front keeps an ink edge against what's behind
        s.a[m] = c; return m

    def ell(s, cx, cy, rx, ry=None, c=2, over=False):
        x, y = s.local(); return s.put(((x - cx) / rx) ** 2 + ((y - cy) / (ry or rx)) ** 2 < 1, c, over)

    def poly(s, pts, c=2, over=False):
        im = Image.new('L', (256, s.h * 8)); q = [s.to(*p) for p in pts]
        ImageDraw.Draw(im).polygon([(8 * (x + 8), 8 * (y - s.top)) for x, y in q], fill=255)
        return s.put(np.asarray(im).reshape(s.h, 8, 32, 8).mean((1, 3)) > 120, c, over)

    def line(s, pts, c=2, over=False, bare=False):
        """One pixel wide, through pixel centres."""
        m = np.zeros((s.h, 32), bool); q = [tuple(int(np.floor(v)) for v in s.to(x + .5, y + .5)) for x, y in pts]
        for (x0, y0), (x1, y1) in zip(q, q[1:] or q):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n) - s.top
                if -8 <= x < 24 and 0 <= y < s.h: m[y, x + 8] = True
        if bare: s.bare |= m
        return s.put(m, c, over)

    def limb(s, pts, r=1.1, c=2, over=True):
        """A thicker, rounded limb."""
        m = np.zeros((s.h, 32), bool); q = [s.to(*p) for p in pts]
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            for t in np.linspace(0, 1, 12): m |= (s.X - x0 - (x1 - x0) * t) ** 2 + (s.Y - y0 - (y1 - y0) * t) ** 2 < r * r
        return s.put(m, c, over)

    def dot(s, *pts, c=1):
        for p in pts: s.line([p], c)

    def x(s, x, y): s.line([(x - 1, y - 1), (x + 1, y + 1)], 1); s.line([(x + 1, y - 1), (x - 1, y + 1)], 1)

    def shine(s, m, n=99, dx=-1, dy=-1):
        """Light on the upper left edge of a part."""
        k = 0
        for y, x in np.argwhere(m):
            u, v = x + dx, y + dy
            if (not (0 <= u < 32 and 0 <= v < s.h) or not m[v, u]) and s.a[y, x] == 2 and (y + 1 < s.h and m[y + 1, x]) and k < n: s.a[y, x] = 3; k += 1

    def done(s):
        """Outlines everything but bare lines, then picks the 16 columns that hold the most. `dx` is how far they sit from the usual ones."""
        m = (s.a > 0) & ~s.bare; keep = np.where(s.bare, s.a, 0); s.a[grow(m) & ~m] = 1; s.a[keep > 0] = keep[keep > 0]
        n = (s.a > 0).sum(0); s.dx = max(range(-7, 8), key=lambda d: (n[8 + d:24 + d].sum(), -abs(d)))
        s.lost = int(n.sum() - n[8 + s.dx:24 + s.dx].sum()); s.a = s.a[:, 8 + s.dx:24 + s.dx]; return s.a


# ---- c, the crawler: a hermit crab in a thimble. Tough: a stack of thimbles and two great claws ----
def crawler(b, p, T=False):
    k = p[-1] == '2'
    rot, dx = dict(move_1=(0, 0), move_2=(5, 0), wind_1=(-12, 0), wind_2=(-24, 1), hit_1=(26, 1), hit_2=(13, 1), tired=(4, 0), stun=(-34, 2), body=(172, 1))[p]
    if p != 'body':
        for i, x in enumerate((2, 6, 10)): b.line([(x, 13), (x, 15 - ((i + k) % 2 if p[0] == 'm' else 0))])
    with b.at(x=dx, y=(-1 if k and p[0] == 'm' else 0) - (6 if p == 'body' else 0), rot=rot, px=3 if rot < 0 else 9 if p != 'body' else 6, py=14 if p != 'body' else 11):
        if T: s = b.poly([(3, 4), (4, -4), (5, -5.6), (8, -5.6), (9, -4), (10, 4)]); b.shine(s, 5, dy=0); b.line([(3, 2), (9, 2)], 3); b.dot((5, -3), (7, -3), (6, -1), (5, 0), (8, 0), (6, 1))
        s = b.poly([(2.4, 5), (3.6, 3.6), (9.2, 3.6), (10.4, 5), (11.4, 12.4), (1.2, 12.4)], 2, True)
        b.shine(s, 7, dy=0); b.line([(1, 12), (10, 12)], 3); b.dot((5, 5), (7, 5), (4, 7), (6, 7), (8, 7), (5, 9), (7, 9), (9, 9))
        if p == 'body': [b.line([(x, 13), (x, 14)]) for x in (3, 6, 9)]; return
    big = 1 if T else 0
    if p in ('move_1', 'move_2', 'tired'):
        y = 12 - k + (p == 'tired') * 2; b.line([(11, 14), (13, y)], 2, True); b.line([(13, y), (13, y - 2 - big)], 3); b.line([(13, y), (15, y - 1), (15, y - 2 - big)], 3)
    if p == 'wind_1': b.line([(10, 14), (13, 12), (13, 7 - big * 4)], 2, True); b.line([(11, 5 - big * 4), (13, 7 - big * 4), (15, 5 - big * 4)], 3)
    if p == 'wind_2':
        y = 4 - big * 6; b.line([(9, 14), (13, 13), (13, y)], 2, True); b.line([(12, 14), (14, 13), (14, y)], 2); b.poly([(10.6, y - 4), (11, y + 1), (13, y + 2.4), (15, y + 2.4), (16, y + 1), (16, y - 4), (14, y), (12.6, y)], 3, True)
        if T: b.line([(6, 13), (3, 10)], 2, True)
    if p == 'hit_1': b.poly([(10, 12), (12, 10.4), (16, 9.6), (14, 12.6), (16, 15.6), (12, 15.6), (10, 14.6)], 3, True)
    if p == 'hit_2': b.poly([(10.6, 12), (15, 12), (16, 13.6), (15, 15.6), (10.6, 15)], 3, True); b.line([(13, 13), (15, 13)], 1)
    if p == 'stun': b.line([(11, 13), (14, 14)]); b.x(12, 10) if False else None; b.dot((15, 15), c=3)
    if T and p in ('move_1', 'move_2', 'hit_1', 'tired'): b.line([(8, 13), (9, 10), (11, 9)], 2, True); b.line([(11, 9), (11, 7)], 3); b.line([(12, 10), (13, 8)], 3) if p[0] != 'h' else None


# ---- f, the fly: a mosquito with a sewing needle for a nose. Tough: four wings and two needles ----
def fly(b, p, T=False):
    rot, dx, dy = dict(move_1=(0, 0, 0), move_2=(0, 0, 0), wind_1=(-30, 0, 1), wind_2=(-52, 0, 2), hit_1=(14, -1, 0), hit_2=(4, 0, 0), tired=(14, 0, 1), stun=(-108, 1, 1), body=(165, 0, 0))[p]
    with b.at(rot=rot, x=dx, y=dy - 3 * T * (p != 'body'), px=8, py=8):
        n = 5 if T else 0
        if p[0] == 'h': W = [[(6, 7), (-3, 5), (-3, 2), (6, 5)], [(6, 7), (-2, 1), (0, -1.4), (8, 5)]] + ([[(6, 6), (0, -4), (2, -6), (8, 4)]] if T else [])
        elif p == 'body': W = [[(6, 7), (0, 6), (0, 3), (7, 6)]]
        elif p != 'move_2' and p != 'tired': W = [[(5, 7), (.4 - n * .1, 1.6 - n), (2.6, 0 - n), (7, 7)], [(7, 7), (6.6, .4 - n), (9.6, .4 - n), (8.6, 7)]] + ([[(5, 8), (-3, 4), (-2, 1), (6, 7)], [(8, 7), (12, -2), (14, 0), (9, 7)]] if T else [])
        else: W = [[(5, 6), (-1.4, 4), (-1, 7.6), (6, 8.6)], [(7, 8), (3.4, 14), (6.4, 15), (9, 9)]] + ([[(6, 5), (-1, -1), (1, -3), (8, 5)]] if T else [])
        for q in W: b.poly(q, 3, True)
        if T:                                                               # a long banded tail that hooks forward under it
            m = b.limb([(7, 10), (3, 11), (1.6, 14), (3, 17)], 2.1); b.shine(m, 4); b.line([(3, 9), (3, 12)], 1); b.line([(0, 13), (3, 13)], 1); b.line([(4, 18), (5, 19)], 3)
        else: b.ell(4.6, 9.6, 4, 2.2, 2, True); b.line([(3, 8), (3, 11)], 1); b.line([(5, 8), (5, 11)], 1)
        b.ell(10, 8, 2.7 + T * .4, 2.6 + T * .4, 2, True); b.dot((11, 7), (10, 7)) if p not in ('stun', 'body') else b.x(10, 8); b.dot((9, 6), c=3)
        b.line([(12, 9), (15, 12)], 3)
        if T: b.line([(10, 11), (13, 16)], 3)
        elif p[0] == 'm': b.line([(8, 11), (7, 13)])


# ---- h, the hopper: a cricket that is mostly hind leg. Tough: a saw-legged locust with a crest ----
def hopper(b, p, T=False):
    if p == 'body':
        with b.at(y=-3 if T else 0):
            b.ell(8, 9, 5 if T else 4.4, 3.4); b.ell(12, 11, 2.7, 2.6, 2, True); b.x(12, 11); b.limb([(6, 7), (2.6, 3), (9, 1.4)], 1.1, 3); b.line([(6, 7), (6, 11)], 1)
        return
    air = p in ('hit_1', 'hit_2')
    d, r = dict(move_1=(0, 0), move_2=(-1, 0), wind_1=(1, 4), wind_2=(2, 8), hit_1=(-3, -26), hit_2=(-3, 16), tired=(1, 0), stun=(0, -26))[p]
    if T and air: d -= 3
    hip = (6.5, 11 + d); knee, foot = dict(move_1=((2.5, 5.5), (1.5, 15.5)), move_2=((3, 4.5), (2, 15.5)), wind_1=((1.8, 6), (2.5, 15.5)), wind_2=((1.4, 4.4), (4, 15.5)), hit_1=((3, 11), (.5, 15.5)), hit_2=((2, 8), (.5, 12)), tired=((1.6, 7), (1.5, 15.5)), stun=((3, 7), (1.5, 15.5)))[p]
    if T: knee = (knee[0], knee[1] - (5 if not air else 2)); foot = (foot[0], foot[1] - (2 if air else 0))
    if not air: b.line([(9, 12), (8, 15)]); b.line([(12, 12), (13, 15)])
    with b.at(y=d, rot=r, px=7, py=11):
        m = b.ell(9, 11 - T, 4.6, 2.7 + T * .8, 2, True); b.shine(m, 5); b.line([(9, 8), (9, 13)], 1); b.line([(6, 9), (6, 13)], 1)
        b.ell(13.2, 9.6 - T, 2.9, 2.8, 2, True)
        b.x(13, 9 - T) if p == 'stun' else b.line([(14, 8 - T), (14, 9 - T)], 1)
        if p == 'wind_2': b.line([(12, 6 - T), (8, 4 - T), (6, 5 - T)], 3, bare=True)
        elif air: b.line([(12, 6 - T), (8, 3 - T)], 3, bare=True); b.line([(13, 6 - T), (10, 1 - T)], 3, bare=True)
        else: b.line([(13, 6 - T), (13, 3 - T), (15, 1 - T)], 3, bare=True)
        if T: b.poly([(9, 6), (10, 1), (11.6, 5), (13.4, 2.4), (14, 6.6)], 3, True)
    b.line([(knee[0] - .5, knee[1]), (foot[0] - .5, foot[1] - .5)], 2, True)
    d_ = np.array(knee) - hip; n_ = np.array([-d_[1], d_[0]]) / np.hypot(*d_); n_ = -n_ if n_[1] > 0 else n_; g = 2.1 + T * .5
    b.poly([tuple(np.array(hip) + n_ * g), tuple(np.array(knee) + n_ * .9), tuple(np.array(knee) - n_ * .9), tuple(np.array(hip) - n_ * g * .8)], 2, True)
    b.line([tuple(np.array(hip) + n_ * (g - .8) - .5), tuple(np.array(knee) - .5)], 3)
    if T:
        for t in (.3, .6, .9): b.dot((hip[0] + (knee[0] - hip[0]) * t + 1, hip[1] + (knee[1] - hip[1]) * t - 2.4), c=3)
    if not air: b.line([(foot[0] - .5, 15), (foot[0] + 1.5, 15)], 2)


# ---- x, the charger: a rhinoceros beetle. Tough: plated, with a burnt match for a horn ----
def charger(b, p, T=False):
    k = p[-1] == '2'
    rot, dx, dy = dict(move_1=(0, 0, 0), move_2=(0, 0, -1), wind_1=(-9, -1, 0), wind_2=(-20, 0, 0), hit_1=(9, 0, 0), hit_2=(6, 0, 1), tired=(4, 0, 1), stun=(-14, 0, 0), body=(180, 0, -6 - 3 * T))[p]
    F = dict(hit_1=[(3, 0), (7, 5), (11, 9)], hit_2=[(3, 4), (7, 8), (11, 12)], wind_2=[(3, 1), (6, 7), (10, 12)], wind_1=[(3, 2), (6, 6), (10, 11)], stun=[(3, 0), (6, 6), (10, 13)]).get(p, [(2, 2 + k), (6, 6 + k), (10, 10 + k)])
    if p != 'body': [b.line([(x, 12), (f, 15)]) for x, f in F]
    H = 3.4 if T else 0
    with b.at(x=dx, y=dy, rot=rot, px=4 if p != 'body' else 7.5, py=13 if p != 'body' else 10):
        s = b.poly([(0, 13), (.2, 9), (2, 6 - H), (5, 4.6 - H), (8.4, 5.4 - H), (10.4, 8 - H), (11, 13)], 2); b.shine(s, 7)
        b.line([(6, 5 - H), (5, 8), (6, 12)], 1); b.line([(0, 11), (10, 11)], 1) if T else None
        if T: b.line([(3, 6 - H), (2, 9)], 1); b.poly([(1, 5), (.4, 1), (3.4, 3)], 3, True); b.poly([(5, 1.6), (6, -2.6), (8, 1.6)], 3, True)
        b.ell(11, 10.6 - T, 2.8, 2.5 + T * .5, 2, True); b.x(11, 10 - T) if p in ('stun', 'body') else b.dot((12, 9 - T), (12, 10 - T))
        hy = -4 if T else 0
        if p == 'stun': b.line([(13, 10), (15, 12)], 3, True)
        elif p[0] == 'h': b.line([(12, 9 - T), (17, 7 - T)], 3, True); b.line([(12, 10 - T), (15, 9 - T)], 3); (b.ell(18, 7 - T, 1.8, 1.6, 1), b.dot((18, 6 - T), c=3)) if T else None
        else: b.line([(12, 9 - T), (14, 7 - T), (15, 3 + hy)], 3, True); b.line([(13, 9 - T), (15, 6 + hy / 2)], 3)
        if T and p[0] != 'h' and p != 'stun': b.ell(14.8, 2.4 + hy, 1.6, 2, 1); b.dot((14, 1 + hy), c=3)
    if p == 'wind_2': b.dot((0, 13), (1, 15), c=3)


# ---- s, the spitter: a teapot that boils over. Tough: a tall coffee pot with two spouts ----
def spitter(b, p, T=False):
    k = p[-1] == '2'
    rot, sw, lift, dy = dict(move_1=(-4, 1, 0, 0), move_2=(4, 1, 0, -1), wind_1=(-7, 1.05, 1, 0), wind_2=(-14, 1.12, 3, 0), hit_1=(20, .96, 0, 0), hit_2=(9, 1, 0, 0), tired=(0, .9, 0, 1), stun=(-26, 1, 2, 0), body=(168, .95, 0, -6 - 4 * T))[p]
    if p != 'body': [b.line([(x, 12), (x, 15 - ((i + k) % 2 if p[0] == 'm' else 0))]) for i, x in enumerate((5, 9))]
    U = 5 if T else 0
    with b.at(rot=rot, y=dy, px=7, py=12):
        b.line([(3, 5 - U), (1, 5 - U), (0, 6 - U), (0, 9), (1, 10), (3, 10)], 2)
        b.poly([(10, 12), (12, 10), (12.8, 6), (14, 4), (16, 4), (15.4, 7), (14.6, 11), (11, 13.4)], 2, True); b.line([(13, 6), (13, 8)], 3)
        if T: b.poly([(9, 6), (11.6, 3), (12, -1), (15, -2), (14, 3), (11, 8)], 2, True)
        m = b.ell(7, 9.4, 4.7 * sw, 4.2 * sw, 2, True) if not T else b.poly([(2.4, 13), (3 - (sw - 1) * 6, 4), (4.4, -1), (9.6, -1), (11 + (sw - 1) * 6, 4), (11.6, 13)], 2, True)
        b.shine(m, 7)
        if T: b.line([(3, 1), (10, 1)], 3)
        with b.at(y=-lift - U - T, rot=-lift * 7, px=4, py=5):
            b.poly([(3, 6), (4, 3.6), (10, 3.6), (11, 6)] if not T else [(3.4, 6.4), (5, 2), (9, 2), (10.6, 6.4)], 3, True); b.line([(6, 2 - 2 * T), (7, 2 - 2 * T)], 2)
        e = 8 - U * .8
        if p in ('stun', 'body'): b.x(7, int(e))
        elif p == 'tired': b.line([(6, e), (7, e)], 1); b.line([(9, e), (10, e)], 1)
        else: b.line([(6, e), (6, e + 1)], 1); b.line([(9, e), (9, e + 1)], 1)
        if p[0] == 'w': b.line([(7, e + 3), (8, e + 3)], 1)
    if p == 'wind_2': b.dot((9, 1 - U * 2), (11, 2 - U * 2), (10, 0 - U * 2), c=3)


# ---- k, the shield bearer: a beetle behind a coat button, armed with a pin. Tough: a bigger button and scissors ----
def bearer(b, p, T=False):
    k = p[-1] == '2'; U = 5 if T else 0
    def shield(x, y, rx, ry, rot=0):
        with b.at(rot=rot, px=x, py=y):
            b.ell(x, y, rx, ry, 3, True); b.ell(x, y, rx - 1.1, ry - 1.5, 2); r = ry * .3
            for q in ((-1, 1) if rx < 3.4 else (-1.4, .6)): b.dot((x - .5, y + q * r - .5))
            if T: b.dot((x - .5, y - .5))
    def arm(x0, y0, x1, y1):
        if not T: return b.line([(x0, y0), (x1, y1)], 3, True)
        n = (0, 4) if abs(x1 - x0) > abs(y1 - y0) else (4, 0); b.line([(x0, y0), (x1, y1)], 3, True); b.line([(x0, y0), (x1 + n[0], y1 + n[1])], 3, True); b.line([(x0, y0), (x1, y1)], 3)
        b.ell(x0 + .5, y0 + .5, 1.9, 1.9, 2, True); b.dot((x0, y0))
    if p == 'body':
        with b.at(y=-3 if T else 0): b.ell(6.4, 9, 4.6, 4.2); b.line([(3, 5), (2, 2)]); b.line([(7, 5), (7, 2)]); shield(12, 8, 2.8, 5 + T, 35); b.x(6, 9)
        return
    x = dict(wind_2=-1, hit_1=1).get(p, 0)
    for i, f in enumerate((3, 7)): b.line([(f + x, 12), (f + x, 15 - ((i + k) % 2 if p[0] == 'm' else 0))])
    with b.at(x=x, rot=dict(wind_1=-6, wind_2=-12, hit_1=14, hit_2=8, stun=-18, tired=6).get(p, 0), px=5, py=14):
        m = b.ell(5, 9.6 - U * .5, 4.4, 4.3 + U * .5); b.shine(m, 6); b.line([(3, 7 - U), (2, 10), (3, 13)], 1)
        b.ell(8, 7 - U, 2.8, 2.7, 2, True); b.line([(7, 4 - U), (5, 2 - U)]); b.line([(9, 4 - U), (9, 2 - U)]); b.x(8, 7 - U) if p == 'stun' else b.line([(9, 6 - U), (9, 7 - U)], 1)
        if T: b.line([(6, 5 - U), (10, 5 - U)], 3)
    if p in ('move_1', 'move_2', 'tired'): shield(12.6, 10 - k * (p[0] == 'm') + (p == 'tired') - U * .4, 3, 5.4 + U * .45)
    if p == 'wind_1': shield(12, 13, 3.8, 2.6); arm(9, 9 - U, 6, (1 if T else 0) - U)
    if p == 'wind_2': shield(12.2, 14, 3.8, 2); b.line([(6, 9 - U), (8, 4 - U)], 2, True); arm(6, 2 - U, 15, (1 if T else 4) - U)
    if p[0] == 'h': shield(8, 14, 4, 2); arm(7, 9 - U * .4, 17 - k, (6 if T else 9) - U * .4)
    if p == 'stun': shield(12.8, 13, 3, 2.6, 0)


# ---- w, the wisp: a cold flame with a hungry face. Tough: crowned, inside a ring ----
def wisp(b, p, T=False):
    k = p[-1] == '2'; U = 4 if T else 0
    def ring(cy, rx, ry): b.put((((b.X - 8) / rx) ** 2 + ((b.Y - cy) / ry) ** 2 < 1) & (((b.X - 8) / (rx - 1.2)) ** 2 + ((b.Y - cy) / (ry - 1.2)) ** 2 >= 1) & ((b.Y > cy) | (b.a == 0)), 3, True)
    if p in ('hit_1', 'hit_2'):
        with b.at(y=-U):
            b.poly([(16, 8.4), (14, 4.6), (9, 3), (0, 1.4 + k), (4, 5.4), (-1, 8), (4, 10.6), (0, 14 - k), (9, 13.4), (14, 12)])
            b.ell(10.4, 8.4, 4.2, 3.6, 3); b.line([(9, 6), (10, 7)], 1); b.line([(13, 6), (12, 7)], 1); b.poly([(9, 9), (14, 9), (13, 12), (10, 12)], 1)
            if T: b.line([(4, 1), (4, 15)], 3, True); b.line([(3, 2), (3, 14)], 3)
        return
    if p == 'body':
        with b.at(y=-U): b.ell(8, 7, 4.8, 4.6); b.poly([(4, 8), (10, 16), (12, 8)], 2); b.ell(8, 7, 3.2, 3, 3); b.x(6, 7); b.x(10, 7)
        return
    w = dict(wind_1=5, wind_2=6, stun=4.8, tired=4).get(p, 4.4); t = -1.6 if k else 1.6
    with b.at(y=-U * .5 if T else 0):
        b.ell(8, 10.4, w, 4.6); b.poly([(8 - w, 10), (6.4 + t * .5, 5.4), (8 + t, (3 if p == 'tired' else 1) - U), (10 + t * .4, 5.4), (8 + w, 10)])
        if p[0] == 'm': b.dot((11 + k, 2 + k), (3 - k, 6), c=2)
        if p[0] == 'w' or T:
            hh = {'wind_2': 0, 'wind_1': 4}.get(p, 5) - U * .7
            for f in (-1, 1): b.poly([(8 + f * w, 11), (8 + f * (w + .9), hh), (8 + f * (w * .36), 6.6)])
        b.ell(8, 10.8, w - 1.5, 3.5, 3)
        if p == 'stun': b.x(6, 10); b.x(10, 10)
        elif p == 'wind_2': b.line([(4, 8), (6, 10)], 1); b.line([(11, 8), (9, 10)], 1); b.dot((5, 10), (10, 10)); b.poly([(5, 11.6), (11, 11.6), (10.4, 14.4), (5.6, 14.4)], 1); b.dot((6, 12), (9, 12), c=3)
        elif p == 'tired': b.line([(5, 10), (6, 10)], 1); b.line([(9, 10), (10, 10)], 1)
        else: b.line([(6, 9), (6, 11)], 1); b.line([(9, 9), (9, 11)], 1)
        if T: ring(12.4, 8, 3)


# ---- d, the diver: a bird whose beak is as long as it is. Tough: a pickaxe-headed one with a crest ----
def diver(b, p, T=False):
    U = 6 if T else 0
    if p == 'body':
        with b.at(y=-U * .5):
            b.ell(7, 8, 4, 3.6); b.poly([(5, 8), (0, 12), (4, 13), (8, 10)], 2, True); b.poly([(6, 6), (4, 1), (9, 2), (9, 6)], 2, True); b.line([(10, 9), (15, 12)], 3, True); b.x(8, 8)
        return
    if p == 'wind_2':                                                      # wrapped up tight, beak tucked away, tail fanned
        with b.at(y=-U * .5):
            b.poly([(6, 3), (3, -1 - T * 2), (7, 1), (8, -2 - T * 2), (9, 1), (13, -1 - T * 2), (10, 3)], 3 if T else 2, True)
            m = b.ell(8, 7.6, 5.2 + T * .8, 5 + T); b.shine(m, 6); b.line([(7, 3), (8, 7), (7, 12)], 1); b.line([(4, 6), (5, 10)], 1); b.line([(11, 6), (10, 10)], 1)
            b.dot((6, 5), (9, 5), c=3); b.dot((7, 13), (8, 13), c=3)
        return
    fold = p in ('hit_1', 'hit_2'); dy = dict(move_2=-1, wind_1=-1, hit_1=1, hit_2=1, tired=0).get(p, 0)
    with b.at(y=dy, rot=-40 if p == 'stun' else 0, px=8, py=8):
        if p in ('move_1', 'stun', 'wind_1'): wing = [(7, 7), (3, 1), (-.5, 1), (.5, 4), (0, 6), (3, 7.6), (6, 9.4)] if p != 'wind_1' else [(7, 7), (5, -1), (1.4, -1), (1.6, 2), (.6, 4), (3, 7), (6, 9.4)]
        elif p == 'move_2': wing = [(7, 5), (3, 5), (-.5, 9), (.6, 10), (0, 12.6), (3.4, 11), (6, 10)]
        elif p == 'tired': wing = [(7, 5), (3, 3.4), (-.5, 5), (1, 7), (0, 9), (4, 9.4), (7, 9)]
        else: wing = [(7, 7), (5.4, 0), (3.4, -2), (3.6, 6), (6, 10)]
        for f in (0, 1): b.poly([((16 - x if f else x), y - U * .6) for x, y in wing], 2, True)
        for f in (0, 1): b.line([((14.5 - x if f else x + .5), y - U * .6) for x, y in (([(6, 7), (2, 3)] if p != 'move_2' else [(6, 6), (2, 8)]) if not fold else [(5, 3), (5, 7)])], 3)
        h = 1 if fold else 0
        m = b.ell(8, 6.4 - U * .5, 2.8 - h * .3, 4 + U * .4 + h, 2, True); b.shine(m, 3)
        b.x(8, 7) if p in ('stun',) else b.dot((6, 7), (9, 7)); b.dot((7, 5 - U // 2), (8, 5 - U // 2), c=3)
        if T: b.poly([(4, 9), (12, 9), (12.6, 10.6), (3.4, 10.6)], 3, True); b.poly([(6, 1 - U), (5, -3 - U), (8, -1 - U), (11, -3 - U), (10, 1 - U)], 3, True)
        b.poly([(6, 9.4), (10, 9.4), (8.6, 15.6), (7.4, 15.6)], 3, True); b.line([(8, 11), (8, 14)], 2)
        if p == 'hit_1': b.line([(4, -3 - U), (4, -1 - U)], 3); b.line([(11, -3 - U), (11, -1 - U)], 3)
    if p == 'tired': b.a[(b.Y > 14)] = 0; b.dot((4, 15), (5, 14), (11, 14), (12, 15), c=3); b.dot((7, 14), (8, 14), c=3)


# ---- e, the lunger: an eel, all jaw. Tough: an angler with its own lamp ----
def lunger(b, p, T=False):
    k = p[-1] == '2'; U = 5 if T else 0
    def head(x, y, rot, gape, s=1.):
        """Upper and lower jaw hinged at (x, y)."""
        with b.at(x=x - 8, y=y - 8, rot=rot, sx=s, sy=s, px=8, py=8):
            with b.at(rot=gape * .5, px=6, py=8): b.poly([(4, 7.6), (14.4, 7.6), (13, 10), (5, 10.8)], 2, True); [b.line([(q, 6), (q, 6)], 3) for q in (9, 11, 13)] if gape > 20 else None
            with b.at(rot=-gape * .5, px=6, py=8):
                m = b.poly([(4, 9), (4, 5.4), (7, 4), (11, 5.6), (15, 7.8), (14.6, 8.6)], 2, True); b.shine(m, 5); [b.line([(q, 9), (q, 9)], 3) for q in (8, 10, 12)] if gape > 20 else None
                b.x(8, 6) if p in ('stun', 'body') else (b.ell(8.4, 6.2, 1.6, 1.4, 3), b.dot((9, 6)))
                if T: b.line([(7, 3), (8, 0), (12, 0)], 2, True); b.ell(13, 1.4, 1.7, 1.7, 3, True)
    if p in ('hide_1', 'hide_2'):                                          # only eyes and bubbles over the water
        y = 14 - k; b.poly([(3, 16), (3.6, y + 1), (5.4, y - 1), (7, y + .6), (9, y + .6), (10.6, y - 1), (12.4, y + 1), (13, 16)]); b.dot((5, y), (10, y))
        b.dot((13, 11 - 3 * k), (2, 9 + 2 * k), c=3); b.dot((14, 6 + k), c=3) if k else b.dot((3, 5), c=3); 
        if T: b.line([(8, y), (8, y - 4), (11, y - 5)]); b.ell(12.4, y - 4, 1.7, 1.7, 3, True)
        return
    def body(path, r0, r1):
        q = smooth(path, 8); m = np.zeros(b.a.shape, bool)
        for i, (x, y) in enumerate(q): m |= (b.X - x) ** 2 + (b.Y - y) ** 2 < (r0 + (r1 - r0) * i / len(q)) ** 2
        b.put(m, 2); b.shine(m, 8); 
        for i in range(5, len(q) - 6, 6): b.dot((q[i][0] - .2, q[i][1] + .4))
    s = 1.12 if T else .92
    if p in ('move_1', 'move_2'): body([(-1, 11 + 2 * k), (2, 14 - 3 * k), (5, 11 + 2 * k), (8, 12)], 1, 2.2); head(10, 11.4 - T, 0, 8 + 14 * k, s * .82)
    elif p == 'wind_1': body([(3, 16), (4, 13 - U * .5), (6, 9.6 - U)], 2.6, 2.6); head(8, 8.6 - U, -20, 14, s)
    elif p == 'wind_2': body([(6, 16), (3, 13 - U * .5), (5, 8.4 - U)], 2.8, 2.8); head(7.6, 7.4 - U, -34, 66, s)
    elif p == 'hit_1': body([(0, 13), (3, 10), (6, 8)], 1.2, 2.6); head(8.4, 8, 6, 72, s)
    elif p == 'hit_2': body([(0, 10), (3, 8), (6, 9)], 1.2, 2.6); head(8.6, 9.6, 16, 4, s)
    elif p == 'tired': body([(1, 11), (3, 14), (7, 13.4)], 1.3, 2.4); head(8.8, 13, 0, 24, s)
    elif p == 'stun': body([(5, 16), (3, 13), (5, 10)], 2.4, 2.4); head(7, 9, -58, 30, s)
    else: body([(3, 4), (2, 9), (5, 12)], 1.4, 2.4); head(8, 11.4, 180, 20, s)


# ---- p, the dropper: a spider on a thread. Tough: twice the legs' reach and a skull on its back ----
def dropper(b, p, T=False):
    k = p[-1] == '2'; r = 1.1 if T else 0
    if p == 'body':
        with b.at(y=-T * 3):
            b.ell(8, 9, 4 + r, 3.6 + r)
            for x, a in ((4, 1), (6, 3), (10, 3), (12, 1)): b.line([(8 + (x - 8) * .4, 7), (x, 4), (x + (1 if x < 8 else -1), a)], 3, bare=True)
            b.x(8, 9)
        return
    hang = p in ('hang_1', 'hang_2', 'wind_1', 'wind_2')
    y = dict(hang_1=7, hang_2=8, wind_1=8, wind_2=5, hit_1=8, hit_2=10, tired=12, stun=12).get(p, 10 - k) - (T * 2 if not hang else 0)
    if hang: b.line([(7, b.top), (7, int(y) - 3)], 3, bare=True)
    J = dict(hang_1=[(3, -3, 2, 1), (4, -1, 3, 4)], hang_2=[(3, -2, 2, 2), (4, 0, 3, 5)], wind_1=[(4, -4, 5, -6), (5, -1, 5, 3)], wind_2=[(5, 1, 4, 5), (4, 3, 2, 6)],
             hit_1=[(5, -3, 7, -6), (6, -1, 8, -3), (5, 2, 7, 6)], hit_2=[(5, -4, 7, 5), (4, -2, 4, 5)], tired=[(5, 0, 7, 3), (5, 2, 7, 3)], stun=[(4, 1, 7, 0), (4, 2, 6, 3)]).get(p, [(5, -4, 7 - k, 5 + k), (4, -3, 3 + 2 * k, 5 + k)])
    if T: J = [(a * 1.12, c * 1.35, d * 1.1, e * (1.35 if e < 0 else 1.2)) for a, c, d, e in J]
    lim = lambda v: min(v, 15)
    for f in (-1, 1):
        for i, (a, c, d, e) in enumerate(J):
            if i and f > 0 and p[0] == 'm': d = d - 2 * k + 1
            b.line([(7.5 + f * 2, y), (7.5 + f * a, y + c), (7.5 + f * d, lim(y + e) if hang or p[0] == 'h' and p != 'hit_2' else 15)], 3, bare=True)
            if T: b.line([(7.5 + f * 2, y + 1), (7.5 + f * a, y + c + 1)], 3, bare=True)
    ry = dict(wind_2=3.9, hit_1=3.4, tired=2.8).get(p, 3.2)
    m = b.ell(8, y, 3.5 + r - (p == 'wind_2') * .5, ry + r, 2, True); b.shine(m, 5)
    if T: b.poly([(5.4, y - 3), (10.6, y - 3), (10, y), (6, y)], 3); b.line([(6, y - 2), (6, y - 1)], 1); b.line([(9, y - 2), (9, y - 1)], 1); b.poly([(6, y - .4), (10, y - .4), (9.6, y + 2), (6.4, y + 2)], 3); b.dot((6.6, y + 1), (8.6, y + 1))
    elif p == 'stun': b.x(8, int(y))
    else: b.dot((6, y), (9, y), c=1); b.dot((7, y - 2), (8, y - 2), c=3); b.line([(7, y + 2), (8, y + 2)], 1)
    if p == 'stun' and T: b.x(8, int(y) + 1)


# ---- a, the acolyte: a monk under a candle snuffer. Tough: hooded twice, with a long hook ----
def acolyte(b, p, T=False):
    k = p[-1] == '2'; U = 5 if T else 0
    if p in ('roll_1', 'roll_2', 'body'):
        with b.at(rot=dict(roll_1=100, roll_2=215, body=150)[p], y=2 if p[0] == 'r' else 0, px=8, py=8):
            b.ell(8, 9, 5.2 + T * .6, 5 + T * .6); b.poly([(3, 7), (3.6, 4), (6, 2), (10, 2), (12.4, 4), (13, 7)], 2, True); b.line([(4, 7), (12, 7)], 3); b.line([(5, 11), (8, 13), (11, 11)], 1); b.line([(9, 1), (12, 0)], 3)
        return
    rot, dx, sy = dict(move_1=(4, 0, 1), move_2=(4, 0, .96), wind_1=(-8, -1, .9), wind_2=(-16, 0, .84), hit_1=(24, 1, .92), hit_2=(16, 1, .92), tired=(12, 0, .84), stun=(-20, 0, .92))[p]
    top = 4 - U
    def staff(x0, y0, x1, y1, bx, by): b.line([(x0, y0), (x1, y1)], 3, True); b.line([(x1, y1), (bx, by)], 3)
    if p == 'wind_2': staff(3, 11 - U, 2, -5 - U, 6, -7 - U)
    with b.at(rot=rot, x=dx, sy=sy, px=7, py=15):
        s = k * 2 if p[0] == 'm' else 1
        b.poly([(4.6, top), (9.4, top), (11 + s * .4, 15.9), (8, 14.6 + (s == 0)), (5, 15.9), (2.4 - s * .4, 15.9)], 2); b.line([(4, 13), (5, top + 4)], 3); b.line([(8, 9 - U * .4), (8, 14)], 1)
        b.poly([(4, top + 2), (11, top + 2), (11, top - 2), (4, top - 2)], 1); b.dot((7, top), (9, top), c=3)
        c = b.poly([(1.8, top - 1), (3, top - 4), (4.6, top - 6), (9.4, top - 6), (11, top - 4), (12.4, top - 1)], 2, True); b.shine(c, 5); b.line([(2, top - 2), (11, top - 2)], 3)
        b.line([(6, top - 7), (7, top - 8), (8, top - 7)], 3)
        if T: b.poly([(1, top + 6), (3.6, top + 2), (11, top + 2), (13.6, top + 6)], 3, True); b.line([(7, top + 3), (7, top + 5)], 1); b.poly([(3, top - 5), (1, top - 10), (5, top - 7)], 3, True); b.poly([(9, top - 7), (13, top - 10), (11, top - 5)], 3, True)
    if p in ('move_1', 'move_2', 'tired', 'stun'): b.line([(8, 7 - U), (11, 8 - U)], 2, True); staff(12, 15 if p != 'stun' else 13, 12, -1 - U + (p == 'tired') * 3, 14, -2 - U + (p == 'tired') * 3); b.dot((15, -1 - U + (p == 'tired') * 3), c=3)
    if p == 'wind_1': staff(9, 12 - U, 12, -3 - U, 14, -4 - U); b.dot((15, -3 - U), c=3)
    if p == 'hit_1': b.line([(9, 9 - U), (11, 11 - U)], 2, True); staff(9, 9 - U, 15, 12 - U * .4, 15, 15 - U * .4); b.line([(9, 10 - U), (14, 13 - U * .4)], 3)
    if p == 'hit_2': staff(9, 11 - U, 15, 14, 13, 15)


# ---- q, the gunner: a squat cone-hat with a musket. Tough: two barrels and a powder keg on its back ----
def gunner(b, p, T=False):
    k = p[-1] == '2'; U = 4 if T else 0
    if p == 'body':
        with b.at(rot=160, px=8, py=8, y=-1): b.ell(7, 9, 4.6, 4.4); b.poly([(1, 7), (13, 7), (10, 3), (4, 3)], 3, True); b.x(8, 9); b.line([(9, 13), (15, 6)], 3, True)
        return
    x, rot, sq = dict(move_1=(0, 0, 1), move_2=(0, 0, .95), wind_1=(-1, -3, .92), wind_2=(-1, 4, .8), hit_1=(-2, -14, .84), hit_2=(-1, -5, .84), tired=(0, 4, .86), stun=(0, -20, .95))[p]
    for i, f in enumerate((4, 8)): b.line([(f + x, 12), (f + x + (1 if p[0] in 'wh' and i else 0), 15 - ((i + k) % 2 if p[0] == 'm' else 0))])
    if T: b.poly([(-.4, 3), (3, 3), (3, 11), (-.4, 11)], 3, True); b.line([(0, 5), (2, 5)], 1); b.line([(0, 9), (2, 9)], 1)
    with b.at(x=x, rot=rot, sy=sq, px=6, py=14):
        m = b.poly([(3, 4 - U), (9, 4 - U), (10.6, 13.6), (1.6, 13.6)], 2, T); b.shine(m, 5); b.line([(2, 10), (9, 10)], 1); b.dot((8, 10), c=3)
        b.poly([(4, 4 - U), (10, 4 - U), (10, 1 - U), (4, 1 - U)], 1); b.dot((7, 2 - U), (9, 2 - U), c=3)
        b.poly([(0, 1.4 - U), (13, 1.4 - U), (13, .2 - U), (9.6, -1 - U), (8.6, -4 - U), (4.6, -4 - U), (3.6, -1 - U), (0, .2 - U)], 3, True); b.line([(4, -1 - U), (8, -1 - U)], 2)
    y = 6 - U * .5
    def gun(x0, y0, x1, y1):
        b.line([(x0, y0), (x1, y1)], 3, True)
        if T: b.line([(x0, y0 + 2), (x1, y1 + 2)], 3, True) if abs(x1 - x0) > abs(y1 - y0) else b.line([(x0 + 2, y0), (x1 + 2, y1)], 3, True)
        else: b.line([(x0, y0 + 1), (x0 + (x1 - x0) * .4, y0 + 1 + (y1 - y0) * .4)], 2)
    if p[0] == 'm': gun(5, 9, 12, 2 - U * .5); b.dot((8, 8), c=2)
    if p == 'wind_1': gun(5, y + 3, 15, y + 1)
    if p == 'wind_2': gun(5, y + 2, 15, y + 2); b.dot((14, y), c=3)
    if p == 'hit_1': gun(2, y + 3, 11, y); b.dot((13, y - 1), (14, y + 1), (13, y - 3), c=3)
    if p == 'hit_2': gun(4, y + 3, 14, y + 1)
    if p == 'tired': gun(12, 14, 12, 4 - U * .5); b.line([(8, 8), (11, 6)], 2, True); b.line([(14, 0 - U * .5), (14, 3 - U * .5)], 2) if not T else None
    if p == 'stun': b.line([(9, 15), (15, 15)], 3, True)


# ---- R, the ringer: a hunched giant wearing a bell, with a mallet. Only ever tough ----
def ringer(b, p, T=True):
    k = p[-1] == '2'
    if p == 'body':
        b.ell(7, 7, 5.4, 5.4); 
        with b.at(rot=200, px=9, py=8): b.poly([(6, 0), (11, 0), (13, 6), (14.6, 8), (3, 8), (4.6, 6)], 3, True); b.line([(4, 7), (13, 7)], 1)
        return
    x, rot, dy = dict(move_1=(0, 0, 0), move_2=(0, 3, -1), wind_1=(-1, -7, 0), wind_2=(-1, -14, 0), hit_1=(0, 20, 1), hit_2=(0, 14, 1), tired=(0, 10, 1), stun=(0, -16, 1))[p]
    b.line([(4, 12), (3, 15), (5, 15)], 2); b.line([(5, 12), (4, 15)], 2); b.line([(9, 12), (10 - k * (p[0] == 'm'), 15), (12, 15)], 2); b.line([(8, 12), (9, 15)], 2)
    def mallet(x0, y0, x1, y1, flat):
        b.line([(x0, y0), (x1, y1)], 2, True)
        b.poly([(x1 - 3, y1 - 2), (x1 + 4, y1 - 2), (x1 + 4, y1 + 3), (x1 - 3, y1 + 3)] if flat else [(x1 - 2, y1 - 3), (x1 + 3, y1 - 3), (x1 + 3, y1 + 4), (x1 - 2, y1 + 4)], 3, True)
        b.line([(x1 - 1, y1 + 1), (x1 + 2, y1 + 1)] if flat else [(x1, y1 - 1), (x1, y1 + 2)], 2)
    if p == 'wind_2': mallet(9, 2, 4, -12, True)
    with b.at(x=x, y=dy, rot=rot, px=7, py=13):
        m = b.poly([(1, 13.4), (.6, 6), (3, 0), (8, -1), (12, 3), (12.4, 9), (11, 13.4)], 2, p == 'wind_2'); b.shine(m, 7); b.line([(2, 10), (10, 10)], 1); b.dot((6, 11), c=3)
        with b.at(rot=8, px=9, py=0):
            b.poly([(6.4, -8.4), (10, -8.4), (11.6, -6.4), (12, -2), (14, .6), (14, 1.8), (3, 1.8), (3, .6), (5, -2), (5.2, -6.4)], 3, True); b.line([(4, 0), (13, 0)], 1); b.line([(6, -3), (11, -3)], 2); b.line([(8, -10), (9, -10)], 3)
        b.dot((9, 3), (11, 3), c=3) if p != 'stun' else None; b.line([(8, 2), (12, 2)], 1)
    if p[0] == 'm': b.limb([(7, 5), (10, 8)], 1.3); mallet(10, 8, 12, 11, False)
    if p == 'wind_1': b.limb([(6, 4), (11, 3)], 1.3); mallet(11, 4, 12, -6, True)
    if p == 'wind_2': b.limb([(5, 5), (8, 1), (7, -3)], 1.3)
    if p == 'hit_1': b.limb([(6, 6), (11, 9)], 1.4); mallet(10, 7, 12, 13, True); b.line([(8, 5), (14, 5)], 3) if False else None
    if p in ('hit_2', 'tired'): b.limb([(6, 6), (11, 10)], 1.4); mallet(11, 8, 12, 13, True)
    if p == 'stun': mallet(5, 13, 12, 13, False)


# letter: (function, rows of 16 for the plain one and the tough one, poses only it has)
CAST = dict(c=(crawler, 1, 2, []), f=(fly, 1, 2, []), h=(hopper, 1, 2, []), x=(charger, 1, 2, []), s=(spitter, 1, 2, []), k=(bearer, 1, 2, []), w=(wisp, 1, 2, []),
            d=(diver, 1, 2, []), e=(lunger, 1, 2, ['hide_1', 'hide_2']), p=(dropper, 1, 2, ['hang_1', 'hang_2']), a=(acolyte, 2, 2, ['roll_1', 'roll_2']), q=(gunner, 2, 2, []), R=(ringer, 0, 2, []))
KINDS = [k for k in 'cfhxskwdepaq'] + [k.upper() for k in 'cfhxskwdepaq'] + ['R']


def poses(kind): return POSES + CAST[kind.lower() if kind != 'R' else 'R'][3] + ['burst_1', 'burst_2']


def raw(kind, p):
    f, lo, hi, _ = CAST['R' if kind == 'R' else kind.lower()]; b = Bug(16 * (hi if kind.isupper() else lo)); f(b, p, kind.isupper()); return b
def burst(kind, late):
    """The creature's own pieces thrown out from a white flash: cut from its standing pose, so it's always recognisable."""
    q = raw(kind, 'move_1'); a = q.done(); a = np.where(a == 1, 0, a); h = q.h; ys, xs = np.nonzero(a); cy = min(ys.mean(), h - 7.5)
    o = Bug(h); far = 5 if late else 3
    for gy in range(int(cy) % 4, h, 4):
        for gx in range(0, 16, 4):
            c = np.zeros((4, 4), np.uint8); g = a[gy:gy + 4, gx:gx + 4]; c[:g.shape[0]] = g
            dx, dy = gx + 2 - 8, gy + 2 - cy; d = np.hypot(dx, dy) or 1
            if (c > 0).sum() < 4 or d < 3: continue
            nx, ny = int(round(gx + dx / d * far)), int(round(gy + dy / d * far - late))
            c[0, 0] = c[3, 3] = 0
            if late: c[0, 3] = c[3, 0] = 0; c[3 if (gx + gy) // 4 % 2 else 0] = 0
            for j in range(4):
                for i in range(4):
                    if c[j, i] and 0 <= ny + j < h and 0 <= nx + i < 16: o.a[ny + j, 8 + nx + i] = c[j, i]
    x, y = np.abs(o.X - 8), np.abs(o.Y - o.top - round(cy))
    if not late: o.a[(x + y < 5) | (x < 1) & (y < 7) | (y < 1) & (x < 7)] = 3
    else: o.a[(np.abs(x - y) < .6) & (x > 2) & (x < 4.6)] = 3
    o.done(); return o


def frame(kind, p):
    """A finished picture, 16 across: `a`, how far it sits from the usual columns `dx`, and its height `h`."""
    if p.startswith('burst'): return burst(kind, p == 'burst_2')
    b = raw(kind, p); b.done(); return b


BONE = [(2, 1, 3), (19, 19, 25), (31, 31, 31)]
if __name__ == '__main__':
    import sys, importlib
    S = 6; AR = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']
    LIVES = dict(c=1, f=0, h=1, x=1, s=3, k=2, w=4, d=2, e=3, p=4, a=5, q=5, R=2)
    sel = sys.argv[1]; hs = [frame(k, 'move_1').h + 4 for k in sel]
    out = Image.new('RGB', (13 * 18, sum(hs))); Y = 0
    for k, h in zip(sel, hs):
        m = importlib.import_module(AR[LIVES[k if k == 'R' else k.lower()]]).area()
        for j, f in enumerate(poses(k)):
            c = Image.new('RGB', (18, h), to8(m['lit' if j % 2 else 'dark'][0][0])); q = frame(k, f); a = q.a
            if q.lost or abs(q.dx) > 5: print(k, f, 'dx', q.dx, 'lost', q.lost)
            for y, x in np.argwhere(a): c.putpixel((int(x) + 1, int(y) + 3), to8(BONE[a[y, x] - 1]))
            out.paste(c, (j * 18, Y))
        Y += h
    out.resize((out.width * S, out.height * S), 0).save(f'{gettempdir()}/bugs.png'); print(out.size)
