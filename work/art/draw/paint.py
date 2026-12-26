"""Full-screen pictures. A picture is painted as a material and a brightness for every pixel, dithered inside that material's own four colours, then each 8x8 tile
takes whichever of the eight palettes shows it best. Colour order in every palette is the UI's: 0 dark shade, 1 black, 2 body, 3 light."""
from ui import *
from emblems import E as EMBLEMS
B8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]])
class Paint:
    """`v` runs 0 black, 1 dark shade, 2 body, 3 light. `m` is the palette whose colours a pixel wants."""
    def __init__(s, pals, w=160, h=144, m=0): s.w, s.h, s.pals = w, h, pals; s.v = np.zeros((h, w)); s.m = np.full((h, w), m); s.Y, s.X = np.mgrid[0:h, 0:w] + .5; s.hard = np.zeros((h, w), bool); s.bay = np.tile((_4 + .5) / 16, (h // 4, w // 4)); s.force = {}
    def poly(s, pts): im = Image.new('L', (s.w * 4, s.h * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255); return np.asarray(im).reshape(s.h, 4, s.w, 4).mean((1, 3)) > 127
    def ell(s, cx, cy, rx, ry=None): return ((s.X - cx) / rx) ** 2 + ((s.Y - cy) / (ry or rx)) ** 2 < 1
    def rect(s, x, y, w, h): return (s.X > x) & (s.X < x + w) & (s.Y > y) & (s.Y < y + h)
    def soft(s, mask, v, m): v = np.broadcast_to(v, s.v.shape); s.v[mask] = np.clip(v[mask], 0, 3); s.m[mask] = m; s.hard[mask] = 0; return s
    def flat(s, mask, c, m):
        """Clean colour c of the palette, never dithered."""
        s.v[mask] = {1: 0, 0: 1, 2: 2, 3: 3}[c]; s.m[mask] = m; s.hard[mask] = 1; return s
    def stamp(s, a, x, y, m, skip=0, out=0):
        """A drawing in colour numbers. `skip` is see-through; `out` pixels of black go round it."""
        h, w = a.shape; k = np.zeros(s.v.shape, bool); q = np.zeros(s.v.shape, int)
        for j in range(h):
            for i in range(w):
                if a[j, i] != skip and 0 <= y + j < s.h and 0 <= x + i < s.w: k[y + j, x + i] = 1; q[y + j, x + i] = a[j, i]
        g = k.copy()
        for _ in range(out): g |= np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1)
        s.flat(g & ~k, 1, m)
        for c in range(4): s.flat(k & (q == c), c, m)
        return s
    def target(s):
        lo = np.floor(s.v).astype(int); up = (s.v - lo > s.bay) & ~s.hard; k = np.clip(lo + up, 0, 3); order = np.array([1, 0, 2, 3]); pal = np.array(s.pals, float); return pal[s.m, order[k]]
    def page(s, only=range(8)):
        """The picture as a Page: each tile in its best palette."""
        T = s.target(); pg = Page(s.h // 8, s.w // 8); pg.pals = s.pals; P = np.array(s.pals, float); lum = np.array([.9, 1.2, .7]); s.err = np.zeros((s.h // 8, s.w // 8))
        for y in range(s.h // 8):
            for x in range(s.w // 8):
                t = T[y * 8:y * 8 + 8, x * 8:x * 8 + 8]; d = (((t[:, :, None, None] - P[None, None]) * lum) ** 2).sum(-1); near = d.min(-1).sum((0, 1)); want = np.bincount(s.m[y * 8:y * 8 + 8, x * 8:x * 8 + 8].ravel(), minlength=8)
                k = s.force.get((x, y)); k = min(only, key=lambda i: (near[i], -want[i])) if k is None else k; a = d[:, :, k].argmin(-1).astype(np.uint8)
                a[t.sum(-1) <= P[k][1].sum()] = 1; pg.tiles(x, y, a, k); s.err[y, x] = near[k]
        return pg
_4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
from PIL import ImageDraw
def tiles_of(pg):
    """How many tiles of its own it needs, flips found."""
    seen = set(); base_ = {small(c).tobytes() for c in CHARS} | {np.ones((8, 8), np.uint8).tobytes()}
    for y in range(pg.h):
        for x in range(pg.w):
            t = pg.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            if t.tobytes() not in base_: seen.add(min(v.tobytes() for v in (t, t[:, ::-1], t[::-1], t[::-1, ::-1])))
    return len(seen)
def hero_art(anim, t, size=2, blade=0, crop=(48, 56)):
    """The hero as he looks in the game, in one array of palette numbers and one of colours. The point between his feet is at (48, 48)."""
    from gb import Hero
    H = Hero(); c = np.zeros((72, 96), np.uint8); p = c.copy()
    for x, y, px, pal, fl in reversed(H.sprites(anim, t, 48, 56, False, size)):
        q = px[:, ::-1] if fl else px
        for j, i in np.argwhere(q): c[y + j, x + i] = q[j, i]; p[y + j, x + i] = pal
    return c, p, H.pal
