"""Tools for drawing a blade's strokes: weapons turned to any angle, sweeps, rings, lines, and the packing into sprites.

Coordinates are whole pixels from his feet, x forward and y down, so the floor is y = 0; only the middles of arcs may be between two. Angles are degrees from level ahead, down
positive. A picture has a solid part, which is what hurts, and a faint one, which may go past it: trails, sparks, smoke.
Steel wears the blade's own tint, fire the FIRE palette. 1 dark, 2 body, 3 light."""
import math
import numpy as np

W, H, OX, OY = 192, 144, 72, 100
Y, X = np.mgrid[0:H, 0:W]; X = X - OX + .5; Y = Y - OY + .5
CHECK = (np.floor(X).astype(int) + np.floor(Y).astype(int)) % 2 == 0
rad = math.radians


def blank(): return np.zeros((H, W), np.uint8)
def at(p, ang, d): return p[0] + math.cos(rad(ang)) * d, p[1] + math.sin(rad(ang)) * d


class Pic:
    def __init__(s): s.steel, s.fire, s.steel_faint, s.fire_faint = blank(), blank(), blank(), blank(); s.ang = 0; s.blade = blank() > 0

    def layer(s, faint, fire): return getattr(s, ('fire' if fire else 'steel') + ('_faint' if faint else ''))
    def ink(s, m, c, faint=False, fire=False, over=True):
        a = s.layer(faint, fire); m = m if over else m & (a == 0); a[m] = c[m] if isinstance(c, np.ndarray) else c

    # ---- lines and shapes ----
    def line(s, p, q, c=3, w=.5, faint=False, fire=False, dash=None):
        p = (p[0] + .5, p[1] + .5); q = (q[0] + .5, q[1] + .5); d = np.array(q, float) - p; L = max(1e-6, d @ d); t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / L, 0, 1)
        m = (X - p[0] - t * d[0]) ** 2 + (Y - p[1] - t * d[1]) ** 2 <= w * w + .02
        if dash: m &= (t * math.sqrt(L) + dash[2] if len(dash) > 2 else t * math.sqrt(L)) % (dash[0] + dash[1]) < dash[0]
        s.ink(m, c, faint, fire)

    def path(s, pts, c=3, w=.5, faint=False, fire=False, dash=None):
        """A curve through points, w its half thickness: a number, or one for each end."""
        pts = [np.array(p, float) + .5 for p in pts]; w0, w1 = w if isinstance(w, tuple) else (w, w)
        seg = [np.hypot(*(b - a)) for a, b in zip(pts, pts[1:])]; whole = sum(seg); gone = 0
        for a, b, L in zip(pts, pts[1:], seg):
            for k in range(int(L * 3) + 1):
                u = k / 3; f = min(1, (gone + u) / whole)
                if dash and (gone + u) % (dash[0] + dash[1]) >= dash[0]: continue
                x, y = a + (b - a) * min(1, u / L if L else 0); r = w0 + (w1 - w0) * f
                s.ink((X - x) ** 2 + (Y - y) ** 2 <= max(r, .5) ** 2 + .02, c, faint, fire)
            gone += L

    def sweep(s, c, r, a0, a1, w=6., tail=.35, squash=1., tilt=0, thin=1.2, body=2, faint=False, fire=False, core=True):
        """What a blade's end cuts out of the air going from angle a0 to a1 round c: r outside, w thick at the front and nothing at
        the back. The last `tail` of it is only dots."""
        dx, dy = X - c[0], Y - c[1]; ct, st = math.cos(rad(tilt)), math.sin(rad(tilt)); u, v = dx * ct + dy * st, (-dx * st + dy * ct) / squash
        R = np.hypot(u, v); A = np.degrees(np.arctan2(v, u)); span = a1 - a0
        t = ((A - a0) * np.sign(span)) % 360 / abs(span); on = (t <= 1)
        th = w * np.clip(t, 0, 1) ** thin; band = on & (R <= r) & (R >= r - np.maximum(th, .9))
        solid = band & (t >= tail); a = np.zeros_like(s.steel); a[solid] = body
        if core: a[solid & (R >= r - np.maximum(th * .45, .9))] = 3
        s.ink(a > 0, a, faint, fire)
        s.ink(band & (t < tail) & (CHECK | (t > tail * .6)), body, True, fire)

    def moon(s, c, r, a0, a1, w, solid=None, squash=1., tilt=0, peak=.6, warm=0, eaten=0., tip=0., white=.55):
        """A crescent from a0 to a1, w thick where it's thickest, `peak` of the way along: white outside, the blade's own tint inside.
        Only what lies between the angles `solid` hurts. `warm`: a lick of his flame that thick behind it. `eaten`: how much of the
        way from a0 on has gone already. `white`: how much of it is white."""
        dx, dy = X - c[0], Y - c[1]; ct, st = math.cos(rad(tilt)), math.sin(rad(tilt)); u, v = dx * ct + dy * st, (-dx * st + dy * ct) / squash
        R = np.hypot(u, v); span = a1 - a0; t = ((np.degrees(np.arctan2(v, u)) - a0) * np.sign(span)) % 360 / abs(span); on = (t <= 1) & (t >= eaten)
        q = np.where(t < peak, t / peak, (1 - t) / (1 - peak)); th = np.maximum(w * np.sin(np.clip(q, 0, 1) * math.pi / 2) ** .8, tip or .9)
        if eaten: th = th * np.clip((t - eaten) / .2, .01, 1)
        band = on & (R <= r) & (R > r - th)
        hurts = band if solid is None else band & (((np.degrees(np.arctan2(v, u)) - min(solid)) % 360) <= abs(solid[1] - solid[0]))
        a = np.where(R > r - np.maximum(th * white, .9), 3, 2).astype(np.uint8); s.ink(band & ~hurts, a, True); s.ink(hurts, a)
        if warm:
            k = np.clip((t - .12) / .3, 0, 1) * np.clip((.8 - t) / .25, 0, 1); lick = on & (R <= r - th) & (R > r - th - warm * k - .01) & (k > 0)
            s.ink(lick, np.where(R > r - th - warm * k * .4, 3, np.where(R > r - th - warm * k * .75, 2, 1)).astype(np.uint8), True, True)

    def leaf(s, p, q, w, bow=0., peak=.5, hurts=None, fire=False, faint=False, cut=(0., 1.), edge=1, core=.5):
        """A slash from p to q, w thick at `peak` of the way and nothing at its ends, bent `bow` to the left of its way. Its white is
        on the left, `core` of it. `cut`: the part of the way that's left. `hurts`: the box outside which it's faint."""
        d = np.array(q, float) - p; L = np.hypot(*d); d /= L; dx, dy = X - p[0] - .5, Y - p[1] - .5; t = (dx * d[0] + dy * d[1]) / L; v = dx * d[1] - dy * d[0] - bow * 4 * t * (1 - t)
        on = (t >= cut[0]) & (t <= cut[1]) & (t > 0) & (t < 1);
        k = np.clip(np.where(t < peak, t / peak, (1 - t) / (1 - peak)), 0, 1); th = np.maximum(w * np.sin(k * math.pi / 2) ** .9, 1.)
        for end, gone in ((t - cut[0], cut[0] > 0), (cut[1] - t, cut[1] < 1)): th = th * np.clip(end / .16, .01, 1) if gone else th
        m = on & (np.abs(v) <= th / 2)
        a = np.where(v > th * (.5 - core) - .01, 3, 2).astype(np.uint8)
        if fire: a = np.where(v > th * .1, 3, np.where(v > -th * .25, 2, 1)).astype(np.uint8)
        far = m if hurts is None else m & ~((X > hurts[0]) & (X < hurts[1] + 1) & (Y > hurts[2]) & (Y < hurts[3] + 1))
        if faint: s.ink(m, a, True, fire, over=False); return
        if hurts is not None: s.ink(far, a, True, fire)
        s.ink(m & ~far if hurts is not None else m, a, False, fire)

    def tongues(s, c, r, a0, a1, w, n, lean=14, k=0., squash=1., hurts=None, front=.4):
        """Fire dragged round c from a0 to a1: a band w deep inside r whose back edge breaks up into n licks. `k`: how far it has burned away."""
        dx, dy = X - c[0], (Y - c[1]) / squash; R = np.hypot(dx, dy); span = a1 - a0; t = ((np.degrees(np.arctan2(dy, dx)) - a0) * np.sign(span)) % 360 / abs(span); on = t <= 1
        deep = r - R; saw = (t * n + deep / lean) % 1; full = np.sin(np.clip(t, 0, 1) * math.pi) ** .6; reach = np.maximum(w * full * (1 - k * .5) * (.5 + .7 * saw), 1.5)
        m = on & (deep >= k * w * .35) & (deep <= reach) & (saw > k * .75)
        a = np.where(deep < reach * front, 3, np.where(deep < reach * .8, 2, 1)).astype(np.uint8); there = m & (False if hurts is None else ((np.degrees(np.arctan2(dy, dx)) - hurts[0]) % 360) <= hurts[1] - hurts[0])
        s.ink(m & ~there, a, True, True, over=False); s.ink(there, a, False, True, over=False)

    def arc(s, c, r, a0, a1, w=.8, c_=3, faint=False, fire=False, squash=1., dash=None, tilt=0):
        """A thin piece of a ring. dash = (on, off) in degrees."""
        dx, dy = X - c[0], Y - c[1]; ct, st = math.cos(rad(tilt)), math.sin(rad(tilt)); u, v = dx * ct + dy * st, (-dx * st + dy * ct) / squash
        R = np.hypot(u, v); t = (np.degrees(np.arctan2(v, u)) - a0) % 360
        m = (np.abs(R - r) <= w / (1 if squash > .6 else 1)) & (t <= a1 - a0)
        if dash: m &= t % (dash[0] + dash[1]) < dash[0]
        s.ink(m, c_, faint, fire)

    def dots(s, *pts, faint=True, fire=False):
        for x, y, c in pts: s.layer(faint, fire)[int(y) + OY, int(x) + OX] = c

    def edge(s):
        """A dark line round everything."""
        for lay in (s.steel, s.steel_faint):
            m = lay > 0; e = np.zeros_like(m); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]; lay[e & ~m & (s.steel == 0)] = 1

    def glint(s, x, y, n=3, faint=True, fire=False, c=3):
        """A four-pointed star, n long."""
        a = s.layer(faint, fire); x, y = int(math.floor(x)), int(math.floor(y))
        for k in range(-n, n + 1):
            v = c if abs(k) < n else 2; a[y + OY + k, x + OX] = v; a[y + OY, x + OX + k] = v
        if n > 3:
            for i in (-1, 1):
                for j in (-1, 1): a[y + OY + i, x + OX + j] = 2

    # ---- a thing held at p, turned by ang: shape(u, v) gives colours, u along it and v across, v < 0 the lit side ----
    def thing(s, shape, p, ang, flip=False, size=1., outline=True, faint=False, fire=False, sharp=False):
        """`sharp`: its outline cuts through what's white behind it too."""
        s.ang = ang; ca, sa = math.cos(rad(ang)), math.sin(rad(ang)); dx, dy = (X - p[0] - .5) / size, (Y - p[1] - .5) / size
        u, v = dx * ca + dy * sa, -dx * sa + dy * ca
        a = shape(u, -v if flip else v).astype(np.uint8); lay = s.layer(faint, fire)
        if outline:
            m = a > 0; e = np.zeros_like(m); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
            lay[e & ~m & (sharp | (lay != 3))] = 1
        lay[a > 0] = a[a > 0]; s.blade |= a > 0



