"""The Snuffer: a black iron candle cap, a cloak like spilled wax, two hands that belong to nobody. Cloak is background; cap, hands and what's under the cap are the rig."""
from tempfile import gettempdir
from big import Big, np
from kit import Pic, smooth
PAL = [[(0, 0, 2), (10, 10, 14), (25, 26, 29)], [(5, 3, 6), (20, 16, 15), (31, 28, 22)], [(6, 1, 2), (28, 4, 5), (31, 27, 20)], [(1, 4, 10), (9, 19, 28), (27, 31, 31)]]   # iron; old wax; danger; the cold echo of your weapon
CLOAK = [(0, 0, 1), (8, 8, 11), (21, 21, 24)]                             # after the area's colour 0
EMBER = [(0, 0, 1), (8, 7, 10), (31, 15, 3)]                              # below half its rim smoulders
def cap(rot=0, half=0):
    """Joint: the middle of the rim."""
    b = Big()
    with b.at(rot=rot):
        b.limb([(2, -34), (6, -38), (11, -36), (10, -31), (6, -31)], 1.5, 1.2, 2); b.line([(3, -36), (6, -38), (9, -38)], 3)
        m = b.poly([(-15, 0), (-15, -2.4), (-12, -5), (-10.8, -12), (-10.2, -21), (-8.6, -27), (-4.4, -31), (4.4, -31), (8.6, -27), (10.2, -21), (10.8, -12), (12, -5), (15, -2.4), (15, 0)])
        b.shade(m, 2, 4, 3); k = b.poly([(-3, -31), (3, -31), (2.4, -35), (-2.4, -35)]); b.shade(k, 1, 1, 1)
        b.line([(-14, -2.6), (13, -2.6)], 3, on=m); b.line([(-14, -.6), (14, -.6)], 1, on=m); b.line([(-10, -7), (10, -7)], 1, on=m); b.line([(-9, -8.4), (3, -8.4)], 3, on=m)
        b.line([(-10, -20), (10, -20)], 1, on=m)
        for x in (-6, 0, 6): b.dot((x, -5), c=1)
        if half: b.line([(3, -28), (0, -22), (4, -17), (1, -11), (3, -8)], 1, on=m); b.line([(4, -27), (1.4, -22), (5, -17), (2.4, -12)], 3, on=m)
    return b.done()
def split(d, at=-15):
    """The cap in two rows of sprites, so it can be 32x48 and still load in two frames."""
    a, x, y = d; k = at - y; return (a[:k], x, y), (a[k:], x, at)
def face(k):
    """What shows under the rim: never more than an edge."""
    b = Big()
    if k == 'shade': b.poly([(-7, 0), (7, 0), (6, 8), (0, 12), (-6, 8)], 1, curve=True); b.line([(-5, 7), (-2, 10), (2, 11)], 2); b.dot((4, 3), (3, 3), c=3); return b.done(False)
    if k == 'blink': b.poly([(-7, 0), (7, 0), (6, 8), (0, 12), (-6, 8)], 1, curve=True); b.line([(-5, 7), (-2, 10), (2, 11)], 2); return b.done(False)
    lit = k in ('lit', 'low')                                             # a candle: he was one of you
    m = b.poly([(-6.6, 12), (-6.8, 0), (-5.6, -5), (-2, -7), (2, -6), (5.6, -4), (6.8, 1), (6.6, 12)]); b.shade(m, 1 + lit, 1 if lit else 5, 2)
    for x, y in ((-5, 5), (-1.6, 9), (2, 3), (5, 8)): b.line([(x, -4), (x, y)], 3 if x < 0 or lit else 2, on=m); b.dot((x + 1, y), c=1)
    b.line([(-4, 1), (-2, 2)], 1); b.line([(2, 2), (4, 1)], 1)            # two hollows under the drips
    b.line([(0, -7), (0, -10), (2, -12)], 1)
    if k == 'ember': b.dot((2, -12), (1, -12), c=3)
    if lit: b.poly([(1, -24 if k == 'lit' else -18), (4.4, -15), (3, -10), (-1, -10), (-2.4, -14)], 3, curve=True); b.line([(1, -12), (1, -14)], 2)
    return b.done()
