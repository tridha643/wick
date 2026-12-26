"""A small posable skeleton, rendered flat at pixel size with a dark outline round every part, then tidied.
One Rig serves every outfit, weapon class and new character: change its proportions, thicknesses and trailing cloth.
Characters face right. Angles are degrees from straight down, positive forward; the torso's is from straight up.
The feet stand on y = 0 and up is negative. Colours: 1 outline, 2 light, 3 dark."""
from dataclasses import dataclass
from kit import np
from hero_round import dil, smooth
W, H, CX, GY = 72, 72, 36, 52
D = np.radians
V = lambda x, y: np.array([x, y], float)
down = lambda ang, L: V(np.sin(D(ang)) * L, np.cos(D(ang)) * L)


def blobs(m, near):
    """The connected parts of a mask, by 4 or 8 neighbours."""
    left = {tuple(p) for p in np.argwhere(m)}; out = []
    step = [(0, 1), (1, 0), (0, -1), (-1, 0)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if near == 8 else [])
    while left:
        todo = [left.pop()]; b = np.zeros_like(m)
        while todo:
            y, x = todo.pop(); b[y, x] = True
            for dy, dx in step:
                if (y + dy, x + dx) in left: left.discard((y + dy, x + dx)); todo.append((y + dy, x + dx))
        out.append(b)
    return out


class Fig:
    """One frame: its pixels in `a`, plus the anchors other sprites hang from, relative to the feet."""
    def __init__(s):
        s.a = np.zeros((H, W), np.uint8); s.scarf = False
        s.Y, s.X = np.mgrid[0:H, 0:W]
        s.X, s.Y = s.X + .5 - CX, s.Y + .5 - GY
        s.hand = s.palm = s.neck = (0, -7); s.head = ((0, -7), 0, None); s.aim = s.aim2 = s.look = s.bones = None

    def limb(s, pts, r0, r1):
        """A chain of tapering capsules."""
        m = np.zeros((H, W), bool)
        n = len(pts) - 1
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            d = b - a; L = max(1e-6, d @ d)
            t = np.clip(((s.X - a[0]) * d[0] + (s.Y - a[1]) * d[1]) / L, 0, 1)
            r = r0 + (r1 - r0) * (i + t) / n
            m |= (s.X - a[0] - t * d[0]) ** 2 + (s.Y - a[1] - t * d[1]) ** 2 < r * r
        return m

    def poly(s, pts):
        """A convex polygon."""
        m = np.ones((H, W), bool); n = len(pts)
        area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            c = (b[0] - a[0]) * (s.Y - a[1]) - (b[1] - a[1]) * (s.X - a[0])
            m &= (c >= 0) if area > 0 else (c <= 0)
        return m

    def put(s, m, c, over=True):
        """Fills m and outlines it; `over` = False leaves whatever is already drawn, so the part merges with it."""
        e = dil(m) & ~m
        s.a[e if over else e & (s.a == 0)] = 1
        s.a[m] = c

    def rim(s, m, dx, dy, part=None, c=2):
        """A one-pixel catch of light on the edge of m that faces (dx, dy)."""
        e = m & ~np.roll(m, (-dy, -dx), (0, 1))
        s.a[e if part is None else e & part] = c

    def clean(s):
        """What a pixel artist tidies first: stray pixels, pinholes and outline that borders nothing."""
        a = s.a
        for _ in range(2):
            b = np.pad(a, 1)
            n = [b[:-2, 1:-1], b[2:, 1:-1], b[1:-1, :-2], b[1:-1, 2:]]
            fill = sum((q > 1).astype(int) for q in n)
            a[(a > 1) & (fill == 0)] = 1
            a[(a == 0) & (sum((q > 0).astype(int) for q in n) == 4)] = 1
            if s.scarf: a[(a == 2) & (sum((q == 2).astype(int) for q in n) == 0) & (fill >= 3)] = 3
        if not s.scarf:
            # Inner lines only where they say something: specks of cloth walled in by edge light, and stubs of line, melt into the suit.
            for _ in range(2):
                inside = (a == 1) & ~dil(a == 0)
                for m in blobs(a == 3, 4):
                    if m.sum() <= 5: a[dil(m) & inside] = 3
                inside = (a == 1) & ~dil(a == 0)
                for m in blobs(inside, 8):
                    if m.sum() <= 2 and not (dil(dil(m)) & (a == 1) & ~m & ~inside).sum() > 3: a[m] = 3
        a[(a == 1) & ~dil(a > 1)] = 0

    def touch(s, *px):
        """Hand edits: (x, y, colour) relative to the feet."""
        for x, y, c in px: s.a[y + GY, x + CX] = c


