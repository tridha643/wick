"""A larger painter for bosses. Every picture is drawn round its joint at (0, 0): x ahead, y down. 1 ink, 2 body, 3 light."""
from bugs import grow
from kit import np, Image, ImageDraw, to8, smooth, BAYER
R = 72
class Big:
    def __init__(s): s.a = np.zeros((2 * R, 2 * R), np.uint8); s.bare = np.zeros((2 * R, 2 * R), bool); s.Y, s.X = np.mgrid[-R:R, -R:R] + .5; s.M = np.eye(3); s.stack = []; s.bay = np.tile(BAYER, (R // 2, R // 2))
    def at(s, x=0, y=0, rot=0, sx=1, sy=1, px=0, py=0):
        c, d = np.cos(np.radians(rot)), np.sin(np.radians(rot)); T = lambda u, v: np.array([[1, 0, u], [0, 1, v], [0, 0, 1.]])
        s.stack.append(s.M); s.M = s.M @ T(px + x, py + y) @ np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.]]) @ np.diag([sx, sy, 1]) @ T(-px, -py); return s
    def __enter__(s): return s
    def __exit__(s, *_): s.M = s.stack.pop()
    def local(s): I = np.linalg.inv(s.M); return I[0, 0] * s.X + I[0, 1] * s.Y + I[0, 2], I[1, 0] * s.X + I[1, 1] * s.Y + I[1, 2]
    def to(s, x, y): v = s.M @ np.array([x, y, 1]); return v[0], v[1]
    def put(s, m, c=2, over=True):
        if over: s.a[grow(m) & ~m & (s.a > 0)] = 1
        s.a[m] = c; return m
    def ell(s, cx, cy, rx, ry=None, c=2, over=True): x, y = s.local(); return s.put(((x - cx) / rx) ** 2 + ((y - cy) / (ry or rx)) ** 2 < 1, c, over)
    def mask(s, pts):
        im = Image.new('L', (R * 16, R * 16)); ImageDraw.Draw(im).polygon([(8 * (x + R), 8 * (y + R)) for x, y in (s.to(*p) for p in pts)], fill=255); return np.asarray(im).reshape(2 * R, 8, 2 * R, 8).mean((1, 3)) > 120
    def poly(s, pts, c=2, over=True, curve=False): return s.put(s.mask(smooth(list(pts) + [pts[0]], 8) if curve else pts), c, over)
    def limb(s, pts, r0, r1=None, c=2, over=True, curve=True):
        r1 = r0 if r1 is None else r1; q = smooth(pts, 14) if curve and len(pts) > 2 else [tuple(np.array(pts[i]) + (np.array(pts[i + 1]) - pts[i]) * t) for i in range(len(pts) - 1) for t in np.linspace(0, 1, 30)]; m = np.zeros_like(s.bare)
        for i, p in enumerate(q): x, y = s.to(*p); r = r0 + (r1 - r0) * i / (len(q) - 1); m |= (s.X - x) ** 2 + (s.Y - y) ** 2 < r * r
        return s.put(m, c, over)
    def line(s, pts, c=1, bare=False, on=None):
        m = np.zeros_like(s.bare); q = [s.to(*p) for p in pts]
        for (x0, y0), (x1, y1) in zip(q, q[1:] or q):
            n = int(max(abs(x1 - x0), abs(y1 - y0), 1) * 1.5)
            for i in range(n + 1):
                x, y = int(np.floor(x0 + (x1 - x0) * i / n)) + R, int(np.floor(y0 + (y1 - y0) * i / n)) + R
                if 0 <= x < 2 * R and 0 <= y < 2 * R: m[y, x] = True
        if on is not None: m &= on
        if bare: s.bare |= m
        s.a[m] = c; return m
    def dot(s, *p, c=1): [s.line([q], c) for q in p]
    def shade(s, m, light=2, dark=2, dith=2, dx=-1, dy=-1):
        """Light from the upper left: a lit edge, a dithered fall-off inside it, and ink creeping up from the lower right."""
        def far(ux, uy, n):
            """How many steps from the edge in that direction, up to n."""
            d = np.full(m.shape, n + 1); q = m.copy()
            for k in range(1, n + 1):
                q = q & np.roll(np.roll(m, -uy * k, 0), -ux * k, 1); d[(d == n + 1) & ~q] = k
            return d
        b = s.a == 2; l = far(dx, dy, light + dith); k = far(-dx, -dy, dark + dith)
        s.a[m & b & (k <= dark)] = 1; s.a[m & b & (k > dark) & (k <= dark + dith) & (s.bay < .5)] = 1
        s.a[m & b & (l <= light)] = 3; s.a[m & b & (l > light) & (l <= light + dith) & (s.bay < .5)] = 3; return m
    def done(s, outline=True):
        if outline: m = (s.a > 0) & ~s.bare; g = grow(m) & ~m & (s.a == 0); s.a[g] = 1
        ys, xs = np.nonzero(s.a); assert ys.min() > 0 and xs.min() > 0 and ys.max() < 2 * R - 1 and xs.max() < 2 * R - 1
        return s.a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), int(xs.min()) - R, int(ys.min()) - R