def hand(k='hang'):
    """Long wax fingers out of a torn black cuff, like a puppeteer's. The wrist is at (0, 0). Three sprites wide at most."""
    b = Big()
    # turn, four fingers (knuckle, bend, tip), thumb; drawn reaching ahead, then turned
    K = [(8, -5), (10, -1.8), (10, 1.8), (8, 5)]
    F = dict(hang=(84, [(15, -8, 20, -7), (17, -3, 23.6, -1), (17, 2.6, 23, 5), (13, 8, 18, 10)], (8, -10)), hang2=(84, [(15, -7, 21, -8), (17, -3, 22, -4), (17, 3, 24, 3), (13, 8, 17, 8)], (9, -9)),
             claw=(-84, [(15, -9, 20, -5), (18, -4, 23.6, -2), (18, 4, 23, 3), (14, 9, 18, 6)], (7, -10)), flat=(-90, [(16, -3.6, 23, -4), (17, -1, 25, -1.4), (17, 1.6, 24, 1.4), (15, 4, 21, 4)], (10, 6.4)),
             pinch=(-76, [(15, -7, 19, -2), (16, 3, 12, 6), (14, 6, 9, 7), (11, 7, 7, 7)], (17, 1)), grip=(-80, [(14, -5, 13, 2), (15, -2, 13, 4), (14, 2, 11, 6), (12, 5, 8, 7)], (12, -6)),
             push=(-62, [(14, -7, 19, -9), (17, -3, 23, -4), (17, 3, 22, 4), (13, 8, 17, 11)], (4, 11)), limp=(120, [(14, -3, 17, 3), (15, 0, 17, 6), (14, 4, 14, 9), (11, 7, 10, 11)], (10, -7)))[k]
    with b.at(rot=F[0], sx=.88, sy=.88 if k not in ('push', 'limp') else .8):
        cuff = b.poly([(-6, -7), (1, -5.4), (3, 0), (1, 5.4), (-6, 7), (-4, 3.4), (-8, 1), (-5, -2.6)], 1); b.line([(1, -5), (2.6, 0), (1, 5)], 2); b.line([(-3, -4), (-5, -2)], 2)
        thumb = lambda: (b.limb([(3, 2.6 if F[2][1] > 0 else -2.6), ((3 + F[2][0]) / 2, F[2][1] * .8), F[2]], 2.5, 1.5), b.line([((3 + F[2][0]) / 2, F[2][1] * .8), F[2]], 3))
        if k not in ('pinch', 'push'): thumb()
        for (x, y), (mx, my, tx, ty) in zip(K, F[1]): b.limb([(x - 2, y * .8), (mx, my), (tx, ty)], 2.2, 1.5); b.line([(x, y * .9), (mx, my), (tx, ty)], 3); b.dot((mx, my), c=2)
        m = b.poly([(0, -3), (4, -5.6), (9, -6), (11, -2), (11, 3), (8.6, 6), (3, 5), (0, 3)], curve=True)
        if k in ('pinch', 'push'): thumb()
    b.shade(m, 1, 2, 2); return b.done()
def smoke(k, r=7):
    """A puff that opens and thins: no outline, so it stays soft."""
    b = Big()
    for i, (x, y, q) in enumerate(((-3, 1, 1), (3, 2, .9), (0, -3, 1), (4, -3, .6))): b.ell(x * (.7 + k * .35), y * (.7 + k * .35) - k, r * .55 * q, None, 2, False); b.ell(x * (.7 + k * .35) - 1, y * (.7 + k * .35) - 1.4 - k, r * .26 * q, None, 3, False)
    b.a[(b.a > 0) & (b.bay < (.0, .4, .74)[k])] = 0; b.a[abs(b.X) > 8] = 0; b.a[abs(b.Y + 1 + k) > 8] = 0; return b.done(False)
def thread(k):
    b = Big(); b.line([(np.sin(t * .55 + k * 1.6) * (1 + t * .13), -t) for t in range(16)], 3, bare=True); return b.done(False)
def spark(k): b = Big(); b.ell(0, -3, 1.6 + k * .8, 2.4 + k, 2); b.ell(0, -2.4, .8 + k * .6, 1.2 + k * .6, 3); return b.done(False)

