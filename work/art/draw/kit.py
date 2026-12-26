"""Drawing kit for Wick's scenery: 4-shade pictures, tile packing, room mockups."""
import numpy as np
from PIL import Image, ImageDraw

BACK, PROP, ROCK, SLICK, DANGER, LAMP, GLOW, HUD = range(8)
_b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
BAYER = (_b + .5) / 16


def smooth(pts, n=12):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = (np.array(q, float) for q in p[i - 1:i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out] + [tuple(pts[-1])]


class Pic:
    def __init__(s, w, h, pal, fill=0):
        s.w, s.h, s.pal = w, h, pal
        s.a = np.full((h, w), fill, np.uint8)
        s.Y, s.X = np.mgrid[0:h, 0:w] + .5
        s.bay = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]

    def poly(s, pts):
        im = Image.new('L', (s.w * 4, s.h * 4))
        ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255)
        return np.asarray(im).reshape(s.h, 4, s.w, 4).mean((1, 3)) > 127

    def rect(s, x, y, w, h): return (s.X > x) & (s.X < x + w) & (s.Y > y) & (s.Y < y + h)
    def ell(s, cx, cy, rx, ry=None): return ((s.X - cx) / rx) ** 2 + ((s.Y - cy) / (ry or rx)) ** 2 < 1
    def ring(s, cx, cy, r, t): return s.ell(cx, cy, r) & ~s.ell(cx, cy, r - t)

    def stroke(s, pts, r0, r1=None, curve=True):
        r1 = r0 if r1 is None else r1
        q = smooth(pts) if curve and len(pts) > 2 else [tuple(np.array(pts[0]) + (np.array(pts[-1]) - pts[0]) * t) for t in np.linspace(0, 1, 60)] if len(pts) == 2 else pts
        m = np.zeros((s.h, s.w), bool)
        for i, (x, y) in enumerate(q):
            r = r0 + (r1 - r0) * i / max(1, len(q) - 1)
            m |= (s.X - x) ** 2 + (s.Y - y) ** 2 < r * r
        return m

    def put(s, m, c): s.a[m] = c; return s
    def dith(s, m, c, level): s.a[m & (s.bay < level)] = c; return s

    def edge(s, m, dx, dy):
        """Pixels of m whose neighbour at (dx, dy) is outside m."""
        n = np.zeros_like(m)
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            v, u = y + dy, x + dx
            n[y, x] = not (0 <= v < s.h and 0 <= u < s.w and m[v, u])
        return n

    def mirror(s): s.a[:, s.w // 2:] = s.a[:, :s.w // 2][:, ::-1]; return s
    def flipv(s): s.a[s.h // 2:] = s.a[:s.h // 2][::-1]; return s

    def text(s, x, y, rows):
        for j, r in enumerate(rows.split()):
            for i, c in enumerate(r):
                if c not in ' _' and 0 <= y + j < s.h and 0 <= x + i < s.w: s.a[y + j, x + i] = 0 if c == '.' else int(c)
        return s


def pic(pal, rows):
    r = rows.split()
    return Pic(len(r[0]), len(r), pal).text(0, 0, rows)


class Sheet:
    """Unique tiles, matching a tile to any flip of an earlier one in the same palette."""
    def __init__(s): s.tiles, s.seen = [], {}

    def add(s, t, pal):
        for f, v in ((0, t), (1, t[:, ::-1]), (2, t[::-1]), (3, t[::-1, ::-1])):
            k = (pal, v.tobytes())
            if k in s.seen: return s.seen[k], f
        s.seen[(pal, t.tobytes())] = len(s.tiles)
        s.tiles.append((t, pal))
        return len(s.tiles) - 1, 0


START = {'ledge': 116, 'spikes': 120, 'wax': 124, 'rock': 128}  # hard pieces all follow rock
LIMIT = {0: 116, 116: 120, 120: 124, 124: 128, 128: 160}


def count(area):
    """Unique tiles in each number range, and what each piece added."""
    out, by = {}, {}
    for first, names in ((0, area['soft']), (116, ['ledge']), (120, ['spikes']), (124, ['wax']), (128, area['hard'])):
        sh = Sheet()
        if not first: sh.add(np.zeros((8, 8), np.uint8), BACK)
        for n in names:
            p, before = area['pics'][n], len(sh.tiles)
            for y in range(0, p.h, 8):
                for x in range(0, p.w, 8):
                    t = p.a[y:y + 8, x:x + 8]
                    if t.any(): sh.add(t, p.pal)
            by[n] = len(sh.tiles) - before
        out[first] = f'{len(sh.tiles)}/{LIMIT[first] - first}' + ('  OVER' if len(sh.tiles) > LIMIT[first] - first else '')
    return out, by


CANDLE = """................ .......3........ ......33........ ......333....... .......3........ .....111111..... ....12222221.... ....12222221....
....12122121.... ....12122121.... ....12222221.... ....12222221.... ....12222221.... .....111111..... .....33..33..... .....33..33....."""
CPAL = [None, (12, 6, 5), (30, 27, 21), (31, 20, 4)]
to8 = lambda c: tuple(v << 3 | v >> 2 for v in c)


def rock_quarter(p, edges, q):
    """Quarter q (0 1 / 2 3) of a rock cell. The picture is four cells: closed, top+bottom open, sides open, all open."""
    v = edges & (2 if q > 1 else 1) != 0
    h = edges & (8 if q % 2 else 4) != 0
    x, y = (v + 2 * h) * 16 + q % 2 * 8, q // 2 * 8
    return p.a[y:y + 8, x:x + 8]


def room(area, grid, props, lit, candle=None, w=10, h=8, sil=False):
    pal = area['lit' if lit else 'dark']
    g = grid.split()
    pics = area['pics']
    idx = np.zeros((h * 16, w * 16), np.uint8)
    pl = np.zeros((h * 2, w * 2), np.uint8)
    at = lambda x, y: g[min(max(y, 0), h - 1)][min(max(x, 0), w - 1)]
    b = pics['back']
    def tile(tx, ty, t, p): idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = t; pl[ty, tx] = p
    for ty in range(h * 2):
        for tx in range(w * 2):
            tile(tx, ty, b.a[ty * 8 % b.h:ty * 8 % b.h + 8, tx * 8 % b.w:tx * 8 % b.w + 8], b.pal)
    def stamp(p, x, y):
        for j in range(p.h // 8):
            for i in range(p.w // 8):
                t = p.a[j * 8:j * 8 + 8, i * 8:i * 8 + 8]
                if t.any() and 0 <= x + i < w * 2 and 0 <= y + j < h * 2: tile(x + i, y + j, t, p.pal)
    # Order matters: glow, props, lamps, then everything the player touches.
    found = [(c, x * 2 - 3, y * 2 - (5 if c == 'L' else 8)) for y in range(h) for x in range(w) for c in g[y][x] if c in 'LG']
    for c, x, y in found: stamp(pics['glow'], x, y)
    for pr in props: stamp(pics[pr[0]], *pr[1:])
    for c, x, y in found: stamp(pics['lamp' if c == 'L' else 'great'], x, y)
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if c in '#~':
                same = '#~='
                e = (at(x, y - 1) not in same) | (at(x, y + 1) not in same) << 1 | (at(x - 1, y) not in same) << 2 | (at(x + 1, y) not in same) << 3
                for q in range(4):
                    alt = 'rock2' if (x * 5 + y * 3 + q) % 7 < 3 else 'rock'
                    p = pics['slick' if c == '~' else alt]
                    tile(x * 2 + q % 2, y * 2 + q // 2, rock_quarter(p, e, q), p.pal)
            n = {'-': 'ledge', '^': 'spikes', '=': 'breakable', '%': 'web', '|': 'gate', '!': 'lever', ':': 'levergate', 'v': 'wax', 'o': 'lantern'}.get(c)
            if n:
                p = pics[n]
                if c == 'v' and at(x, y - 1) == 'v': p = Pic(16, 16, p.pal); p.a[:] = pics[n].a[16:]
                for j in range(2):
                    for i in range(2):
                        t = p.a[j * 8:j * 8 + 8, i * 8:i * 8 + 8]
                        if t.any(): tile(x * 2 + i, y * 2 + j, t, p.pal)
    rgb = np.array([[to8(c) for c in p] for p in pal], np.uint8)
    pp = pl.repeat(8, 0).repeat(8, 1)
    im = rgb[pp, idx]
    if sil: im = np.where(np.isin(pp, [ROCK, SLICK, DANGER])[..., None] & (idx > 0)[..., None], 0, np.where((idx > 0)[..., None] & ~(pp == BACK)[..., None], 110, 220)).repeat(3, 2)[..., :3].astype(np.uint8)
    if candle:
        cx, cy = candle
        for j, r in enumerate(CANDLE.split()):
            for i, c in enumerate(r):
                if c != '.': im[cy + j, cx + i] = to8(CPAL[int(c)])
    return Image.fromarray(im)


def sheet(ims, cols, scale=3, gap=8):
    w = max(i.width for i in ims); h = max(i.height for i in ims)
    rows = -(-len(ims) // cols)
    out = Image.new('RGB', (cols * (w * scale + gap) + gap, rows * (h * scale + gap) + gap), (40, 40, 44))
    for n, i in enumerate(ims):
        out.paste(i.resize((i.width * scale, i.height * scale), 0), (gap + n % cols * (w * scale + gap), gap + n // cols * (h * scale + gap)))
    return out
