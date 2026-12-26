"""The drain: everything that ever went down it. Wet hair, coins for eyes, a comb for teeth. Its mouth is background; the head and two arms are the rig."""
from tempfile import gettempdir
from big import Big, np
from kit import Pic, smooth
PAL = [[(1, 2, 3), (9, 14, 10), (23, 28, 16)], [(4, 2, 1), (23, 15, 5), (31, 28, 15)]]           # hair; coins and comb
MOUTH = [(1, 1, 3), (9, 9, 14), (19, 20, 25)]                             # the iron ring's background palette, after the area's own colour 0
def strands(b, m, seed, n=9, w=13, y0=-8, y1=12):
    """Wet highlights that follow the hair down."""
    r = np.random.default_rng(seed)
    for i in range(n):
        x = -w + 2 * w * (i + .5) / n; k = r.uniform(-1.6, 1.6); c = 3 if i % 3 == 1 else 1; b.line([(x * .7, y0 + r.uniform(0, 4)), (x + k, (y0 + y1) / 2), (x * 1.04 - k, y1 - r.uniform(0, 5))], c, on=m)
def head(mood='o', half=0, k=1.):
    b = Big()
    with b.at(sx=k, sy=k):
        m = b.poly([(-14, 0), (-12, -9), (-5, -14), (4, -14.4), (11, -10), (14.6, -1), (14.4, 9), (12.4, 15), (10.6, 9), (8, 16), (5, 10), (1, 15.4), (-3, 10), (-6, 16), (-9, 10), (-12.6, 15.4), (-14.6, 8)]); b.shade(m, 1, 2, 2); strands(b, m, 4)
        g = 6 if mood == 'O' else 2.6 if mood in 'ox' else 1.4
        b.ell(0, 6.6, 7.4, g, 1, False)
        for x in range(-6, 7, 2): b.line([(x - .5, 6.6 - g * .7), (x - .5, 6.6 - g * .7 + max(1, g * .55))], 3)
        if g > 3: [b.line([(x - .5, 6.6 + g * .8), (x - .5, 6.6 + g * .4)], 3) for x in range(-4, 6, 2)]
        for i, x in enumerate((-6.4, 6)):
            if half and i: b.ell(x, -3, 3.6, 3.6, 1); b.dot((x, -3), (x - 1, -3), c=3); continue
            b.ell(x, -3, 4, 4, 3); b.ell(x, -3, 2.9, 2.9, 2, False)
            if mood == 'x': b.line([(x - 2, -5), (x + 1, -2)], 1); b.line([(x + 1, -5), (x - 2, -2)], 1)
            else: b.poly([(x - 1.2, -4.2), (x + 1.2, -4.2), (x + 1.2, -1.8), (x - 1.2, -1.8)], 1, False)
        b.line([(-5, -13), (-2, -8), (-4, -6)], 2); b.line([(3, -14), (5, -9)], 2)
    return b.done()
def eyes(shut=0, half=0):
    """All you see of it most of the time: two coins catching the light, far down the pipe."""
    b = Big()
    for i, x in enumerate((-7, 7)):
        if half and i: b.dot((x, 0), (x - 1, 0), c=3); continue
        if shut: b.line([(x - 3, 0), (x + 2, 0)], 3); continue
        b.ell(x, 0, 4, 4, 3); b.ell(x, 0, 2.9, 2.9, 2, False); b.poly([(x - 1.2, -1.2), (x + 1.2, -1.2), (x + 1.2, 1.2), (x - 1.2, 1.2)], 1, False)
    return b.done()
def hand(k='open', half=0):
    """Five ropes of hair ending in bent pins. The wrist is at (0, 0); it reaches ahead."""
    b = Big(); F = dict(open=[(-9, -11), (3, -14), (10, -7), (11, 2), (4, 10)], palm=[(3, -15), (8, -9), (9.6, -1), (8, 7), (3, 13)], fist=[(-5, 8), (1, 9.6), (7, 8), (10, 2), (8, -4)], stuck=[(-10, 7), (-5, 12), (1, 13), (7, 12), (11, 7)], grip=[(-7, 5), (-3, 8), (2, 8.6), (7, 6), (10, -2)])[k]
    for i, (x, y) in enumerate(F):
        mx, my = x * .55 + (2 if k == 'palm' else 0), y * .55 - (3 if k in ('stuck', 'grip') else 0)
        b.limb([(0, 0), (mx, my), (x, y)], 3.2, 1.7); a = np.arctan2(y - my, x - mx); L = 2 if k == 'fist' else 4
        b.line([(x, y), (x + np.cos(a) * L, y + np.sin(a) * L)], 3)
    m = b.ell(1, 0, 7.4 if k != 'fist' else 9, 6.6 if k != 'fist' else 8.4); b.shade(m, 1, 1, 2); b.line([(-3, -3), (1, -1), (5, -3)], 3, on=m); b.line([(-3, 2), (2, 3), (5, 1)], 1, on=m)
    if half: b.line([(-2, -5), (0, 0), (-2, 5)], 3, on=m)
    return b.done()
