"""Every slash in the hero's hand, in the order it is seen: the frame before, its three pictures, the frame after."""
from tempfile import gettempdir
import sys
from arms import *
from fighter import F, A, draw as hero_draw, FL, MOODS, paint, FIRE, STEEL
from kit import Image, to8
def pose(an, t):
    for f, h in A[an][2]:
        if t < h: return f
        t -= h
    return f
def cell(n, m, k, bg=(3, 8, 11)):
    c = Image.new('RGB', (92, 76), to8(bg)); an = MOVES[n][m]; t0 = STARTS[an]; t = (max(0, t0 - 1), t0, t0 + 3, t0 + 6, t0 + 9)[k]; f = pose(an, t); g = F[f]; mood = A[an][0]
    prev = pose('idle', 0) if k == 0 and t0 == 0 else f; g = F[prev]
    x, y = 36, 66; hero_draw(c, prev, FL[f'{mood}_1', 3], x, y, look='suit', arc_=(P_(np.zeros((1, 1), np.uint8)), 0, 0))
    if 0 < k < 4: p, ax, ay = SETS[n]()[m][k - 1]; paint(c, p.a, x + ax, y + ay, FIRE if n in HOT else TINTS[n])
    elif g.aim is not None:
        for (hx, hy), v in held(n, g.aim).items():
            q = (x + g.hand[0] + hx, y + g.hand[1] + hy)
            if 0 <= q[0] < 92 and 0 <= q[1] < 76: c.putpixel(q, to8(TINTS[n][v - 1]))
    return c
if __name__ == '__main__':
    ns = [int(v) for v in sys.argv[1]]; ms = [int(v) for v in sys.argv[2]]; o = Image.new('RGB', (5 * 92 * (2 if len(ms) * len(ns) > 5 else 1), 76 * (-(-len(ns) * len(ms) // 2) if len(ms) * len(ns) > 5 else len(ns) * len(ms))))
    for i, (n, m) in enumerate((n, m) for n in ns for m in ms):
        for k in range(5): o.paste(cell(n, m, k), ((i % 2 * 460 if o.width > 460 else 0) + k * 92, (i // 2 if o.width > 460 else i) * 76))
    o.resize((o.width * (2 if o.width > 460 else 3), o.height * (2 if o.width > 460 else 3)), 0).save(f'{gettempdir()}/cuts.png')