def wrapped(g, f, P, up, fwd, neck, fl, nl, fa, na, tail, behind):
    """A loose coat and a scarf that trails from the neck in two strands. Colours: 1 outline, 2 light, 3 dark."""
    fist = lambda l, r: f.limb([l[2], l[2] + (l[2] - l[1]) * .22], r, r - .1)
    # Back to front: far arm, far leg, cloth, near leg, coat, collar wrap, near arm.
    f.put(f.limb(fa, g.arm - .15, .95), 3); f.a[fist(fa, 1.15)] = 2
    f.put(f.limb(fl[:3], g.leg - .4, .95) | f.limb(fl[2:], .95, .75), 3)
    for k in (0, 1) if tail else ():
        q = [neck - fwd * 1.6 + up * .2]
        for n, (a, L) in enumerate(tail): q.append(q[-1] + down(a + (0 if k else 16 - 4 * n), L * (.8 if k else 1.12)))
        m = f.limb([np.array(p) for p in smooth([tuple(p) for p in q], 5)], g.cloth, .55)
        f.put(m, 2 if k else 3)
        if k: f.a[m & ~np.roll(m, -1, 0) & np.roll(m, 1, 0)] = 3
    m = f.limb(nl[:3], g.leg, 1.05) | f.limb(nl[2:], 1.05, .85)
    f.put(m, 3); f.rim(m, 1, 0, f.limb(nl[:2], 2.2, 1.6))
    m = f.poly([neck - fwd * (g.chest + .3) - up * .6, neck - fwd * 1.5 + up * .5, neck + fwd * (g.chest - .5) + up * .3, neck + fwd * g.chest - up * 1.4,
                P + up * 2.4 + fwd * 1.9, P + fwd * 2.4 - up * 1.6, P - fwd * g.hem - up * 2.2, P + up * 2.4 - fwd * 1.8])
    f.put(m, 3); f.rim(m, 1, 0, f.poly([neck - fwd - up, neck + fwd * 4 - up, P + fwd * 4 + up * 1.5, P + up * 1.5]))
    f.put(f.limb([neck - fwd * 1.9 + up * .5, neck + fwd * 1.8 + up * .1], 1.15, 1.15), 2)
    m, h = f.limb(na, g.arm, 1.0), fist(na, 1.2)
    if behind:
        back = np.zeros_like(f.a); back[dil(m)] = 1; back[m] = 3; back[h] = 2; f.a = np.where(f.a > 0, f.a, back)
    else: f.put(m, 3); f.put(h, 2)


def tailored(g, f, P, up, fwd, neck, fl, nl, fa, na, tail, behind, cross=False):
    """A suit: square shoulders, a nipped waist, a shirt front with a thin tie, and jacket tails that flap from the waist.
    Colours: 1 edge light, 2 shirt white, 3 cloth. Hands are one tone, set off by a white cuff."""
    unit = lambda v: v / max(1e-6, np.hypot(*v))
    def sleeve(l, r, over=True):
        d = unit(l[2] - l[1])
        f.put(f.limb([l[0], l[1], l[2] - d * .6], r, r - .2), 3, over)
        for k in (1.3, 2.1): f.a[f.limb([l[2] + d * k, l[2] + d * (k + .1)], 1.0, 1.0)] = 1
        f.a[f.limb([l[2] + d * .25, l[2] + d * .3], .8, .8)] = 2
    if not cross: sleeve(fa, 1.15)
    f.put(f.limb(fl[:3], 1.45, .95) | f.limb(fl[2:], .95, .8), 3)
    if tail:
        m = np.zeros_like(f.a, bool)
        for k in (0, 1):
            q = [P - fwd * (1.5 if k else .3) + up * 1.8]
            for n, (a, L) in enumerate(tail): q.append(q[-1] + down((a if a < -130 else max(-108, a * .85)) + (-4 if k else 14), L * (.6 if k else .5)))
            m |= f.limb([np.array(p) for p in smooth([tuple(p) for p in q], 5)], 1.7, .75)
        f.put(m, 3)
    f.put(f.limb(nl[:3], 1.6, 1.0) | f.limb(nl[2:], 1.0, .85), 3)
    waist, hem = P + up * 2.9, P - up * .9
    jacket = f.poly([neck - fwd * 3.4 - up * .9, neck - fwd * 2.7 + up * .1, neck + fwd * 2.8 + up * .1, neck + fwd * 3.3 - up * 1.1, waist + fwd * 1.9, waist - fwd * 1.8])
    jacket |= f.poly([waist - fwd * 1.8, waist + fwd * 1.9, hem + fwd * 2.2, hem - fwd * 2.3])
    f.put(jacket, 3, False)
    # Shirt front, stamped a row at a time so the tie stays one clean dark line. Bent double, only a sliver of white is left to see.
    lean = up[1] > -.88
    for n in range(4 if lean else 6):
        c = neck + up * (.5 - n) + fwd * (1.9 if lean else 1.35 if n else 1.0)
        x, y = int(np.floor(c[0])) + CX, int(np.floor(c[1])) + GY
        if lean:
            f.a[y, x] = 2; f.a[y, x - 1] = 3
            if n == 0: f.a[y, x - 1] = f.a[y - 1, x] = 2
            continue
        for k in (-1, 1) if n < 5 else ():
            if n < 4 or k > 0: f.a[y, x + k] = 2
        f.a[y, x] = 2 if n == 0 else 3
    if behind:
        old = f.a.copy(); f.a[:] = 0; sleeve(na, 1.25); f.a = np.where(old > 0, old, f.a)
    else: sleeve(na, 1.25)
    if cross: sleeve(fa, 1.15)