def rope(rot=0, half=0):
    """A twist of hair lying at an angle: level, rising, standing or falling."""
    b = Big()
    with b.at(rot=rot): m = b.poly([(-8, -1.6), (-5, -3.1), (3, -3.1), (8, -1.6), (8, 1.6), (5, 3.1), (-3, 3.1), (-8, 1.6)])
    if rot == -90: b.a[~(abs(b.X) < 3.1)] = 0; m &= abs(b.X) < 3.1
    b.shade(m, 1, 1, 1)
    with b.at(rot=rot): b.line([(-6, 1.6), (-1, -2)], 3, on=m); b.line([(0, 2), (5, -1.6)], 1 if not half else 3, on=m)
    return b.done()
def drop(k):
    b = Big(); b.ell(0, 0, 2 + k, 3 - k, 2); b.dot((-1, -1), c=3); return b.done()
def suck(k):
    """Air and spray going the wrong way."""
    b = Big(); [b.line([(-7 + i * 2 + k * 2, y), (3 + i + k * 2, y * .6)], 3 if i != 1 else 2, bare=True) for i, y in enumerate((-5, 0, 5))]; return b.done(False)


# ---- the mouth, in background tiles: 96x80 ----
def mouth(state='calm', t=0, half=0):
    p = Pic(96, 80, 3); r = lambda k: ((p.X - 48) / (47.5 * k)) ** 2 + ((p.Y - 40) / (39.5 * k)) ** 2
    ring = r(1) < 1; hole = r(.76) < 1; ang = np.degrees(np.arctan2(p.Y - 40, p.X - 48))
    p.a[ring] = 2; p.a[(r(1) >= .93) & ring] = 1; p.a[(r(.96) >= .93) & (r(.96) < 1)] = 3
    lit = (p.X - 48) * .5 + (p.Y - 40) < 0; p.a[ring & (r(.86) < 1) & ~lit] = 1; p.a[ring & (r(.86) < 1) & lit & (p.bay < .45)] = 1; p.a[ring & (r(.8) < 1)] = 1
    for q in range(0, 360, 30):
        x, y = 48 + 42 * np.cos(np.radians(q + 15)), 40 + 34.6 * np.sin(np.radians(q + 15)); p.a[p.ell(x, y, 3)] = 1; p.a[p.ell(x - .4, y - .4, 2)] = 3
    p.a[hole] = 1
    if state in ('calm', 'plug') and not half:                             # rusted bars, bent apart by what lives here
        for x, bow in ((24, -7), (36, -4), (60, 4), (72, 7)):
            c = x + bow * np.sin((p.Y - 12) / 56 * np.pi); p.a[hole & (np.abs(p.X - c) < 2)] = 2; p.a[hole & (np.abs(p.X - c + 1) < .6)] = 3
    if state == 'inhale':
        d = np.sqrt(r(.76)); s = (ang * 2 + 360 * 1.1 * np.log(d + .12) * 2 + t * 120) % 360; p.a[hole & (s < 70) & (d > .22)] = 2; p.a[hole & (s < 26) & (d > .3)] = 3
    if state == 'plug': p.a[r(.7) < 1] = 2; p.a[(r(.7) < 1) & (r(.62) > 1) & lit] = 3; p.a[p.ell(48, 40, 6, 5)] = 1; p.a[p.ell(48, 39, 4, 3)] = 3; p.a[(r(.62) < 1) & ~lit & (p.bay < .3) & ~p.ell(48, 40, 7, 6)] = 1
    if half:
        for q in ([(14, 20), (22, 27), (20, 33), (28, 38)], [(80, 56), (72, 52), (73, 46), (66, 43)], [(60, 3), (57, 10), (62, 15)]): p.a[p.stroke(q, 1.6, .8) & ring] = 1
    if state != 'plug':
        for i, x in enumerate((30, 37, 43, 52, 57, 66)):                   # hair hangs over the lip
            y1 = 72 + (i * 5 % 9) - (2 if x in (30, 66) else 0); p.a[p.stroke([(x + 3, 60 - abs(x - 48) * .3), (x, 66), (x - 1, min(79, y1))], 1.7, .7)] = 1; p.a[p.stroke([(x + 2.4, 62 - abs(x - 48) * .3), (x - .6, 67), (x - 1.4, min(77, y1 - 2))], .6, .5)] = 2
    return p
