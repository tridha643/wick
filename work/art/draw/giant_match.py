"""The Match spear: a match as tall as he is. Every stroke, the hold at every angle, and the fire it leaves on the floor.

    python3 giant_match.py                 draws the sheet, giant_match.png, over his own poses
    python3 giant_match.py --write         puts the art and its rows into knight_weapons.blood at the root

Coordinates are pixels from his feet, x forward and y down, so the floor is y = 0. Wood wears the STEEL palette, which
the Match tints, and fire wears FIRE. One 8x16 sprite has one palette: wood beside fire is recoloured as if lit by it."""
import math, os, re, sys
import numpy as np

W, H, OX, OY = 144, 112, 64, 80
Y, X = np.mgrid[0:H, 0:W]; X = X - OX + .5; Y = Y - OY + .5
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')

class Pic:
    def __init__(s): s.wood = np.zeros((H, W), np.uint8); s.fire = np.zeros((H, W), np.uint8)

    def shaft(s, butt, tip, char=6):
        """Four pixels thick: light above, dark below, and scorched next to the head."""
        (x0, y0), (x1, y1) = butt, tip; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = (-uy, ux) if ux >= 0 else (uy, -ux)
        if abs(ux) < .2: nx, ny = 1, 0
        u = (X - x0) * ux + (Y - y0) * uy; v = (X - x0) * nx + (Y - y0) * ny; on = (u >= 0) & (u <= L)
        s.wood[on & (np.abs(v) <= 2)] = 2
        s.wood[on & (v >= -2) & (v < -1)] = 3
        s.wood[on & (v > 1) & (v <= 2)] = 1
        s.wood[on & (np.abs(v) <= 2) & (u > L - char) & ((X.astype(int) + Y.astype(int)) % 2 == 0)] = 1
        s.wood[on & (np.abs(v) <= 2) & (u < 1.2)] = 1

    def blob(s, x, y, rx, ry, c, ang=0):
        a = math.radians(ang); dx, dy = X - x, Y - y; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
        m = (u / rx) ** 2 + (v / ry) ** 2 <= 1; s.fire[m] = np.maximum(s.fire[m], c) if c > 1 else np.maximum(s.fire[m], 1)

    def tongue(s, x0, y0, x1, y1, r, bend=0, core=1.):
        """A lick of flame from a round foot at (x0, y0) to a point at (x1, y1)."""
        L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for c, k, far in ((1, 1, 1), (2, .72, .84), (3, .4 * core, .6)):
            if k * r < .45: continue
            for t in np.linspace(0, far, 28):
                b = math.sin(t * math.pi) * bend; q = (1 - t / far) ** .75 * r * k + .25
                m = (X - x0 - (x1 - x0) * t - nx * b) ** 2 + (Y - y0 - (y1 - y0) * t - ny * b) ** 2 <= q * q
                s.fire[m] = np.maximum(s.fire[m], c)

    def dots(s, *pts):
        for x, y, c in pts:
            s.fire[OY + y, OX + x] = c

    def streak(s, x0, x1, y, c=2, dy=0):
        for x in range(x0, x1): s.fire[OY + y + round(dy * (x - x0) / max(1, x1 - x0)), OX + x] = c

    def head(s, x, y, ang, heat):
        """heat 0 a dull glow, 1 hot, 2 about to catch."""
        s.blob(x, y, 6.4, 4.9, 1, ang); s.blob(x, y - .4, 5.2, 3.7, 2, ang)
        s.blob(x + math.cos(math.radians(ang)) * .8, y - .8, (2.4, 3.4, 4.6)[heat], (1.5, 2.3, 3)[heat], 3, ang)

def along(hand, ang, back, front):
    c, d = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return (hand[0] - c * back, hand[1] - d * back), (hand[0] + c * front, hand[1] + d * front)

def spear(hand, ang, back, front, heat):
    p = Pic(); b, t = along(hand, ang, back, front); c, d = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    p.shaft(b, (t[0] - c * 4, t[1] - d * 4)); p.head(t[0], t[1], ang, heat); return p, t

# ---- the strokes ----
def clear(p, x0, x1):
    """What his body hides is left out, so it costs no sprites."""
    a = OX + x0; b = OX + x1; p.wood[:, a:b] = 0; return p

