"""One whole fight at true speed, ending in the finisher. No bar, 160x144, ten sprites a line, all pictures from the compiled files."""
import importlib, sys, re
from gb import *
from fx_floor import over, CELLS, AREAS
from play import *
from play_view import cut_up
import bug_moves as BM
from show_bugs import pic_of, save
K = Hero(); FX = Rom('fx', 'fx_'); src = open('../knight_fx.blood').read(); FN = re.search(r'const NAMES: str = "(.*?)"', src)[1].split()
WN = {k: int(v) for k, v in re.findall(r'pub const ([A-Z_]+): u8 = (\d+)', open('../knight_weapons.blood').read())}
memo = {}
def mv(name): at, b = FX.t['fx_moves']; return FX.rd(at + FN.index(name) * 8, 8, b)
def fpic(i):
    if i not in memo:
        at, b = FX.t['fx_pictures']; w = FX.rd(at + i * 8, 8, b); px = FX.tiles(w[1] | w[2] << 8, w[3], w[0]); l = FX.rd(w[4] | w[5] << 8, w[3] * 4, b); memo[i] = [(sg(l[j * 4 + 1]), sg(l[j * 4]), px[l[j * 4 + 2] // 2], l[j * 4 + 3]) for j in range(w[3])]
    return memo[i]
class Fight:
    def __init__(s, area, grid, props, lit, x, cam=None):
        s.n = area; g = grid.split(); s.wide = len(g[0]) * 16; s.im = np.array(room(CELLS[area], grid, props, lit, w=len(g[0]), h=9)); s.lit = lit; s.scr = Screen(160, 144); s.frames = []; s.log = []
        s.solid = np.zeros(s.im.shape[:2], bool)
        for j, r in enumerate(g):
            for i, c in enumerate(r):
                if c == '#': s.solid[j * 16 + 2:j * 16 + 16, i * 16:i * 16 + 16] = 1
        s.x, s.y, s.left, s.anim, s.at, s.size = float(x), 112, False, 'idle', 0, 2; s.fx = []; s.fl = []; s.bugs = []; s.pops = []; s.freeze = 0; s.shake = 0; s.cam = max(0, x - 70); s.t = 0; s.area = AREAS.index(area); s.ghosts = []
    def go(s, anim, left=None): s.anim, s.at = anim, 0; s.left = s.left if left is None else left; return s
    def add(s, name, x, y, left=False, vx=0, vy=0, g=0, hold=0, drag=1., late=0, loops=1): m = mv(name); s.fx.append(dict(n=name, x=x, y=y, l=left, vx=vx, vy=vy, g=g, stay=hold, t=-late, m=m, drag=drag, loops=loops)); return s
    def shot(s, i, x, y, left=False, vx=0, vy=0, n=2, h=3, life=0): s.fx.append(dict(w=i, k=n, h=h, x=x, y=y, l=left, vx=vx, vy=vy, g=0, stay=0, t=0, drag=1., life=life or n * h)); return s
    def ground(s, name, x, times=(4, 10, 40)): s.fl.append([name, int(x), 0, times]); return s
    def pop(s, n, x, y, mult=0): s.pops.append([n, x, y, 0, mult]); return s
    def sparks(s, x, y, d, n=3):
        for i, (nm, vx, vy) in enumerate((('spark', 3.4, -.4), ('spark_high', 2.8, -2.2), ('spark_low', 2.6, 1.2), ('spark_up', .8, -3))[:n]): s.add(nm, x + d * 6, y, d < 0, vx * d, vy, drag=.88)
        return s
    def tick(s, dx=0, dy=0):
        s.t += 1; stop = s.freeze > 0; s.freeze -= 1; s.shake -= 1; X, Y = int(s.x), int(s.y)
        if not stop: s.x += dx; s.y += dy; s.at += 1
        want = min(max(s.x - 76 + (-8 if s.left else 8), 0), s.wide - 160); s.cam += max(-2.5, min(2.5, (want - s.cam) * .12)); c = int(s.cam); sh = (0, 1, -1, 2, -2)[s.shake % 5] if s.shake > 0 else 0
        im = s.im.copy(); hero = K.sprites(s.anim, s.at, int(s.x), int(s.y), s.left, s.size); a, b, small, gh = [], [], [], []
        for f in s.fl:
            f[2] += 1; t = f[2]; i = 0
            while i < 3 and t > f[3][i]: t -= f[3][i]; i += 1
            if i < 3: over(im, f'{f[0]}_{i + 1}', s.n, f[1], 112, s.lit)
            else: f[3] = None
        s.fl = [f for f in s.fl if f[3]]; keep = []
        for q in s.fx:
            q['t'] += 1
            if q['t'] <= 0: keep.append(q); continue
            t = q['t'] - 1; q['x'] += q['vx']; q['y'] += q['vy']; q['vx'] *= q['drag']; q['vy'] = q['vy'] * q['drag'] + q['g']
            if 'w' in q:
                if t >= q['life']: continue
                sp = [(sx, sy, px, pal) for sx, sy, px, pal in K.row('weapon_effects', q['w'] + t // q['h'] % q['k'], 8, K.w)[1]]
            else:
                m = q['m']; t = max(0, t - q['stay']); i = t // m[2]
                if i >= m[1] * q['loops']: continue
                sp = fpic(m[0] + i % m[1])
            keep.append(q); (small if q.get('n', '')[:4] in ('spar', 'embe', 'puff') else a).extend((int(q['x']) + (-8 - sx if q['l'] else sx), int(q['y']) + sy, px, pal, q['l']) for sx, sy, px, pal in sp)
        s.fx = keep; gs = []
        for q in s.ghosts:
            q[4] -= 1
            if q[4] > 0: gs.append(q)
            if q[4] > 0 and s.t % 2: gh += [(q[1] + (-8 - sx if q[3] else sx), q[2] + sy, px, pal, q[3]) for sx, sy, px, pal in fpic(mv('ghost_' + q[0])[0])]
        s.ghosts = gs; pal = {i: p for i, p in enumerate(K.pal)}; P3 = BM.palettes(s.area); pal[4], pal[5], pal[6] = P3[0], P3[1], P3[2]; pal[7] = [(20, 20, 22), (31, 31, 31), (31, 31, 31)]
        for w in s.bugs:
            if not stop or w['white'] <= 0: w['t'] += 1
            if not stop and w['go']: w['go'](w)
            lp, st = BM.moves(w['k'])[w['s']]; n = sum(h for _, h in st); t = w['t'] % n if lp else min(w['t'], n - 1)
            if w['s'] == 'burst' and w['t'] >= n: w['s'] = 'gone'; continue
            for p, h in st:
                if t < h: break
                t -= h
            A_, ox = pic_of(w['k'], p); l = w['f'] < 0; flip = w['s'] == 'flung' and w['t'] // 4 % 2; A_ = A_[-16:] if w['s'] == 'flung' else A_; A_ = A_[::-1] if flip else A_; A_ = A_[:, ::-1] if l else A_
            w['white'] -= 1; p_ = 7 if w['white'] > 0 else 4 + BM.colour(w['k'], w['s']); b += cut_up(A_, int(w['x']) - 8 + (-ox if l else ox), 112 + int(w['y']) - A_.shape[0], p_)
        s.bugs = [w for w in s.bugs if w['s'] != 'gone']; tx = []
        for p in s.pops:
            p[3] += 1; y = p[2] - 12 * min(p[3], 24) // 24; a_ = points(p[0]); tx += cut_up(a_, int(p[1]) - a_.shape[1] // 2, y, 1)
            if p[4]: tx += cut_up(times(p[4]), int(p[1]) - a_.shape[1] // 2 + a_.shape[1], y, 1)
        s.pops = [p for p in s.pops if p[3] < 30]
        layer = [(x - c, y + sh, px, q, f) for x, y, px, q, f in hero + a + b + small + tx + gh]; s.scr.lost = 0; out = s.scr.show(np.roll(im[:144, c:c + 160], sh, 0), np.roll(s.solid[:144, c:c + 160], sh, 0), layer, pal)
        hf = np.zeros(400, int)
        for q in hero + a + b: hf[q[1] + 100:q[1] + 116] += 1
        s.frames.append(out); s.log.append((s.scr.line, int(hf[:212].max()), s.scr.lost, s.scr.oam, s.anim)); return s
    def run(s, n, dx=0): [s.tick(dx) for _ in range(n)]; return s
    def bug(s, k, x, f=-1, y=0): w = dict(k=k, x=float(x), y=float(y), f=f, s='calm', t=0, white=0, go=None); s.bugs.append(w); return w
def to(w, st, go=None): w['s'], w['t'], w['go'] = st, 0, go
def finisher(s, w, kind='', first=5):
    """Works for either side: d is the way he goes."""
    big = kind == 'big'; d = 1 if w['x'] > s.x else -1; s.go('coil', d < 0)
    for _ in range(first): s.tick()
    ox = s.x; s.ghosts.append(['coil', int(ox), int(s.y), d < 0, 14]); s.x = w['x'] + 24 * d; s.go('through', d < 0); H = 16 if big else 9; s.freeze = H; s.shake = H; w['white'] = H + 2
    s.add('through_big' if big else 'through', s.x, s.y, d < 0, hold=H); s.add('star_big' if big else 'star', w['x'], s.y - 14)
    for _ in range(H): s.tick()
    s.go('no_look', d < 0); s.shake = 6; y = s.y - 21; s.shot(WN['MUZZLE'], s.x - 24 * d, y, d > 0)
    if big: s.add('burst', w['x'], s.y - 20); s.add('ring_big', w['x'], s.y - 18, late=4); s.add('puff_big', w['x'] - 14, s.y - 26, vy=-.4, late=22); s.add('puff_big', w['x'] + 12, s.y - 16, vy=-.3, late=26)
    else: s.add('ring', w['x'], s.y - 14, late=6); s.add('puff', w['x'] - d * 4, s.y - 16, vx=-d * .6, vy=-.3, late=18)
    s.sparks(w['x'] - d * 8, s.y - 10, -d, 4); s.ground('shock', w['x'], (3, 3, 3)); s.ground('crack_big' if big else 'crack', w['x']); to(w, 'burst')
    for i in range(3): s.add('ember', w['x'] + 9 * i - 9, s.y - 26 + 5 * i, vx=-d * .3, vy=-.5, g=.06, late=8 + 4 * i)
    return d
G = lambda *r: ' '.join(r)
def main():
    W = 20; F = '#' * W; E = '#' + '.' * (W - 2) + '#'
    from show_bugs import PROPS2
    s = Fight('rootwell', G(F, E, E, E, E, E, E, F, F), sum((PROPS2[1](x) for x in (1, 21)), []), 1, 40)
    h = s.bug('h', 190); c = s.bug('X', 262); h['go'] = lambda w: w.__setitem__('x', w['x'] - .35); s.run(26); s.go('run'); s.run(36, 1.75)
    # the hopper leaps; he rolls under it and comes up behind
    to(h, 'rear'); s.run(8, 1.75); s.go('idle'); s.run(8); leap = lambda w: (w.__setitem__('x', w['x'] - 2.6), w.__setitem__('y', -26 * np.sin(np.pi * min(1, w['t'] / 22)))); to(h, 'rush', leap); s.go('roll')
    for i in range(24):
        if i in (4, 12): s.ghosts.append([f'roll_{2 + i // 8 * 2}', int(s.x), 112, False, 7])
        s.tick(2.5)
    to(h, 'tired'); h['y'] = 0.; h['f'] = 1; s.add('puff_small', s.x - 10, 108); s.go('idle', True); s.run(3)
    s.x = min(s.x, h['x'] + 26) if s.x - h['x'] < 60 else s.x; s.go('run', True)
    while s.x - h['x'] > 27: s.tick(-1.75)
    for an, k, n, push in (('slash_a', 1, 12, 2), ('slash_b', 1, 12, 2), ('slash_c', 7, 22, 0)):
        s.go(an, True)
        for i in range(n):
            s.tick(-.4)
            if i == k:
                s.freeze = 2 if push else 4; h['white'] = 3 if push else 5; h['x'] -= push; hx, hy = h['x'] - 3, 102; s.add('star_small', hx, hy) if push else s.add('star', hx - 5, hy, late=3); s.sparks(hx - 4, hy, -1, 2)
                if not push: up = lambda w: (w.__setitem__('y', min(0, -46 + .13 * (w['t'] - 19) ** 2)), w.__setitem__('x', w['x'] - .25)); to(h, 'flung', up); s.shake = 3
                else: to(h, 'broken')
    # two shots under it and it bursts in the air
    s.go('fire_up', True)
    for i in range(12):
        if i in (1, 8): s.shot(WN['SPARK'] , s.x - 2, 76, vy=-5, n=2, h=4, life=5)
        s.tick()
        if i == 6: h['white'] = 3
    s.freeze = 5; h['white'] = 0; hx, hy = h['x'], 112 + h['y'] - 8; to(h, 'burst'); s.add('star', hx, hy); s.add('ring_small', hx, hy, late=3); s.sparks(hx, hy, -1, 4); s.sparks(hx, hy, 1, 2); s.add('puff_small', hx - 4, hy, vy=-.3, late=6); s.pop(20, hx, int(hy) - 14, 2); s.shake = 4; s.run(8); s.go('idle', True); s.run(10)
    # the charger warns, charges, and he turns it aside
    s.left = False; c['go'] = None; to(c, 'rear'); s.go('idle', False); s.run(40); to(c, 'rush', lambda w: w.__setitem__('x', w['x'] - 3.2)); s.go('idle')
    while c['x'] - s.x > 44: s.tick()
    s.go('slash_b', False)
    while c['x'] - s.x > 30: s.tick()
    s.freeze = 6; c['white'] = 6; s.add('star', c['x'] - 6, 96); s.add('ring_small', c['x'] - 6, 96, late=6); s.sparks(c['x'], 96, 1, 3); s.shake = 4; to(c, 'broken', lambda w: w.__setitem__('x', w['x'] + max(0, 1.6 - w['t'] * .12))); s.ground('scorch', c['x'] - 12, (3, 6, 24)); s.run(20); s.go('idle'); s.run(6); s.go('run')
    while c['x'] - s.x > 34: s.tick(1.75)
    a = len(s.frames); finisher(s, c); s.run(10); s.go('settle'); s.run(3); s.pop(100, c['x'], 74, 3); s.run(5); b = len(s.frames); s.size = 3; s.go('cuff'); s.run(56); s.go('idle'); s.run(50)
    return s, a, b
if __name__ == '__main__':
    s, a, b = main(); print('frames', len(s.frames), 'finisher', a, 'to', b, '=', b - a); L = s.log
    print('most a line', max(q[0] for q in L), 'hero and effect', max(q[1] for q in L), [(i, q) for i, q in enumerate(L) if q[1] > 7][:6], 'frames that lost lines', sum(q[2] > 0 for q in L), [(i, q) for i, q in enumerate(L) if q[2]][:12], 'most sprites', max(q[3] for q in L))
    save([Image.fromarray(s.frames[int(i * 1.2)]) for i in range(int(len(s.frames) / 1.2))], '../fight.gif', 3)
    st = [*range(a, b, 2)][:20]; o = Image.new('RGB', (5 * 162, 4 * 146), (60, 60, 60)); [o.paste(Image.fromarray(s.frames[k]), (i % 5 * 162, i // 5 * 146)) for i, k in enumerate(st)]; o.save('../finisher_1x.png'); o.resize((o.width * 2, o.height * 2), 0).save('../finisher.png')
    st = [*range(0, a, max(1, a // 25))][:25]; o = Image.new('RGB', (5 * 162, 5 * 146), (60, 60, 60)); [o.paste(Image.fromarray(s.frames[k]), (i % 5 * 162, i // 5 * 146)) for i, k in enumerate(st)]; o.resize((o.width * 2, o.height * 2), 0).save('/tmp/fight.png')
