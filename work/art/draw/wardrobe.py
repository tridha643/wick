"""The six outfits he can wear, in the order the engine numbers them, and every pose drawn in each.
A pose keeps its anchors in all six: same hand, same flame, same feet. What changes is the cloth, and the piece he wears at his neck or head.
That piece hangs from the same links as his coat tails (`tail` in fighter.py), so it already knows how fast he goes and which way."""
from fighter import *
from hero_round import smooth

SUIT = LOOKS['suit'][0]
BLUE_FIRE = [(3, 6, 22), (8, 20, 31), (28, 31, 31)]
# Name: BODY (1 the edge that catches light, 2 trim, 3 cloth), then FIRE. HEAD never changes, because the points and the smoke wear it too.
OUTFITS = {
    'black suit': (SUIT, FIRE),
    'plain wax': ([(12, 6, 4), (22, 16, 11), (31, 29, 23)], FIRE),
    'beeswax': ([(10, 3, 2), (31, 30, 24), (31, 22, 5)], FIRE),
    'bell ringer': ([(13, 20, 31), (31, 24, 7), (4, 8, 20)], FIRE),
    'moth cloak': ([(21, 12, 23), (30, 26, 21), (10, 4, 14)], FIRE),
    'burnt out': ([(15, 14, 17), (31, 16, 3), (5, 5, 7)], BLUE_FIRE),
}
EDGE, TRIM, CLOTH = 1, 2, 3
unit = lambda v: v / max(1e-6, np.hypot(*v))
turned = lambda v, deg: V(v[0] * np.cos(D(deg)) - v[1] * np.sin(D(deg)), v[0] * np.sin(D(deg)) + v[1] * np.cos(D(deg)))
heading = lambda deg: V(np.sin(D(deg)), np.cos(D(deg)))                    # as in the rig: from straight down, positive forward


def bones_of(n):
    """His skeleton in a pose. The ones drawn by hand have none, so theirs is set down here."""
    g = F[n]
    if g.bones: return g.bones
    if n.startswith('flip'):
        q = int(n[-1]) - 1; at = lambda x, y: V(*((x, y), (-y, x), (-x, -y), (y, -x))[q]) + V(*HUB); up = at(.5, -1) - V(*HUB); a = 90 * q
        return dict(hip=at(-4, 5), up=unit(up), fwd=unit(turned(up, 90)), neck=at(2, -4), far=[at(3, -3), at(6, 2), at(1, 3)], near=[at(1, -3), at(4, 3), at(0, 3)], thigh=[at(-4, 5), at(6, 1), at(-2, 6)], tail=((-70 - a, 4), (-30 - a, 4), (10 - a, 4)))
    if n.startswith('roll'):
        q = int(n[-1]) - 2; hx, hy = g.head[0]; c = V(0, -7); up = unit(V(hx, hy) - c)
        return dict(hip=c - up * 3, up=up, fwd=turned(up, 90), neck=c + up * 3, far=[c, c, c], near=[c, c, c], thigh=[c, c, c], tail=((-96, 4), (-88, 4), (-84, 3)))
    x, y = g.head[0]; up = V(1, 0)                                          # burnt down to the suit, on the floor
    return dict(hip=V(-4, -3), up=up, fwd=V(0, 1), neck=V(x - 4, y + 1), far=[V(4, -1)] * 3, near=[V(2, -1)] * 3, thigh=[V(-4, -2), V(-8, -1), V(-11, -1)], tail=((-60, 3), (-84, 4), (-90, 4)))


class Cloth:
    """One pose being dressed: `a` is his body, `over` what lies on top of the head too."""
    def __init__(s, n):
        s.n, s.b, s.g = n, bones_of(n), Fig(); s.g.a = s.a = F[n].a.copy(); s.over = np.zeros_like(s.a); s.X, s.Y = s.g.X, s.g.Y
        s.limb = s.g.limb
    def near(s, p, r): return (s.X - p[0]) ** 2 + (s.Y - p[1]) ** 2 < r * r
    def inside(s): return ~dil(s.a == 0)
    def wrists(s): return s.near(s.b['far'][2], 3.4) | s.near(s.b['near'][2], 3.4)
    def chain(s, start, links, bend=1., long=1.):
        q = [start]
        for a, L in links: q.append(q[-1] + heading(a * bend) * L * long)
        return [np.array(p) for p in smooth([tuple(p) for p in q], 6)]
    def lay(s, m, c, edge=EDGE):
        """A piece on top of everything, with its own outline."""
        e = dil(m) & ~m; s.over[e & (s.over == 0)] = edge; s.over[m] = c[m] if isinstance(c, np.ndarray) else c
    def along(s, pts):
        """For each pixel, how far along the chain its nearest point lies, in pixels."""
        d = np.stack([(s.X - p[0]) ** 2 + (s.Y - p[1]) ** 2 for p in pts]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pts), axis=0).T))]
        return L[d.argmin(0)]
    def dot(s, p, c, only=CLOTH):
        x, y = int(np.floor(p[0])) + CX, int(np.floor(p[1])) + GY
        if 0 <= x < W and 0 <= y < H and s.a[y, x] == only: s.a[y, x] = c