# ---- the cloak, in background tiles: 96x80, two mirrored halves ----
def cloak(state='calm', half=0):
    p = Pic(96, 80, 3); up = dict(calm=0, wide=1, rise_1=0, rise_2=0, cower=0)[state]
    out = {'calm': [(48, 6), (40, 5), (33, 9), (25, 12), (17, 20), (13, 32), (14, 46), (10, 60), (5, 72), (0, 80), (48, 80)],
           'wide': [(48, 6), (40, 5), (33, 8), (22, 8), (10, 4), (2, 0), (1, 12), (6, 22), (3, 30), (10, 38), (9, 48), (15, 58), (10, 70), (4, 80), (48, 80)],
           'cower': [(48, 14), (40, 14), (32, 20), (24, 27), (18, 38), (15, 50), (10, 64), (4, 74), (0, 80), (48, 80)],
           'rise_2': [(48, 40), (42, 39), (34, 43), (27, 49), (22, 58), (14, 69), (5, 76), (0, 80), (48, 80)],
           'rise_1': [(48, 63), (40, 64), (30, 69), (18, 73), (6, 77), (0, 80), (48, 80)]}[state]
    m = p.poly(out); top = out[0][1]; p.a[m] = 1
    e = p.edge(m, -1, 0) | p.edge(m, 0, -1) | p.edge(m, -1, -1)
    # folds fall from the shoulder and spread along the floor
    for i, (x0, x1) in enumerate(((21, 9), (28, 20), (34, 31), (41, 41))):
        y0 = {'calm': 24, 'wide': 22, 'cower': 34, 'rise_2': 58, 'rise_1': 74}[state] + i % 2 * 5
        q = [(x0, y0), ((x0 * 2 + x1) / 3 + 1.5, (y0 * 2 + 80) / 3), (x1, 81)]; f = p.stroke(q, 2.6, 4.5) & m; g = p.stroke([(x - 1.8, y) for x, y in q], .7, .8) & m
        p.a[f & (p.bay < .42)] = 2; p.a[g] = 2
    if state == 'wide':
        for x1, y1 in ((3, 3), (3, 13), (6, 30), (11, 47)): p.a[p.stroke([(33, 14), ((33 + x1) / 2, (14 + y1) / 2 + 3), (x1, y1)], .7) & m] = 2
    p.a[e] = 3
    if state in ('calm', 'wide', 'cower'):
        d = top - 6                                                       # a high collar, and nothing inside it
        c = p.poly([(48, 6 + d), (39, 0 + d), (36, 4 + d), (37, 14 + d), (42, 23 + d), (48, 28 + d)]); p.a[c] = 1; p.a[c & (p.edge(c, -1, 0) | p.edge(c, 0, 1))] = 3; p.a[p.stroke([(37, 3 + d), (38.4, 13 + d), (43, 21 + d), (48, 25.6 + d)], .6)] = 2
        cord = [(27, 22 + d), (33, 34 + d), (41, 41 + d), (48, 43 + d)]; p.a[p.stroke(cord, .6)] = 2   # trophies: every candle he has put out
        for x, y, h in ((30, 30 + d, 8), (36.5, 38 + d, 10), (44.5, 42.6 + d, 9)):
            b = p.rect(x - 2, y + 2, 4, h); p.a[p.rect(x - 3, y + 1, 6, h + 2)] = 1; p.a[b] = 2; p.a[p.rect(x - 2, y + 2, 1, h - 1)] = 3; p.a[p.rect(x - 1, y + 2, 2, 1)] = 3; p.a[p.rect(x, y - .5, 1, 2)] = 3
    if half:                                                              # burnt through, and still burning along the lower edges
        top = {'rise_1': 72, 'rise_2': 60}.get(state, 46); hole = np.zeros_like(m); q = np.random.default_rng(9)
        for x, y, r in ((17, 53, 3.4), (28, 64, 4.4), (39, 56, 3), (11, 68, 3), (34, 49, 2)):
            if y - r > top:
                for _ in range(5): hole |= p.ell(x + q.uniform(-r, r) * .7, y + q.uniform(-r, r), r * q.uniform(.35, .8), r * q.uniform(.6, 1.2))
        for x, h in ((2, 5), (9, 12), (16, 6), (24, 10), (32, 5), (39, 11), (46, 5)): hole |= p.poly([(x, max(top, 80 - h)), (x + 3.4, 81), (x - 3.4, 81)])
        near = np.roll(hole, 1, 0) | np.roll(hole, -1, 0) | np.roll(hole, 1, 1) | np.roll(hole, -1, 1); lip = m & ~hole & near; p.a[lip] = 2; p.a[lip & (np.roll(hole, -1, 0) | (p.bay < .4))] = 3; p.a[hole] = 0
    return p.mirror()
STATES = ('rise_1', 'rise_2', 'calm', 'wide', 'cower')
WALLS = [(n + '_2' * h, cloak(n, h)) for h in (0, 1) for n in STATES]

