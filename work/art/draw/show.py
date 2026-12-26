"""The look test: one unbroken run of moves in a Crossing room, simulated at 60 steps a second. A GIF can't hold 60, so it samples at 50.
Also draws the key-pose sheet."""
from tempfile import gettempdir, mkdtemp
import sys
from fighter import *
import crossing, beasts
from kit import room
OUT = '..'
AREA = crossing.area()
CELLS = 23; LAMP = 18
GRID = ' '.join(['#' * CELLS] * 1 + ['#' + '.' * (CELLS - 1)] * 5 + ['#' + '.' * (LAMP - 1) + 'L' + '.' * (CELLS - LAMP - 1)] + ['#' * CELLS])
PROPS = [('capital', 8, 2), *[('shaft', 8, y) for y in (4, 6, 8, 10, 12)], ('candelabra', 14, 2), ('capital', 24, 2), *[('shaft', 24, y) for y in (4, 6, 8, 10, 12)]]
FLOOR = 112
HUSK = [(2, 1, 3), (19, 19, 25), (31, 31, 31)]
WHITE = [(31, 31, 31)] * 3
DUST = [(12, 12, 15), (19, 19, 22), (25, 25, 27)]
VIEW = 160
def cloud(*balls):
    p = Pic(16, 16, 0)
    for cx, cy, r in balls: p.a[np.hypot(p.X - cx, p.Y - cy) < r] = 2
    p.a[(p.a == 2) & (np.roll(p.a, 1, 0) == 0)] = 3
    return p
PUFF = [cloud((6, 11, 2.6), (10, 11.5, 2.1)), cloud((4, 10, 2.1), (9, 8.5, 2.6), (12.5, 11, 1.6)), cloud((2.5, 8.5, 1.3), (8, 6, 1.7), (13.5, 9.5, 1.1))]
GLINT = burst(8, 0, 4, 4, 1.5, core=1.5)