def coil(heat):
    p, (x, y) = spear((-3, -13), -7, 19, 16, heat)
    if heat == 0: p.tongue(x - 1, y - 3, x - 6, y - 10, 2.4)
    if heat == 1: p.tongue(x, y - 3, x - 6, y - 14, 3, 1); p.tongue(x - 4, y - 2, x - 9, y - 8, 2)
    if heat == 2: p.tongue(x, y - 2, x - 4, y - 20, 4.6, 2); p.tongue(x - 4, y - 2, x - 8, y - 12, 3, 1); p.dots((int(x) + 4, int(y) - 12, 2), (int(x) + 1, int(y) - 17, 3))
    return clear(p, -10, 5)

def shoot(low):
    """On its way: the head is a comet over a shaft that already reaches from his hand."""
    p, (x, y) = spear((16, -12), 6 if low else 0, 2, 20, 1)
    p.tongue(x - 2, y - 2, x - 20, y - 6, 3.6, 1); p.tongue(x - 2, y + 2, x - 16, y + 4, 2.4, -1); return p

def light(k, low):
    """The two scrapes. The second goes low, along the floor, and leaves the head hotter."""
    ang = 9 if low else 0; reach = (26, 26, 24, 12)[k]; hand = (16 if k == 2 else 19, -13 if not low else -12)
    if k == 3: hand = (16, -13); reach += 1
    p, (x, y) = spear(hand, ang, 0, reach, 1 if low and k < 3 else (1, 1, 0, 0)[k])
    if k == 0:
        p.tongue(x - 1, y - 3, x - 15, y - 8, 3.2, 1)
        if low: p.tongue(x - 2, y + 2, x - 13, -2, 2.6); p.dots((44, -2, 3), (47, -3, 3), (50, -6, 2), (41, -1, 2), (37, -2, 2), (50, -13, 3))
        else: p.dots((50, -20, 3), (46, -22, 2), (42, -21, 3), (50, -6, 3), (45, -6, 2), (39, -20, 2))
    if k == 1:
        p.tongue(x - 1, y - 3, x - 8, y - 12, 3 + low, 1); p.tongue(x - 5, y - 3, x - 12, y - 8, 2)
        if low: p.dots((40, -1, 2), (50, -4, 3), (45, -2, 2), (49, -14, 2))
        else: p.dots((50, -23, 2), (44, -24, 1), (50, -5, 2))
    if k == 2: p.tongue(x - 1, y - 3, x - 6, y - 11 - 2 * low, 2.6 + low * .6, 1)
    if k == 3: p.tongue(x - 1, y - 3, x - 5, y - 10 - 2 * low, 2.6 + low * .6, 1)
    return p

def rays(p, cx, cy, spec):
    for a, r, w in spec: p.tongue(cx, cy, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), w)

def flare(k):
    """The strike: a blast round the tip, near three cells wide and two high, then the match burns on."""
    reach = (20, 20, 21, 13)[k]; p, (x, y) = spear(((19, 19, 17, 16)[k], -14), -4, 0, reach, 2); cx, cy = 38, -17
    if k == 0:
        rays(p, cx, cy, ((-90, 16, 6), (-55, 20, 6), (-28, 20, 6), (0, 19, 6), (32, 20, 6), (62, 17, 5), (90, 15, 5), (118, 17, 5), (148, 20, 6), (180, 19, 5), (-152, 20, 6), (-125, 20, 6)))
        p.blob(cx, cy, 13, 11, 2); p.blob(cx, cy, 10, 8.4, 3)
    if k == 1:
        for fx, fy, x1, y1, r, b in ((27, -9, 20, -24, 5, 2), (32, -11, 29, -33, 6, 2), (39, -12, 40, -34, 6.4, -2), (46, -11, 49, -31, 6, -2), (52, -8, 57, -21, 4.6, -1), (28, -6, 19, -5, 3.4, 0), (49, -6, 57, -4, 3.4, 0)): p.tongue(fx, fy, x1, y1, r, b)
        p.blob(cx, -9, 14, 6, 2); p.blob(cx, -9, 11, 4, 3)
    if k == 2:
        for fx, fy, x1, y1, r, b in ((25, -3, 21, -10, 2.6, 1), (31, -8, 27, -26, 4, 2), (46, -8, 50, -25, 4.4, -2), (52, -4, 55, -13, 3, -1)): p.tongue(fx, fy, x1, y1, r, b, .6)
        p.tongue(x, y - 1, x - 2, y - 19, 5.4, 2); p.dots((22, -27, 2), (24, -29, 2), (54, -30, 2), (43, -33, 2))
    if k == 3: p.tongue(x, y - 1, x - 5, y - 18, 5, 2); p.tongue(x - 5, y - 1, x - 11, y - 10, 3, 1)
    return p

