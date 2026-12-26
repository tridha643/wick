"""The great moth: a furred body between two pairs of wings that beat out of step. Every wing is drawn once and mirrored for the other side."""
from tempfile import gettempdir
from big import Big, np
PAL = [[(3, 1, 4), (17, 11, 17), (28, 24, 27)], [(4, 1, 3), (24, 15, 6), (31, 29, 17)]]          # dust-grey wings; gold for the eyes on them, its own eyes and its fur
def wing(P, C, a, big, half, tear):
    """Scalloped edge, a pale margin, an inked band inside it, veins, and one eye."""
    b = Big(); m = b.poly(P); far = np.hypot(b.X, b.Y); b.shade(m, 1, 1, 2)
    def inner(k):
        q = m.copy()
        for _ in range(k): q = q & np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)
        return q
    R = max(np.hypot(*p) for p in P); out = far > R * .5; b.a[m & out & ~inner(2)] = 3; b.a[inner(2) & ~inner(3) & out] = 1
    for x, y in P[2:-2:2]: b.line([(x * .3, y * .3), (x * .62, y * .62)], 1, on=m)
    with b.at(x=C[0], y=C[1], rot=a): b.ell(0, 0, *big, 1, False); b.ell(0, 0, big[0] - 1.2, big[1] - 1.1, 3, False); b.ell(.3, 0, max(1, big[0] * .34), max(1, big[1] * .55), 1, False)
    if half:
        for x, y in tear: q = b.mask([(x * 1.25 - y * .16, y * 1.25 + x * .16), (x * .62, y * .62), (x * 1.25 + y * .16, y * 1.25 - x * .16)]); b.a[q] = 0
        x, y = C; b.a[(b.X - x * .55) ** 2 + (b.Y - y * .55) ** 2 < 3] = 0
    return b.done()
UP = [([(0, 0), (1, -13), (5, -24), (11, -31), (15, -30), (14, -26), (19, -24), (17, -20), (20, -15), (16, -12), (15, -6), (8, 1)], (11, -20), -64), ([(0, -3), (6, -13), (14, -20), (22, -22), (21, -18), (22.6, -14), (19, -12), (20, -7), (16, -5), (14, 0), (4, 4)], (13.6, -11.6), -38),
      ([(0, -3), (6, -4), (11.4, -1), (13.4, 4), (11.6, 6), (13, 11), (10, 12), (8, 17), (5, 13), (1, 5)], (8.6, 5), 40), ([(0, 2), (2, -10), (4, -22), (8, -30), (12, -28), (10, -22), (13, -18), (10, -12), (10, -4), (4, 4)], (7, -16), -74),
      ([(-1, -9), (4, -10), (8, -2), (11, 7), (10, 10), (14, 14), (12, 17), (14, 21), (9, 20), (6, 23), (3, 20), (-1, 22)], (6, 12), 70)]
LOW = [([(0, -2), (6, -8), (12, -9), (13, -5), (14.6, -1), (11, 2), (11, 6), (5, 7)], (8, -1.6), -20), ([(0, -2), (8, -3), (13, 2), (12, 6), (14, 10), (10, 12), (9, 22), (6, 13), (1, 8)], (7.6, 5), 30), ([(0, -1), (6, 2), (9, 8), (8, 12), (10, 16), (6, 18), (5, 26), (3, 17), (-1, 7)], (4.6, 9), 60),
       ([(0, 2), (2, -8), (5, -19), (8, -14), (7, -4), (3, 4)], (4.6, -8), -70), ([(0, 0), (4, 6), (8, 13), (7, 17), (10, 26), (5, 22), (0, 12)], (4.6, 13), 70)]