@dataclass
class Rig:
    torso: float = 7.5
    thigh: float = 5.6
    shin: float = 6
    upper: float = 4.4
    fore: float = 4.8
    leg: float = 1.8        # near thigh thickness
    arm: float = 1.3
    chest: float = 2.7      # shoulder half-width
    hem: float = 2.9        # how far the coat flares at the back
    cloth: float = 1.5      # the trailing cloth's thickness where it starts
    drop: float = 1.2       # how far below the neck the arms hang
    reach: float = 1.0      # the far shoulder, in front of the spine
    back: float = .6        # the near shoulder, behind it
    neck: float = 3.2       # from the neck to the middle of the head
    style: object = None    # how the skeleton is dressed: `wrapped` (coat and scarf) or `tailored` (suit)

    def pose(g, torso=12, near=(25, -10), far=(-15, -35), arm=(-40, -20), off=(30, 80), y=None, x=0, lift=0, head=0,
             tail=((-60, 4), (-40, 4), (-20, 4)), aim=None, aim2=None, look='open', behind=False, cross=False, foot=(0, 0), fix=()):
        """near, far: thigh and shin. arm: the weapon arm, on our side. off: the other. tail: the trailing cloth's links.
        Without `y` the pelvis is set so that the lower foot stands on the ground; `lift` raises it.
        behind: the near arm passes behind him. cross: the far arm passes in front of his chest."""
        f = Fig()
        legs = []
        for th, sh in (near, far):
            k = down(th, g.thigh); legs.append((k, k + down(sh, g.shin)))
        P = V(x, -(max(l[1][1] for l in legs) + 1.4) - lift if y is None else -y)
        up = V(np.sin(D(torso)), -np.cos(D(torso))); fwd = V(-up[1], up[0])
        neck = P + up * g.torso
        def leg(l, dx, ft):
            hip = P + fwd * dx
            return [hip, hip + l[0], hip + l[1], hip + l[1] + V(np.cos(D(ft)), np.sin(D(ft))) * 1.9]
        def arm_(angs, dx):
            sh = neck - up * g.drop + fwd * dx; e = sh + down(angs[0], g.upper)
            return [sh, e, e + down(angs[1], g.fore)]
        fa, na = arm_(off, g.reach), arm_(arm, -g.back)
        (g.style or wrapped)(g, f, P, up, fwd, neck, leg(legs[1], .6, foot[1]), leg(legs[0], -.4, foot[0]), fa, na, tail, behind, **({'cross': True} if cross else {}))
        f.scarf = (g.style or wrapped) is wrapped
        f.clean(); f.touch(*fix)
        r = lambda p: (int(np.floor(p[0] + .5)), int(np.floor(p[1] + .5)))
        grip = lambda l: l[2] + (l[2] - l[1]) / np.hypot(*(l[2] - l[1])) * 1.7      # the fist, just past the wrist
        f.hand, f.palm, f.neck = r(grip(na)), r(grip(fa)), r(neck)
        f.head = (r(neck + up * g.neck + V(head * .05, 0)), head + torso * .35, 0)
        f.aim, f.aim2, f.look = aim, aim2, look
        f.bones = dict(hip=P, up=up, fwd=fwd, neck=neck, far=fa, near=na, thigh=leg(legs[0], -.4, foot[0]), tail=tail)
        return f


def blade(ang, length=10, ball=1.6, ink=True):
    """A straight blade along `ang` (0 right, 90 down) with a ball for a pommel. The grip is left clear, so the fist shows through it.
    Returns pixels {(x, y): colour} round the hand: 1 outline, 2 steel, 3 light."""
    c, s = np.cos(D(ang)), np.sin(D(ang))
    px = {}
    for y in range(-18, 19):
        for x in range(-18, 19):
            u, v = x * c + y * s, -x * s + y * c
            if .6 < u < length + .5 and abs(v) < (1.05 if u < length * .62 else .62): px[x, y] = 3 if v * (1 if c >= 0 else -1) < -.1 or u > length - 1 else 2
            if (u + 2.3) ** 2 + v * v < ball ** 2: px[x, y] = 3 if v * (1 if c >= 0 else -1) < .5 else 2
    if ink:
        for x, y in list(px):
            for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k = (x + q[0], y + q[1])
                if k not in px and k[0] ** 2 + k[1] ** 2 > 1.2: px[k] = 1
    return px