def above(k):
    """A thrust overhead with a small blast at the tip."""
    p, (x, y) = spear((5, -26), -90, 1, (25, 25, 19, 10)[k], 1); s = (-1, 1, -1, 1)[k]
    if k == 0:
        rays(p, x, y, ((-90, 9, 4), (-45, 12, 4), (0, 11, 4), (40, 13, 4), (90, 10, 3), (140, 13, 4), (180, 11, 4), (-135, 12, 4)))
        p.blob(x, y, 7.6, 6.6, 2); p.blob(x, y, 5.4, 4.6, 3)
    if k == 1:
        for x1, y1, r in ((-6, -50, 3.4), (-3, -59, 4), (5, -60, 4.6), (13, -59, 4), (16, -50, 3.4)): p.tongue(5 + (x1 - 5) * .35, y, x1, y1, r)
    if k >= 2: p.tongue(x + s, y - 2, x - 3 * s, y - 12, 3, 1)
    return p

def below(k):
    p, (x, y) = spear((5, -9), 90, 2, (20, 20, 16, 10)[k], 1); s = (-1, 1, -1, 1)[k]
    if k == 0:
        rays(p, x, y, ((90, 9, 4), (45, 12, 4), (0, 11, 4), (-40, 14, 4), (-140, 14, 4), (180, 11, 4), (135, 12, 4)))
        p.blob(x, y, 7.6, 6.6, 2); p.blob(x, y, 5.4, 4.6, 3)
    if k == 1:
        for x1, y1, r in ((-6, 3, 3.6), (-2, 19, 3.4), (12, 19, 3.4), (16, 3, 3.6)): p.tongue(5 + (x1 - 5) * .35, y, x1, y1, r)
    if k >= 2: p.tongue(x - 3, y - 1, x - 6, y - 12, 2.6, -1); p.tongue(x + 3, y - 1, x + 6, y - 9, 2, 1)
    return p

def lance(k):
    """Out of a dash: held low in both hands and driven like a lance, the fire swept back round it. Then he digs his heels
    in and the fire goes on without him."""
    p, (x, y) = spear((15, -11) if k < 2 else (9, -12), 0, 0, (26, 26, 29, 22)[k], (2, 2, 2, 1)[k])
    if k < 2:
        p.tongue(x - 1, y - 2, x - 24, (-23, -20)[k], 5.4, (3, 1)[k]); p.tongue(x - 1, y + 3, x - 22, (-1, 1)[k], 4.6, (-2, -1)[k])
        p.blob(x - .4, y, 6.8, 7, 2); p.blob(x, y, 5.2, 4.8, 3); p.dots(*(((21, -20, 2), (18, -24, 2), (19, -3, 2)), ((18, -21, 2), (24, -23, 3), (16, -2, 2)))[k])
    if k == 2:
        p.tongue(x - 5, y - 1, x + 9, y - 16, 6, 3); p.tongue(x - 3, y + 2, x + 11, y - 5, 5, 2); p.tongue(x - 7, y - 2, x - 5, y - 17, 4.4, 2)
        p.blob(x, y, 7, 6, 2); p.blob(x + 1, y - .4, 5.2, 4, 3)
    if k == 3: p.tongue(x, y - 2, x + 3, y - 18, 4.4, -2); p.tongue(x - 4, y - 2, x - 6, y - 11, 2.6, 1); p.dots((37, -27, 2))
    return p

