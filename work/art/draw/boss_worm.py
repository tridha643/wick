"""The thorn worm: a living bramble root. A thorn-crested head with a hooked beak, leading eight barrel segments."""
from tempfile import gettempdir
from big import Big, np
PAL = [[(1, 1, 2), (11, 14, 6), (25, 27, 13)], [(2, 1, 3), (17, 10, 13), (31, 24, 22)]]          # bark; the bloom at its death
def head(rot=0, jaw=0., half=0, eye='o', flip=False):
    b = Big()
    with b.at(rot=rot, sx=.83):
        for q in ([(-4, -6), (-5.6, -14), (3, -9)], [(3, -8), (1, -16), (9, -8)], [(-4, 6), (-5.6, 13), (4, 8)]): m = b.poly(q, 3)
        if half: b.poly([(8, -8), (8, -14), (13, -6)], 3); b.poly([(2, 8), (2, 14), (8, 9)], 3)
        with b.at(rot=jaw * 34, px=1, py=3):
            for x in (9, 13): b.poly([(x, 5), (x + 1.4, .6), (x + 3, 5)], 3, False)
            m = b.poly([(-2, 3), (8, 4.4), (15, 3.4), (18, 1), (16.6, 7), (9, 10.6), (1, 9.4)]); b.shade(m, 1, 1, 1)
        with b.at(rot=-jaw * 24, px=1, py=-2):
            for x in (6, 10): b.poly([(x, 1), (x + 1.6, 6), (x + 3, 1)], 3, False)
            m = b.poly([(-6, -5), (0, -9), (8, -9.6), (15, -7), (20, -1), (20.4, 6), (17.6, 2.6), (13, 2), (-2, 4), (-6, 2)]); b.shade(m, 2, 2, 2)
            if eye == 'o': b.ell(9, -3.6, 2.5, 2.2, 3); b.dot((10, -3.4), (10, -4.4)); b.line([(5, -7), (12, -5.6)])
            elif eye == 'x': b.line([(7, -6), (11, -2)]); b.line([(11, -6), (7, -2)]) 
            elif eye == '-': b.line([(6, -4), (11, -3)])
            if half: b.line([(-3, -6), (1, -3), (0, 0), (4, 2)], 3)
        b.line([(-3, -7), (-1, -3), (-1, 2)], 1)
    return b.done()
def seg(rot=0, half=0):
    """A barrel of bark as long as it is thick, ringed and thorned. On a slant it's longer and thinner, so that a chain on a curve has no gaps and still fits 16x16."""
    b = Big(); sx, sy = (1.05, .8) if rot % 90 else (1, 1)
    with b.at(rot=rot, sx=sx, sy=sy):
        for x, y in ((-3, -5.4), (3.4, -5.4), (-3, 5.4), (3.4, 5.4)) if not rot % 90 else ((-1, -5.4), (1.4, 5.4)): b.poly([(x - 2.6, y * .6), (x - 2, y * 1.36), (x + 2.4, y * .7)], 3, False)
        m = b.poly([(-6.6, -3.4), (-5, -5.6), (3, -5.6), (6.8, -3.4), (6.8, 3.4), (3, 5.6), (-5, 5.6), (-6.6, 3.4)])
    b.shade(m, 2, 2, 1)
    with b.at(rot=rot, sx=sx, sy=sy):
        b.line([(-4, -6), (-3, 0), (-4, 6)], 1, on=m); b.line([(1.4, -6), (2.6, 0), (1.4, 6)], 1, on=m)
        if half: b.line([(-6, -2), (-1, 0), (1, 3), (6, 2)], 3, on=m)
    return b.done()
def tail(rot=0, half=0):
    """The thin end: one sprite wide when it stands."""
    b = Big(); sx = 1.15 if rot % 90 else 1
    with b.at(rot=rot, sx=sx): m = b.poly([(-6.6, -1.4), (-4, -3.2), (4, -3.2), (6.6, -1.8), (6.6, 1.8), (4, 3.2), (-4, 3.2), (-6.6, 1.4)])
    b.shade(m, 1, 1, 1)
    with b.at(rot=rot):
        b.line([(-1, -3), (0, 3)], 1, on=m)
        if half: b.line([(-4, -1), (4, 1)], 3, on=m)
    return b.done()
