"""The great bell: forty pixels of bronze with an eye cast in its waist, on a chain, with a clapper that lags behind."""
from tempfile import gettempdir
from big import Big, np
PAL = [[(3, 1, 3), (19, 10, 5), (31, 24, 11)], [(3, 1, 3), (12, 12, 18), (27, 28, 31)]]           # bronze; iron for the chain and clapper
def bell(tilt=0, half=0, eye='-'):
    b = Big(); m = {0: 1.6, 20: 2, 40: 5, 74: 8.5}[tilt]; right = [(4, 5), (10, 8), (12.6, 15), (13.4, 24), (15, 31), (18.6, 37), (18.8, 40.6)]
    with b.at(rot=-tilt):
        b.ell(0, 3, 4.6, 4.6, 2); b.ell(0, 2.6, 1.8, 2, 0)
        body = b.poly([(-x, y) for x, y in right[::-1]] + right); lip = b.ell(0, 40, 18.8, m, 2, False); body |= lip
        b.shade(body, 2, 4, 3, dx=-1, dy=0 if tilt < 60 else -1)
        for y, w in ((12, 11.6), (14, 12.2), (33, 16)): b.line([(-w, y), (-w * .5, y + 1), (w * .5, y + 1), (w, y)], 3 if y != 14 else 1, on=body)
        b.line([(-17, 36), (-8, 37.4), (8, 37.4), (17, 36)], 1, on=body)
        if tilt: b.ell(0, 40.4, 16.6, max(1.4, m - 1.6), 1, False); b.line([(-17, 40), (-9, 40 + m * .8), (0, 40 + m - 1), (9, 40 + m * .8), (17, 40)], 3)
        for x in (-7, 0, 7): b.line([(x - 1, 9.4), (x + 1, 9.4)], 1, on=body)
        if eye == '-': b.line([(-7, 23), (-3, 25), (3, 25), (7, 23)], 1); b.line([(-6, 25), (-3, 27)], 1); b.line([(6, 25), (3, 27)], 1)
        else:
            b.ell(0, 24, 8, 5 if eye == 'O' else 3.4, 1, False); b.ell(0, 24, 6.6, 3.8 if eye == 'O' else 2.4, 3, False); b.ell(0, 24.4, 1.8, 2.6, 1, False)
            b.line([(-9, 18), (-1, 20.4)], 1); b.line([(9, 18), (1, 20.4)], 1)
        if half:
            b.line([(8, 6), (5, 11), (9, 15), (6, 19)], 1); b.line([(9, 6), (6, 11), (10, 15), (7, 19)], 3); b.line([(11, 28), (8, 32), (12, 36)], 3); b.line([(10, 28), (7, 32), (11, 36)], 1)
    a, x, y = b.done()
    if half and tilt < 60:
        with b.at(rot=-tilt): b.a[b.mask([(9, 44), (11, 37.6), (13.4, 40), (15, 36.8), (17.6, 45)])] = 0
        b.a[:, :] = np.where(b.a > 0, b.a, 0); ys, xs = np.nonzero(b.a); a, x, y = b.a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), int(xs.min()) - 72, int(ys.min()) - 72
    return a, x, y
BANDS = 3
def bands(d):
    """Cuts a picture into strips of 16 rows, so each is one row of sprites."""
    a, x, y = d; out = []
    for k in range(BANDS):
        q = a[k * 16:k * 16 + 16]
        if not q.any(): q = np.zeros((1, 1), np.uint8); q[0, 0] = 1; out.append((q, 0, y + k * 16)); continue
        xs = np.nonzero(q.any(0))[0]; ys = np.nonzero(q.any(1))[0]; out.append((q[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], x + int(xs[0]), y + k * 16 + int(ys[0])))
    assert a.shape[0] <= 48, a.shape; return out
def clap(hot=0):
    b = Big(); b.line([(-1, -9), (-1, 0)], 2); b.line([(0, -9), (0, 0)], 3); m = b.ell(0, 3, 6, 5.6); b.shade(m, 2, 2, 1); return b.done()
def link(k):
    b = Big(); b.ell(0, -4, 3, 4.4, 2); b.ell(0, -4, 1.2, 2.4, 0); b.line([(0, 0), (0, 5)], 3); b.line([(-1, 0), (-1, 5)], 2); return b.done()
def toll(k):
    """The note, running along the floor."""
    b = Big()
    for r, c in ((14, 2), (10, 3)) if k == 0 else ((15, 3), (11, 2)):
        m = ((b.X + 6) ** 2 + (b.Y - 2) ** 2 < r * r) & ((b.X + 6) ** 2 + (b.Y - 2) ** 2 > (r - 2.4) ** 2) & (b.X > -1) & (b.Y < 0) & (b.Y > -13); b.a[m] = c
    return b.done()
def shard(k):
    b = Big(); [b.poly([(x, y), (x + 5, y - 4), (x + 6, y + 2), (x + 2, y + 4)], c) for x, y, c in (((-7, -4, 2), (2, 2, 3)) if k == 0 else ((-7, 3, 3), (1, -4, 2)))]; return b.done()


