"""python show_hero.py   out/hero.png: every drawing of the hero and the effects on the old well's wall. out/hero.gif: a fall, with the
game's own speeds (sixteenths of a pixel a frame), sampled at 30 a second."""
from PIL import ImageFont
from kit import *
import commons, fx, hero, old_well

PLACE = old_well.place(); PLACE['pal'][CRATE] = commons.WOOD
OUT = HERE / 'out'
FONT = ImageFont.load_default(11)
WALLS = well(PLACE, ['#........#'] * 27)


def cell(f, n, w=44, h=52, x=22, y=42):
    """One drawing on a piece of the wall."""
    top = 16 + n * 37 % 300; left = 24 + n * 23 % 60
    s = Screen(WALLS[top:top + h, left:left + w].copy()); s.frame(f, x, y)
    return s.show(commons.SPRITES)


def strips(anims, scale=4, **k):
    """Each animation in a row, with its name."""
    out = []; n = 0
    for name, fr in anims:
        ims = []
        for f, t in fr: ims.append(cell(f, n, **k)); n += 1
        w, h = ims[0].size
        im = Image.new('RGB', (len(ims) * (w * scale + 4), h * scale + 18), (20, 20, 24)); d = ImageDraw.Draw(im)
        d.text((2, 2), name + '  ' + ' '.join(str(t) for _, t in fr), fill=(255, 190, 90), font=FONT)
        for i, q in enumerate(ims): im.paste(q.resize((w * scale, h * scale), 0), (i * (w * scale + 4), 16))
        out.append(im)
    return out


def flow(ims, width):
    """Strips packed into rows."""
    at = []; x = y = row = 0
    for im in ims:
        if x and x + im.width > width: x = 0; y += row + 6; row = 0
        at.append((x, y)); x += im.width + 14; row = max(row, im.height)
    out = Image.new('RGB', (width, y + row), (20, 20, 24))
    for im, p in zip(ims, at): out.paste(im, p)
    return out


def stack(ims):
    out = Image.new('RGB', (max(i.width for i in ims), sum(i.height + 10 for i in ims)), (20, 20, 24)); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + 10
    return out


def png():
    A, E = hero.animations(), fx.effects()
    him = flow(strips([(k, v[1]) for k, v in A.items()]), 1480)
    fxs = strips([(k, v) for k, v in E.items()], w=52, h=48, x=26, y=22)
    if hasattr(fx, 'digits'): fxs += strips([('digits, times', [(f, '') for f in fx.digits() + [fx.times()]])], w=16, h=20, x=4, y=2)
    real = [f for _, v in A.items() for f, _ in v[1]]
    small = stack([Image.fromarray(np.concatenate([np.asarray(cell(f, i + j, w=30, x=15)) for j, f in enumerate(real[i:i + 48])], 1)) for i in range(0, len(real), 48)])
    stack([him, flow(fxs, 1480), small]).save(OUT / 'hero.png')


# Something to land on. The real creatures are drawn elsewhere.
BUG = art("....11111111.... ..112222222211.. .12233322222221. .12332222222221. 1222222222222221 1222112222112221 1222112222112221 1222222222222221 .11111111111111. ..11..1111..11..")


class Clip:
    """A clip that plays once, or comes round to its loop."""
    def __init__(s, frames, loops=None): s.f, s.loops, s.i, s.t = frames, loops, 0, 0
    def step(s):
        s.t += 1
        if s.t >= s.f[s.i][1]:
            if s.i + 1 < len(s.f): s.i += 1; s.t = 0
            elif s.loops is not None: s.i, s.t = s.loops, 0
            else: return False
        return True
    @property
    def pic(s): return s.f[s.i][0]