# ---- into sprites ----
def on_a_line(spots): return max([sum(1 for _, y in spots if y <= q < y + 16) for q in range(-20, H)] or [0])
def strips(m):
    """Every way to cover a mask with 8x16 sprites: columns share one offset, and each column starts at its own ink."""
    if not m.any(): return [[]]
    ys, xs = np.nonzero(m); ways = []
    for o in range(8):
        out = []
        for c in range((xs.min() + o) // 8 * 8 - o, xs.max() + 1, 8):
            col = m[:, max(0, c):c + 8].any(1); y = 0
            while col[y:].any(): y += int(np.argmax(col[y:])); out.append((c, y)); y += 16
        ways.append(out)
    return ways
def rows_of(m):
    """The same in rows of one height, which share no line: worth a sprite more where lines are full."""
    if not m.any(): return []
    ys, xs = np.nonzero(m); y1, x1 = ys.max() + 1, xs.max() + 1
    return [[(x, y) for y in range(ys.min() // 2 * 2 - v, y1, 16) for x in range((xs.min() + o) // 8 * 8 - o, x1, 8) if m[max(0, y):y + 16, max(0, x):x + 8].any()] for v in range(0, 16, 2) for o in range(8)]
def shown(spots, others):
    """Which of them the game leaves in, in this order, on lines the others already take: ten a line, counted in twos."""
    n = others.copy(); out = []
    for _, y in spots:
        band = slice(max(0, y) // 2 * 2, (y + 17) // 2 * 2); out.append(n[band].max() < 10)
        if out[-1]: n[band] += 1
    return out
def under(spots):
    m = np.zeros((H, W), bool)
    for x, y in spots: m[y:y + 16, max(0, x):x + 8] = True
    return m

MOST, A_LINE = 11, 5                                   # sprites in a picture, and on one line of it
def spots_of(q): return [t[:2] for t in q]
def crowd(body=None):
    """Sprites already on each line where he fights: his own, by the width of a pose, and two creatures on the floor."""
    n = np.zeros(H); n[OY - 32:OY - 16] += 2; n[OY - 16:OY] += 4
    if body is not None:
        for y in range(H):
            xs = np.nonzero(body[max(0, y - 6):y + 7].any(0))[0]
            if len(xs): n[y] += (xs[-1] - xs[0]) // 8 + 1
    return n
def settle(spots, a, others):
    """Slides each sprite up or down, as far as its own ink lets it, to where the lines are emptiest."""
    free = np.ones_like(a, bool); reach = []
    for x, y in spots:
        m = np.zeros_like(free); m[y:y + 16, max(0, x):x + 8] = True; m &= free & (a > 0); free &= ~m; ys = np.nonzero(m.any(1))[0]; reach.append((ys[-1] - 15, ys[0]) if len(ys) else (y, y))
    spots = list(spots)
    for _ in range(3):
        for i, (lo, hi) in enumerate(reach):
            own = np.zeros(H)
            for j, (_, y) in enumerate(spots):
                if j != i: own[max(0, y):y + 16] += 1
            n = others + own; full = own >= A_LINE
            spots[i] = (spots[i][0], min(range(lo, hi + 1), key=lambda y: (int(full[max(0, y):y + 16].sum()), float((n[max(0, y // 2 * 2):(y + 17) // 2 * 2] ** 3).sum()), abs(y - spots[i][1]))))
    return spots
def pack(p, others=None):
    """The picture cut into sprites, (x, y, whether it wears FIRE), those with something solid in them first and his flame's last."""
    steel = np.where(p.steel > 0, p.steel, p.steel_faint); fire = np.where(p.fire > 0, p.fire, p.fire_faint); fire = np.where(steel > 0, 0, fire)
    solid = p.steel > 0; ink = lambda m, q: int(m[q[1]:q[1] + 16, max(0, q[0]):q[0] + 8].sum()); firm = lambda q: ink(solid, q) > 0
    # overlapping sprites show the first one's pixels, and a pixel is only ever put in one, so any order looks the same
    # so the blade comes first and what has the least on it last, because a full line leaves out the last
    a = steel; others = crowd() if others is None else others; best = None; order = lambda q: (not firm(q), -min(ink(p.blade, q), 12) // 4, -ink(solid, q), -ink(a > 0, q))
    for cold in [settle(q, steel, others) for q in strips(steel > 0)] + rows_of(steel > 0):
        cold = sorted(cold, key=order); left = np.where(under(cold), 0, fire); lost = int((under(cold) & ~under([q for q, k in zip(cold, shown(cold, others)) if k]) & (steel > 0)).sum())
        for hot in strips(left > 0):
            line = on_a_line(hot + cold); key = (max(0, sum(map(firm, cold)) - MOST), max(0, len(hot + cold) - MOST), line > A_LINE and line, lost // 8, len(cold) + len(hot), lost, -int((left > 0).sum()))
            if best is None or key < best[0]: best = (key, hot, cold)
    _, hot, cold = best; fire = np.where(under(cold), 0, fire); a = steel + fire; n = sum(map(firm, cold))
    hot = [q for q in hot if ink((fire > 0), q) > 3]; spots = [(*q, 0) for q in cold] + [(*q, 1) for q in hot]; spare = 0
    while len(spots) > n and (len(spots) > MOST or on_a_line(spots_of(spots)) > A_LINE):        # only ever something faint, the emptiest first
        full = max(range(-20, H), key=lambda q: sum(y <= q < y + 16 for _, y, _ in spots)); over = [q for q in spots[n:] if len(spots) > MOST or q[1] <= full < q[1] + 16]
        if not over: break
        spots.remove(min(over, key=lambda q: ink(a > 0, q))); spare += 1
    a = np.where(under([t[:2] for t in spots if not t[2]]), steel, np.where(under([t[:2] for t in spots if t[2]]), fire, 0)).astype(np.uint8)
    ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return dict(a=a[y0:y1, x0:x1], x=int(x0 - OX), y=int(y0 - OY), spots=[(int(x - OX), int(y - OY), f) for x, y, f in spots], firm=n, warm=sum(t[2] for t in spots),
                solid=box((p.steel > 1) | (p.fire > 1)), line=on_a_line(spots_of(spots)), spare=spare)
def box(m):
    if not m.any(): return None
    ys, xs = np.nonzero(m); return int(xs.min() - OX), int(xs.max() - OX), int(ys.min() - OY), int(ys.max() - OY)
