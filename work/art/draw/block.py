"""Our own block lettering: every letter is one solid slab, opened only by thin even slits, quarter-round corners and dots, so a word packs into a rectangle.
A letter is (width against height, slits, rounded corners, pieces cut away). Everything is in fractions of the slab, except the slit, which is `g` pixels."""
from kit import np
# h x0 x1 y : a slit across at y from x0 to x1.  v x y0 y1 : a slit down.  c x0 y0 x1 y1 : cut that corner out.  t x0 y0 x1 y1 x2 y2 : cut a triangle.  o x y : a round hole
L = {
 'A': (.72, 'v .5 .64 1; o .5 .36', 'ab'), 'B': (.72, 'h .34 .72 .3; h .34 .72 .68; t 1.04 .4 .84 .5 1.04 .6', 'bc'), 'C': (.68, 'h .42 1 .5', 'ad+'), 'D': (.72, 'v .48 .28 .72', 'bc+'), 'E': (.62, 'h .4 1 .33; h .4 1 .67', ''),
 'F': (.62, 'h .4 1 .32; c .46 .62 1 1', ''), 'G': (.72, 'h .42 1 .34; v .5 .34 .7', 'ad'), 'H': (.72, 'v .5 0 .38; v .5 .62 1', ''), 'I': (.32, '', ''), 'J': (.62, 'c 0 0 .5 .58; v .5 .56 .74', 'cd'),
 'K': (.74, 'v .5 0 .36; v .5 .64 1; t 1.05 .3 .7 .5 1.05 .7', ''), 'L': (.6, 'c .48 0 1 .66', ''), 'M': (1.0, 'v .34 .34 1; v .66 .34 1', 'ab'), 'N': (.76, 'v .35 .36 1; v .65 0 .64', ''), 'O': (.74, 'v .5 .3 .7', 'abcd+'),
 'P': (.68, 'h .36 .7 .32; c .5 .64 1 1', 'bc.6'), 'Q': (.74, 'v .5 .3 .6; v .72 .72 1', 'abd+'), 'R': (.72, 'h .36 .72 .3; v .5 .66 1; t 1.05 .46 .86 .55 1.05 .64', 'b'), 'S': (.68, 'h .4 1 .33; h 0 .6 .67', 'ac'), 'T': (.68, 'c 0 .34 .27 1; c .73 .34 1 1', ''),
 'U': (.72, 'v .5 0 .66', 'cd'), 'V': (.72, 'v .5 0 .56; t -.02 .55 -.02 1.02 .4 1.02; t 1.02 .55 1.02 1.02 .6 1.02', ''), 'W': (1.0, 'v .34 0 .66; v .66 0 .66', 'cd'), 'X': (.74, 't .26 -.05 .74 -.05 .5 .34; t .26 1.05 .74 1.05 .5 .66; t -.05 .32 -.05 .68 .26 .5; t 1.05 .32 1.05 .68 .74 .5', ''),
 'Y': (.72, 'v .5 0 .4; c 0 .62 .27 1; c .73 .62 1 1', ''), 'Z': (.66, 'h 0 .6 .33; h .4 1 .67', ''), "'": (.26, 'c 0 .36 1 1', ''),
}
def slab(ch, H, g=2, w=None):
    ratio, cuts, rnd = L[ch]; W = w or max(3, round(ratio * H)); Y, X = np.mgrid[0:H, 0:W] + .5; m = np.ones((H, W), bool); big = '+' in rnd
    r = min(W, H) * (.5 if big else .34)
    for k, (cx, cy, sx, sy) in {'a': (r, r, -1, -1), 'b': (W - r, r, 1, -1), 'c': (W - r, H - r, 1, 1), 'd': (r, H - r, -1, 1)}.items():
        if k in rnd:
            if '.6' in rnd and k == 'c': cy = H * .64 - r; m &= ~((X > cx) & (Y > cy) & (Y < H * .64) & ((X - cx) ** 2 + (Y - cy) ** 2 > r * r)); continue
            m &= ~(((X - cx) * sx > 0) & ((Y - cy) * sy > 0) & ((X - cx) ** 2 + (Y - cy) ** 2 > r * r))
    for q in filter(None, (c.strip() for c in cuts.split(';'))):
        k, *v = q.split(); v = [float(z) for z in v]
        if k == 'h': y0 = round(v[2] * H - g / 2); m[y0:y0 + g, round(v[0] * W):max(round(v[0] * W) + 1, round(v[1] * W))] = False
        if k == 'v': x0 = round(v[0] * W - g / 2 - .01); m[round(v[1] * H):round(v[2] * H), x0:x0 + g] = False
        if k == 'c': m[round(v[1] * H):round(v[3] * H), round(v[0] * W):round(v[2] * W)] = False
        if k == 'o': m &= (X - v[0] * W) ** 2 + (Y - v[1] * H) ** 2 > (g * .75) ** 2
        if k == 't':
            p = [(v[i] * W, v[i + 1] * H) for i in (0, 2, 4)]; s = [(p[(i + 1) % 3][0] - p[i][0]) * (Y - p[i][1]) - (p[(i + 1) % 3][1] - p[i][1]) * (X - p[i][0]) for i in range(3)]; m &= ~(((s[0] >= 0) & (s[1] >= 0) & (s[2] >= 0)) | ((s[0] <= 0) & (s[1] <= 0) & (s[2] <= 0)))
    return m
def flame_dot(h):
    """A small upright flame, h high."""
    w = max(3, round(h * .7)); Y, X = np.mgrid[0:h, 0:w] + .5; r = w / 2; return ((X - r) ** 2 + (Y - (h - r)) ** 2 < r * r) | ((Y < h - r) & (abs(X - r) < r * (Y / (h - r)) ** 1.3))
def word(t, H, g=2, gap=1, main=2, accent=3, flames=True, wide=None):
    """Colours 1 (black) round `main` letters; a space or a dash becomes a disc in `accent`; each I wears a flame for its dot."""
    out = []
    for ch in t:
        if ch in ' -':
            d = max(6, round(H * .22) * 2); a = np.ones((H, d), np.uint8); Y, X = np.mgrid[0:H, 0:d] + .5; a[(X - d / 2) ** 2 + (Y - H // 2) ** 2 < d * d / 4 + .5] = accent
        else:
            m = slab(ch, H, g, wide and max(3, round(L[ch][0] * wide))); a = np.where(m, main, 1).astype(np.uint8)
            if ch == 'I' and flames: f = flame_dot(round(H * .42)); w = max(a.shape[1], f.shape[1]); a = np.ones((H, w), np.uint8); k = round(H * .5); s = max(3, round((wide or H) * .32)); a[k:, (w - s) // 2:(w - s) // 2 + s] = main; x = (w - f.shape[1]) // 2; a[:f.shape[0], x:x + f.shape[1]][f] = accent
        out += [a, np.ones((H, gap), np.uint8)]
    return np.hstack(out[:-1])
def fit(t, H, W, **k):
    """The word stretched or squeezed to exactly W, by its letters' widths and then by spare gaps."""
    best = max((word(t, H, wide=v / 4, **k) for v in range(12, 240)), key=lambda a: (a.shape[1] <= W, a.shape[1] if a.shape[1] <= W else -a.shape[1])); d = W - best.shape[1]; assert 0 <= d < 14, (t, d)
    return np.pad(best, ((0, 0), (d // 2, d - d // 2)), constant_values=1)
def stack(lines, H, W, gap=2, **k): return np.vstack([np.vstack([fit(t, h, W, **k), np.ones((gap, W), np.uint8)]) for t, h in zip(lines, H)])[:-gap]
