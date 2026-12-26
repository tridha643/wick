"""Every creature at true speed, area by area, with the hero in frame: walk, wind-up, attack, tired, then he cuts it open and throws it into the next.
Simulated at 60 steps a second and sampled at 50, the fastest a GIF can hold."""
from tempfile import gettempdir
import importlib, sys
import show
from show import *
import bug_moves as BM
ENV = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']
CASTS = ['cfCF', 'chxHX', 'fdkFDR', 'shekSEK', 'wpsWP', 'aqkAQ']
W_ = 30
PROPS2 = [lambda x: [('capital', x + 11, 2), *[('shaft', x + 11, y) for y in (4, 6, 8, 10, 12)], ('candelabra', x + 2, 2)], lambda x: [('root', x + 14, -2), ('root', x + 14, 6), ('husk', x + 4, 0), ('bulb', x + 12, 0)],
          lambda x: [('bell', x + 5, 1), ('rope', x + 13, 0), ('window', x + 0, 2)], lambda x: [('outfall', x + 4, 1), ('flange', x + 15, 2), *[('pipe', x + 15, y) for y in range(4, 14)]],
          lambda x: [('moth', x + 4, 2), ('cocoon', x + 16, 2)], lambda x: [('figure', x + 7, 0), ('slit', x + 1, 3), *[('bars', x + 1, y) for y in range(5, 9)]]]
GR = ' '.join(['#' * W_] + ['#' + '.' * (W_ - 2) + '#'] * 6 + ['#' * W_])
FLY = 'fwd'
pics = {}
def pic_of(k, p):
    if (k, p) not in pics: q = BM.frame(k, BM.real(k, p)); pics[k, p] = (q.a, q.dx)
    return pics[k, p]


def bug(im, k, state, t, x, y, face, area, white=False, tumble=False):
    loop, st = BM.moves(k)[state]; n = sum(h for _, h in st); t = t % n if loop else min(t, n - 1)
    for p, h in st:
        if t < h: break
        t -= h
    a, dx = pic_of(k, p); left = face < 0
    if tumble: a = a[-16:]
    if state == 'flung' and tumble % 2: a = a[::-1]
    pal = WHITE if white else BM.palettes(area)[BM.colour(k, state)]
    paint(im, a, int(x) - 8 + (-dx if left else dx), FLOOR + int(y) - a.shape[0], pal, left)