def build():
    from boss_rig import Boss, EASE, SPRING, BETWEEN, HURTS, OPEN, AIM, KEEP, SHAKE, REACH
    w = Boss('bell', 2); w.part('top', y=30, how=EASE, lag=2); w.part('waist', 'top'); w.part('lip', 'top'); w.part('clapper', 'top', y=44, how=SPRING, lag=3 | 3 << 4, mx=52, my=50)
    for i in (1, 2, 3): w.part(f'link{i}', None, how=BETWEEN, lag=2 * i - 1, to='top')
    w.share = {'link2': 'link1', 'link3': 'link1'}
    for half in (0, 1):
        for n, t, e in (('calm', 0, '-'), ('glare', 0, 'O'), ('lean', 20, 'o'), ('far', 40, 'O'), ('tipped', 74, '-')):
            for k, d in enumerate(bands(bell(t, half, e))): w.pic(f'{n}_{k}' + '_2' * half, d)
        w.pic('clap' + '_2' * half, clap(), 1); w.pic('link' + '_2' * half, link(0), 1)
    w.look = 17
    for i in range(2): w.pic(f'toll_{i + 1}', toll(i), 2); w.pic(f'shard_{i + 1}', shard(i))
    def pose(name, x, y, pic, cx=0, cy=0, flip=0, **kw): w.pose(name, top=(x, y, pic + '_0', flip), waist=(0, 0, pic + '_1', flip), lip=(0, 0, pic + '_2', flip), clapper=(cx, cy, 'clap'), link1=(0, 0, 'link'), link2=(0, 0, 'link'), link3=(0, 0, 'link'), **kw)
    pose('hang', 0, 0, 'calm'); pose('wake', 0, 0, 'glare')
    for n, L in (('', 38), ('low_', 52)):
        for k, (pic, a) in enumerate((('glare', 0), ('lean', 20), ('far', 40))):
            for f in (0, 1) if k else (0,):
                s_ = -1 if f else 1; sn, cs = np.sin(np.radians(a)), np.cos(np.radians(a)); pose(f'{n}swing_{k * s_}', int(round(s_ * L * sn)), int(round(L * cs - 30)), pic, int(round(s_ * 44 * sn)), int(round(44 * cs - 44)), f)
    pose('lift', 0, -14, 'glare', 0, -4); pose('lift_2', 0, -11, 'glare', 0, -4); pose('slam', 0, 32, 'glare', 0, -8); pose('settle', 0, 28, 'calm', 0, -6)
    pose('tip', 0, 22, 'tipped', 38, -30); pose('ring_1', 3, 2, 'lean', 14, -4); pose('ring_2', -3, 2, 'lean', -14, -4, 1); pose('hurt', -5, 16, 'far', 20, -20); pose('crack', 0, 22, 'far', 10, -8)
    w.pose('split', 'crack', top=(-12, 10), waist=(6, 4), lip=(-6, 10), clapper=(24, 10), link1=(0, 0, None), link2=(0, 0, None), link3=(0, 0, None)); w.pose('heap', 'split', top=(-20, 40), waist=(0, 0, None), lip=(20, -30), clapper=(56, -11)); w.pose('gone', 'heap', top=(-20, 40, None), waist=(0, 0, None), lip=(0, 0, None))
    w.order = ['clapper', 'top', 'waist', 'lip', 'link1', 'link2', 'link3']; w.fixed = 4; w.whole = ['top', 'waist', 'lip']; B = 'top waist lip clapper'
    def swings(n): return [(n + 'swing_1', 9, 8, 0, 0, 0, B), (n + 'swing_2', 15, 0, 0, 0, 0, B), (n + 'swing_1', 7, -10, 0, 0, 0, B), (n + 'swing_0', 7, -16, 0, 0, 0, B, '', 'whoosh'), (n + 'swing_-1', 7, -10, 0, 0, 0, B), (n + 'swing_-2', 15, 0, 0, 0, 0, B), (n + 'swing_-1', 7, 10, 0, 0, 0, B), (n + 'swing_0', 7, 16, 0, 0, 0, B, '', 'whoosh')]
    w.move('hang', ('hang', 60)); w.move('enter', ('hang', 50), ('wake', 40, 0, 0, 0, SHAKE, '', '', 'toll'), ('hang', 10))
    w.move('swing', ('wake', 12, 0, 0, 0, 0, '', '', 'creak'), ('swing_-2', 28), *swings(''), *swings(''), ('swing_1', 9), ('hang', 20)); w.move('low_swing', ('wake', 12, 0, 0, 0, 0, '', '', 'creak'), ('low_swing_-2', 28), *swings('low_'), *swings('low_'), ('swing_1', 9), ('hang', 20))
    w.move('slam', ('lift', 8, 0, 0, 0, 0, '', '', 'creak'), *[(f'lift{"_2" * (i % 2)}', 5) for i in range(5)], ('slam', 14, 0, 0, 0, SHAKE, B, '', 'slam'), ('settle', 20), ('tip', 16), ('tip', 56, 0, 0, 0, OPEN, '', 'clapper', 'gape'), ('hang', 24))
    w.move('double_slam', ('lift', 8, 0, 0, 0, 0, '', '', 'creak'), *[(f'lift{"_2" * (i % 2)}', 5) for i in range(4)], ('slam', 14, 0, 0, 0, SHAKE, B, '', 'slam'), ('lift', 24), ('slam', 14, 0, 0, 0, SHAKE, B, '', 'slam'), ('settle', 20), ('tip', 16), ('tip', 50, 0, 0, 0, OPEN, '', 'clapper', 'gape'), ('hang', 24))
    w.move('call', *[(f'ring_{i % 2 + 1}', 9, 0, 0, 0, 0, '', '', 'toll' if i % 2 == 0 else '') for i in range(6)], ('wake', 12, 0, 0, 0, 0, '', '', 'flies'), ('hang', 60))
    w.move('hurt', ('hurt', 12), ('tip', 10)); w.move('death', ('crack', 20, 0, 0, 0, SHAKE, '', '', 'crack'), ('wake', 16, 0, 0, 0, SHAKE), ('crack', 20, 0, 0, 0, SHAKE, '', '', 'crack'), ('split', 26, 0, 0, 0, 0, '', '', 'snap'), ('heap', 26, 0, 0, 0, SHAKE, '', '', 'slam'), ('gone', 80, 0, 0, 0, 0, '', '', 'toll'))
    return w