def thorn(k):
    b = Big(); b.poly([(-2.6, -4), (0, 7), (2.6, -4)], 2); b.line([(-1.5, -4), (-.5, 4)], 3)
    if k: b.line([(-2, -7), (-2, -5)], 3, bare=True); b.line([(1, -8), (1, -5)], 3, bare=True)
    return b.done()
def dust(k):
    """The floor lifts before it breaks. Stands on y = 0."""
    b = Big(); h = (4, 7, 10)[k]
    for x, r in ((-7, 3.2), (-2, 4.2), (3, 4.4), (8, 3)): b.ell(x * (1 + k * .06), -h * (.45 if abs(x) > 5 else .8), r - k * .5, r - k * .3, 2)
    b.line([(-10, -1), (10, -1)], 3); b.dot((-9, -h - 3), (2, -h - 5), (9, -h - 2), c=3); return b.done()
def flower(k):
    """What's left: the bramble blooms."""
    b = Big(); n = (3.4, 4.6, 5.6)[k]
    for i in range(5):
        with b.at(rot=i * 72 - 90, y=-9): b.ell(n * .62, 0, n * .62, n * .4, 2)
    b.ell(0, -9, 2.6, 2.6, 3); b.line([(0, -5), (1, -1)], 1); return b.done()
def shard(k):
    b = Big(); [b.poly([(x, y), (x + 4, y - 3), (x + 5, y + 2)], c) for x, y, c in (((-6, -4, 2), (2, -5, 3), (-3, 3, 3), (3, 4, 2)) if k == 0 else ((-8, -7, 3), (5, -6, 2), (-7, 5, 2), (5, 6, 3)))]; return b.done()


