"""The block emblems (WEAPONS.md): one word packed into one solid rectangle, opened only by thin black gaps, with a circle of its own: a flame, an eye, a clapper, a drop, a sun.
Colours 0 a second accent or something gone out, 1 black, 2 the letters, 3 the accent. One palette each, no dither. Every size is whole tiles."""
from block import *
from kit import Image, to8
def disc(H, W, cx, cy, r): Y, X = np.mgrid[0:H, 0:W] + .5; return (X - cx) ** 2 + (Y - cy) ** 2 < r * r
def plain(ch, H, w, g): return np.where(slab(ch, H, g, w), 2, 1).astype(np.uint8)
def flame_i(H, w, g, core=3, skin=0, drop=False):
    """An I whose dot is a flame, or upside down a drop."""
    a = np.ones((H, w), np.uint8); h = round(H * .46); f = flame_dot(h); f = f[:, :w] if f.shape[1] > w else f; x = (w - f.shape[1]) // 2; a[:h, x:x + f.shape[1]][f] = skin
    k = h * 5 // 9
    if k > 3 and w > k: c = flame_dot(k); cx = (w - c.shape[1]) // 2; a[h - k - 1:h - 1, cx:cx + c.shape[1]][c] = core
    else: a[:h][a[:h] == skin] = core
    s = max(3, round(w * .72)); s += (w - s) % 2; a[h + max(1, g - 1):, (w - s) // 2:(w + s) // 2] = 2; return a
def eye(H, w, g, ring=2, gap=1, pupil=3, slit=False):
    """An O that looks back: a ring, a black gap, a bright middle."""
    a = np.ones((H, w), np.uint8); Y, X = np.mgrid[0:H, 0:w] + .5; r = min(w, H) / 2; ex = np.maximum(np.abs(Y - H / 2) - (H / 2 - r), 0) if H >= w else 0; ax = np.maximum(np.abs(X - w / 2) - (w / 2 - r), 0)
    d = np.hypot(ax if w > H else X - w / 2, ex if H > w else Y - H / 2); a[d < r + .1] = ring; t = max(2, r * .34); a[d < r - t] = gap
    p = disc(H, w, w / 2, H / 2, max(1.5, r - t - max(1, g * .7))); a[p] = pupil
    if slit: a[(np.abs(X - w / 2) < max(1, r * .14)) & p] = 1
    return a
def with_disc(ch, H, w, g, x, y, r, c=3, ring=0):
    """A letter with a disc in its open part. x and y as fractions, r in pixels."""
    a = plain(ch, H, w, g); a[disc(H, w, x * w, y * H, r + max(1, g - 1))] = 1; a[disc(H, w, x * w, y * H, r)] = c
    if ring: a[disc(H, w, x * w, y * H, r - 1.5)] = ring
    return a
def f_ball(H, w, g, c=3): r = min((w - round(.46 * w) - 1) / 2, H * .19); return with_disc('F', H, w, g, 1 - r / w, 1 - r / H, r, c)
def l_ball(H, w, g, c=3): r = min(w * .2, H * .24); return with_disc('L', H, w, g, 1 - r / w, r / H + .06, r, c)
def sun_w(H, w, g):
    """A W with the sun coming up out of it."""
    k = round(H * .5); a = np.ones((H, w), np.uint8); r = w * .36; a[disc(H, w, w / 2, k - g, r)] = 3; a[disc(H, w, w / 2, k - g, r * .6)] = 0; a[k - g:] = 1; a[k:] = plain('W', H - k, w, g); return a
def drain_d(H, w, g):
    a = np.where(slab('D', H, g, w), 2, 1).astype(np.uint8); Y, X = np.mgrid[0:H, 0:w] + .5; r = min(w, H) * .36; q = np.hypot(X - w * .5, Y - H / 2); a[(np.abs(X - w * .48) < g) & (np.abs(Y - H / 2) < H * .3)] = 2; a[q < r] = 1; a[q < r - g * .6] = 3
    for k in range(6): t = np.pi / 3 * k + .5; a[np.hypot(X - w * .5 - r * .52 * np.cos(t), Y - H / 2 - r * .52 * np.sin(t)) < max(.9, r * .15)] = 1
    a[q < max(.9, r * .15)] = 1; return a
def q_tail(H, w, g):
    """A Q: an O with a square foot and a cut running out through it."""
    a = plain('O', H, w, g); a[H * 2 // 3:, w * 2 // 3:] = 2; n = round(H * .42)
    for k in range(n): y, x = H - 1 - k, w - 1 - round(k * w * .55 / n); a[y, max(0, x - 1):x + 1] = 1
    return a
def a_dot(H, w, g): a = plain('A', H, w, g); a[disc(H, w, w / 2, H * .4, w * .24)] = 3; return a
def pipes(t, H, W, g, gap):
    """A short word between two level bars."""
    m = pack(t, H, W, g, gap, {}, H * 1.5); d = W - m.shape[1] - 2 * gap; l = d // 2; b = lambda n: np.where(np.mgrid[0:H, 0:n][0] // (H // 2) == (H // 2) // (H // 2 + 1), 2, 2).astype(np.uint8)
    q, s = b(l), b(d - l); q[H // 2 - g // 2:H // 2 + g - g // 2] = 1; s[H // 2 - g // 2:H // 2 + g - g // 2] = 1; o = np.ones((H, gap), np.uint8); return np.hstack([q, o, m, o, s])
def cap(H, W, g):
    """The Snuffer's cap as a lid over his name."""
    Y, X = np.mgrid[0:H, 0:W] + .5; a = np.ones((H, W), np.uint8); a[((X - W / 2) / (W / 2)) ** 2 + ((H - g - 3 - Y) / (H - g - 3)) ** 2 < 1] = 2; a[H - 3:] = 2; a[H - g - 3:H - 3] = 1; return a
def gap_disc(H, g, c=3, r=None):
    r = r or H * .22; w = max(5, round(r * 2) + 2); a = np.ones((H, w), np.uint8); a[disc(H, w, w / 2, H / 2, r)] = c; return a
def pack(t, H, W, g, gap, special, scale, more=0):
    out = []
    for i, ch in enumerate(t):
        if ch == ' ': out.append(special.get(i, lambda H, w, g: gap_disc(H, g))(H, 0, g))
        else:
            ratio = {'I': .5, 'O': .86}.get(ch, L[ch][0]) if i in special or ch != 'I' else .3; w = max(3, round(ratio * scale)) + (i < more); out.append(special[i](H, w, g) if i in special else plain(ch, H, w, g))
        out.append(np.ones((H, gap), np.uint8))
    return np.hstack(out[:-1])
def lettering(t, H, W, g=2, gap=1, **special):
    """Stretched to exactly W: first all the letters together, then the last few pixels one letter at a time."""
    sp = {int(k[1:]): v for k, v in special.items()}; best = None
    for v in range(32, 400):
        a = pack(t, H, W, g, gap, sp, v / 4)
        if a.shape[1] <= W and (best is None or a.shape[1] >= best.shape[1]): best, at = a, v / 4
    for n in range(len(t) + 1):
        a = pack(t, H, W, g, gap, sp, at, n)
        if a.shape[1] == W: return a
    assert False, (t, W - best.shape[1])
def stacked(*rows_): return np.vstack([q for r in rows_ for q in (r, np.ones((2, r.shape[1]), np.uint8))][:-1])
def tidy(a):
    H, W = a.shape; return np.pad(a, ((0, -H % 8), (0, -W % 8)), constant_values=1)
F = lambda **k: (lambda H, w, g: flame_i(H, w, g, **k)); O = lambda **k: (lambda H, w, g: eye(H, w, g, **k)); Fb = lambda c: (lambda H, w, g: f_ball(H, w, g, c)); Lb = lambda c: (lambda H, w, g: l_ball(H, w, g, c)); Dc = lambda c, k=.22: (lambda H, w, g: gap_disc(H, g, c, H * k))
WAX, INK, ORANGE, YELLOW = (31, 29, 23), (0, 0, 1), (31, 15, 2), (31, 28, 9)
# name: (picture, palette 0-3, where it's for)
E = {
 'wick':     (lettering('WICK', 48, 128, 4, 3, _1=F()), (ORANGE, INK, WAX, YELLOW)),
 'snuffed':  (lettering('SNUFFED', 32, 136, 2, 2, _3=Fb(3), _4=Fb(0)), ((9, 9, 11), INK, (20, 21, 23), ORANGE)),
 'dawn':     (lettering('DAWN', 40, 136, 3, 3, _2=sun_w), ((31, 30, 20), INK, (31, 21, 14), (31, 26, 6))),
 'lamp_lit': (lettering('LAMP LIT', 32, 144, 2, 2, _4=lambda H, w, g: np.ones((H, 5), np.uint8), _6=F()), (ORANGE, INK, WAX, YELLOW)),
 'crossing': (lettering('CROSSING', 16, 112, 2, 1, _2=O(), _5=F(core=3, skin=3)), ((14, 7, 3), INK, (30, 25, 16), (31, 17, 3))),
 'rootwell': (lettering('ROOTWELL', 16, 112, 2, 1, _1=O(slit=True), _2=O(slit=True)), ((8, 12, 3), INK, (18, 27, 6), (31, 22, 3))),
 'belfry':   (lettering('BELFRY', 16, 96, 2, 1, _3=Fb(3)), ((6, 9, 18), INK, (16, 21, 31), (31, 24, 8))),
 'cistern':  (lettering('CISTERN', 16, 104, 2, 1, _1=F(core=3, skin=3)), ((3, 12, 13), INK, (9, 24, 22), (29, 31, 29))),
 'mothwood': (lettering('MOTHWOOD', 16, 120, 2, 1, _1=O(), _5=O(), _6=O()), ((17, 8, 12), INK, (27, 14, 21), (31, 27, 12))),
 'the_hall': (lettering('THE HALL', 16, 112, 2, 1, _3=Dc(3, .3)), ((10, 10, 13), INK, (23, 24, 27), (31, 19, 4))),
 'thorn_worm': (stacked(lettering('THORN', 19, 96, 2, 2, _2=O(slit=True)), lettering('WORM', 19, 96, 2, 2, _1=O(slit=True))), ((8, 12, 3), INK, (18, 27, 6), (31, 22, 3))),
 'great_bell': (stacked(lettering('GREAT', 14, 96, 2, 2), lettering('BELL', 24, 96, 2, 2, _2=Lb(3), _3=Lb(3))), ((14, 8, 2), INK, (27, 20, 8), (31, 30, 22))),
 'the_drain':  (stacked(pipes('THE', 12, 96, 2, 2), lettering('DRAIN', 26, 96, 2, 2, _0=drain_d, _3=F(core=3, skin=3))), ((3, 12, 13), INK, (9, 24, 22), (29, 31, 29))),
 'great_moth': (stacked(lettering('GREAT', 14, 96, 2, 2), lettering('MOTH', 24, 96, 2, 2, _1=O())), ((17, 8, 12), INK, (27, 14, 21), (31, 27, 12))),
 'snuffer':  (stacked(cap(12, 96, 2), lettering('SNUFFER', 26, 96, 2, 1, _3=Fb(3), _4=Fb(0))), ((9, 9, 12), INK, (23, 24, 28), ORANGE)),
 'wildfire': (lettering('WILDFIRE', 16, 96, 2, 1, _1=F(core=3, skin=3), _5=F(core=3, skin=3)), ((19, 6, 1), INK, (31, 15, 3), (31, 28, 12))),
 'white_heat': (lettering('WHITE HEAT', 16, 128, 2, 1, _2=F(core=3, skin=3), _5=Dc(3, .28)), ((20, 20, 22), INK, (31, 31, 30), (31, 25, 10))),
 'hard_wax': (lettering('HARD WAX', 16, 112, 2, 1, _4=Dc(3, .28)), ((16, 10, 2), INK, (30, 22, 5), (31, 31, 20))),
 'quicksilver': (lettering('QUICKSILVER', 16, 136, 2, 1, _0=q_tail, _2=F(core=3, skin=3), _6=F(core=3, skin=3)), ((5, 11, 20), INK, (12, 22, 31), (30, 31, 31))),
 'magnet':   (lettering('MAGNET', 16, 88, 2, 1, _1=a_dot), ((5, 14, 5), INK, (13, 27, 10), (29, 31, 20))),
}
E = {k: (tidy(a), p) for k, (a, p) in E.items()}
def rgb(k): a, p = E[k]; return np.array([to8(c) for c in p], np.uint8)[a]
def sheet(scale=1):
    rows_ = [['wick'], ['snuffed'], ['dawn', 'lamp_lit'], ['crossing', 'rootwell'], ['belfry', 'cistern'], ['mothwood', 'the_hall'], ['thorn_worm', 'great_bell', 'the_drain'], ['great_moth', 'snuffer'], ['wildfire', 'white_heat'], ['hard_wax', 'quicksilver'], ['magnet']]; y = 8; ims = []
    for r in rows_: ims.append((y, r)); y += max(E[k][0].shape[0] for k in r) + 8
    im = Image.new('RGB', (320, y), (0, 0, 8))
    for y, r in ims:
        x = 8
        for k in r: im.paste(Image.fromarray(rgb(k)), (x, y)); x += E[k][0].shape[1] + 8
    return im.resize((im.width * scale, im.height * scale), 0)
if __name__ == '__main__': sheet().save('../emblems_1x.png'); sheet(4).save('../emblems.png'); print({k: a.shape[::-1] for k, (a, _) in E.items()})
