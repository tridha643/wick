"""Slashes, by the rules in FEEL.md: the trail runs from the blade's last tip to its next, it is white-hot on the outside and at the head,
its body is colour 2, its tail colour 1 on fire palettes (burnt orange) and 2 on steel ones. It ends by the tail catching up with the head. No dither."""
import numpy as np
def path(pts, n=240):
    """A smooth line through points, evenly stepped."""
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack([*o, P[-2:-1]]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; return np.stack([np.interp(np.linspace(0, l[-1], n), l, o[:, k]) for k in (0, 1)], 1)
def trail(q, t0, t1, thick, side=1, fire=True, white=.4, head=.34, lines=True, point=2):
    """The part t0..t1 of a path as a crescent. The path is its outer, leading edge; it thickens inwards (`side` 1: to the right of travel) towards the head.
    Returns (picture, x, y) round the same origin as the path."""
    n = len(q); s = q[int(t0 * (n - 1)):int(t1 * (n - 1)) + 1]; x0, y0 = np.floor(s.min(0) - thick - 3).astype(int); x1, y1 = np.ceil(s.max(0) + thick + 3).astype(int)
    Y, X = np.mgrid[y0:y1, x0:x1] + .5; d = np.gradient(s, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    dx, dy = X[..., None] - s[:, 0], Y[..., None] - s[:, 1]; k = (dx * dx + dy * dy).argmin(-1); u = k / (len(s) - 1)
    ax, ay = np.take_along_axis(dx, k[..., None], 2)[..., 0], np.take_along_axis(dy, k[..., None], 2)[..., 0]; tx, ty = d[k, 0], d[k, 1]
    inward = (-ty * ax + tx * ay) * side; along = tx * ax + ty * ay
    w = thick * np.clip(u, 0, 1) ** .8 * np.sqrt(np.clip((1.0 - u) / head, 0, 1)); w = np.maximum(w, 1.0 * (u > .02))                  # thin to nothing at the tail, a point at the head
    m = (inward > -.6) & (inward < w) & (np.abs(along) < 1.2); a = np.zeros(X.shape, np.uint8); f = inward / np.maximum(w, .01)
    a[m] = 2; a[m & ((f < white + .16 * np.clip((u - .55) / .45, 0, 1)) & (u > .22))] = 3
    if fire: a[m & (u < .2)] = 1; a[m & (f > .84) & (w > 4)] = 1
    else: a[m & (f > .86) & (w > 5)] = 1
    if lines and thick > 6:                                                                                                                # what is left of the blade's own streaks, only in the tail half
        for back, end in ((.52, .5), (.74, .62)): a[m & (np.abs(inward - w * back) < .5) & (u < end) & (u > .12)] = 0
    return a, x0, y0
def cut(pts, thick, side=1, fire=True, keep=(0, .4, .72), slim=(1, .74, .46)):
    """The three pictures: all of it at once, then the tail catching up."""
    q = path(pts); return [trail(q, t, 1, thick * k, side, fire) for t, k in zip(keep, slim)]
class P_:
    def __init__(s, a): s.a = a; s.h, s.w = a.shape
# Where the hero's blade tip is when each move starts, and where it is when the slash is over and the blade is seen again, from fighter's poses.
SWEEP = dict(slash_a=([(-7, -39), (10, -40), (25, -32), (31, -17), (25, -1)], 1), slash_b=([(18, 1), (30, -8), (32, -24), (15, -36)], -1),
             slash_c=([(-20, -33), (-10, -45), (10, -48), (32, -38), (41, -18), (29, 0)], 1), up=([(23, -19), (23, -36), (8, -49), (-9, -47), (-18, -35)], -1), down=([(-15, -6), (-9, 7), (3, 12), (13, 8), (17, -3)], -1))
def swing(move, thick, fire=True, reach=1.0, side=None, **k):
    """A move's slash as (picture, x, y) three times. `reach` pushes the middle of the path out and leaves both ends on the blade's tip."""
    pts, sd = SWEEP[move]; c = np.array([4., -18.]) if move != 'down' else np.array([1., -6.]); n = len(pts); o = []
    for i, p in enumerate(pts): w = np.sin(np.pi * i / (n - 1)); o.append(tuple(c + (np.array(p, float) - c) * (1 + (reach - 1) * w)))
    return [(P_(a), x, y) for a, x, y in cut(o, thick, sd, fire, **k)]