def gif(scale=3):
    A, E = hero.animations(), fx.effects()
    rows_ = ['#........#'] * 7 + ['#####....#'] + ['#........#'] * 21 + ['#.....==.#'] + ['#........#'] * 27 + ['#' * 10] * 4
    cratey, floor = 29 * 16, 57 * 16
    whole, broken = (well(PLACE, r) for r in (rows_, [r.replace('=', '.') for r in rows_]))
    x, y, vy, face, ground = 34., 112., 0, 1, True
    now, play, mode = 'idle', Clip(A['idle'][1], 0), ''
    crate, bugs = True, [[108, 47 * 16], [40, floor - 10]]
    fxs, shots, shells, out = [], [], [], []; hits = 0; fast = 0; ammo = 7; wait = 0; cam = 40.; lost = 0; dead = 0; rest = 0

    def go(name):
        nonlocal now, play
        now, play = name, Clip(A[name][1], A[name][0])
    def effect(name, ex, ey, held=None, vel=(0, 0), flip=False): fxs.append([Clip(E[name]), ex, ey, held, vel, flip])

    for t in range(900):
        done = not play.step()
        busy = now in ('shoot', 'dry', 'stomp', 'hurt', 'slam', 'land', 'launch', 'over', 'cheer', 'death') and not done
        # The script of what he does.
        move = 0
        if hits == 0 and t > 50 and y < 700: move = 1 if x < 108 else 0
        if ground and y >= floor and now != 'slam' and hits < 2 and not busy: move = -1
        if move and now not in ('hurt', 'death'): x += move * 1.25; face = move
        if now == 'hurt': x += .8
        if ground and t > 50 and x > 76 and y < 200: vy = -58; ground = False; go('launch'); busy = True
        if not ground:
            vy = min(40, vy + 3); y += vy / 16; fast = fast + 1 if vy >= 40 else 0
            wait = max(0, wait - 1)
            trigger = 422 < y < 500 or 600 < y < 650
            if trigger and vy > 0 and not wait and now != 'stomp':
                wait = 8
                if ammo:
                    ammo -= 1; vy = -12; go('shoot'); busy = True; effect('flash', 0, 0, True)
                    shots.append([x, y + 6, Clip(E['bullet'], 0)]); shells.append([x + 5, y - 3, .9, -1.9, Clip(E['shell'], 0)])
                elif now != 'dry': go('dry'); busy = True; effect('dry', x, y)
            for b in bugs[:]:
                if vy > 0 and abs(b[0] - x) < 12 and b[1] - 2 < y < b[1] + 8 and hits == 0:
                    bugs.remove(b); y = b[1]; vy = -50; ammo = 7; go('stomp'); busy = True; effect('ring', x, y); effect('pop', b[0], b[1] + 5)
            if vy > 0 and y >= floor:
                y = floor; ground = True
                if now not in ('hurt', 'death'):
                    go('slam' if fast > 20 else 'land'); busy = True; effect('dust', x, y)
                vy = 0; mode = ''
            elif not busy and now != 'death':
                want = 'rise' if vy < -8 else 'plunge' if fast > 24 else 'fall'
                if want == 'fall' and now in ('rise', 'launch'): want = 'over'
                if now != want and not (now == 'over' and not done): go(want)
        elif now == 'death': pass
        elif not busy:
            want = 'run' if move else 'idle'
            if now != want: go(want)
            for b in bugs:
                if y >= floor and abs(b[0] - x) < 13:
                    hits += 1
                    effect('spark', x - 6, y - 8)
                    if hits == 1: go('hurt'); vy = -40; ground = False
                    else: go('death'); dead = t
        if dead and t == dead + 14: effect('smoke', x + 1, y - 30, None, (0, -.35))
        if dead and t == dead + 60: effect('smoke', x - 6, y - 14, None, (0, -.3))
        if dead and t > dead + 110: break
        for s in shots[:]:
            s[1] += 5; s[2].step()
            if crate and s[1] > cratey - 4: crate = False; shots.remove(s); effect('chip', s[0], cratey); effect('splinters', 112, cratey + 6)
            elif s[1] > y + 80: shots.remove(s)
        for s in shells[:]:
            s[0] += s[2]; s[1] += s[3]; s[3] += .17; s[4].step()
            if s[1] > y + 90: shells.remove(s)
        cam += (min(max(0, y - 62), len(rows_) * 16 - 136) - cam) * .3
        if t % 2: continue
        top = int(cam); hx, hy = int(x), int(y)
        s = Screen((whole if crate else broken)[top:top + 136].copy())
        s.frame(play.pic, hx, hy - top, face < 0)
        for f in fxs[:]:
            q, ex, ey, held, vel, flip = f
            s.frame(q.pic, hx if held else int(ex), (hy if held else int(ey)) - top)
        for q in shots: s.frame(q[2].pic, int(q[0]), int(q[1]) - top)
        for q in shells: s.frame(q[4].pic, int(q[0]), int(q[1]) - top)
        for b in bugs: s.frame(Frame((SOFT, BUG, -8, 0)), b[0], b[1] - top)
        im = s.show(commons.SPRITES); lost += s.lost
        out.append(im.resize((160 * scale, 136 * scale), 0))
        for f in fxs[:]:
            for _ in (0, 1):
                f[1] += f[4][0]; f[2] += f[4][1]
                if f in fxs and not f[0].step(): fxs.remove(f)
    out = [i.convert('P', palette=Image.ADAPTIVE, colors=64) for i in out]
    out[0].save(OUT / 'hero.gif', save_all=True, append_images=out[1:], duration=[30 + 10 * (i % 3 == 0) for i in range(len(out))], loop=0)
    print(len(out), 'pictures, pixels lost to the ten sprite limit:', lost)
    return out


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    png(); gif()