# ---- the answer: one Great Lamp seen across the whole dark world, 80x64 ----
def answer():
    """Colour 3 lights first (the flame), then 2, then 1: ring by ring, with the palette alone."""
    p = Pic(80, 64, 0); d = np.sqrt(((p.X - 40) / 1.12) ** 2 + (p.Y - 32) ** 2) / 32
    for c, r0, r1 in ((1, .34, 1.0), (2, .16, .56)): p.a[p.bay < np.clip((r1 - d) / (r1 - r0), 0, 1)] = c
    p.a[p.ell(40, 32, 11)] = 2; p.flipv(); p.mirror()
    f = p.poly(smooth([(40, 16), (45, 27), (47, 34), (45, 40), (40, 43), (35, 40), (33, 34), (35, 27), (40, 16)])); p.a[f] = 3; p.mirror(); return p
LIGHTS = [('Rootwell', [(3, 8, 2), (14, 20, 4), (31, 29, 13)]), ('Belfry', [(9, 2, 6), (25, 9, 13), (31, 26, 25)]), ('Cistern', [(0, 7, 9), (3, 21, 21), (24, 31, 29)]), ('Mothwood', [(8, 5, 0), (24, 16, 2), (31, 30, 15)])]


def build():
    from boss_rig import Boss, EASE, RIGID, SPRING, HURTS, OPEN, AIM, SHAKE, SPOT as S
    w = Boss('snuffer', 5); w.part('head', y=-74, how=EASE, lag=2); w.part('cap', y=-69, how=EASE, lag=2); w.part('rim', 'cap'); w.part('left', x=-42, y=-46, how=EASE, lag=3, turn=0); w.part('right', x=42, y=-46, how=EASE, lag=3); w.part('thread', 'head', x=1, y=-12, how=SPRING, lag=3 | 2 << 4, mx=4, my=4)
    for half in (0, 1):
        T = '_2' * half
        for n, rot in (('cap', 0), ('tilt', -12), ('lean', 12)): a, b = split(cap(rot, half)); w.pic(n + T, a); w.pic(n + '_rim' + T, b)
        a, b = split(cap(90, half), 0); w.pic('side' + T, a); w.pic('side_rim' + T, b)
        for n in ('shade', 'blink'): w.pic(n + T, face(n))
        for n in ('dead', 'ember', 'lit', 'low'): w.pic(n + T, face(n), 1)
        for n in ('hang', 'hang2', 'claw', 'flat', 'pinch', 'grip', 'push', 'limp'): w.pic(n + T, hand(n), 1)
        for i in (0, 1): w.pic(f'thread_{i + 1}' + T, thread(i))
    w.look = 24
    for i in range(3): w.pic(f'smoke_{i + 1}', smoke(i, 9))
    for i in range(3): w.pic(f'spark_{i + 1}', spark(i), 2)
    C = lambda n, dx=0, dy=0, f=0: dict(cap=(dx, dy, n, f), rim=(0, 0, n + '_rim', f)); H = lambda n, x=0, y=0, m=None, x2=None, y2=None: dict(left=(-x, y, n, 1), right=(x if x2 is None else x2, y if y2 is None else y2, m or n, 0))
    p = w.pose
    p('hidden', wall='none', head=(0, 60, None), cap=(0, -90, None), rim=(0, 0, None), left=(20, 60, None, 1), right=(-20, 60, None), thread=(0, 0, None))
    p('fall', 'hidden', **C('cap', 0, -70)); p('landed', 'fall', **C('cap', 0, 69)); p('lift_1', 'landed', wall='rise_1', **C('cap', 0, 56), left=(4, 30, 'claw', 1), right=(-4, 30, 'claw')); p('lift_2', 'lift_1', wall='rise_2', **C('cap', 0, 32), left=(0, 6), right=(0, 6))
    p('calm', wall='calm', head=(0, 0, 'shade'), thread=(0, 0, None), **C('cap'), **H('hang')); p('calm_2', 'calm', head=(0, 1), cap=(0, 1), **H('hang2', 1, 3, 'hang', 0, -3)); p('look', 'calm', head=(1, 0, 'blink'), **C('lean', 1), **H('hang', 0, -2, 'hang2', 1, 2))
    p('sink_1', 'calm', wall='rise_2', head=(0, 0, None), **C('cap', 0, 34), **H('hang', -16, 22)); p('sink_2', 'sink_1', wall='rise_1', cap=(0, 60), **H('limp', -30, 80)); p('rise', 'calm', wall='rise_2', **H('hang', -8, 10)); p('sunk', 'hidden', cap=(0, 80, None))
    # the cap slams: one hand lifts it by the ring, and the hall sees what is under it
    p('take', 'calm', head=(0, 1, 'dead'), **C('tilt', 2, -7), right=(-32, -58, 'grip'), left=(4, 14, 'hang2', 1), thread=(0, 0, 'thread_1')); p('over', 'take', **C('cap', 0, 7, S), right=(9, -56, 'grip', S), left=(-2, 10, 'hang', 1)); p('over_2', 'over', **C('tilt', 0, 3, S), right=(10, -60, 'grip', S), thread=(0, 0, 'thread_2'))
    p('slam', 'over', **C('cap', 0, 69, S), right=(0, 12, 'push', 0)); p('down', 'slam', right=(0, 0, 'hang'), left=(0, 4, 'hang2', 1), head=(0, 2, 'dead')); p('down_2', 'down', thread=(0, 0, 'thread_2'), head=(1, 3), **H('hang2', 2, 0, 'claw', 2, -4)); p('fetch', 'down', right=(8, 12, 'grip', S)); p('return', 'take', cap=(1, -4))
    # the hands sweep in from both walls and clap where you stood
    p('wide', 'calm', wall='wide', head=(0, -2, 'blink'), **C('cap', 0, -2), **H('flat', 30, 6)); p('wide_2', 'wide', **H('flat', 34, 26)); p('clap', 'wide', wall='calm', left=(-9, 34, 'flat', S), right=(9, 34, 'flat', S | 1)); p('stuck', 'clap', head=(0, 2, 'shade'), **C('lean', 0, 2), left=(-7, 34, 'flat', S), right=(7, 34, 'flat', S | 1)); p('stuck_2', 'stuck', **C('tilt', 0, 1), left=(-9, 33), right=(9, 35))
    # he throws your own last weapon back, cold
    p('draw', 'calm', head=(0, 0, 'blink'), **C('lean', 2, 0), right=(-22, 10, 'grip'), left=(6, 12, 'hang2', 1)); p('draw_2', 'draw', wall='wide', right=(-32, 8, 'grip')); p('throw', 'draw', wall='calm', **C('tilt', -2, 1), right=(16, 14, 'push'))
    # and puts a lamp out between finger and thumb
    p('reach', 'calm', head=(0, 0, 'shade'), **C('tilt', -1, -1), left=(-10, -14, 'claw', 1), right=(0, 10, 'hang')); p('pinch', 'reach', left=(-10, -12, 'pinch', 1)); p('pinched', 'pinch', left=(-10, -8), **C('tilt', -1, 1))
    # the finale: the cap comes down over you, and the light throws it off
    p('loom', 'over', wall='wide', **C('cap', 0, -6, S), left=(-10, 14, 'claw', 1), right=(10, 14, 'claw')); p('loom_2', 'loom', cap=(0, -10, w.pic_id['cap'], S), left=(-12, 9), right=(12, 9)); p('snuff', 'loom', wall='calm', **C('cap', 0, 69, S), left=(-4, 0, 'flat', 1), right=(4, 0, 'flat'), thread=(0, 0, None))
    p('blind', wall='cower', head=(0, 12, 'ember'), cap=(-78, 53, 'side', 0), rim=(0, 0, 'side_rim'), left=(-14, -14, 'push', 1), right=(-24, -10, 'push'), thread=(0, 0, 'thread_1')); p('blind_2', 'blind', head=(1, 13), left=(-15, -12), right=(-23, -13), thread=(0, 0, 'thread_2'))
    p('struck', 'blind', head=(4, 10, 'ember'), left=(-20, -26, 'claw', 1), right=(18, -26, 'claw'), thread=(0, 0, None)); p('kneel', 'struck', wall='rise_2', head=(0, 28, 'lit'), left=(8, 32, 'limp', 1), right=(-8, 32, 'limp')); p('kneel_2', 'kneel', wall='rise_1', head=(0, 50), left=(12, 80, None, 1), right=(-12, 80, None)); p('burn', 'kneel_2', wall='none', head=(0, 60), left=(12, 80, None), right=(-12, 80, None)); p('burn_2', 'burn', head=(0, 60, 'low')); p('out', 'burn', head=(0, 60, 'dead'), thread=(0, 0, 'thread_1')); p('out_2', 'out', thread=(0, 0, 'thread_2'))
    w.order = ['left', 'right', 'rim', 'cap', 'head', 'thread']; w.fixed = 4; w.whole = ['cap', 'rim']
    m = w.move; m('calm', ('calm', 26), ('calm_2', 26), ('calm', 26), ('look', 30)); m('hidden', ('hidden', 20))
    m('enter', ('fall', 2, 0, 0, 0, 0, '', '', 'smoke'), ('landed', 40, 0, 0, 0, SHAKE, '', '', 'clang'), ('lift_1', 14, 0, 0, 0, 0, '', '', 'smoke'), ('lift_2', 12), ('calm', 40, 0, 0, 0, 0, '', '', 'loom'))
    m('leave', ('sink_1', 8, 0, 0, 0, 0, '', '', 'smoke'), ('sink_2', 8, 0, 0, 0, 0, '', '', 'smoke'), ('sunk', 26)); m('come', ('sunk', 2, 0, 0, 0, 0, '', '', 'smoke'), ('sink_2', 8, 0, 0, 0, 0, '', '', 'smoke'), ('sink_1', 8), ('rise', 10), ('calm', 24))
    m('slam', ('take', 16, 0, 0, 0, AIM, '', '', 'lift'), *[(q, 7, 0, 0, 0, AIM) for q in ('over', 'over_2') * 2], ('over_2', 8), ('slam', 9, 0, 0, 0, SHAKE, 'cap rim', '', 'clang'), *[(q, 9, 0, 0, 0, OPEN, '', 'cap rim head') for q in ('down', 'down_2') * 3], ('fetch', 12), ('return', 14), ('calm', 16))
    m('clap', ('wide', 16, 0, 0, 0, 0, '', '', 'spread'), ('wide_2', 16, 0, 0, 0, AIM), ('clap', 14, 0, 0, 0, HURTS, 'left right', '', 'sweep'), ('stuck', 6, 0, 0, 0, SHAKE, '', 'left right', 'clap'), *[(q, 6, 0, 0, 0, OPEN, '', 'left right', 'tug' if q == 'stuck_2' else '') for q in ('stuck', 'stuck_2') * 5], ('calm', 22))
    m('echo', ('draw', 14, 0, 0, 0, 0, '', '', 'cold'), ('draw_2', 14), ('throw', 26, 0, 0, 0, 0, '', '', 'echo'), ('calm', 14)); m('snuff_lamp', ('reach', 18, 0, 0, 0, 0, '', '', 'reach'), ('pinch', 12), ('pinched', 26, 0, 0, 0, 0, '', '', 'lamp_out'), ('calm', 12))
    m('snuff_you', ('take', 20, 0, 0, 0, AIM, '', '', 'lift'), *[(q, 10, 0, 0, 0, AIM) for q in ('loom', 'loom_2') * 3], ('snuff', 8, 0, 0, 0, 0, '', '', 'snuff'), ('snuff', 20, 0, 0, 0, SHAKE, '', '', 'blackout')); m('blind', *[(q, 10, 0, 0, 0, OPEN, '', 'head left right') for q in ('blind', 'blind_2') * 4])
    m('hurt', ('stuck_2', 4)); m('death', ('struck', 40, 0, 0, 0, SHAKE, '', '', 'cry'), ('kneel', 26, 0, 0, 0, 0, '', '', 'lit'), ('kneel_2', 26, 0, 0, 0, 0, '', '', 'smoke'), ('burn', 100, 0, 0, 0, 0, '', '', 'smoke'), ('burn_2', 30), ('out', 14, 0, 0, 0, 0, '', '', 'gone'), *[(q, 14) for q in ('out_2', 'out') * 4])
    w.walls = [(n, a, CLOAK) for n, a in WALLS]; return w