WALLS = [('calm', mouth()), ('calm_2', mouth('calm', 0, 1)), ('inhale_1', mouth('inhale', 0)), ('inhale_2', mouth('inhale', 1)), ('inhale_3', mouth('inhale', 2)), ('plug', mouth('plug'))]


def build():
    from boss_rig import Boss, ALONG, EASE, BETWEEN, HURTS, OPEN, AIM, SHAKE, REACH
    w = Boss('drain', 3); w.part('head', how=EASE, lag=2); w.part('eyes', how=EASE, lag=3); w.part('left', x=-40, how=EASE, lag=2); w.part('right', x=40, how=EASE, lag=2)
    for s in ('left', 'right'):
        for i in (1, 2, 3): w.part(f'{s}{i}', None, y=(5, 6, 3)[i - 1], how=BETWEEN, lag=2 * i, turn=ALONG, to=s)
    w.share = {f'{s}{i}': f'{s}1' for s in ('left', 'right') for i in (1, 2, 3)}
    for half in (0, 1):
        T = '_2' * half
        for n, q in (('calm', 'o'), ('gape', 'O'), ('dizzy', 'x')): w.pic('head_' + n + T, head(q, half))
        for i, k in enumerate((.8, .55)): w.pic(f'head_small_{i + 1}' + T, head('x', half, k))
        w.pic('eyes' + T, eyes(0, half), 1); w.pic('eyes_shut' + T, eyes(1, half), 1)
        for n in ('open', 'palm', 'fist', 'stuck', 'grip'): w.pic(n + T, hand(n, half))
        [w.pic(n + T, rope(r, half)) for n, r in (('rope', 0), ('rope_rise', -45), ('rope_up', -90), ('rope_fall', 45))]
    w.look = 16
    for i in range(2): w.pic(f'drop_{i + 1}', drop(i), 0); w.pic(f'suck_{i + 1}', suck(i), 0)
    arm = lambda q, v: {f'{q}{i}': (0, 0, v) for i in (1, 2, 3)}; none = {**arm('left', None), **arm('right', None)}; L, R = arm('left', 'rope'), arm('right', 'rope')
    w.pose('watch', wall='calm', head=(0, 8, None), eyes=(0, -6, 'eyes'), left=(2, 24, 'grip', 1), right=(2, -16, 'grip'), **none); w.pose('watch_2', 'watch', eyes=(5, -3), left=(1, 22), right=(3, -14)); w.pose('blink', 'watch', eyes=(0, -6, 'eyes_shut'))
    w.pose('hidden', 'watch', eyes=(0, 0, 'eyes_shut'), left=(24, 10, None), right=(-24, -6, None))
    w.pose('wide', 'watch', eyes=(8, -6), right=(50, 10, 'open'), **R); w.pose('wide_2', 'wide', right=(54, 2)); w.pose('low', 'wide', eyes=(8, 6), right=(50, 40, 'palm', 1)); w.pose('swept', 'low', eyes=(-8, 6), right=(-126, 40)); w.pose('back', 'wide', eyes=(-6, 0), right=(-90, 0, 'open', 1))
    w.pose('raise', 'watch', eyes=(-4, -6), left=(0, -30, 'open', 3), **L); w.pose('fist', 'raise', eyes=(-4, -8), left=(0, -38, 'fist', 3)); w.pose('slam', 'raise', eyes=(-4, 6), left=(0, 45, 'stuck', 3)); w.pose('tug', 'slam', eyes=(-2, 2), left=(-2, 42))
    w.pose('out', 'tug', head=(0, 24, 'head_dizzy'), eyes=(0, 0, None), right=(8, -20, 'open')); w.pose('out_2', 'out', head=(3, 27)); w.pose('yelp', 'out', head=(0, 18, 'head_gape'), left=(-12, 38, 'open', 1), **none)
    w.pose('brace', 'watch', eyes=(0, -4, 'eyes_shut'), left=(-6, 28)); w.pose('inhale', 'brace', wall='inhale_1', eyes=(0, 0, None), head=(0, 0, 'head_gape'), left=(-6, 32), right=(8, -24)); w.pose('inhale_b', 'inhale', wall='inhale_2'); w.pose('inhale_c', 'inhale', wall='inhale_3')
    w.pose('flail', 'watch', eyes=(0, 0, None), head=(-4, 12, 'head_dizzy'), left=(-14, 34, 'open', 1), right=(14, -24, 'open')); w.pose('flail_2', 'flail', head=(4, 8), left=(-18, -20), right=(12, 26))
    w.pose('down_1', 'flail', wall='inhale_2', head=(0, 6, 'head_small_1'), left=(10, 22, 'grip', 1), right=(-10, -16, 'grip')); w.pose('down_2', 'down_1', wall='inhale_3', head=(0, 2, 'head_small_2'), left=(20, 14), right=(-20, -10)); w.pose('gone', 'hidden', wall='plug', eyes=(0, 0, None))
    w.order = ['left', 'right', 'head', 'eyes'] + [f'{q}{i}' for q in ('left', 'right') for i in (1, 2, 3)]; w.fixed = 4
    w.move('watch', ('watch', 40), ('watch_2', 50), ('blink', 6), ('watch_2', 14)); w.move('hidden', ('hidden', 40)); w.move('enter', ('hidden', 30, 0, 0, 0, SHAKE, '', '', 'gurgle'), ('blink', 24), ('watch', 40, 0, 0, 0, 0, '', '', 'grab'))
    w.move('sweep', ('wide', 10, 0, 0, 0, 0, '', '', 'creak'), ('wide_2', 10), ('wide', 8), ('low', 16, 0, 0, 0, 0, '', '', 'slap'), ('swept', 34, 0, 0, 0, 0, 'right', '', 'scrape'), ('back', 14), ('watch', 16))
    w.move('slam', ('raise', 14, 0, 0, 0, AIM, '', '', 'creak'), ('fist', 24, 0, 0, 0, AIM), ('fist', 8, 0, 0, 0, 0), ('slam', 10, 0, 0, 0, SHAKE, 'left', '', 'slam'), *[(q, 6, 0, 0, 0, OPEN, '', 'left', 'tug' if q == 'tug' else '') for q in ('tug', 'slam') * 5], ('watch', 24))
    w.move('stunned', ('yelp', 10, 0, 0, 0, SHAKE, '', '', 'yelp'), *[(q, 12, 0, 0, 0, OPEN, '', 'head') for q in ('out', 'out_2') * 3], ('watch', 20))
    w.move('inhale', ('brace', 34, 0, 0, 0, SHAKE, '', '', 'gurgle'), *[(q, 7, 0, 0, 0, 0, 'head', '', 'inhale' if not i else '') for i, q in enumerate(('inhale', 'inhale_b', 'inhale_c') * 4)], ('brace', 10), ('watch', 20))
    w.move('death', *[(q, 10, 0, 0, 0, SHAKE, '', '', 'yelp' if i % 2 == 0 else '') for i, q in enumerate(('flail', 'flail_2') * 3)], ('down_1', 16, 0, 0, 0, 0, '', '', 'inhale'), ('down_2', 14), ('gone', 90, 0, 0, 0, 0, '', '', 'plug'))
    w.walls = [(n, p, MOUTH) for n, p in WALLS]; return w