def upper(k, half=0): """Forewing, right side; the shoulder is at (0, 0). 0 raised, 1 spread, 2 lowered, 3 swept back for a dive, 4 folded over the back."""; P, C, a = UP[k]; return wing(P, C, a, (4.6, 3.6) if k != 3 else (3.6, 2.4), half, [P[4], P[7]])
def lower(k, half=0): """Hindwing with a tail."""; P, C, a = LOW[k]; return wing(P, C, a, (2.8, 2.6), half, [P[3]])
def body(k='calm', half=0):
    """Head on: combed feelers, two lamps for eyes, a ruff, a banded belly."""
    b = Big(); dive = k == 'dive'
    if dive:
        m = b.poly([(-3, -18), (0, -20), (3, -18), (5, -6), (4, 3), (-4, 3), (-5, -6)], 2); b.shade(m, 1, 1, 2); [b.line([(-5, y), (0, y + 1), (4, y)], 1, on=m) for y in (-15, -11, -7)]
        m = b.ell(0, 3, 7, 5.6, 3); [b.line([(x, 1), (x * 1.2, 6)], 2, on=m) for x in (-5, -2, 2, 5)]; h = 10
    else:
        L = 22; m = b.poly([(-5, 0), (5, 0), (5.4, 10), (3.4, L - 3), (0, L), (-3.4, L - 3), (-5.4, 10)], 2); b.shade(m, 1, 1, 2); [b.line([(-5, y), (0, y + 1.4), (5, y)], 1, on=m) for y in range(8, L, 4)]
        m = b.ell(0, 2, 7, 5.4, 3); [b.line([(x, 0), (x * 1.2, 6)], 2, on=m) for x in (-5, -2, 2, 5)]; h = -5 if k != 'fold' else 1
    for f in (-1, 1):
        t = dict(calm=(6.4, -10), scream=(7, -6), dive=(4, 10), fold=(7, -7), hurt=(6.6, 0), blow=(6.6, -11))[k]; q = [(f * 2, h - 3 if not dive else h + 3), (f * t[0] * .8, h + t[1] * .5), (f * t[0], h + t[1])]
        b.line(q, 3); [b.dot((q[0][0] + (q[2][0] - q[0][0]) * u + f, q[0][1] + (q[2][1] - q[0][1]) * u), c=3) for u in (.5, .8)]
    m = b.ell(0, h, 5.6, 4.8, 2 if k != 'fold' else 3); b.shade(m, 1, 1, 1)
    if k == 'fold': b.line([(-3, h + 3.6), (3, h + 3.6)], 2, on=m)
    for f in (-1, 1):
        if k == 'fold': b.line([(f * 1.4 - .5, h - .6), (f * 2.6 - .5, h + .6), (f * 4 - .5, h - .4)], 1)                    # shut, and easy to see that they are
        elif k == 'hurt': b.line([(f * 3 - 1.4, h - 1), (f * 3 + .6, h)], 1)
        else: b.ell(f * 3, h - .6, 2.4, 2.6 if k != 'blow' else 1.7, 3); b.dot((f * 2.4 - .5, h - .6), c=1)
    if k == 'scream': b.ell(0, h + 3.4, 2, 2.4, 1, False)
    if k == 'blow': b.ell(0, h + 3.4, 2.4, 1.4, 3)
    return b.done()
def eyes(k):
    b = Big()
    for f in (-1, 1): b.ell(f * 3.4, 0, 2.6, 2.8 if k == 0 else 1, 3); b.dot((f * 2.4 - .5, 0), c=1)
    return b.done()
def dust(k):
    b = Big(); r = np.random.default_rng(3 + k); n = (9, 12, 9)[k]; w = (4, 6.4, 7)[k]
    for _ in range(n): x, y = r.normal(0, w * .5, 2); x, y = np.clip(x, -3.6, 2.6), np.clip(y * 1.2, -w, w); b.dot((x, y), (x + 1, y), c=2); b.dot((x, y - 1), c=3)
    return b.done(False)
def burn(k):
    b = Big(); R = (4, 7, 7)[k]
    for i in range(6):
        with b.at(rot=i * 60 + k * 20): b.poly([(1, -2), (R, 0), (1, 2)], 2, False)
    b.ell(0, 0, (3, 4, 0.1)[k], None, 3, False)
    if k == 2: b.a[b.X ** 2 + b.Y ** 2 < 16] = 0
    return b.done()
def gust(k):
    b = Big(); [b.line([(-7 + (i * 3 + k * 4) % 7, y), (0, y - 1), (7 - (i * 5 + k * 3) % 6, y)], 3 if i % 2 else 2) for i, y in enumerate((-5, 0, 5))]; return b.done(False)