def build():
    from boss_rig import Boss, EASE, ALONG, HEADING, HURTS, OPEN, AIM, KEEP, TRAIL, SHAKE, REACH
    w = Boss('worm', 1); w.part('head', turn=HEADING)
    N = 7
    for i in range(1, N + 1): w.part(f's{i}', 'head' if i == 1 else f's{i - 1}', how=EASE, lag=1, mx=14, my=14, turn=ALONG)
    w.back = {f's{i}': 3 + i * 7 for i in range(1, N + 1)}; w.share = {}
    LOOK = [('ahead', (0, .25)), ('up_ahead', (-45, .5)), ('up', (-90, .5)), ('down_ahead', (45, .3)), ('down', (90, .1)), ('roar', (0, 1)), ('spit', (-84, .8)), ('back', (-24, .7)), ('hurt', (-18, .6, 'x')), ('rest', (6, .3, '-')), ('level', (0, 0))]
    for half in (0, 1):
        for n, q in LOOK: w.pic(n + '_2' * half, head(q[0], q[1], half, *(q[2:] or ())))
        for n, r in (('seg', 0), ('seg_rise', -45), ('seg_up', -90), ('seg_fall', 45)): w.pic(n + '_2' * half, seg(r, half))
        for n, r in (('tail', 0), ('tail_rise', -45), ('tail_up', -90), ('tail_fall', 45)): w.pic(n + '_2' * half, tail(r, half))
    w.look = 19
    for n, f, k, pal in (('thorn', thorn, 2, 2), ('dust', dust, 3, 0), ('shard', shard, 2, 0), ('flower', flower, 3, 2 + 1)):
        for i in range(k): w.pic(f'{n}_{i + 1}', f(i), pal)
    S = [f's{i}' for i in range(1, N + 1)]; body = lambda *q: {s: (*o, 'seg' if s < 's5' else 'tail') for s, o in zip(S, q)}
    # each offset is from the piece before it
    w.pose('leap', head=(0, 0, 'ahead'), **body(*[(-14, 0)] * 7))
    w.pose('deep', head=(0, 0, 'up'), **body((0, 11), *[(0, 14)] * 6))
    w.pose('stand', head=(0, 0, 'level'), **body((-11, 8), (-7, 13), (-1, 14), (3, 13), (2, 13), (0, 13), (0, 13)))
    w.pose('rear', head=(0, 0, 'back'), **body((-8, 12), (4, 14), (9, 11), (4, 13), (-4, 12), (-3, 13), (0, 13)))
    w.pose('sweep', head=(0, 0, 'roar'), **body((-12, 8), (-8, 13), (-5, 14), (-2, 14), (0, 13), (0, 13), (0, 13)))
    w.pose('roar', 'stand', head=(0, 0, 'roar'))
    w.pose('flop', head=(0, 0, 'rest'), **body((-10, -13), (-6, -14), (-13, -4), (-13, 7), (-5, 13), (-2, 13), (0, 13)))
    w.pose('gasp', 'flop', head=(0, 0, 'level'))
    w.pose('hurt', 'flop', head=(0, 0, 'hurt'), s1=(-6, -13), s2=(-8, -13))
    w.pose('tall', head=(0, 0, 'up_ahead'), **body((-7, 12), (-3, 14), (3, 14), (2, 14), (-1, 13), (-1, 13), (0, 13)))
    w.pose('gulp', 'tall', head=(0, 0, 'level'), s1=(-10, 7), s2=(-6, 12), s3=(5, 12))
    w.pose('spit', 'tall', head=(0, 0, 'spit'), s1=(-2, 11), s2=(-1, 14), s3=(1, 14))
    w.pose('writhe', 'tall', head=(0, 0, 'hurt'), s1=(-11, 9), s2=(8, 11), s3=(10, 11), s4=(-6, 13)); w.pose('writhe_2', 'tall', head=(0, 0, 'spit'), s1=(5, 13), s2=(-9, 11), s3=(-9, 11), s4=(7, 12))
    w.pose('fall_1', 'flop', head=(0, 0, 'hurt'), s5=(-5, 13, None), s6=(0, 10, None), s7=(0, 10, None)); w.pose('fall_2', 'fall_1', s3=(-9, 3, None), s4=(0, 10, None)); w.pose('fall_3', 'fall_2', s1=(-9, 3, None), s2=(0, 10, None)); w.pose('gone', 'fall_3', head=(0, 0, None))
    w.walks = 1; w.order = ['head'] + S; H = 'head'
    under = ('deep', 30, 0, 0, 0, 0, '', '', '')
    # pose, frames, speed across, speed down, pull down, flags, what hurts, what can be hurt, cue
    Y = lambda h, fl=0: (0, h, 3, fl | REACH)
    w.move('hidden', ('deep', 1))
    w.move('enter', ('deep', 40, *Y(40, SHAKE), '', '', 'rumble'), ('stand', 34, *Y(-46)), ('rear', 24, *Y(-58)), ('roar', 44, *Y(-44, SHAKE), '', '', 'roar'), ('stand', 20, *Y(-46)), ('deep', 40, *Y(44)))
    w.move('burst', ('deep', 1, 0, 40, 0, AIM), ('deep', 36, *Y(40), '', '', 'dust'), ('leap', 74, 20, -104, 44, TRAIL, [H, *S], '', 'burst'), ('leap', 30, 0, 48, 0, TRAIL, [H, *S], '', 'dig'))
    w.move('sweep', ('deep', 6, *Y(40), '', '', 'dust'), ('stand', 26, *Y(-40)), ('rear', 30, -10, -46, 3, REACH, '', '', 'hiss'), ('sweep', 50, 48, -25, 2, REACH | SHAKE, [H], '', 'plough'), ('flop', 12, 14, -9, 2, REACH, '', '', 'thud'),
           ('flop', 46, *Y(-9, OPEN), '', [H], 'dizzy'), ('gasp', 12, *Y(-11, OPEN), '', [H]), ('flop', 12, *Y(-9, OPEN), '', [H]), ('deep', 40, *Y(44)))
    w.move('rain', ('deep', 6, *Y(40), '', '', 'dust'), ('tall', 32, *Y(-82)), ('gulp', 28, *Y(-66), '', '', 'gulp'), ('spit', 10, *Y(-86), '', '', 'spit'), ('tall', 8, *Y(-80)), ('spit', 10, *Y(-86), '', '', 'spit'), ('tall', 8, *Y(-80)), ('spit', 10, *Y(-86), '', '', 'spit'), ('tall', 20, *Y(-80)), ('deep', 40, *Y(44)))
    w.move('hurt', ('hurt', 10, -8, -14, 1, REACH), ('flop', 10, 8, -9, 2, REACH))
    w.move('death', ('writhe', 14, *Y(-70, SHAKE), '', '', 'scream'), ('writhe_2', 14, *Y(-80)), ('writhe', 14, *Y(-70, SHAKE)), ('writhe_2', 14, *Y(-80)), ('fall_1', 16, 6, 40, 8, SHAKE, '', '', 'pop'), ('fall_2', 18, *Y(-9), '', '', 'pop'), ('fall_3', 24, *Y(-9), '', '', 'pop'), ('gone', 90, 0, 0, 0, 0, '', '', 'bloom'))
    return w