def scene():
    from boss_pack import table; from stage import Stage, Table
    from kit import to8; from toys import PICS
    b = build(); t = table(b); t.ids = b.pic_id; print('slots', {t.parts[k]['name']: v for k, v in t.need.items()}, sum(t.need.values()))
    W = 13; g = ' '.join(['#' * W] + ['#' + '.' * (W - 2) + '#'] * 4 + ['#.---...---.#', '#' + '.' * (W - 2) + '#'] + ['#' * W]); CX = 104; CY = -58
    s = Stage('cistern', g, [('flange', 2, 2), *[('pipe', 2, y) for y in range(4, 14)], ('flange', 21, 2), *[('pipe', 21, y) for y in range(4, 14)]], t, [PAL[0], PAL[0], [(6, 1, 2), (28, 4, 5), (31, 27, 20)], PAL[1]], CX, CY, 1, 0, 50)
    s.plug = 0; W_ = dict(WALLS); s.sucking = 0
    def under(st, back):
        n = st.rig.wall[st.boss.step[0]] or 'calm'; n += '_2' * (st.boss.half and n == 'calm'); a = W_[n].a; im = back.copy(); y, x = 112 + CY - 40, CX - 48; q = im[y:y + 80, x:x + 96]
        A_ = s.area[('dark', 'lit')[st.lit]]; pal = [to8(c) for c in ([A_[0][0]] + MOUTH if not st.lit else [A_[0][0], *A_[1][1:]])]
        cell = (a.reshape(10, 8, 12, 8).any((1, 3))).repeat(8, 0).repeat(8, 1); q[cell] = np.array(pal, np.uint8)[a][cell]
        lvl = 'gone' if st.half_at is None else None                      # below half the black water comes up, and leaves the two ledges
        if not lvl:
            k = st.clock - st.half_at; n = ('low_3', 'low_2', 'low_1')[k // 9] if k < 27 else str(st.clock // 11 % 4 + 1)
            if st.plug: st.gone_at = getattr(st, 'gone_at', st.clock); k = st.clock - st.gone_at; n = ('low_1', 'low_2', 'low_3', 'gone')[min(3, k // 9)]
            a = np.tile(PICS['water_' + n][0], (1, st.wide // 16 - 2)); st.wet = np.zeros((128, st.wide), bool); st.wet[96:112, 16:-16] = (a > 0) & (n != 'gone'); im[96:112, 16:-16][a > 0] = np.array([to8(c) for c in A_[2]], np.uint8)[a[a > 0]]
        return im
    s.under = under; s.half_at = None; s.wet = np.zeros((128, s.wide), bool); s.cover = lambda st: st.wet
    def spawn(s, c):
        add = lambda **k: s.shots.append(dict(t=0, **k)); s.sucking = s.rig.wall[s.boss.step[0]].startswith('inhale')
        if c in ('slam', 'slap'): s.shake = 8
        if c in ('slam', 'scrape'): x = s.boss.p[2 if c != 'scrape' else 3][0] >> 8; [add(k='p', pics=['drop_1', 'drop_2'], x=float(x + d * 6), y=-6., vx=d * .9, vy=-1.6, g=.12, life=30, floor=1) for d in (-1, 1)]
        if c == 'plug': s.plug = 1; s.lit = 1; s.shake = 10
    s.spawn = spawn; s.boss.start('hidden'); s.boss.snap(); tick0 = s.tick
    def tick():
        s.sucking = s.rig.wall[s.boss.step[0]].startswith('inhale')
        if s.sucking and s.clock % 14 == 0 and not s.plug:
            for x, y in ((CX - 84, -20), (CX + 78, -34)): s.shots.append(dict(k='p', t=0, pics=['suck_1', 'suck_2'], x=float(x), y=float(y), vx=(CX - x) / 26, vy=(CY - y) / 26, life=24, flip=x > CX))
        tick0()
    s.tick = tick
    s.do(('to', 64), ('face', 1), ('wait', 70)); s.play('enter'); s.play('watch')
    s.do(('to', 84), ('face', 1), ('until', lambda s: s.rig.names[s.boss.step[0]] == 'swept' and s.boss.p[3][0] >> 8 < s.x + 46), ('jump', .6, 14), ('wait', 20)); s.play('sweep')
    s.do(('to', 70), ('until', lambda s: s.rig.names[s.boss.step[0]] == 'fist' and s.boss.t < 9 and s.boss.i > 1), ('roll', 1), ('face', -1), ('slash', 3)); s.play('slam', lambda: int(s.x)); s.do(('to', 96), ('jump', .2), ('slash', 2), ('jump', 0), ('wait', 10)); s.play('stunned')
    s.boss.half = 1; s.half_at = s.clock; s.q = []; s.now = None; s.do(('to', 40), ('call', lambda s: setattr(s, 'ground', -32)), ('jump', .3), ('face', -1), ('pose', 'run', 76), ('wait', 30)); s.play('inhale')
    s.q = []; s.now = None; s.do(('until', lambda s: s.rig.names[s.boss.step[0]] == 'fist' and s.boss.t < 9 and s.boss.i > 1), ('call', lambda s: setattr(s, 'ground', 0)), ('jump', 1.4), ('face', -1), ('slash', 3), ('wait', 30)); s.play('slam', lambda: int(s.x)); s.q = []; s.now = None; s.do(('to', 60), ('face', 1)); s.play('death'); s.rest(40); s.worst(); return s
if __name__ == '__main__':
    from view_big import show; from stage import film; from PIL import Image; from kit import to8
    show([head(), head('O'), head('x'), head('o', 1), eyes(), eyes(1), hand(), hand('palm'), hand('fist'), hand('stuck'), hand('grip'), rope(), rope(-45), rope(-90), drop(0), suck(0)], PAL[0], 8)
    o = np.concatenate([np.array([to8(c) for c in [(2, 1, 6)] + MOUTH], np.uint8)[p.a] for _, p in WALLS], 1); Image.fromarray(o).resize((o.shape[1] * 2, 160), 0).save(f'{gettempdir()}/wall.png')
    film(scene().frames, f'{gettempdir()}/film.png')