def wax(c):
    """A candle and nothing else: no shirt, no cuffs. He's modelled by shade, and what runs off him has set in drips."""
    a, b = c.a, c.b
    a[a == TRIM] = CLOTH; a[(a == EDGE) & c.inside() & c.wrists()] = CLOTH
    low = np.roll(a, -1, 0); back = np.roll(a, 1, 1); top = np.roll(a, 1, 0)
    a[(a == CLOTH) & ((low == EDGE) | (back == EDGE)) & (top != EDGE)] = TRIM
    for side, long in ((.9, 5), (-1.2, 3)):                                 # two runs from the neck
        for k in range(long): c.dot(b['neck'] - b['up'] * (k + .5) + b['fwd'] * side, TRIM)


def beeswax(c):
    """Honey, with a striped scarf wound once round his neck and one long end."""
    a, b = c.a, c.b; up, fwd, neck = b['up'], b['fwd'], b['neck']
    for k in (3, 5): c.dot(neck - up * k + fwd * 2.4, EDGE)
    pts = c.chain(neck - fwd * 1.6 + up * .4, b['tail'], long=min(1., 11.5 / sum(L for _, L in b['tail'])))
    s = c.along(pts); m = c.limb(pts, 1.25, 1.55); c.lay(m, np.where(s % 4 < 2.2, TRIM, EDGE))
    m = c.limb([neck - fwd * 2.4 + up * .7, neck + fwd * 2.3 + up * .3], 1.35, 1.35); c.lay(m, np.where(np.floor((c.X - neck[0]) * fwd[0] + (c.Y - neck[1]) * fwd[1]) % 3 == 0, EDGE, TRIM))


def ringer(c):
    """A bell ringer's blue coat, brass buttons and clasp, and a hood whose point swings behind him."""
    a, b = c.a, c.b; up, fwd, neck = b['up'], b['fwd'], b['neck']
    front = (a == TRIM) & ~c.wrists(); a[front] = CLOTH
    for k in (2.5, 4.5, 6.5): c.dot(neck - up * k + fwd * 1.5, TRIM)
    x, y = V(*F[c.n].head[0]); back = V(x, y) - fwd * 3.2
    pts = c.chain(back + up * 2.2, b['tail'][:2], long=.55)
    m = c.limb([back + up * 2.4, back - up * .5, neck - fwd * 1.6 - up * .4], 1.5, 1.9) | c.limb(pts, 1.5, .6) | c.limb([neck - fwd * 2 - up * .2, neck + fwd * 1.8 - up * .4], 1.3, 1.1)
    c.lay(m, CLOTH); c.over[c.near(neck + fwd * 2.2 - up * .4, 1.1)] = TRIM


def moth(c):
    """A moth's cloak: a ragged pale ruff that the air combs, a pale eye on the coat tail, and a torn hem."""
    a, b = c.a, c.b; up, fwd, neck = b['up'], b['fwd'], b['neck']
    a[(a == TRIM) & ~c.wrists()] = CLOTH
    wind = heading(b['tail'][0][0]); m = np.zeros_like(a, bool)
    for k in range(-4, 5):                                                   # tufts, all bent the way the air goes
        root = neck + fwd * k * .7; out = unit(fwd * k * .5 - up * 1.1 + wind * .9); m |= c.limb([root, root + out * (3.6 if k % 2 else 2.4)], .95, .45)
    m |= c.limb([neck - fwd * 2.4, neck + fwd * 2.2], 1.2, 1.2); c.over[m] = TRIM
    for k in (-2, 0, 2): p = neck + fwd * k * 1.1 - up * .6 + wind * .6; c.over[c.near(p, .72)] = CLOTH


def burnt(c):
    """Charcoal. Embers show where it has cracked, and the ends of his coat are still going."""
    a, b = c.a, c.b; up, fwd, neck, hip = b['up'], b['fwd'], b['neck'], b['hip']
    a[a == TRIM] = CLOTH
    for along, side in ((1.5, 1.6), (2.5, .8), (3.5, 1.4), (4.5, .4), (5.5, -.4)): c.dot(neck - up * along + fwd * side, TRIM)
    k0, k1 = b['thigh'][0], b['thigh'][1]
    for t, side in ((.45, .5), (.65, -.5), (.85, .4)): c.dot(k0 + (k1 - k0) * t + V(side, 0), TRIM)
    for hand in ('far', 'near'): c.dot(b[hand][2], TRIM)


DRESS = {'plain wax': wax, 'beeswax': beeswax, 'bell ringer': ringer, 'moth cloak': moth, 'burnt out': burnt}
def char(h):
    """The top of his head burnt away to a black, ragged edge with embers in it."""
    h = h.copy(); return h


WORN = {}
def worn(n, outfit):
    """His body and his head in an outfit: ((pixels, on the rig's field), (head pixels, x, y))."""
    if (n, outfit) not in WORN:
        head, hx, hy = head_of(F[n]); head = head.copy(); body = F[n].a
        if outfit in DRESS:
            c = Cloth(n); DRESS[outfit](c); on = c.over > 0; body = np.where(on, c.over, c.a)
            head[on[hy + GY:hy + GY + 8, hx + CX:hx + CX + 8]] = 0
            if outfit == 'burnt out': head = char(head)
        WORN[n, outfit] = body, (head, hx, hy)
    return WORN[n, outfit]