def scene():
    from boss_pack import table; from stage import Stage, Table
    b = build(); t = table(b); t.ids = b.pic_id; print('wide', {p['name']: (p['a'].shape[::-1], len(p['spots'])) for p in b.pics if p['name'][0] != 't' and '_2' not in p['name']}); print('slots', {t.parts[k]['name']: v for k, v in t.need.items()}, sum(t.need.values()))
    W = 14; g = ' '.join(['#' * W] + ['#' + '.' * (W - 2) + '#'] * 6 + ['#' * W])
    s = Stage('rootwell', g, [('root', 2, 0), ('root', 2, 8), ('husk', 11, 2), ('bulb', 22, 0), ('root', 23, 4)], t, [PAL[0], PAL[0], [(6, 1, 2), (28, 4, 5), (31, 27, 20)], PAL[1]], 160, 40, -1, 0, 60)
    def spawn(s, c):
        x = s.boss.x >> 8; y = s.boss.y >> 8; add = lambda **k: s.shots.append(dict(t=0, **k))
        if c in ('dust', 'rumble', 'burst', 'dig', 'thud'): add(k='p', pics=['dust_1', 'dust_2', 'dust_3'], x=x, y=0, life=36 if c in ('dust', 'rumble') else 15, hold=5, loop=c in ('dust', 'rumble'))
        if c == 'spit': [add(k='p', pics=['thorn_1', 'thorn_2'], x=float(x + d), y=-104., vx=v, vy=-1., g=.05, life=140, floor=1) for d, v in ((-8, -1.3), (6, .9), (0, -.4))]
        if c == 'pop':
            for i in {'fall_1': (5, 6, 7), 'fall_2': (3, 4), 'fall_3': (1, 2)}[b.poses[s.boss.step[0]]['name']]:
                q = s.boss.p[i]; add(k='p', pics=['shard_1', 'shard_2'], x=q[0] >> 8, y=min(-6, q[1] >> 8), vy=-.6, g=.08, life=12, hold=6)
            s.white = 4
        if c == 'bloom':
            for i, dx in enumerate((-20, 12, -48)): add(k='p', pics=['flower_1', 'flower_2', 'flower_3'], x=x + dx, y=0, life=90, hold=8 + i * 3, loop=0)
        if c in ('burst', 'dig', 'thud'): s.shake = 8
    s.spawn = spawn; s.boss.start('hidden'); s.boss.snap()
    s.do(('wait', 30), ('face', 1)); s.play('enter')
    s.do(('to', 74), ('wait', 20), ('roll', 1), ('wait', 6), ('face', -1), ('wait', 60)); s.play('burst', 80); s.rest(10)
    s.boss.x = 186 << 8; s.boss.y = 40 << 8; s.boss.snap(); s.do(('to', 110), ('face', 1), ('until', lambda s: s.boss.step[0] == b.pose_id['sweep'] and s.boss.x >> 8 < s.x + 40), ('roll', 1), ('jump', -2.2, 99, 12), ('face', -1), ('slash', 3), ('wait', 30)); s.play('sweep'); s.rest(16)
    s.boss.half = 1; s.boss.x = 120 << 8; s.boss.y = 40 << 8; s.boss.snap(); s.do(('to', 50), ('face', 1), ('wait', 60), ('roll', 1), ('wait', 20), ('roll', -1), ('wait', 20)); s.play('rain'); s.rest(16)
    s.do(('wait', 24), ('roll', 1), ('wait', 80), ('roll', -1)); s.boss.y = 40 << 8; s.boss.snap(); s.play('burst', int(s.x)); s.boss.y = 40 << 8; s.boss.snap(); s.play('burst', int(s.x))
    s.boss.x = 150 << 8; s.boss.y = 40 << 8; s.boss.snap(); s.do(('to', 70), ('face', 1), ('wait', 250)); s.play('sweep'); s.boss.x = 150 << 8; s.boss.y = -62 << 8; s.play('death'); s.rest(40)
    s.worst(); return s
if __name__ == '__main__':
    from stage import film
    film(scene().frames, f'{gettempdir()}/film.png')
