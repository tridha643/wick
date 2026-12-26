"""The Crossing's own pieces and its people. Background tiles, in palettes every area has: GLOW (0 wall, 1 orange, 2 ink, 3 pale), ROCK (0 wall, 1 black, 2 stone, 3 lit edge), PROP.
Only the lit windows and the seals on the door bring colours of their own: `COLOURS`, for the palettes SLICK and DANGER, which the Crossing doesn't use."""
from tempfile import gettempdir
from kit import *
P = {}; M = {}      # pictures: name -> (drawing, palette); moves: name -> ([(picture, hold, mirrored)], loops)
def near(m, n=1):
    for _ in range(n): q = np.pad(m, 1); m = m | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
    return m
def wax(p, m, side=1, body=3, shade=1, ink=2, deep=3):
    """A solid piece with an ink edge outside it and its far side in shade."""
    p.a[near(m) & ~m & (p.a == 0)] = ink; p.a[m] = body; far = m & ~np.roll(m, -side * deep, 1) & (np.roll(m, side, 1)); p.a[far] = shade; return m
def flame(p, x, y, h, w, lean=0, c=1, core=3):
    t = (y - p.Y) / h; m = (t >= 0) & (t < 1) & (np.abs(p.X - x - lean * t * t) < w * np.sqrt(np.clip(t * 5, 0, 1)) * (1 - np.clip(t, 0, 1)) ** .7 * 1.15); p.a[m] = c
    t = (y - p.Y) / (h * .5); k = (t >= 0) & (t < 1) & (np.abs(p.X - x - lean * t * t * .3) < w * .5 * (1 - np.clip(t, 0, 1)) ** .7); p.a[k] = core; return m