def ash(k):
    b = Big(); [b.line([(x + (k if i % 2 else -k) * .6, y - k)], 3 if i % 3 else 2, bare=True) for i, (x, y) in enumerate(((-3, 4), (1, 5), (3, 1), (-1, -1), (-3, -5), (2, -6)))]; return b.done(False)


def build():
    from boss_rig import Boss, EASE, HURTS, OPEN, AIM, SHAKE, REACH, KEEP
    w = Boss('moth', 4); w.part('body')
    for n, x, y, l in (('up_r', 3, -2, 0), ('up_l', -3, -2, 0), ('low_r', 3, 12, 1), ('low_l', -3, 12, 1)): w.part(n, 'body', x, y, how=EASE, lag=l)
    w.share = {'up_l': 'up_r', 'low_l': 'low_r'}
    for half in (0, 1):
        T = '_2' * half
        for k, n in enumerate(('high', 'wide', 'down', 'swept', 'fold')): w.pic('up_' + n + T, upper(k, half)); w.pic('low_' + n + T, lower(k, half))
        for n in ('calm', 'scream', 'dive', 'fold', 'hurt', 'blow'): w.pic('body_' + n + T, body(n, half), 1)
        w.pic('eyes' + T, eyes(0), 1); w.pic('eyes_shut' + T, eyes(1), 1)
    w.look = 18
    for i in range(3): w.pic(f'burn_{i + 1}', burn(i), 2)
    for i in range(2): w.pic(f'dust_{i + 1}', dust(i), 0); w.pic(f'gust_{i + 1}', gust(i), 0); w.pic(f'ash_{i + 1}', ash(i), 1)
    def pose(name, b_, u, l, uy=0, ly=0, ux=0, lx=0, y=0): w.pose(name, body=(0, y, 'body_' + b_), up_r=(ux, uy, 'up_' + u), up_l=(-ux, uy, 'up_' + u, 1), low_r=(lx, ly, 'low_' + l), low_l=(-lx, ly, 'low_' + l, 1))
    # the hind pair is always one beat behind
    F = [('high', 'down', 2), ('high', 'high', 0), ('wide', 'high', -2), ('down', 'wide', -3), ('down', 'down', -1), ('wide', 'down', 1)]
    for i, (u, l, y) in enumerate(F): pose(f'fly_{i + 1}', 'calm', u, l, y=y); pose(f'blow_{i + 1}', 'blow', u, l, y=y); pose(f'shake_{i + 1}', 'scream', u, l, y=y, ux=(i % 2) * 2, lx=((i + 1) % 2) * 2)
    pose('rear', 'scream', 'high', 'high', y=-4); pose('rear_2', 'scream', 'high', 'high', y=-6, uy=-1); pose('dive', 'dive', 'swept', 'swept'); w.pose('dive', 'dive', low_r=(0, 0, None), low_l=(0, 0, None)); pose('skid', 'scream', 'wide', 'down', y=-10); pose('fold', 'fold', 'fold', 'fold', y=-22, uy=3, ly=-8); pose('pant', 'fold', 'fold', 'fold', y=-21, uy=3, ux=1, ly=-8); w.pose('fold', 'fold', low_r=(0, 0, None), low_l=(0, 0, None)); w.pose('pant', 'pant', low_r=(0, 0, None), low_l=(0, 0, None)); pose('hurt', 'hurt', 'down', 'down', y=-18, ux=1)
    pose('reel', 'hurt', 'high', 'wide'); pose('reel_2', 'hurt', 'down', 'high')
    for n, b_ in (('ash_1', 'hurt'), ('ash_2', 'fold')): w.pose(n, 'fold', body=(0, -18, 'body_' + b_))
    w.pose('ash_1', 'fold', low_r=(0, 0, None), low_l=(0, 0, None)); w.pose('ash_2', 'ash_1', up_r=(0, 0, None), up_l=(0, 0, None)); w.pose('gone', 'ash_2', body=(0, 0, None))
    w.pose('eyes', 'gone', body=(0, 0, 'eyes')); w.pose('eyes_shut', 'gone', body=(0, 0, 'eyes_shut'))
    w.order = ['body', 'up_r', 'up_l', 'low_r', 'low_l']; A = 'body up_r up_l low_r low_l'
    fly = lambda n, h, vx=0, pre='fly', c='': [(f'{pre}_{i % 6 + 1}', 4, vx, h, 4, REACH, '', '', c if i % 6 == 2 else '') for i in range(n)]
    w.move('hover', *fly(18, -78)); w.move('enter', ('eyes', 40, 0, -78, 3, REACH, '', '', 'chirr'), ('eyes_shut', 5, 0, -78, 3, REACH), ('eyes', 24, 0, -78, 3, REACH), *fly(12, -78, 0, 'shake', 'shriek'), *fly(12, -78))
    one = lambda v: [('rear', 12, -v // 5, -86, 3, REACH, '', '', 'shriek'), ('rear_2', 6, -v // 5, -88, 3, REACH), ('rear', 6, -v // 5, -88, 3, REACH), ('dive', 18, v, -22, 2, REACH, A, '', 'dive'), ('dive', 10, v, -22, 3, REACH, A), ('fly_4', 5, v // 2, -50, 3, REACH), ('fly_5', 5, v // 3, -70, 3, REACH), ('fly_6', 5, 0, -78, 3, REACH)]
    w.move('dive', *one(38)); w.move('dive_back', *one(-38)); w.move('land', ('rear', 24, 0, -84, 3, REACH, '', '', 'shriek'), ('dive', 14, 24, -16, 2, REACH, A, '', 'dive'), ('skid', 14, 14, 0, 2, REACH | SHAKE, '', '', 'thud'), ('fold', 14, 0, 0, 2, REACH), *[(q, 9, 0, 0, 2, REACH | OPEN, '', A) for q in ('pant', 'fold') * 4], ('skid', 8, 0, -20, 3, REACH), *fly(10, -78))
    w.move('dust', *fly(6, -84, 0, 'shake', 'shiver'), *fly(18, -80, 14, 'shake', 'dust'), *fly(6, -78)); w.move('gust', ('rear', 14, 0, -70, 3, REACH, '', '', 'breath'), ('rear_2', 14, 0, -72, 3, REACH), *fly(24, -62, 0, 'blow', 'gust'), *fly(6, -78))
    w.move('hurt', ('hurt', 14, 0, 0, 2, REACH)); w.move('death', *[(q, 8, 0, -50, 3, REACH | SHAKE, '', '', 'shriek' if i == 0 else 'ash') for i, q in enumerate(('reel', 'reel_2') * 3)], ('fold', 20, 0, 0, 3, REACH), ('ash_1', 22, 0, 0, 3, REACH, '', '', 'ash'), ('ash_2', 22, 0, 0, 3, REACH, '', '', 'ash'), ('gone', 80, 0, 0, 3, REACH, '', '', 'light'))
    return w
def scene():
    from boss_pack import table; from stage import Stage, Table
    b = build(); t = table(b); t.ids = b.pic_id; print('slots', {t.parts[k]['name']: v for k, v in t.need.items()}, sum(t.need.values()))
    W = 14; g = ' '.join(['#' * W] + ['#' + '.' * (W - 2) + '#'] * 6 + ['#' * W])
    s = Stage('mothwood', g, [('cocoon', 4, 2), ('bough', 9, 2), ('cocoon', 21, 2)], t, [PAL[0], PAL[0], [(6, 1, 2), (28, 4, 5), (31, 27, 20)], PAL[1]], 112, -78, 1, 0, 50); s.night = 0
    names = t.names; EY = b.pose_id['eyes']; real = t.poses
    def under(st, back):
        if not st.night: return back
        yy, xx = np.mgrid[0:back.shape[0], 0:back.shape[1]]; d = np.sqrt((xx - st.x) ** 2 + ((yy - 112 - st.y + 18) * 1.15) ** 2); from kit import BAYER
        bay = np.tile(BAYER, (back.shape[0] // 4 + 1, back.shape[1] // 4 + 1))[:back.shape[0], :back.shape[1]]; im = back.copy(); im[(d > 34) & ((d - 34) / 14 > bay)] = 0; return im
    s.under = under; show0 = s.boss.sprites
    def sprites(floor=0, pal=4):
        q = show0(floor, pal)
        if s.night and not s.dying and np.hypot((s.boss.x >> 8) - s.x, (s.boss.y >> 8) - s.y + 18) > 52: x, y = s.boss.p[0][0] >> 8, s.boss.p[0][1] >> 8; e = t.pics[b.pic_id['eyes']]; return [(x + sx, y - 5 + sy, a, 7, False) for (sx, sy), a in zip(e['spots'], e['tiles'])]
        return q
    s.boss.sprites = sprites
    def spawn(s, c):
        x, y = s.boss.x >> 8, s.boss.y >> 8; add = lambda **k: s.shots.append(dict(t=0, **k))
        if c == 'dust': [add(k='p', pics=['dust_1', 'dust_2'], x=float(x + d), y=float(y + 24), vy=.42, vx=d * .008, life=120, hold=9, dust=1) for d in (-14, 14)]
        if c == 'gust': [add(k='p', pics=['gust_1', 'gust_2'], x=float(x + d * 24), y=-22. - 18 * (i ^ (s.clock // 24 & 1)), vx=2.6 * d, life=34, hold=4, flip=d < 0) for i, d in enumerate((1 if s.x > x else -1,))]; s.push = 20
        if c == 'ash': [add(k='p', pics=['ash_1', 'ash_2'], x=float(x + d), y=float(y - 8), vy=-.5, vx=d * .03, life=26, hold=12, loop=0) for d in ((-14, 4) if s.clock & 8 else (-3, 13))]
        if c == 'thud': s.shake = 7
        if c == 'light': s.lit = 1; s.night = 0; s.shake = 4
    s.spawn = spawn; s.push = 0; s.dying = 0; tick0 = s.tick
    def tick():
        s.push -= 1
        if s.push > 0 and s.anim not in ('roll',): s.x += .55 * (1 if s.x > s.boss.x >> 8 else -1)
        for q in s.shots:
            if q.get('dust') and any(z['k'] == 'bullet' and abs(z['x'] - q['x']) < 9 and abs(z['y'] - q['y']) < 10 for z in s.shots): q.update(pics=['burn_1', 'burn_2', 'burn_3'], t=0, life=15, hold=5, loop=0, dust=0, vy=0); s.white = 5 if abs(q['x'] - (s.boss.x >> 8)) < 34 and q['y'] - (s.boss.y >> 8) < 46 else s.white
        tick0()
    s.tick = tick; s.boss.start('hover'); s.boss.snap()
    s.do(('to', 60), ('face', 1), ('wait', 60)); s.play('enter'); s.boss.face = -1
    s.do(('wait', 14), ('roll', 1), ('wait', 20), ('face', 1), ('wait', 16), ('roll', -1), ('wait', 30)); s.play('dive'); s.play('dive_back')
    s.now_do(('to', 112), ('wait', 34), ('fire', 100, 'fire_up'), ('wait', 20)); s.boss.x = 84 << 8; s.boss.face = 1; s.play('dust')
    s.now_do(('to', 60), ('face', 1), ('wait', 30), *[q for _ in range(3) for q in (('pose', 'run', 10), ('roll', 1), ('wait', 6))]); s.boss.x = 130 << 8; s.play('gust')
    s.boss.half = 1; s.night = 1; s.now_do(('to', 66), ('face', 1), ('wait', 70), ('roll', 1), ('wait', 20)); s.boss.x = 170 << 8; s.boss.face = -1; s.play('hover'); s.play('dive')
    s.now_do(('to', 84), ('face', 1), ('until', lambda s: s.boss.step[7]), ('call', lambda s: s.now_do(('to', (s.boss.x >> 8) - 30), ('face', 1), ('slash', 3), ('wait', 20))), ('slash', 1), ('wait', 20)); s.boss.x = 180 << 8; s.play('land'); s.now_do(('to', 70), ('face', 1)); s.dying = 1; s.play('death'); s.rest(40); s.worst(); return s
if __name__ == '__main__':
    from view_big import show; from stage import film
    show([upper(i) for i in range(5)] + [upper(1, 1)] + [lower(i) for i in range(5)] + [body(k) for k in ('calm', 'scream', 'dive', 'fold', 'hurt', 'blow')] + [eyes(0), dust(0), dust(1), burn(0), burn(1), gust(0), ash(0)], PAL[0], 8, f=f'{gettempdir()}/big.png')
    film(scene().frames, f'{gettempdir()}/film.png')
