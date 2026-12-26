"""Every toy in use, in its own area, with the hero for scale: six little rooms at true speed."""
from tempfile import gettempdir
from toys import *
from gb import Hero, Screen, rgb
from kit import room
K = Hero(); G = lambda *r: ' '.join(r)
PICT = PICS
class Room:
    def __init__(s, area, grid, lit, x, script, props=(), y=0): s.a = CELLS[area]; s.lit = lit; s.im = np.array(room(s.a, grid, props, lit)); s.g = grid.split(); s.x, s.y = float(x), y; s.vy = 0.; s.q = list(script); s.k = 0; s.t = 0; s.toys = {}; s.shots = []; s.scr = Screen(); s.anim = ''; s.at = 0; s.left = False; s.dark = -20.
    def set(s, key, cell, toy): s.toys[key] = [cell, toy, 0]
    def pictures(s):
        for (cx, cy), toy, t in s.toys.values():
            fr, loop = TOYS[toy]; T = sum(f[1] for f in fr); u = t % T if loop else t
            if not loop and u >= T and toy.split('_')[0] in ('crumble', 'web', 'levergate', 'hold') and 'shuts' not in toy: continue   # broken, burnt or open: nothing left
            for p, h, f in fr:
                if u < h: break
                u -= h
            a, pal, front = PICT[p]; yield cx, cy, a[:, ::-1] if f else a, pal, front
    def draw(s):
        im = s.im.copy(); solid = np.zeros(im.shape[:2], bool); pals = np.array([[to8(c) for c in p] for p in s.a[('dark', 'lit')[s.lit]]], np.uint8)
        def put(x, y, a, pal, front):
            h, w = a.shape; x0, y0 = max(0, x), max(0, y); a = a[y0 - y:128 - y, x0 - x:160 - x]; h, w = a.shape; m = a > 0; im[y0:y0 + h, x0:x0 + w][m] = pals[pal][a][m]
            if front: solid[y0:y0 + h, x0:x0 + w] |= m
        for q in s.pictures(): put(*q)
        if s.dark > -20:
            d = int(s.dark); c = d // 8 * 8; n = d % 8 // 2 + 4 * (s.t // 20 % 2); a, pal, _ = PICT[f'smoke_{n + 1}']; im[:112, :max(0, c)] = pals[ROCK][1]; solid[:112, :max(0, c)] = True
            for y in range(0, 112, 32): put(c, y, a[:min(32, 112 - y)], pal, 1)
        for j, r in enumerate(s.g):
            for i, c in enumerate(r):
                if c == '#': solid[j * 16 + 2:j * 16 + 16, i * 16:i * 16 + 16] = True
        sp = []
        for q in s.shots: sp += [(x, y, a, p, False) for x, y, a, p, _ in K.fx(q[2], int(q[0]), int(q[1]))]
        sp += K.sprites(s.anim, s.at, int(s.x), int(s.y), s.left); pal = {i: p for i, p in enumerate(K.pal)}; pal.update({4 + i: K.pal[0] for i in range(4)}); return s.scr.show(im, solid, sp, pal)
    def tick(s):
        if s.q:
            q = s.q[0]; n, anim, vx = q[:3]
            if s.k == 0 and len(q) > 3: q[3](s)
            if vx: s.left = vx < 0
            s.x += vx
            if anim != s.anim: s.anim, s.at = anim, 0
            else: s.at += 1
            s.k += 1
            if s.k >= n: s.q.pop(0); s.k = 0
        else: s.at += 1
        s.shots = [[x + v, y, f, v, l - 1] for x, y, f, v, l in s.shots if l > 0]
        for t in s.toys.values(): t[2] += 1
        s.t += 1; return s.draw()
