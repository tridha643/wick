"""The six outfits he can wear, in the order the engine numbers them, and every pose drawn in each.
A pose keeps its anchors in all six: same hand, same flame, same feet. What changes is the cloth, and the piece he wears at his neck or head.
That piece hangs from the same links as his coat tails (`tail` in fighter.py), so it already knows how fast he goes and which way."""
from fighter import *
from hero_round import smooth
from rig import blobs

SUIT = LOOKS['suit'][0]
BLUE_FIRE = [(3, 6, 22), (8, 20, 31), (28, 31, 31)]
# Name: BODY (1 the edge that catches light, 2 trim, 3 cloth), then FIRE. HEAD never changes, because the points and the smoke wear it too.
OUTFITS = {
    'black suit': (SUIT, FIRE),
    'plain wax': ([(12, 6, 4), (22, 16, 11), (31, 29, 23)], FIRE),
    'beeswax': ([(10, 3, 2), (31, 30, 24), (31, 22, 5)], FIRE),
    'bell ringer': ([(17, 25, 31), (31, 24, 7), (4, 8, 20)], FIRE),
    'moth cloak': ([(21, 12, 23), (28, 22, 20), (10, 4, 14)], FIRE),
    'burnt out': ([(19, 18, 21), (31, 16, 3), (5, 5, 7)], BLUE_FIRE),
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


def trail(n):
    """The links his scarf and the point of his hood hang by: those of his coat tails. Flat out he outruns them, and they lie level on the air with a wave in them."""
    b = bones_of(n)
    if n.startswith('cling'): return tuple((-84 - 13 * np.cos((int(n[-1]) - 3.5) * np.pi / 3 - k * .4), 5) for k in range(3))      # flapping as the coat does, clear of it
    if n != 'dash_6' and (b['up'][1] < -.75 or not n.startswith(('dash', 'bolt', 'blaze', 'leap', 'through'))): return b['tail']
    return tuple((-92 + (a + 114) * .5, 5) for a, _ in b['tail'])
def bent(links, sway): return [(a + sway, L) for a, L in links]


class Cloth:
    """One pose being dressed: `a` is his body, `over` what lies on top of the head too."""
    def __init__(s, n):
        s.n, s.b, s.g = n, bones_of(n), Fig(); s.g.a = s.a = F[n].a.copy(); s.over = np.zeros_like(s.a); s.X, s.Y = s.g.X, s.g.Y
        s.limb = s.g.limb
    def fast(s): return abs(s.b['tail'][0][0]) > 65 or s.n.startswith(AIRBORNE)
    def near(s, p, r): return (s.X - p[0]) ** 2 + (s.Y - p[1]) ** 2 < r * r
    def inside(s): return ~dil(s.a == 0)
    def wrists(s): return s.near(s.b['far'][2], 3.4) | s.near(s.b['near'][2], 3.4)
    def tails(s):
        """Points along his two coat tails, from the waist to the tip, as the rig hangs them."""
        b = s.b; out = []
        for k in (0, 1):
            q = [b['hip'] - b['fwd'] * (1.5 if k else .3) + b['up'] * 1.8]
            for n, (a, L) in enumerate(b['tail']): q.append(q[-1] + heading((a if a < -130 else max(-108, a * .85)) + (-4 if k else 14)) * L * (.6 if k else .5))
            out.append([np.array(p) for p in smooth([tuple(p) for p in q], 5)])
        return out
    def fray(s, by):
        """Notches bitten out of the ends of his coat."""
        ends = np.zeros_like(s.a, bool)
        for t in s.tails(): ends |= s.near(t[-1], 3.2)
        rim = ends & (s.a > 0) & dil(s.a == 0); s.a[rim & ((np.floor(s.X) + np.floor(s.Y) * 2 + by) % 3 == 0)] = 0
    def chain(s, start, links, long=1.):
        q = [start]
        for a, L in links: q.append(q[-1] + heading(a) * L * long)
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


def bare(n):
    """His body without the coat's tails, for the poses the rig drew (sitting was drawn by hand). What would reach past the suit is cut, and gets its outline."""
    if n not in HOW or n.startswith('sit'): return None
    on = F[n].a > 0; a = np.where(on, WICK.pose(**HOW[n] | {'tail': ()}).a, 0); a[(a > EDGE) & dil(~on)] = EDGE; return a


def wax(c, sway=0, long=1.):
    """A candle and nothing else: no shirt, no cuffs. He's modelled by shade, and what runs off him has set in drips."""
    a, b = c.a, c.b; nude = bare(c.n)
    if nude is not None: a[:] = nude
    a[a == TRIM] = CLOTH; a[(a == EDGE) & c.inside() & c.wrists()] = CLOTH
    for m in blobs((a == EDGE) & c.inside(), 8):                             # the suit's seams go too
        a[m] = CLOTH if m.sum() < 4 else TRIM
    low = np.roll(a, -1, 0); back = np.roll(a, 1, 1); top = np.roll(a, 1, 0)
    a[(a == CLOTH) & ((low == EDGE) | (back == EDGE)) & (top != EDGE)] = TRIM
    for side, drops in ((.9, 5), (-1.2, 3)):                                # two runs from the neck
        for k in range(drops): c.dot(b['neck'] - b['up'] * (k + .5) + b['fwd'] * side, TRIM)


def beeswax(c, sway=0, long=1.):
    """Honey, with a striped scarf wound once round his neck and one long end."""
    b = c.b; up, fwd, neck = b['up'], b['fwd'], b['neck']; L = sum(q for _, q in trail(c.n))
    for k in (3, 5): c.dot(neck - up * k + fwd * 2.4, EDGE)
    pts = c.chain(neck - fwd * 1.6 + up * .4, bent(trail(c.n), sway), long * min(1., (15 if L == 15 else 11.5) / L))
    at = c.along(pts); m = c.limb(pts, 1.25, 1.55); c.lay(m, np.where((at.max() - at) % 6 < 3.4, TRIM, EDGE))
    m = c.limb([neck - fwd * 2.4 + up * .7, neck + fwd * 2.3 + up * .3], 1.35, 1.35); c.lay(m, TRIM)


def ringer(c, sway=0, long=1.):
    """A bell ringer's blue coat, brass buttons and clasp, and a hood: up when he's still, blown back on his shoulders at speed."""
    a, b = c.a, c.b; up, fwd, neck = b['up'], b['fwd'], b['neck']
    a[(a == TRIM) & ~c.wrists()] = CLOTH
    for k in (2.5, 4.5, 6.5): c.dot(neck - up * k + fwd * 1.5, TRIM)
    links = bent(trail(c.n)[:2], sway); collar = c.limb([neck - fwd * 2.2 - up * .1, neck + fwd * 1.8 - up * .3], 1.4, 1.1)
    if c.fast(): m = collar | c.limb([neck - fwd * 2.2 + up * .8, neck - fwd * 3.4 - up * .6], 1.9, 1.7) | c.limb(c.chain(neck - fwd * 3, links, .5 * long), 1.7, 1.1)
    else:
        back = V(*F[c.n].head[0]) - fwd * 2.7
        m = collar | c.limb([back + up * 1.7 + fwd * .4, back - up * .6, neck - fwd * 1.5 - up * .4], 1.35, 1.7) | c.limb(c.chain(back + up * 1.2 - fwd * .6, links, .6 * long), 1.3, .5)
    c.lay(m, CLOTH); c.over[c.near(neck + fwd * 2.2 - up * .4, 1.1)] = TRIM


def moth(c, sway=0, long=1.):
    """A moth's cloak: a ragged pale ruff that the air combs, a pale eye on the coat tail, and a torn hem."""
    a, b = c.a, c.b; up, fwd, neck = b['up'], b['fwd'], b['neck']
    a[(a == TRIM) & ~c.wrists()] = CLOTH
    c.fray(0)
    for t in c.tails(): c.dot(t[len(t) * 3 // 4], TRIM)
    wind = heading(b['tail'][0][0] + sway); m = np.zeros_like(a, bool)
    for k in range(-4, 5):                                                   # tufts, all bent the way the air goes
        root = neck + fwd * k * .7; out = unit(fwd * k * .5 - up * 1.1 + wind * .9); m |= c.limb([root, root + out * (3.6 if k % 2 else 2.4)], .95, .45)
    m |= c.limb([neck - fwd * 2.4, neck + fwd * 2.2], 1.2, 1.2); c.over[m] = TRIM
    for k in (-2, 0, 2): p = neck + fwd * k * 1.1 - up * .6 + wind * .6; c.over[c.near(p, .72)] = CLOTH
    if c.n not in SHELL: h, x, y = head_of(F[c.n]); c.over[y + GY:y + GY + 8, x + CX:x + CX + 8][h > 0] = 0      # his chin stays clear of it


def burnt(c, sway=0, long=1.):
    """Charcoal. Embers show where it has cracked, and the ends of his coat are still going."""
    a, b = c.a, c.b; up, fwd, neck, hip = b['up'], b['fwd'], b['neck'], b['hip']
    a[a == TRIM] = CLOTH
    for along, side in ((1.5, 1.6), (2.5, .8), (3.5, 1.4), (4.5, .4), (5.5, -.4)): c.dot(neck - up * along + fwd * side, TRIM)
    c.fray(1)
    for k, t in enumerate(c.tails()): c.dot(t[-3 - k], TRIM); c.dot(t[-1], TRIM)
    k0, k1 = b['thigh'][0], b['thigh'][1]
    for t, side in ((.45, .5), (.65, -.5), (.85, .4)): c.dot(k0 + (k1 - k0) * t + V(side, 0), TRIM)
    for hand in ('far', 'near'): c.dot(b[hand][2], TRIM)


DRESS = {'plain wax': wax, 'beeswax': beeswax, 'bell ringer': ringer, 'moth cloak': moth, 'burnt out': burnt}
def char(h):
    """The crown of his head, where the flame's light soaked into the wax, burnt black, with embers along the edge of what's left."""
    crown = h == 3; edge = crown & dil(h == 2); Y, X = np.mgrid[0:8, 0:8]; h = h.copy(); h[crown] = 1; h[edge & ((X + Y) % 3 != 0)] = 3; return h


def price(n, sway, long):
    """How far a shape is from its natural one. What the air lifts mustn't hang, and what hangs mustn't float."""
    end = lambda q: sum(np.cos(D(a)) * L for a, L in q) / sum(L for _, L in q)     # 1 straight down, -1 straight up
    links = trail(n); was, now = end(links), end(bent(links, sway))
    return abs(sway) / 15 + (1 - long) * 34 + 150 * (was < -.15 and now > -.1 or was > .4 and now < .1)
BENDS = [(s, l) for l in (1., .8, .6, .4) for s in (0, 10, -10, 20, -20, 32, -32)]


def shape(n, outfit, sway=0, long=1.):
    """What he wears in one shape, before anything is cut: the pose being dressed."""
    c = Cloth(n); DRESS[outfit](c, sway, long); _, hx, hy = head_of(F[n])
    if n not in SHELL: c.over[:hy + GY, hx + CX - 1:hx + CX + 9] = 0                # his flame stays clear: it's his health
    if n.startswith('roll'): c.over[:GY - 14] = 0
    if not n.startswith(AIRBORNE): c.over[GY:] = 0
    return c


def tucked(c, room):
    """What lies on top of him, as far as his sprites reach (`room`). What's cut off from his neck goes, and a cut end gets its outline."""
    over = np.where(room, c.over, 0); neck = c.near(c.b['neck'], 3.5)
    for m in blobs(over > 0, 8):
        if not (m & neck).any(): over[m] = 0
    over[(over > EDGE) & dil(~room & (c.a == 0))] = EDGE; return over


def dressed(n, outfit, bend=(0, 1.), room=np.ones((H, W), bool)):
    """His body and his head in an outfit: (pixels on the rig's field, (head pixels, x, y))."""
    head, hx, hy = head_of(F[n]); head = head.copy()
    if outfit not in DRESS: return F[n].a, (head, hx, hy)
    c = shape(n, outfit, *bend); over = tucked(c, room); on = over > 0
    if n not in SHELL: head[on[hy + GY:hy + GY + 8, hx + CX:hx + CX + 8]] = 0
    if outfit == 'burnt out': head = char(head)
    return np.where(on, over, c.a), (head, hx, hy)