LAMPS = (24, 120, 216); STATIONS = (72, 168)
def scene():
    from boss_pack import table; from stage import Stage, Table, KNIGHT, FLOOR
    from kit import to8, room, ROCK, LAMP
    import snuffer as hall
    b = build(); t = table(b); t.ids = b.pic_id; print('slots', {t.parts[k]['name']: v for k, v in t.need.items()}, sum(t.need.values()))
    big = [(p['name'], len(p['tiles'])) for p in b.pics if len(p['tiles']) > 8]; print('over 8 sprites', big)
    g = '#.............# #.............# #.............# #.............# #.............# #.............# #L.....L.....L# ###############'
    s = Stage('snuffer', g, [], t, [PAL[3], PAL[0], PAL[2], PAL[1]], STATIONS[0], 0, 1, 0, 150); s.on = [1, 1, 1]; s.day = 0; s.black = None; s.wall = 'none'; W_ = dict(WALLS)
    A_ = s.area; B = (4, 4, 5); warm = dict(A_); warm['lit'] = [list(q) for q in A_['dark']]; warm['lit'][ROCK] = [B, (7, 6, 5), (19, 15, 9), (31, 27, 16)]; warm['lit'][LAMP] = [B, (14, 11, 5), (1, 1, 1), (31, 31, 26)]
    glow = np.array(room(warm, ' '.join(s.g), [], 1, w=15))
    def under(st, back):
        im = (st.rooms[1] if st.day else st.rooms[0]).copy()
        if not st.day:
            for i, x in enumerate((0, 72, 168)):
                x1 = (72, 168, 240)[i]
                if st.on[i]: im[:, x:x1] = glow[:, x:x1]
        q = t.wall[st.boss.step[0]]; st.wall = q or st.wall
        if st.wall != 'none':
            n = st.wall + '_2' * st.boss.half; a = W_[n].a; x = (st.boss.x >> 8) - 48; k = im[32:112, x:x + 96]; cell = a.reshape(10, 8, 12, 8).any((1, 3)).repeat(8, 0).repeat(8, 1); c0 = A_['lit' if st.day else 'dark'][0][0]
            for C, rows in ((CLOAK, slice(0, 80 if not st.boss.half else 48)), (EMBER, slice(48, 80) if st.boss.half else slice(0, 0))): col = np.array([to8(c) for c in [c0] + C], np.uint8)[a[rows]]; k[rows][cell[rows]] = col[cell[rows]]
        return im
    s.under = under; add = lambda **k: s.shots.append(dict(t=0, **k)); puff = lambda x, y, vx=0, vy=-.3: add(k='p', pics=['smoke_1', 'smoke_2', 'smoke_3'], x=float(x), y=float(y), vx=vx, vy=vy, life=20, hold=7, loop=0)
    def spawn(st, c):
        x = st.boss.x >> 8
        if c == 'smoke': [puff(x + d, y, d / 40) for d, y in ((-38, -8), (-13, -24), (15, -8), (36, -25))]
        if c in ('clang', 'clap'): st.shake = 9; q = st.boss.p[1 if c == 'clang' else 3][0] >> 8; [puff(q + d * 14, -5, d * .8, -.1) for d in (-1, 1)]
        if c == 'lamp_out': i = st.target; st.on[i] = 0; puff(LAMPS[i], -40); puff(LAMPS[i] + 4, -46, .1, -.5)
        if c == 'echo': add(k='echo', x=float(st.boss.p[4][0] >> 8), y=0., vx=2.4 * st.boss.face, life=44)
        if c == 'gone': puff(x, -22)
    s.spawn = spawn
    def over(st):
        o = []
        for q in st.shots:
            if q['k'] == 'echo': o += [(int(q['x']) + (sx if st.boss.face > 0 else -8 - sx), sy, a, 4, st.boss.face < 0) for sx, sy, a, _ in KNIGHT.row('hero_arcs', KNIGHT_ARC + min(1, q['t'] // 6))[1]]
        return o
    from gb import Rom
    at, bk = KNIGHT.r.t['hero_animations']; KNIGHT_ARC = KNIGHT.r.rd(at + KNIGHT.names.index('slash_b') * 8, 8, bk)[5]; s.over = over
    def dark(n):
        """The screen goes black. One spark; then the four Great Lamps answer, and each sends it a mote."""
        a = answer().a; at = [(0, 0), (80, 0), (0, 64), (80, 64)]; hx, hy = 80, 60; ids = b.pic_id
        for k in range(n):
            im = np.zeros((128, 160, 3), np.uint8); sp = []; got = 0
            for i, (x, y) in enumerate(at):
                u = k - 60 - i * 40; C = [(0, 0, 0)] * 4
                if u >= 0:
                    P3 = LIGHTS[i][1]; C[3] = P3[2]
                    if u >= 6: C[2] = P3[1]
                    if u >= 12: C[1] = P3[0]
                    im[y:y + 64, x:x + 80] = np.array([to8(c) for c in C], np.uint8)[a]
                    if 12 <= u < 40: v = (u - 12) / 28; v = v * v; sp.append((x + 40 + (hx - x - 40) * v, y + 34 + (hy - y - 34) * v, 'spark_1', 4 + i))
                    got += u >= 40
            grow = 0 if got < 2 else 1 if got < 4 else 2; pc = lambda n, x, y, pal: [(int(x) + sx, int(y) + sy, t_, pal, False) for (sx, sy), t_ in zip(b.pics[ids[n]]['spots'], b.pics[ids[n]]['tiles'])]
            q = pc(f'spark_{grow + 1}', hx, hy + (k // 8 % 2), 1); [q.extend(pc(nm, x, y, pal)) for x, y, nm, pal in sp]
            pal = {i: p for i, p in enumerate(KNIGHT.pal)}; pal[1] = [(12, 3, 1), (31, 14, 2), (31, 29, 14)]; pal.update({4 + i: LIGHTS[i][1] for i in range(4)})
            if k > n - 10: im = np.maximum(im, int(255 * (k - n + 10) / 10)).astype(np.uint8)
            s.frames.append(s.scr.show(im, np.zeros((128, 160), bool), q, pal))
    step = lambda n: (lambda st: st.rig.names[st.boss.step[0]] == n)
    s.boss.start('hidden'); s.boss.snap(); s.do(('face', -1), ('wait', 200)); s.play('enter'); s.play('calm')
    s.now_do(('to', 130), ('face', -1), ('until', lambda st: step('over_2')(st) and st.boss.i == 5), ('roll', 1), ('face', -1), ('slash', 3), ('wait', 20)); s.play('slam', lambda: int(s.x))
    s.now_do(('to', 128), ('face', -1), ('until', step('clap')), ('jump', .5), ('face', -1), ('slash', 2), ('wait', 20)); s.play('clap', lambda: int(s.x)); s.now_do(('to', 180), ('face', -1), ('until', step('throw')), ('wait', 12), ('roll', -1), ('slash', 2)); s.play('echo')
    s.boss.half = 1; s.now_do(('to', 180), ('face', -1)); s.target = 0; s.play('snuff_lamp'); s.play('leave'); s.boss.x = STATIONS[1] << 8; s.boss.face = -1; s.boss.snap(); s.do(('to', 100), ('face', 1)); s.play('come'); s.target = 2; s.play('snuff_lamp')
    s.now_do(('until', step('clap')), ('roll', -1), ('face', 1), ('to', 100), ('slash', 2)); s.play('clap', lambda: int(s.x)); s.target = 1; s.now_do(('to', 104), ('face', 1)); s.play('snuff_lamp'); s.play('snuff_you', lambda: int(s.x)); dark(250)
    s.day = 1; s.boss.start('blind'); s.boss.snap(); s.now_do(('to', 134), ('face', 1), ('wait', 14), ('slash', 3)); s.play('blind'); s.now_do(('wait', 20), ('to', 118), ('face', 1)); s.play('death'); s.rest(30); s.worst(); return s
if __name__ == '__main__':
    import sys; from view_big import show; from PIL import Image; from kit import to8
    show([cap(), cap(-14), cap(100), cap(0, 1), face('shade'), face('blink'), face('dead'), face('ember'), face('lit'), face('low')] + [smoke(i) for i in range(3)] + [thread(0), thread(1), spark(0)], PAL[0], 8, f=f'{gettempdir()}/b1.png'); show([face('dead'), face('ember'), face('lit'), face('low')] + [hand(k) for k in ('hang', 'hang2', 'claw', 'flat', 'pinch', 'grip', 'push', 'limp')], PAL[1], 6, f=f'{gettempdir()}/b2.png')
    row = lambda q, C: np.concatenate([np.array([to8(c) for c in [(4, 4, 5)] + C], np.uint8)[p.a] for _, p in q], 1)
    o = np.concatenate([row(WALLS[:5], CLOAK), np.concatenate([row(WALLS[5:], CLOAK)[:48], row(WALLS[5:], EMBER)[48:]])]); Image.fromarray(o).resize((o.shape[1] * 2, o.shape[0] * 2), 0).save(f'{gettempdir()}/wall.png')
    a = answer().a; o = np.concatenate([np.array([to8(c) for c in [(0, 0, 0)] + C], np.uint8)[a] for _, C in LIGHTS], 1); Image.fromarray(o).resize((o.shape[1] * 3, 192), 0).save(f'{gettempdir()}/answer.png')
    from stage import film
    film(scene().frames, f'{gettempdir()}/film.png', 32, 7)