ARCS = [('FIRST', lambda k: light(k, 0)), ('SECOND', lambda k: light(k, 1)), ('HEAVY', flare), ('UP', above), ('DOWN', below)]
# After the 120 strokes: the last picture of each move, the three coils, and the two shots on their way. Then the dash strike.
MORE = [('FIRST_4', lambda: light(3, 0)), ('SECOND_4', lambda: light(3, 1)), ('HEAVY_4', lambda: flare(3)), ('UP_4', lambda: above(3)), ('DOWN_4', lambda: below(3)),
        ('COIL_1', lambda: coil(0)), ('COIL_2', lambda: coil(1)), ('COIL_3', lambda: coil(2)), ('SHOOT_1', lambda: shoot(0)), ('SHOOT_2', lambda: shoot(1)),
        ('LANCE_1', lambda: lance(0)), ('LANCE_2', lambda: lance(1)), ('LANCE_3', lambda: lance(2)), ('LANCE_4', lambda: lance(3))]

# ---- in the hand: (angle, how far the butt is behind the grip, how far the head is ahead) ----
ROWS = [(0, 6, 16), (27, 9, 13), (27, 9, 13), (45, 10, 13), (63, 10, 12), (63, 10, 12), (63, 10, 12), (90, 10, 14), (90, 10, 12), (-103, 9, 26), (180, 6, 16), (225, 12, 16), (243, 12, 18), (297, 12, 18), (315, 8, 17)]
def hold(r, k=0):
    ang, back, front = ROWS[r]; p, (x, y) = spear((0, 0), ang, back, front, k)
    if r == 9: p.tongue(x, y - 2, x + (-3, 1)[k], y - (12, 10)[k], 3.4, (1, -1)[k])
    else: p.tongue(x, y - 2, x - 2, y - 10, 2.8, 1)
    return p

# ---- the fire on the floor and on whoever it caught: 8x16 each, two of each size ----
def flame(k):
    p = Pic()
    big = [((3.6, -4, 1.6, -15, 3.6, 1), (5.6, -3, 7, -11, 2.4, 0)), ((4.4, -4, 6, -16, 3.6, -1), (2.4, -3, .8, -10, 2.4, 0)),
           ((4, -3, 2.4, -10, 3.2, 1), (5.4, -2, 6.8, -7, 2, 0)), ((4, -3, 5.4, -9, 3.2, -1), (2.4, -2, 1.2, -7, 2, 0)), ((4, -1.6, 4.4, -5, 2.4, 0),)][k]
    for t in big: p.tongue(*t)
    a = p.fire[OY - 16:OY, OX:OX + 8]; return a