hit = lambda s: s.shots.append([s.x + (-24 if s.left else 24), s.y - 18, 37, 0, 5]); shot = lambda s: s.shots.append([s.x + (-18 if s.left else 18), s.y - 15, 0, -4 if s.left else 4, 14])
def rooms():
    H = '#########' + '#'; E = '#........#'
    b = Room('belfry', G(H, *[E] * 6, H), 0, 30, [(20, 'run', 1.75), (13, 'slash_a', 0, lambda s: (hit(s), s.set('b', (64, 56), 'bell_hit'))), (50, 'idle', 0), (30, 'run', 1.75), (6, 'idle', -.01), (13, 'slash_a', 0, lambda s: (hit(s), s.set('b', (64, 56), 'bell_hit'))), (13, 'slash_b', 0), (200, 'idle', 0)], [('rope', 11, y) for y in range(2, 7)], y=112); b.set('b', (64, 56), 'bell')
    def surface(s, toy): [s.set(('w', i), (i * 16, 96), toy) for i in range(1, 6)]
    w = Room('cistern', G(H, *[E] * 4, '#......#.#', E, H), 0, 28, [(66, 'run', .8), (4, 'idle', 0), (13, 'slash_a', 0, lambda s: (s.set('l', (112, 96), 'lever_pulled'), surface(s, 'water_drains'), s.set('g', (112, 80), 'levergate_opens'))), (22, 'idle', 0), (84, 'idle', 0), (200, 'idle', 0)], y=112)
    w.im = np.array(room(w.a, G(H, *[E] * 6, H), [], 0)); surface(w, 'water'); w.set('l', (112, 96), 'lever'); w.set('g', (128, 80), 'gate_shut'); w.set('g2', (128, 96), 'gate_shut')
    TOYS['gate_shut'] = ([('gate', 60, 0)], 1); PICT['gate'] = (bars, SLICK, 0); w.q[2] = (13, 'slash_a', 0, lambda s: (s.set('l', (112, 96), 'lever_pulled'), surface(s, 'water_drains'), s.set('g', (128, 80), 'levergate_opens'), s.set('g2', (128, 96), 'levergate_opens')))
    h = Room('mothwood', G(H, *[E] * 6, H), 0, 24, [(28, 'run', 1.75), (56, 'hurt', 0, lambda s: s.set('h', (64, 80), 'hold_catches')), (20, 'idle', 0, lambda s: s.set('h', (64, 80), 'hold_burns')), (30, 'run', 1.4), (200, 'idle', 0)], y=112); h.set('h', (64, 80), 'hold')
    g = '#........#'; v = Room('mothwood', G(H, *[E] * 6, H), 1, 28, [(20, 'idle', 0), (10, 'fire', 0, shot), (12, 'fire', 0), (6, 'fire', 0, lambda s: [s.set(i, (96, 64 + i * 16), 'web_burns') for i in (2, 1)]), (6, 'idle', 0, lambda s: s.set(0, (96, 64), 'web_burns')), (24, 'idle', 0), (54, 'run', 1.75), (200, 'idle', 0)], y=112)
    TOYS['web'] = ([('web', 60, 0)], 1); PICT['web'] = (small, ROCK, 0); [v.set(i, (96, 64 + i * 16), 'web') for i in range(3)]
    c = Room('rootwell', G(H, *[E] * 6, H), 0, 28, [(24, 'run', 1.75), (13, 'slash_a', 0, lambda s: (hit(s), s.set(2, (96, 96), 'crumble_rootwell'))), (13, 'slash_b', 0, lambda s: (hit(s), s.set(1, (96, 80), 'crumble_rootwell'))), (24, 'slash_c', 0, lambda s: s.set(0, (96, 64), 'crumble_rootwell')), (40, 'run', 1.5), (200, 'idle', 0)], y=112); TOYS['stone'] = ([('stone', 60, 0)], 1); PICT['stone'] = (CELLS['rootwell']['pics']['breakable'].a, ROCK, 0); [c.set(i, (96, 64 + 16 * i), 'stone') for i in range(3)]
    s_ = Room('snuffer', G(H, *['..........'] * 6, H), 0, 36, [(40, 'idle', 0), (24, 'roll', 1.6), (34, 'run', .8), (13, 'slash_a', 0), (13, 'slash_b', 0), (40, 'run', .8), (200, 'idle', 0)], y=112); s_.dark = -14.
    return [b, w, h, v, c, s_]
if __name__ == '__main__':
    from show_bugs import save
    R = rooms(); fr = []
    for t in range(216):
        q = [r.tick() for r in R]; R[5].dark += .5 if t < 100 or t > 120 else -.7; o = np.zeros((2 * 128 + 4, 3 * 160 + 8, 3), np.uint8)
        for i, a in enumerate(q): y, x = i // 3 * 132, i % 3 * 164; o[y:y + 128, x:x + 160] = a
        fr.append(o)
    Image.fromarray(np.concatenate([np.concatenate(fr[a:a + 2], 1) for a in (30, 62, 74, 100, 150)][:0] or [np.concatenate([fr[i] for i in p], 1) for p in ((8, 34), (50, 64), (78, 100), (130, 170))])).save(f'{gettempdir()}/film.png')
    save([Image.fromarray(fr[int(i * 1.2)]) for i in range(180)], '../toys.gif', 2)