def play(look, rooms):
    """Yields one finished screen for every 60th of a second."""
    x, y, vy, lit, cam, shake, stop = 40., 0., 0., 0, 0., 0, 0
    fx, drops, shots = [], [], []        # effects: [pictures, palette, x, y, age, hold]
    foes = [dict(x=210., y=0., vx=0., vy=0., hp=99, t=0, hit=0, act='walk', face=-1), dict(x=288., y=0., vx=0., vy=0., hp=3, t=0, hit=0, act='walk', face=-1)]
    clock = 0
    puff = lambda px, py=-5: fx.append([PUFF, DUST, px, py, 0, 4])

    def screen(name, mood, mt, arc_=None):
        im = rooms[lit].copy()
        fl = FLAMES[f'{mood}_{mt // MOODS[mood][1] % len(MOODS[mood][0]) + 1}', 3] if mood else None
        for e in foes:
            if e['hp'] <= 0 and e['act'] != 'thrown': continue
            k = {'windup': 'windup', 'attack': 'attack'}.get(e['act'], ('move_a', 'move_b')[e['t'] // 8 % 2])
            paint(im, beasts.pics['crawler'][k].a, int(e['x']) - 8, FLOOR - 16 + int(e['y']), WHITE if e['hit'] > 0 else HUSK, e['face'] < 0, e['act'] == 'thrown')
            if e['act'] == 'windup' and e['t'] < 5: paint(im, GLINT.a, int(e['x']) - 10, FLOOR - 17, STEEL)
        draw(im, name, fl, int(x), FLOOR + int(y), look=look, arc_=arc_)
        for s in shots: paint(im, SPARK[clock // 3 % 2].a, int(s[0]) - 8, FLOOR + int(s[1]) - 8, FIRE)
        for p, pal, px, py, age, hold in fx:
            q = p[min(age // hold, len(p) - 1)]; paint(im, q.a, int(px) - q.w // 2, FLOOR + int(py) - q.h // 2, pal)
        for d in drops:
            for i in range(2):
                for j in range(2): 
                    if 0 <= int(d[0]) + i < im.width and FLOOR + int(d[1]) + j < 128: im.putpixel((int(d[0]) + i, FLOOR + int(d[1]) + j), to8((31, 25, 14)))
        c = int(cam)
        sh = (0, 1, -1, 2, -2)[shake % 5] if shake else 0
        return im.crop((c + 0, sh, c + VIEW, 128 + sh))

    def world():
        nonlocal cam, shake, lit, clock
        clock += 1
        for e in foes:
            e['t'] += 1; e['hit'] -= 1
            if e['act'] == 'thrown':
                e['x'] += e['vx']; e['vy'] += .2; e['y'] = min(e['y'] + e['vy'], 0); e['vy'] = -1.4 if e['y'] == 0 else e['vy']
                if e['hp'] <= 0: continue
            elif e['act'] == 'walk': e['x'] += .3 * e['face'] if e['t'] % 2 else 0
            elif e['act'] == 'attack': e['x'] += 1.6 * e['face'] if e['t'] < 12 else 0
            else: e['x'] += e['vx']; e['vx'] *= .8
        for s in shots[:]:
            s[0] += 5
            e = foes[1]
            if e['act'] == 'thrown' and e['hp'] > -9 and abs(s[0] - e['x']) < 11:
                shots.remove(s); e['hp'] = -9; e['act'] = 'gone'; shake = 6
                fx.append([CLASH, FIRE, e['x'], e['y'] - 8, 0, 4])
                for i in range(7): drops.append([e['x'], e['y'] - 8, (i - 3) * .55, -2.2 - (i * 7 % 3) * .5])
            elif s[0] > LAMP * 16 + 6 and not lit: shots.remove(s); lit = 1; fx.append([CLASH, FIRE, LAMP * 16 + 8, -14, 0, 4])
            elif s[0] > cam + VIEW: shots.remove(s)
        for f_ in fx: f_[4] += 1
        fx[:] = [f_ for f_ in fx if f_[4] < f_[5] * len(f_[0])]
        for d in drops: d[0] += d[2]; d[1] = min(d[1] + d[3], -2); d[3] = 0 if d[1] >= -2 else d[3] + .22; d[2] *= 1 if d[1] < -2 else 0
        shake = max(0, shake - 1)
        want = min(max(x - 62, 0), CELLS * 16 - VIEW); cam += max(-3.4, min(3.4, (want - cam) * .14))

    def step(name, mood, mt, arc_=None):
        """One frame of play, then any hit-stop: the world freezes and the flame does too."""
        nonlocal stop
        world(); yield screen(name, mood, mt, arc_)
        while stop: stop -= 1; yield screen(name, mood, mt, arc_)

    def anim(k, upto=None, move=lambda i: 0, each=None):
        nonlocal x
        mood, _, st = A[k]; i = 0
        names = [n for n, h in st for _ in range(h)][:upto]
        for i, n in enumerate(names):
            x += move(i)
            if each: each(i)
            a = None
            if k in ARCS:
                q = (i - STRIKE[k]) // 3
                if 0 <= q < 3: a = ARCS[k][q]
            yield from step(n, mood, i, a)

    def strike(at, dmg, throw=False):
        def go(i):
            nonlocal stop, shake
            e = foes[1]
            if i != at: return
            puff(x - 12)
            e['hit'] = 6; e['hp'] -= dmg; e['act'] = 'hurt'; e['vx'] = 1.6; stop = 6 if throw else 4; shake = 7 if throw else 3
            fx.append([CLASH if throw else HIT, FIRE if throw else STEEL, e['x'] - 2, -9, 0, 3])
            if throw: e.update(act='thrown', vx=1.2, vy=-2.7, hp=1)
        return go

    def rest(n):
        names = [q for q, h in A['idle'][2] for _ in range(h)]
        for i in range(n): yield from step(names[i % len(names)], 'calm', i)
    yield from rest(180)
    yield from anim('tie')
    yield from rest(16)
    yield from anim('take_off')
    vy = -58 / 16; puff(x); i = 0
    while True:
        x += 1.25; y += vy; vy = min(vy + (3 if vy < 0 else 7) / 16, 2.5); i += 1
        if y >= 0: y = 0; break
        n, m = ('rise', 'rise') if vy < -.9 else ('top', 'calm') if vy < .7 else (f'fall_{i // 4 % 2 + 1}', 'fall')
        yield from step(n, m, i)
    puff(x - 9); puff(x + 9); shake = 3
    yield from anim('land')
    for i in range(30):
        x += 1.5
        if i % 12 == 3: puff(x - 8, -3)
        yield from step(f'run_{i // 3 % 8 + 1}', 'run', i)
        if i == 10: foes[0].update(act='windup', t=0)
    puff(x - 6); foes[0].update(act='attack', t=0)
    yield from anim('roll', move=lambda i: 2.7 if i < 20 else 2)
    foes[0].update(act='walk', face=1)
    yield from anim('slash_a', 13, lambda i: 2.4 if i < 4 else .15, strike(1, 1))
    yield from anim('slash_b', 13, lambda i: 2 if i < 4 else .1, strike(1, 1))
    yield from anim('slash_c', 24, lambda i: 0 if i < 6 else 3 if i < 9 else .3 if i < 14 else 0, strike(8, 1, True))
    for r in range(2):
        def shoot(i):
            if i == 3:
                g = F['fire_2']; shots.append([x + g.hand[0] + 12, g.hand[1] - 2]); fx.append([MUZZLE, FIRE, x + g.hand[0] + 11, g.hand[1] - 2, 0, 2])
        yield from anim('fire', None, lambda i: -1 if i == 3 else 0, shoot)
    yield from anim('fire', None, lambda i: 0)
    yield from rest(24)
    yield from anim('cuff')
    yield from rest(10)
    for i in range(64):
        x += 1.75
        if i % 12 == 3: puff(x - 8, -3)
        yield from step(f'run_{i // 3 % 8 + 1}', 'run', i)


def gif():
    rooms = [room(AREA, GRID, PROPS, l, w=CELLS) for l in (0, 1)]
    ims = []
    for look in ('suit',):
        fr = list(play(look, rooms)); print(look, len(fr), 'frames of play')
        ims += [fr[int(i * 1.2)] for i in range(int(len(fr) / 1.2))]
    cols = sorted({c for im in ims for _, c in im.getcolors(9999)}); print(len(cols), 'colours')
    lut = {c: i for i, c in enumerate(cols)}
    key = lambda a: a[..., 0].astype(int) << 16 | a[..., 1].astype(int) << 8 | a[..., 2]
    ks = np.array([r << 16 | g << 8 | b for r, g, b in cols]); pal = sum(map(list, cols), []) + [0] * (768 - 3 * len(cols))
    out = []
    for im in ims:
        p = Image.fromarray(np.searchsorted(ks, key(np.array(im))).astype(np.uint8).repeat(4, 0).repeat(4, 1), 'P'); p.putpalette(pal); out.append(p)
    out[0].save(f'{OUT}/hero_look.gif', save_all=True, append_images=out[1:], duration=20, loop=0, optimize=False)
    frames = mkdtemp(prefix='wick-frames-')
    print('Frames in', frames)
    for n, k in enumerate(range(0, len(ims), 7)): ims[k].save(f'{frames}/{n:03}.png')
    return ims


def budget():
    """Every picture the animations can show, with its flame and arc: the most sprites on one line."""
    top = {}
    for k, (mood, _, st) in A.items():
        i = 0; seen = set()
        for n, h in st:
            for _ in range(h):
                q = (i - STRIKE[k]) // 3 if k in ARCS else -1
                for j in range(len(MOODS[mood or 'dash'][0])): seen.add((n, f"{mood or 'dash'}_{j + 1}", q if 0 <= q < 3 else None))
                i += 1
        for n, m, q in seen:
            r = load(n, FLAMES[m, 3], 'suit', ARCS[k][q] if q is not None else None)
            top[k] = max(top.get(k, (0,)), (r[0], n, m, str(q)))
    return top


def poses():
    """The key poses in both outfits at 4x: the big shapes only."""
    row = [('Idle', 'idle_1', 'calm', None), ('Breath', 'idle_3', 'calm', None), ('Tie', 'tie_2', 'calm', None), ('Cuff', 'cuff_1', 'calm', None), ('Run', 'run_1', 'run', None), ('Run', 'run_4', 'run', None),
           ('Rise', 'rise', 'rise', None), ('Fall', 'fall_1', 'fall', None), ('Land', 'land_1', 'land', None), ('Roll', 'roll_1', 'dash', None), ('Roll', 'roll_2', 'dash', None), ('Roll', 'roll_3', 'dash', None),
           ('Roll', 'roll_4', 'dash', None), ('Roll', 'roll_5', 'dash', None), ('Uncurl', 'roll_6', 'dash', None), ('Slash 1', 'slash_a1', 'swing', 0), ('Hold', 'slash_a2', 'swing', None), ('Slash 2', 'slash_b1', 'swing', 0),
           ('Hold', 'slash_b2', 'swing', None), ('Wind up', 'slash_c1', 'flare', None), ('Slash 3', 'slash_c2', 'flare', 0), ('Hold', 'slash_c4', 'flare', None), ('Aim', 'fire_2', 'spit', None), ('Kick', 'fire_1', 'spit', None),
           ('Run and gun', 'run_fire_1', 'spit', None), ('Gun up', 'fire_up_2', 'spit_up', None), ('Gun down', 'fire_down_2', 'spit_up', None), ('Thrust', 'thrust_2', 'swing', None), ('Down slash', 'down_2', 'fall', None), ('Air dash', 'dash_2', 'dash', None),
           ('Second jump', 'wings_2', 'rise', None), ('Wall', 'cling_1', 'fall', None), ('Heal', 'heal_2', 'duck', None), ('Hurt', 'hurt_1', 'duck', None), ('Rest', 'sit_1', 'calm', None), ('Death', 'melt_5', 'duck', None)]
    from PIL import ImageDraw, ImageFont
    import importlib
    # Each row stands in a different area's unlit room, on its real wall and rock colours.
    dark = [importlib.import_module(n).area()['dark'] for n in ('crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer')]
    cw, ch, cols = 72, 60, 6
    out = Image.new('RGB', (cols * cw, 6 * ch), (0, 0, 0)); d = []
    for i, (label, n, m, q) in enumerate(row):
        pal = dark[i // cols]
        c = Image.new('RGB', (cw, ch), to8(pal[0][0]))
        for yy in range(ch - 7, ch):
            for xx in range(cw): c.putpixel((xx, yy), to8(pal[2][1 if yy > ch - 7 else 3]))
        arc_ = ARCS[n[:-1]][q] if q is not None else None
        draw(c, n, FLAMES[m + '_1', 3], 30, ch - 7, look='suit', arc_=arc_)
        if i == 0: paint(c, beasts.pics['crawler']['move_a'].a, 52, ch - 7 - 16, HUSK, True)
        X, Y = i % cols * cw, i // cols * ch
        out.paste(c, (X, Y)); d.append((X, Y, label))
    out = out.resize((out.width * 4, out.height * 4), 0); t = ImageDraw.Draw(out); f_ = ImageFont.load_default(16)
    for X, Y, label in d: t.text((X * 4 + 8, Y * 4 + 6), label, fill=(255, 255, 255), font=f_)
    out.save(f'{OUT}/hero_poses.png')


if __name__ == '__main__':
    print(budget()); poses()
    import json
    json.dump({n: dict(head=[int(v) for v in g.head[0]], neck=list(map(int, g.neck)), hand=list(map(int, g.hand)), palm=list(map(int, g.palm))) for n, g in F.items()}, open(f'{OUT}/hero_anchors.json', 'w'), indent=0)
    for n in ('idle_1', 'run_1', 'land_1', 'slash_c3'):
        ys, xs = np.nonzero(F[n].a); h = head_of(F[n]) if n != 'roll_3' else None
        print(n, 'x', xs.min() - CX, xs.max() - CX, 'top', min(ys.min() - GY, h[2] if h else 0), 'bottom', ys.max() - GY, 'head', F[n].head[0], 'neck', F[n].neck)
    ims = gif(); half = ims
    s = half[::5]; c = 8
    o = Image.new('RGB', (c * 162, -(-len(s) // c) * 130))
    for i, q in enumerate(s): o.paste(q, (i % c * 162, i // c * 130))
    o.resize((o.width * 3 // 2, o.height * 3 // 2), 0).save(f'{gettempdir()}/film.png'); print(o.size, len(s))