# ---- into sprites ----
def line(spots): return max([sum(1 for _, s in spots if s <= q < s + 16) for q in range(H)])
def strips(m):
    """Every way to cover a mask with 8x16 sprites: columns share one offset, and each column starts at its own ink."""
    if not m.any(): return [[]]
    ys, xs = np.nonzero(m); ways = []
    for o in range(8):
        out = []
        for c in range((xs.min() + o) // 8 * 8 - o, xs.max() + 1, 8):
            col = m[:, max(0, c):c + 8].any(1); y = 0
            while col[y:].any():
                y += int(np.argmax(col[y:])); out.append((c, y)); y += 16
        ways.append(out)
    return ways

LIT = np.array([0, 1, 1, 2], np.uint8)
def pack(p, few=8, first=None):
    """(pixels, x, y, sprites, how many of them are fire). Fire first: a full line drops the hand's end, not the head."""
    best = None
    for hot in strips(p.fire > 0):
        under = np.zeros((H, W), bool)
        for x, y in hot: under[y:y + 16, x:x + 8] = True
        a = np.where(p.fire > 0, p.fire, np.where(under, LIT[p.wood], p.wood)).astype(np.uint8)
        for cold in strips((a > 0) & ~under):
            key = (line(hot + cold), few * len(hot + cold) + int(((p.wood > 0) & under & (p.fire == 0)).sum()))         # and as much of the wood as wood as it can
            if best is None or key < best[0]: best = (key, hot, cold, a)
    _, hot, cold, a = best
    if len(hot) > 8: m = np.mean(hot, 0); first = lambda q: abs(q[0] - m[0])
    if first: hot.sort(key=first)           # in a crowd the first two are always drawn, the others only where a line has room
    cold.sort(reverse=True); spots = hot + cold
    ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return a[y0:y1, x0:x1], x0 - OX, y0 - OY, [(x - OX, y - OY) for x, y in spots], len(hot)

HEAD = {'UP': lambda q: q[1], 'DOWN': lambda q: -q[1]}
def everything():
    out = [('HELD_MATCH_%d' % r, 'held', 30 + r, pack(hold(r), 40)) for r in range(15)] + [('HELD_MATCH_15', 'held', 120, pack(hold(9, 1), 40))]
    head = lambda n: HEAD.get(n.split('_')[0], lambda q: (-q[0], q[1]))
    for m, (n, f) in enumerate(ARCS): out += [('MATCH_%s_%d' % (n, k + 1), 'arcs', 30 + m * 3 + k, pack(f(k), first=head(n))) for k in range(3)]
    return out + [('MATCH_' + n, 'arcs', 120 + i, pack(f(), first=head(n))) for i, (n, f) in enumerate(MORE)]

def report(items):
    for n, g, i, (a, x, y, s, hot) in items:
        row = line([(u, v + OY) for u, v in s]); bad = len(s) > (11 if g == 'arcs' else 5) or row > 5
        print('%-16s %3d  %2dx%-2d at %3d,%3d  %d sprites, %d hot, %d a line%s' % (n, i, a.shape[1], a.shape[0], x, y, len(s), hot, row, '  TOO MANY' if bad else ''))

# ---- the sheet ----
WOOD = [(8, 4, 2), (23, 14, 6), (31, 26, 16)]; FIRE = [(19, 7, 1), (31, 19, 3), (31, 31, 24)]
SUIT = [(11, 14, 20), (30, 31, 31), (2, 2, 4)]; FACE = [(2, 2, 4), (31, 30, 24), (31, 21, 9)]
def poses():
    s = open(os.path.join(ROOT, 'knight_hero.blood')).read(); out = {}
    art = lambda n: [l.strip() for l in re.search(r'const ' + n + r': str = """\n(.*?)"""', s, re.S).group(1).split('\n') if l.strip()]
    for m in re.finditer(r'frame\("(\w+)", \[(.*?)\],\n\s+\((.*)\)\)?,\n', s):
        pts = re.findall(r'\((-?\d+), (-?\d+)\)', m.group(3))
        out[m.group(1)] = ([(q[0], art(q[1]), int(q[2]), int(q[3])) for q in re.findall(r'part\((\w+), (\w+), (-?\d+), (-?\d+)', m.group(2))], tuple(map(int, pts[1])))
    return out
def show(packed, pose, P, z=4, at=(0, 0)):
    from PIL import Image
    a, x, y, spots, hot = packed; im = Image.new('RGB', (112, 88), (12, 32, 32)); ox, oy = 36, 66
    c8 = lambda c: tuple(v * 8 for v in c)
    for j in range(112): im.putpixel((j, oy), (60, 140, 70))
    for pal, rows, px, py in (P[pose][0] if pose else []):
        for j, l in enumerate(rows):
            for i, c in enumerate(l):
                if c != '.': im.putpixel((ox + px + i, oy + py + j), c8((FACE if pal == 'HEAD' else SUIT)[int(c) - 1]))
    seen = set()
    for n, (sx, sy) in enumerate(spots):
        for v in range(16):
            for u in range(8):
                qx, qy = sx + u, sy + v; i, j = qx - x, qy - y
                if (qx, qy) in seen: continue
                seen.add((qx, qy))
                if 0 <= i < a.shape[1] and 0 <= j < a.shape[0] and a[j, i]:
                    t = (ox + qx + at[0], oy + qy + at[1])
                    if 0 <= t[0] < 112 and 0 <= t[1] < 88: im.putpixel(t, c8((FIRE if n < hot else WOOD)[a[j, i] - 1]))
    return im.resize((112 * z, 88 * z), 0)
def sheet(items, path):
    from PIL import Image, ImageDraw
    P = poses(); by = {n: p for n, _, _, p in items}; rows = []
    for coil_, sh, mv in (('COIL_1', 'SHOOT_1', 'FIRST'), ('COIL_2', 'SHOOT_2', 'SECOND'), ('COIL_3', None, 'HEAVY')):
        rows.append([(coil_, 'thrust_1')] + ([(sh, 'quick_3')] if sh else []) + [(mv + '_1', 'thrust_2'), (mv + '_2', 'thrust_2'), (mv + '_3', 'thrust_3'), (mv + '_4', 'quick_4')])
    rows.append([('UP_%d' % k, 'up_1') for k in (1, 2, 3, 4)]); rows.append([('DOWN_%d' % k, 'down_1') for k in (1, 2, 3, 4)])
    rows.append([('LANCE_1', 'thrust_2'), ('LANCE_2', 'thrust_3'), ('LANCE_3', 'skid_1'), ('LANCE_4', 'skid_2')])
    held = {0: 'thrust_1', 1: 'settle', 9: 'idle_1', 7: 'down_2', 10: 'coil', 11: 'up_3', 12: 'up_2', 14: 'through'}
    z = 3; w, h = 112 * z + 4, 88 * z + 14; R = len(rows) + 2; o = Image.new('RGB', (w * 6, h * R)); d = ImageDraw.Draw(o)
    for j, r in enumerate(rows):
        for i, (n, pose) in enumerate(r): o.paste(show(by['MATCH_' + n], pose, P, z), (i * w, j * h)); d.text((i * w + 3, j * h + 88 * z), n, fill='white')
    for i, (r, pose) in enumerate(held.items()):
        q = (i % 6 * w, (len(rows) + i // 6) * h); o.paste(show(by['HELD_MATCH_%d' % r], pose, P, z, P[pose][1]), q); d.text((q[0] + 3, q[1] + 88 * z), 'held %d %s' % (r, pose), fill='white')
    for k in range(5):
        a = flame(k); im = Image.new('RGB', (8, 16), (12, 32, 32))
        for v in range(16):
            for u in range(8):
                if a[v, u]: im.putpixel((u, v), tuple(c * 8 for c in FIRE[a[v, u] - 1]))
        o.paste(im.resize((48, 96), 0), (2 * w + 20 + k * 60, (R - 1) * h + 20))
    o.save(path)

# ---- into knight_weapons.blood ----
def text(a, ind='    '): return ''.join(ind + ''.join('.123'[c] for c in r) + '\n' for r in a)
def write():
    path = os.path.join(ROOT, 'knight_weapons.blood'); s = open(path).read(); items = everything()
    for n in set(re.findall(r'const ((?:HELD_MATCH|MATCH)_\w+): str', s)): s = re.sub(r'const ' + n + r': str = """\n.*?"""\n\n?', '', s, flags=re.S)
    old = lambda m: '@H\n' if m[1].startswith('HELD') and not m[1].endswith('_15') else '@A\n' if re.match(r'MATCH_(FIRST|SECOND|HEAVY|UP|DOWN)_[123]$', m[1]) else ''
    s = re.sub(r'(?m)^ +(?:part|lit)\((?:STEEL|FIRE|\d+), ((?:HELD_MATCH|MATCH)_\w+),.*\n', old, s); new = dict(H=[], L=[], A=[], M=[])
    for n, g, i, (a, x, y, spots, hot) in items:
        new[('L' if i == 120 else 'H') if g == 'held' else 'A' if i < 120 else 'M'].append('        lit(%d, %s, %d, %d, [%s]),\n' % (hot, n, x, y, ', '.join('(%d, %d)' % q for q in spots)))
    for k in 'HA': assert s.count('@%s\n' % k * 15) == 1; s = s.replace('@%s\n' % k * 15, ''.join(new[k]))
    for k, f in (('L', 'guns'), ('M', 'effects')): s = s.replace('    ]\n}\n\nfn %s()' % f, ''.join(new[k]) + '    ]\n}\n\nfn %s()' % f, 1)
    art = ''.join('const %s: str = """\n%s    """\n\n' % (n, text(p[0])) for n, _, _, p in items)
    flames = 'const MATCH_FLAMES: str = """\n' + ''.join(text(flame(k)) for k in range(5)) + '    """\n\n'
    s = s.replace('// ---- the tables ----\n', '// ---- the giant match, drawn by work/art/draw/giant_match.py ----\n\n' + art + flames + '// ---- the tables ----\n', 1) if '// ---- the giant match' not in s else s.replace('giant_match.py ----\n\n', 'giant_match.py ----\n\n' + art + flames, 1)
    open(path, 'w').write(s)

if __name__ == '__main__':
    items = everything(); report(items)
    if '--write' in sys.argv: write()
    else: sheet(items, sys.argv[1] if len(sys.argv) > 1 else 'giant_match.png')