def scene():
    from boss_pack import table; from stage import Stage, Table
    import bug_moves as BM
    b = build()
    from boss_rig import pack, cut_tiles
    for p in ('move_1', 'move_2', 'wind_1', 'hit_1', 'burst_1', 'burst_2'): q = BM.frame('f', p); b.pic('fly_' + p, (q.a, -8 + q.dx, -8), 0); b.pics[-1]['pal'] = 0
    t = table(b); t.ids = b.pic_id; print('slots', {t.parts[k]['name']: v for k, v in t.need.items()}, sum(t.need.values()))
    W = 13; g = ' '.join(['#' * W] + ['#' + '.' * (W - 2) + '#'] * 6 + ['#' * W])
    s = Stage('belfry', g, [('window', 3, 3), ('window', 17, 3), ('wheel', 9, -3)], t, [BM.palettes(2)[0], PAL[0], [(6, 1, 2), (28, 4, 5), (31, 27, 20)], PAL[1]], 104, -108, 1, 0, 50)
    def spawn(s, c):
        x = s.boss.p[0][0] >> 8; add = lambda **k: s.shots.append(dict(t=0, **k))
        if c == 'slam': s.shake = 10; [add(k='p', pics=['toll_1', 'toll_2'], x=float(x + 16 * d), y=0, vx=1.7 * d, life=50, hold=5, flip=d < 0) for d in (1, -1)]
        if c == 'toll': s.shake = 4
        if c in ('crack', 'snap'): s.white = 5; [add(k='p', pics=['shard_1', 'shard_2'], x=float(x + d), y=-60., vx=v, vy=-1.5, g=.12, life=60, hold=5, floor=1) for d, v in ((-10, -.8), (12, 1))]
        if c == 'flies': [add(k='p', pics=['fly_move_1', 'fly_move_2'], x=float(q), y=-104., vx=v, vy=1.1, g=-.012, life=70, hold=4, flip=q > s.x) for q, v in ((28, .1), (180, -.6), (110, -.3))]
    s.spawn = spawn; s.boss.start('hang'); s.boss.snap()
    s.do(('to', 72), ('wait', 60)); s.play('enter')
    s.do(('wait', 34), ('roll', 1), ('roll', 1), ('wait', 20), ('face', -1), ('wait', 10), ('roll', -1), ('roll', -1), ('face', 1), ('wait', 20)); s.play('swing')
    s.do(('to', 58), ('face', 1), ('until', lambda s: s.boss.step[8] and s.rig.cues[s.boss.step[8]] == 'slam'), ('wait', 6), ('jump', 0), ('wait', 8), ('roll', 1), ('to', 118), ('jump', .3, 99), ('slash', 3), ('wait', 20)); s.play('slam')
    s.boss.half = 1; s.do(('to', 104), ('wait', 70), ('face', 1), ('fire', 40), ('face', -1), ('fire', 24)); s.play('call')
    s.do(('to', 60), ('face', 1), ('roll', 1), ('roll', 1), ('wait', 20), ('roll', -1), ('roll', -1), ('wait', 20)); s.play('low_swing')
    s.do(('to', 52), ('face', 1), ('wait', 40), ('jump', 0), ('wait', 6), ('jump', 0), ('wait', 12), ('to', 116), ('slash', 3)); s.play('double_slam'); s.do(('to', 50), ('face', 1)); s.play('death'); s.lit = 1; s.rest(50); s.worst(); return s
if __name__ == '__main__':
    from view_big import show; from stage import film
    show([bell(t, h, e) for h in (0, 1) for t, e in ((0, '-'), (0, 'O'), (20, 'o'), (40, 'O'), (74, '-'))] + [clap(), link(0), toll(0), toll(1), shard(0)], PAL[0], 8)
    film(scene().frames, f'{gettempdir()}/film.png')