# ---- four windows, 32x48: one arch of black stone, and in the leaded glass what each lamp watches over ----
def window(kind):
    p = Pic(32, 48, PROP, 1); arch = lambda k: (p.ell(16, 16, 13 - k) & (p.Y < 16)) | (p.rect(3 + k, 16, 26 - 2 * k, 27 - k))
    sill = p.rect(1, 44, 30, 2); p.put(sill, 2); p.put(p.rect(1, 44, 30, 1), 3); p.put(arch(0), 2); p.put(arch(1), 1); g = arch(2.2); p.put(g, 0); d = np.hypot(p.X - 16, p.Y - 20); p.dith(g, 2, np.clip(1.15 - d / 19, 0, .92))
    if kind == 'rootwell':                                                      # the husk with its one bright slit
        m = p.ell(16, 13, 5, 4) | p.ell(16, 23, 7, 8) | p.poly([(10, 27), (22, 27), (16, 41)]); 
        for s in (-1, 1):
            for y, u, v in ((17, 10, 10), (22, 11, 20), (26, 10, 32)): m |= p.stroke([(16, y), (16 + s * u * .8, (y + v) / 2 - 1), (16 + s * u, v)], .8)
            m |= p.stroke([(16 + s * 2, 11), (16 + s * 6, 6)], .7)
        p.put(m & g, 1); p.put(p.ell(16, 23, 2, 6), 3); p.put(p.ell(12.6, 12.6, 1.6) | p.ell(19.4, 12.6, 1.6), 3)
        for y in (32, 35, 38): p.put(p.rect(16 - (41 - y) * .4, y, (41 - y) * .8, 1), 2)
    if kind == 'belfry':
        m = p.rect(15, 5, 2, 6) | p.poly([(12, 11), (20, 11), (22, 18), (23, 27), (27, 33), (5, 33), (9, 27), (10, 18)]); p.put(m & g, 3); p.put(p.poly([(17, 12), (20, 12), (22, 18), (23, 27), (27, 32), (19, 32)]) & g, 2); p.put(p.rect(5, 29, 22, 1) & m, 1); p.put(near(m) & ~m & g, 1); q = p.ell(16, 37, 2.8); p.put(near(q) & g & ~m, 1); p.put(q, 3)
    if kind == 'cistern':
        m = p.ell(16, 28, 7.5, 7.5) | p.poly([(16, 8), (22.4, 24), (9.6, 24)]); p.put(near(m) & g, 1); p.put(m, 3); p.put(m & ~np.roll(np.roll(m, -3, 1), -2, 0), 2); p.put(p.ell(12.8, 28, 1.4, 3), 0)
        for y in (39, 42):
            for x in range(6, 27): p.a[y - (x // 3 % 2), x] = 3 if g[y, x] else p.a[y, x]
    if kind == 'mothwood':
        m = p.poly([(15, 19), (5, 9), (5, 22), (9, 27), (15, 25)]) | p.poly([(15, 25), (8, 29), (9, 37), (12, 40), (15, 31)]); m |= m[:, ::-1]; p.put(near(m) & g, 1); p.put(m & g, 2); e = p.ell(9.4, 18, 3) | p.ell(22.6, 18, 3); p.put(e, 1); p.put(p.ell(9.4, 18, 1.9) | p.ell(22.6, 18, 1.9) | p.ell(11.6, 33, 1.2) | p.ell(20.4, 33, 1.2), 3)
        p.put(p.ell(16, 24, 1.5, 8), 1); p.put((p.stroke([(16, 17), (14, 11), (11, 8)], .6) | p.stroke([(16, 17), (18, 11), (21, 8)], .6)) & g, 1)
    lead = (p.rect(3, 16.2, 26, 1) | p.rect(3, 30.2, 26, 1)) & g & np.isin(p.a, (0, 2)); p.put(lead & ~near(p.a == 3), 1)
    return p.a
WINDOWS = ['rootwell', 'belfry', 'cistern', 'mothwood']; SLOT = dict(rootwell=SLICK, belfry=DANGER, cistern=SLICK, mothwood=DANGER)
dead = lambda a: np.array([0, 1, 0, 2], np.uint8)[a]                              # no light behind it: only the lead and the shapes
for n in WINDOWS: P[f'window_{n}_dark'] = (dead(window(n)), PROP); P[f'window_{n}_lit'] = (window(n), SLOT[n])
# ---- the sealed door, 48x64: two leaves under one arch, four sockets, one keyhole the shape of a flame ----
def seal_door(open_=0):
    p = Pic(48, 64, ROCK); arch = lambda k: (p.ell(24, 24, 23.5 - k) & (p.Y < 24)) | p.rect(.5 + k, 24, 47 - 2 * k, 40); p.put(arch(0), 1); p.put(arch(0) & ~arch(1), 3); p.put(arch(2) & ~arch(3), 2); d = arch(5)
    for y in range(24, 64, 8): p.put(p.rect(0, y, 48, 1) & arch(1) & ~arch(4), 2)
    if open_:
        p.put(d, 0); w = p.poly([(5, 8), (11, 14), (11, 60), (5, 64)]); w |= w[:, ::-1]; p.put(w & d, 1); e = p.rect(10, 13, 1, 48) | p.rect(37, 13, 1, 48); p.put(e, 3); q = np.clip(1.05 - np.abs(p.X - 24) / 15, 0, 1); p.dith(d & ~w & ~e, 3, q)
        return p.a
    p.put(d, 1); p.put(d & ~arch(6), 2); p.put(p.rect(23, 5, 2, 59), 1); p.put(p.rect(22, 6, 1, 58) | p.rect(25, 6, 1, 58), 2)
    for y in (13.5, 50.5): p.put((p.rect(6, y, 16, 1.5) | p.rect(26, y, 16, 1.5)) & d, 2)
    for x in (16, 32):
        for y in (24, 40): p.put(p.ell(x, y, 7.4), 2); p.put(p.ell(x, y, 6.2), 1); p.put(p.ell(x, y, 5.2) & ~p.ell(x + .6, y + .8, 4.6), 2)
    m = p.rect(20, 27, 8, 11) | p.ell(24, 27, 4) | p.ell(24, 38, 4); p.put(near(m), 2); p.put(m, 1); p.put(p.ell(24, 34, 2.4, 3) | p.poly([(24, 25), (26, 33), (22, 33)]), 3); return p.a
P['seal_door'] = (seal_door(), ROCK); P['seal_door_open'] = (seal_door(1), ROCK)
def seal(i):
    """One lit seal, 16x16: put it over its socket, at tiles (1, 2) (3, 2) (1, 4) (3, 4) of the door. Colours: 0 stone, 1 black, 2 and 3 two lamps."""
    p = Pic(16, 16, 0, 1); c = 2 + i % 2; p.put(p.ell(8, 8, 7.4), 0); p.put(p.ell(8, 8, 6.2), 1); p.put(p.ell(8, 8, 5), c); t = p.stroke([(5, 7), (6, 5.4), (7.6, 4.6)], .8); p.put(t, 0); return p.a
for i, n in enumerate(WINDOWS): P[f'seal_{n}'] = (seal(i), SLICK if i < 2 else DANGER)
# ---- the shelf of the last eight candles, 32x48, and what stands on it: 8x16 each, by how far they got ----
def shelf():
    """Two boards on brackets under a small plate with a flame on it. Wax has run off both."""
    p = Pic(32, 48, GLOW); m = p.poly([(10, 7), (10, 3), (16, 0), (22, 3), (22, 7)]); p.put(m, 2); p.put(p.rect(11, 6, 10, 1), 1); flame(p, 16, 6, 5, 1.7)
    for y in (22, 46):
        p.put(p.rect(0, y, 32, 1), 3); p.put(p.rect(0, y + 1, 32, 1), 2)
        if y == 46: continue
        for x in (3, 25): p.put(p.poly([(x, 24), (x + 4, 24), (x + 4, 26), (x + 2, 30), (x, 30)]), 2); p.put(p.rect(x, 24, 1, 6), 1)
        for x, h in ((11, 4), (12, 6), (13, 3), (19, 3), (20, 2)): p.put(p.rect(x, 24, 1, h), 3); p.a[24 + h, x] = 1
    return p.a
P['shelf'] = (shelf(), GLOW); SPOTS = [(x, y) for y in (1, 4) for x in range(4)]      # where each stub goes on it, in tiles
def stub(k, f=0):
    """0 an empty place; 1 to 5 burnt out in Rootwell, the Belfry, the Cistern, Mothwood, the Hall: the further, the shorter; 6 and 7 came home, still alight."""
    p = Pic(8, 16, GLOW)
    p.a[14] = 3; p.a[15] = 2                                                      # the board it stands on
    if k == 0: p.a[13, 2:6] = 2; return p.a
    h = {1: 11, 2: 9, 3: 7, 4: 5, 5: 3}.get(k, 8); top = 14 - h; m = p.rect(2, top, 4, h); p.a[near(m) & ~m & (p.Y < 14)] = 2; p.a[m] = 3; p.a[top:14, 5] = 1; p.a[top + 1:min(14, top + 4), 1] = 3
    if k < 6: p.a[top - 1, 3] = 2; p.a[max(0, top - 2), 4] = 2
    else: p.a[:top - 1] = 0; flame(p, 4, top, 6, 2.1, (-.8, .8)[k - 6]); p.a[top - 1, 1:7] = np.where(p.a[top - 1, 1:7] == 0, 2, p.a[top - 1, 1:7])
    return p.a
for k in range(8): P[f'stub_{k}'] = (stub(k), GLOW)
# ---- the mirror, 32x48, on its two feet; now and then light runs across it ----
def mirror(t=0):
    p = Pic(32, 48, GLOW); gl = p.ell(16, 20, 10, 16); fr = p.ell(16, 20, 13, 19); p.put(near(fr), 2); p.put(fr, 1); p.put(fr & ~p.ell(17, 21, 12.6, 18.6), 3); p.put(near(gl), 2); p.put(gl, 2)
    p.put(p.ell(16, 1.6, 2.6, 2), 1); p.put(p.poly([(14, 38), (18, 38), (19, 44), (13, 44)]), 1); s = p.stroke([(5, 47), (9, 43.5), (16, 43), (23, 43.5), (27, 47)], 1.4); p.put(near(s) & ~fr & (p.a == 0), 2); p.put(s, 1)
    for x in (3, 29): p.put(p.rect(x - 1, 20, 2, 26), 2)
    k = p.X + p.Y * .7; p.dith(gl, 1, np.clip((p.Y - 22) / 22, 0, .45))
    for c, w in {0: ((22, 1.6), (26, 1)), 1: ((24, 3),), 2: ((31, 4),), 3: ((38, 3),)}[t]: p.put(gl & (np.abs(k - c) < w), 3)
    return p.a
for t in range(4): P[f'mirror_{t + 1}'] = (mirror(t), GLOW)
M['mirror'] = ([('mirror_1', 120, 0), ('mirror_2', 4, 0), ('mirror_3', 4, 0), ('mirror_4', 4, 0)], 1)
# ---- the forge, 40x40: a stone hearth with a hood, and an anvil in front of it ----
def forge(t):
    p = Pic(40, 40, GLOW); hood = p.poly([(8, 0), (20, 0), (22, 10), (27, 15), (1, 15), (6, 10)]); p.put(hood, 2); p.put(p.edge(hood, -1, 0) | p.rect(1, 14, 26, 1), 3); hearth = p.rect(1, 15, 26, 25); p.put(hearth, 2); mouth = p.rect(4, 17, 20, 13) | p.ell(14, 18, 10, 3); p.put(mouth, 2)
    p.put(p.rect(4, 27, 20, 3), 2); p.dith(mouth, 1, np.clip((p.Y - 15) / 17, 0, .8))
    for x, h, w, ln in ((9, 8, 2.4, 1), (14, 12, 3.2, -1), (19, 9, 2.6, 1)): flame(p, x, 29, h + (0, 2, -1)[(t + x) % 3], w, ln * (1, -1.4, .4)[(t + x // 5) % 3])
    p.put(p.rect(4, 28, 20, 1) & (np.floor(p.X / 2 + t) % 3 != 0), 1); p.put(p.rect(0, 30, 28, 2), 2); p.put(p.rect(0, 30, 28, 1), 3)
    for x, y in ((3, 34), (12, 34), (21, 34), (7, 37), (17, 37)): p.put(p.rect(x, y, 5, 1), 1)
    a = p.poly([(20, 25), (38, 25), (38, 28), (33, 30.5), (33, 34), (37, 37), (37, 40), (24, 40), (24, 37), (28, 34), (28, 30.5), (24, 29)]); p.put(near(a), 2); p.put(a, 2); p.put(p.rect(21, 25, 17, 1), 3); p.put(p.rect(29, 31, 1, 4), 1); p.put(p.rect(25, 37, 12, 1), 1); return p.a
for t in range(3): P[f'forge_{t + 1}'] = (forge(t), GLOW)
M['forge'] = ([(f'forge_{t + 1}', 6, 0) for t in range(3)], 1)
# ---- the people ----
def face(p, x, y, rows_):
    for j, r in enumerate(rows_.split()):
        for i, c in enumerate(r):
            if c != '.' and 0 <= y + j < p.h and 0 <= x + i < p.w: p.a[y + j, x + i] = int(c)
CHAND = """....22222222.... ..223333333322.. .23333333333312. .23222333222312. .22333222333212. .22323222323212. .22333232333212. .23222333222312. .23333333333312. .23332333233312. .23333222333112. ..233333333112.. ..223333331122.. ....22222222...."""
def chandler(f):
    """She has made every candle there is: broad, half melted, small round glasses, an apron, and a row of new wicks on a string."""
    p = Pic(32, 40, GLOW); y = int(f == 1)
    body = p.poly([(6, 40), (5, 33), (7, 25 + y), (11, 21 + y), (21, 21 + y), (25, 25 + y), (27, 33), (26, 40)]); p.put(body, 2); p.put(body & ~np.roll(body, 1, 1), 1)
    ap = p.poly([(12, 23 + y), (20, 23 + y), (22, 31), (23, 40), (9, 40), (10, 31)]); p.put(ap, 3); p.put(ap & (p.X > 19), 1); p.put(p.rect(9, 30 + y, 14, 1), 2)
    r = CHAND.split()
    if f == 2: r[9], r[10], r[11] = '.23333222333312.', '.23333222333112.', '..233322233112..'
    face(p, 8, 9 + y, ' '.join(r)); face(p, 7, 14 + y, '.232 .232 .232 .232 .232 ..2.'); face(p, 21, 13 + y, '232. 232. 232. .2..')   # hair of old drips
    p.put(p.rect(15.4, 6 + y, 1.4, 4), 2); flame(p, 16, 8 + y, 7, 2.6, (.8, -.8, 0)[f])
    for s in (-1, 1): a = p.stroke([(16 + s * 8, 25 + y), (16 + s * 11, 29 + y), (16 + s * 9, 33 + y), (16 + s * 5, 33.6 + y)], 1.7); p.put(near(a), 2); p.put(a, 3); p.put(a & (p.X > 26), 1)
    p.a[34 + y, 11:21] = 2
    for x in (12, 14, 16, 18, 20): p.a[35 + y:min(40, 39 + y), x] = 1 if x > 18 else 2 if x % 4 else 1
    return p.a
for f in range(3): P[f'chandler_{f + 1}'] = (chandler(f), GLOW)
M['chandler'] = ([('chandler_1', 40, 0), ('chandler_2', 40, 0)], 1); M['chandler_talks'] = ([('chandler_3', 6, 0), ('chandler_1', 6, 0)], 1)
def stall():
    """The awning over her goods, 48x16: hang it from a ledge or a wall and repeat the middle 16."""
    p = Pic(48, 16, GLOW)
    for x in range(48):
        k = x % 16
        for y in range(16):
            if y < 9 or (k - 7.5) ** 2 / 60 + (y - 8.5) ** 2 / 34 < 1: p.a[y, x] = (3, 1)[x // 16 % 2] if y > 1 else 2
    m = p.a > 0; e = m & ~np.roll(m, -1, 0); p.a[e | p.rect(0, 9, 48, 1)] = 2; p.a[15] = 0; return p.a
P['stall'] = (stall(), GLOW)
OLD = ["""...222222... ..23333332.. .2333333312. .2322332212. .2233333212. .2333223312. .2333333312. .2323333212. .2322222212. .2323333212. ..23323312.. ..23323312.. ...23.2312.. ...22.231... ......22....""",
       """...22222222... ..2333333332.. .233333333312. .232233322312. .233333333312. .223333332212. .233322333312. .233233233112. .233333333112. ..2333333112.."""]
def elder(kind, f):
    """Two old candles. The tall one is bent like a hook over a stick, with a beard of drips; the short one has run into its own puddle and has nowhere to be."""
    p = Pic(24, 32, GLOW); y = int(f == 1); r = OLD[kind].split()
    if kind == 0:
        m = p.stroke([(8, 32), (6.5, 24), (7.4, 17 + y), (12, 11 + y)], 4.4, 4); wax(p, m); p.a[31] = np.where(p.a[31] > 0, 2, 0)
        st = p.rect(20, 17, 1.4, 15) | p.stroke([(20.7, 17.6), (19.4, 15.8), (18, 17)], .8); p.put(near(st) & (p.a == 0), 2); p.put(st, 1); hand = p.stroke([(9, 23), (14, 26), (20, 23)], 1.5); p.put(near(hand) & ~st, 2); p.put(hand, 3)
        if f == 2: r[8], r[9] = '.2332222312.', '.2333223312.'
        face(p, 8, 6 + y, ' '.join(r)); p.a[4 + y:6 + y, 14] = 2; flame(p, 14.5, 5 + y, 5, 1.9, (1, -1, 0)[f])
    else:
        pool = p.poly([(0, 32), (3, 29), (8, 27.6), (16, 27.6), (21, 29), (24, 32)]); m = p.rect(6, 22, 12, 9) | pool; wax(p, m); p.a[31] = np.where(p.a[31] > 0, 2, 0); face(p, 1, 28, '..11 .113'); face(p, 5, 17 + y, ' '.join(r))
        if f == 2: p.a[23:26, 10:13] = 2
        face(p, 4, 22 + y, '.22 .32 .32 232 232 .2.'); p.a[15 + y:17 + y, 12] = 2; flame(p, 12.4, 16 + y, 5, 1.9, (-1, 1, 0)[f])
    return p.a
for k, n in enumerate(('elder', 'puddle')):
    for f in range(3): P[f'{n}_{f + 1}'] = (elder(k, f), GLOW)
    M[n] = ([(f'{n}_1', 48, 0), (f'{n}_2', 48, 0)], 1); M[f'{n}_talks'] = ([(f'{n}_3', 6, 0), (f'{n}_1', 6, 0)], 1)
# ---- colours: the four lit windows, then the door's two pairs of seals; and the hall itself, warmer with each lamp ----
INK = (1, 1, 2)
COLOURS = [[(5, 10, 3), INK, (17, 25, 5), (31, 27, 9)], [(5, 6, 17), INK, (14, 18, 31), (31, 26, 12)], [(2, 9, 12), INK, (7, 22, 22), (26, 31, 28)], [(13, 5, 10), INK, (26, 12, 19), (31, 27, 12)],
           [(9, 9, 11), INK, (17, 28, 5), (15, 19, 31)], [(9, 9, 11), INK, (9, 26, 25), (31, 16, 23)]]
def warmth(dark, lit):
    """Five sets of eight palettes, for no lamp to four: from cold blue through dusk to the lit hall."""
    out = []
    for k in range(5):
        t = k / 4; bump = 4 * t * (1 - t); out.append([[tuple(int(round(np.clip(a + (b - a) * t + bump * e, 0, 31))) for a, b, e in zip(p, q, (-2, -2.5, 3) if sum(p) > 9 and (n not in (LAMP, GLOW) or i == 0) else (0, 0, 0))) for i, (p, q) in enumerate(zip(x, y))] for n, (x, y) in enumerate(zip(dark, lit))])
    return out
def tiles(a):
    s = set()
    for y in range(0, a.shape[0], 8):
        for x in range(0, a.shape[1], 8):
            t = a[y:y + 8, x:x + 8]
            if t.any(): s.add(min(v.tobytes() for v in (t, t[:, ::-1], t[::-1], t[::-1, ::-1])))
    return len(s)
if __name__ == '__main__':
    import crossing
    A = crossing.area(); W = warmth(A['dark'], A['lit']); print({n: tiles(a) for n, (a, _) in P.items()})
    def look(n, k):
        a, pal = P[n]; q = COLOURS[WINDOWS.index(n.split('_')[1])] if n.endswith('_lit') else COLOURS[4 + (pal == DANGER)] if n[5:] in WINDOWS and n.startswith('seal') else W[k][pal]
        return Image.fromarray(np.array([to8(c) for c in q], np.uint8)[a])
    skip = [n for n in P if n.startswith(('chandler', 'elder', 'puddle', 'stub'))]
    for sub, sc, col, fn in ((skip, 6, 9, 'people'), ([n for n in P if n not in skip], 3, 12, 'hall')):
        ims = []
        for k in (0, 4):
            for n in sub: c = Image.new('RGB', (34, 42) if fn == 'people' else (50, 66), to8(W[k][0][0])); c.paste(look(n, k), (1, 1)); ims.append(c)
        sheet(ims, col, sc, 2).save(f'{gettempdir()}/{fn}.png')
