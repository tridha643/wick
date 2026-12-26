"""Everything Wickfall's drawings share: pictures in four shades, tiles, sprites, and a model of the screen to look at them on.

A place (see wells.py) is a dict:
  back     three 128x128 pictures: the wall behind a room, 16 tiles wide, each able to follow any other
  backpal  for each picture a 16x16 grid of palette numbers: 0 wall or 4 prop (1 and 5 are the same in shade)
  rock     32 tiles of 8x8: open edges (1 above, 2 below, 4 left, 8 right), then the same 16 drawn a second way
  side     8 tiles of the shaft's left wall where it faces the well, from top to bottom, and `deep`, 8 of what's behind it
  pal      eight palettes of four colours, each (red, green, blue) from 0 to 31
"""
import pathlib, re, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WALL, SHADE, ROCK, CRATE, PROP, PROP_SHADE, GLOW, BAR = range(8)
SUIT, WAX, FIRE, DANGER, SOFT, STEEL, COLD, FLASH = range(8)
_b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
to8 = lambda c: tuple(v << 3 | v >> 2 for v in c)


def smooth(pts, n=12):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = (np.array(q, float) for q in p[i - 1:i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out] + [tuple(pts[-1])]


class Pic:
    """A picture in colour numbers 0 to 3."""
    def __init__(s, w, h, fill=0):
        s.w, s.h = w, h
        s.a = np.full((h, w), fill, np.uint8)
        s.Y, s.X = np.mgrid[0:h, 0:w] + .5
        s.bay = (np.tile(_b, (h // 4 + 1, w // 4 + 1))[:h, :w] + .5) / 16

    def poly(s, pts):
        im = Image.new('L', (s.w * 4, s.h * 4))
        ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255)
        return np.asarray(im).reshape(s.h, 4, s.w, 4).mean((1, 3)) > 127

    def rect(s, x, y, w, h): return (s.X > x) & (s.X < x + w) & (s.Y > y) & (s.Y < y + h)
    def ell(s, cx, cy, rx, ry=None): return ((s.X - cx) / rx) ** 2 + ((s.Y - cy) / (ry or rx)) ** 2 < 1
    def ring(s, cx, cy, r, t): return s.ell(cx, cy, r) & ~s.ell(cx, cy, r - t)

    def stroke(s, pts, r0, r1=None, curve=True):
        r1 = r0 if r1 is None else r1
        q = smooth(pts) if curve and len(pts) > 2 else [tuple(np.array(a) + (np.array(b) - a) * t) for a, b in zip(pts, pts[1:]) for t in np.linspace(0, 1, 60)]
        m = np.zeros((s.h, s.w), bool)
        for i, (x, y) in enumerate(q):
            r = r0 + (r1 - r0) * i / max(1, len(q) - 1)
            m |= (s.X - x) ** 2 + (s.Y - y) ** 2 < r * r
        return m

    def put(s, m, c): s.a[m] = c; return s
    def dith(s, m, c, level): s.a[m & (s.bay < level)] = c; return s
    def shift(s, m, dx, dy):
        n = np.zeros_like(m)
        ys, xs = np.nonzero(m)
        ok = (ys + dy >= 0) & (ys + dy < s.h) & (xs + dx >= 0) & (xs + dx < s.w)
        n[ys[ok] + dy, xs[ok] + dx] = True
        return n
    def edge(s, m, dx, dy):
        """Pixels of m whose neighbour at (dx, dy) is outside m."""
        return m & ~s.shift(m, -dx, -dy)
    def mirror(s): s.a[:, s.w // 2:] = s.a[:, :s.w // 2][:, ::-1]; return s

    def text(s, x, y, rows):
        for j, r in enumerate(rows.split()):
            for i, c in enumerate(r):
                if c != '_' and 0 <= y + j < s.h and 0 <= x + i < s.w: s.a[y + j, x + i] = 0 if c == '.' else int(c)
        return s


def art(rows):
    """A picture typed out, '.' for 0."""
    r = rows.split()
    return Pic(len(r[0]), len(r)).text(0, 0, rows).a


# ---- sprites ----

class Frame:
    """One drawing of a moving thing, front layer first. Each layer is a palette, pixels (0 is clear) and where its top left
    corner is, measured from the thing's own point."""
    def __init__(s, *layers): s.layers = list(layers)
    def add(s, pal, a, x, y): s.layers.append((pal, np.asarray(a, np.uint8), int(x), int(y))); return s

    def sprites(s):
        """8x16 sprites that cover it: (x, y, 16x8 pixels, palette)."""
        out = []
        for pal, a, ox, oy in s.layers:
            cols = np.nonzero(a.any(0))[0]
            x = -99
            for c in cols:
                if c < x + 8: continue
                x = c
                strip = np.zeros((a.shape[0] + 16, 8), np.uint8)
                part = a[:, x:x + 8]
                strip[:a.shape[0], :part.shape[1]] = part
                y = -99
                for r in np.nonzero(strip.any(1))[0]:
                    if r < y + 16: continue
                    y = r
                    out.append((x + ox, y + oy, strip[y:y + 16].copy(), pal))
        return out


class Screen:
    """160x144, ten sprites a line, first come first served."""
    def __init__(s, back, solid=None): s.im = back.copy(); s.n = np.zeros(400, int); s.draw = []; s.lost = 0
    def sprite(s, x, y, px, pal, flip=False):
        s.draw.append((x, y, px[:, ::-1] if flip else px, pal))
    def frame(s, f, x, y, flip=False, pal=None):
        for sx, sy, px, p in f.sprites():
            s.sprite(x + (-8 - sx if flip else sx), y + sy, px, p if pal is None else pal, flip)
    def show(s, pals):
        h, w = s.im.shape[:2]
        jobs = []
        for x, y, px, pal in s.draw:
            keep = np.zeros(16, bool)
            for r in range(16):
                if 0 <= y + r < h:
                    keep[r] = s.n[y + r] < 10; s.n[y + r] += 1; s.lost += not keep[r] and px[r].any()
            jobs.append((x, y, px, pal, keep))
        for x, y, px, pal, keep in reversed(jobs):
            for r in range(16):
                if keep[r]:
                    for c in range(8):
                        if px[r, c] and 0 <= x + c < w: s.im[y + r, x + c] = to8(pals[pal][px[r, c]])
        return Image.fromarray(s.im)


# ---- rooms, as the game lays them out ----

def rooms():
    src = (ROOT / 'wick_level.blood').read_text()
    body = src[src.index('const ROOMS'):src.index('\n]', src.index('const ROOMS'))]
    out = [r.split() for r in re.findall(r'"([^"]+)"', body)]
    out += [re.search(r'const %s: str = "([^"]+)"' % n, src)[1].split() for n in ('CAMP', 'START')]
    return out


def bricks():
    """Crate and gate, drawn in commons.py."""
    import commons
    return commons.crate(), commons.gate()


def well(place, rows, panels=(0, 1, 2), first=0, pal=None):
    """An RGB picture of rows of 16x16 cells, painted by the same rules as the game."""
    h = len(rows)
    solid = lambda x, y: x < 0 or x > 9 or rows[min(max(y, 0), h - 1)][x] == '#'
    idx = np.zeros((h * 16, 160), np.uint8); pl = np.zeros((h * 2, 20), int)
    crate, gate = bricks()
    for ty in range(h * 2):
        for tx in range(20):
            c = rows[ty // 2][tx // 2]
            wy = ty + first * 2
            if c == '#':
                e = (not solid(tx // 2, (ty - 1) // 2)) | (not solid(tx // 2, (ty + 1) // 2)) << 1 | (not solid((tx - 1) // 2, ty // 2)) << 2 | (not solid((tx + 1) // 2, ty // 2)) << 3
                if tx in (0, 19): t = place['deep'][wy % 8]
                elif tx in (1, 18) and e == (8 if tx == 1 else 4): t = place['side'][wy % 8]
                else: t = place['rock'][e + (16 if (tx * 5 + ty * 3) % 7 < 3 else 0)]
                if tx == 19 or tx == 18 and e == 4: t = t[:, ::-1]
                p = ROCK
            elif c in '=|':
                b = crate if c == '=' else gate
                t = b[ty % 2 * 8:ty % 2 * 8 + 8, tx % 2 * 8:tx % 2 * 8 + 8]; p = CRATE
            else:
                n = panels[wy // 16 % len(panels)]; y = wy % 16; x = tx - 2
                t = place['back'][n][y * 8:y * 8 + 8, x * 8:x * 8 + 8]; p = place['backpal'][n][y][x]
                above = rows[(ty - 1) // 2][tx // 2] if ty else '.'
                if above in '#=|' and p in (WALL, PROP): p += 1
            idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = t; pl[ty, tx] = p
    rgb = np.array([[to8(c) for c in p] for p in (pal or place['pal'])], np.uint8)
    return rgb[pl.repeat(8, 0).repeat(8, 1), idx]


def count(place):
    """How many different tiles a place needs, flips counted once. The limit is 128."""
    seen = set()
    n = 0
    tiles = list(place['rock']) + list(place['side']) + list(place['deep'])
    for b in place['back']: tiles += [b[y:y + 8, x:x + 8] for y in range(0, 128, 8) for x in range(0, 128, 8)]
    for t in tiles:
        if t.tobytes() not in seen:
            n += 1
            for f in (t, t[:, ::-1], t[::-1], t[::-1, ::-1]): seen.add(f.tobytes())
    return n


def sheet(ims, cols, scale=3, gap=8):
    ims = [i if isinstance(i, Image.Image) else Image.fromarray(i) for i in ims]
    w = max(i.width for i in ims); h = max(i.height for i in ims)
    rows = -(-len(ims) // cols)
    out = Image.new('RGB', (cols * (w * scale + gap) + gap, rows * (h * scale + gap) + gap), (40, 40, 44))
    for n, i in enumerate(ims):
        out.paste(i.resize((i.width * scale, i.height * scale), 0), (gap + n % cols * (w * scale + gap), gap + n // cols * (h * scale + gap)))
    return out