def scene(n):
    A_ = importlib.import_module(ENV[n]).area(); props = sum((PROPS2[n](x) for x in (1, 21, 41)), [])
    rooms = [room(A_, GR, props, l, w=W_) for l in (0, 1)]; cast = CASTS[n]
    hx = 40.; clock = 0; cam = 0.; fx = []; shots = []; shake = 0; ground = lambda k: -30 if k in 'fF' else -14 if k in 'wW' else -58 if k in 'dD' else -56 if k in 'pP' else 0
    foes = [dict(k=k, x=100. + 58 * i, y=float(ground(k)), st='special' if k in 'eEpP' else 'calm', t=i * 5, white=0, vx=0., vy=0., home=100. + 58 * i) for i, k in enumerate(cast)]
    out = []
    def tick(pose, mood, mt, arc_=None, hop=0):
        nonlocal clock, cam, shake
        clock += 1
        for e in foes:
            e['t'] += 1; e['white'] -= 1
            if e is not cur and e['st'] == 'calm' and e['k'] not in 'dDsSqQ': e['x'] += .25 * (1 if (clock // 40 + foes.index(e)) % 2 else -1); e['face'] = 1 if (clock // 40 + foes.index(e)) % 2 else -1
        for f_ in fx: f_[4] += 1
        fx[:] = [f_ for f_ in fx if f_[4] < f_[5] * len(f_[0])]
        for s in shots: s['x'] += s['vx']; s['y'] += s['vy']; s['vy'] += s.get('g', 0); s['t'] += 1
        for s in shots[:]:
            if s['y'] > 0 or s['t'] > s['life']:
                shots.remove(s)
                if s['n'] == 'glob': fx.append([[BM.SHOTS['splat'][0]], BM.palettes(n)[2], s['x'], -8, 0, 7])
        shake = max(0, shake - 1); want = min(max(hx - 44, 0), W_ * 16 - VIEW); cam += max(-3.4, min(3.4, (want - cam) * .12))
        dead = sum(e['st'] == 'gone' for e in foes); im = rooms[1 if dead * 2 >= len(cast) else 0].copy()
        for e in foes:
            if e['st'] == 'gone': continue
            if e['k'] in 'pP' and (e['st'] in ('special', 'rear')):
                for yy in range(16, FLOOR + int(e['y']) - 15): 
                    if 0 <= int(e['x']) - 1 < im.width: im.putpixel((int(e['x']) - 1 + (0 if e.get('face', -1) > 0 else 0), yy), to8((31, 31, 31)))
            bug(im, e['k'], e['st'], e['t'], e['x'], e['y'], e.get('face', -1), n, e['white'] > 0, tumble=e['t'] // 4 + 2 if e['st'] == 'flung' else False)
        draw(im, pose, FLAMES[f'{mood}_{mt // MOODS[mood][1] % len(MOODS[mood][0]) + 1}', 3] if mood else None, int(hx), FLOOR + int(hop), look='suit', arc_=arc_)
        for s in shots: a = BM.SHOTS[s['n']]; a = a[s['t'] // 5 % len(a)]; paint(im, a, int(s['x']) - a.shape[1] // 2, FLOOR + int(s['y']) - 16, BM.palettes(n)[2], s['vx'] < 0)
        for p, pal, px, py, age, hold in fx:
            q = p[min(age // hold, len(p) - 1)]; q = getattr(q, 'a', q); paint(im, q, int(px) - q.shape[1] // 2, FLOOR + int(py) - q.shape[0] // 2, pal)
        c = int(cam); sh = (0, 1, -1, 2, -2)[shake % 5] if shake else 0
        out.append(im.crop((c, sh, c + VIEW, 128 + sh)))
    idle = [q for q, h in A['idle'][2] for _ in range(h)]
    def wait(m, f=None):
        for i in range(m):
            if f: f(i)
            tick(idle[clock % len(idle)], 'calm', clock)
    def play_(k, upto=99, f=None):
        mood, _, st = A[k]; names = [q for q, h in st for _ in range(h)][:upto]
        for i, q in enumerate(names):
            if f: f(i)
            a = None
            if k in ARCS and 0 <= (j := (i - STRIKE[k]) // 3) < 3: a = ARCS[k][j]
            tick(q, mood, i, a)
    def burst_(e): e['st'] = 'burst'; e['t'] = 0
    cur = None
    wait(20)
    for i, e in enumerate(foes):
        cur = e; k = e['k'].lower() if e['k'] != 'R' else 'R'; e['face'] = -1
        gap = dict(s=74, q=74, x=70, f=52, h=54, R=58).get(k, 40)
        while hx < e['x'] - gap:                                              # run up to it
            hx += 1.75; tick(f'run_{clock // 3 % 8 + 1}', 'run', clock)
        def st(s): e['st'] = s; e['t'] = -1
        rear = sum(h for _, h in BM.moves(e['k'])['rear'][1])
        if k == 'a': st('special'); wait(14, lambda i: e.update(x=e['x'] - .8))
        st('rear'); wait(rear); st('rush'); y0 = e['y']; go = e['x'] - hx - 25
        if k == 'c': wait(14, lambda i: e.update(x=e['x'] - min(go / 9, 2.6) * (i < 9)))
        elif k == 'x': wait(20, lambda i: e.update(x=e['x'] - go / 20))
        elif k == 'f': wait(20, lambda i: e.update(x=e['x'] - go / 20, y=y0 + (22 * (i + 1) / 20)))
        elif k == 'w': wait(26, lambda i: e.update(x=e['x'] - go / 26, y=y0 + 10 * (i + 1) / 26))
        elif k == 'h': wait(24, lambda i: e.update(x=e['x'] - go / 24, y=-34 * (1 - ((i - 11.5) / 12) ** 2) if i < 23 else 0)); shake = 3; fx.append([PUFF, DUST, e['x'], -5, 0, 4])
        elif k == 'd': wait(12, lambda i: e.update(y=min(0, y0 + .42 * (i + 1) ** 2))); e['y'] = 0; shake = 4; fx.append([PUFF, DUST, e['x'], -5, 0, 4])
        elif k == 'p': wait(14, lambda i: e.update(y=min(0, y0 + .3 * (i + 1) ** 2))); e['y'] = 0; st('calm'); wait(24, lambda i: e.update(x=e['x'] - (go) / 24))
        elif k == 'e': wait(22, lambda i: e.update(x=e['x'] - go / 22, y=-20 * (1 - ((i - 10.5) / 11) ** 2) if i < 21 else 0))
        elif k == 's': shots.append(dict(n='glob', x=e['x'] - 9, y=-8., vx=-1.25, vy=-2.5, g=.14, t=0, life=99)); wait(44)
        elif k == 'q':
            def three(i):
                if i in (1, 13, 25): shots.append(dict(n='bolt', x=e['x'] - 12, y=-4., vx=-2.6, vy=0., t=0, life=26)); fx.append([[MUZZLE[1]], FIRE, e['x'] - 14, -11, 0, 3])
            wait(36, three)
        elif k == 'R':
            shake = 6
            for v in (-1.3, 1.3): shots.append(dict(n='wave', x=e['x'] + 10 * np.sign(v), y=0., vx=v, vy=0., t=0, life=46))
            wait(18); st('tired')
            for j in range(36): tick('take_off' if j < 3 else 'rise' if j < 14 else 'top' if j < 20 else 'fall_1' if j < 34 else 'land_1', 'rise' if j < 16 else 'fall', j, hop=-34 * (1 - ((j - 18) / 18) ** 2))
        else: wait(18, lambda i: e.update(x=e['x'] - .5 * (i < 6)))
        st('tired'); wait(16 if k not in 'dq' else 30)
        while hx < e['x'] - 28: hx += 2.2; tick(f'run_{clock // 3 % 8 + 1}', 'run', clock)
        e['y'] = 0 if k not in 'fw' else e['y']
        def hit(at, state, throw=False):
            def f(i):
                nonlocal shake, hx
                if i < 4: hx += .8
                if i == at:
                    e['white'] = 6; st(state); fx.append([CLASH if throw else HIT, FIRE if throw else STEEL, e['x'] - 2, e['y'] - 9, 0, 3]); shake = 6 if throw else 3
                    if throw: e.update(vx=2.4, vy=-3.0, face=-1)
                if e['st'] == 'broken' and i > at: e['x'] += .5 if i < at + 6 else 0
                if e['st'] == 'flung': fly_()
            return f
        def fly_():
            e['x'] += e['vx']; e['vy'] += .19; e['y'] += e['vy']
            nx = foes[i + 1] if i + 1 < len(foes) else None
            if nx and nx['x'] - e['x'] < 12: burst_(e); nx['white'] = 6; nx['x'] += 5; fx.append([HIT, STEEL, nx['x'] - 8, nx['y'] - 8, 0, 3])
            elif e['y'] >= 0: e['y'] = 0; burst_(e)
        play_('slash_a', 13, hit(1, 'broken'))
        if e['k'].isupper(): play_('slash_b', 13, hit(1, 'broken')); play_('slash_c', 24, hit(8, 'flung', True))
        else: play_('slash_b', 13, hit(1, 'flung', True))
        for j in range(60):
            if e['st'] == 'flung': fly_()
            elif e['st'] == 'burst' and e['t'] >= 7: e['st'] = 'gone'
            elif e['st'] == 'gone': break
            tick(idle[clock % len(idle)], 'calm', clock)
    cur = None; wait(16)
    return out


def save(ims, f, scale=3):
    cols = sorted({c for im in ims for _, c in im.getcolors(9999)}); assert len(cols) <= 256, len(cols)
    key = lambda a: a[..., 0].astype(int) << 16 | a[..., 1].astype(int) << 8 | a[..., 2]
    ks = np.array([r << 16 | g << 8 | b for r, g, b in cols]); pal = sum(map(list, cols), []) + [0] * (768 - 3 * len(cols)); o = []
    for im in ims:
        p = Image.fromarray(np.searchsorted(ks, key(np.array(im))).astype(np.uint8).repeat(scale, 0).repeat(scale, 1), 'P'); p.putpalette(pal); o.append(p)
    o[0].save(f, save_all=True, append_images=o[1:], duration=20, loop=0, optimize=False); print(f, len(ims), 'pictures', len(cols), 'colours')


if __name__ == '__main__':
    which = [int(c) for c in sys.argv[1]] if len(sys.argv) > 1 else range(6); every = []
    for n in which:
        fr = scene(n); print(ENV[n], len(fr)); every += [fr[int(i * 1.2)] for i in range(int(len(fr) / 1.2))]
    s = every[::int(sys.argv[2]) if len(sys.argv) > 2 else 24]; c = 8; o = Image.new('RGB', (c * 162, -(-len(s) // c) * 130))
    for i, q in enumerate(s): o.paste(q, (i % c * 162, i // c * 130))
    o.save(f'{gettempdir()}/film.png'); print(o.size)
    if len(sys.argv) < 2: save(every, '../creatures.gif')
