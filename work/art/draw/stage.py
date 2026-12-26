"""A boss and the hero in an arena, drawn through the picture chip in gb.py. Simulated at 60 steps a second."""
import importlib
from gb import *
from boss_rig import *
WHITE = [(20, 20, 22), (31, 31, 31), (31, 31, 31)]
KNIGHT = Hero()
FLOOR = 112
class Stage:
    def __init__(s, area, grid, props, rig, pals, x, y, face=-1, lit=0, hero=40, scenery=None):
        A_ = scenery or importlib.import_module(area).area(); g = grid.split(); s.wide = len(g[0]) * 16; s.area = A_
        s.rooms = [np.array(room(A_, grid, props, l, w=len(g[0]))) for l in (0, 1)]; s.lit = lit; s.g = g
        s.solid = [np.zeros((128, s.wide), bool) for _ in (0, 1)]
        for l in (0, 1):
            c0 = to8(A_[('dark', 'lit')[l]][0][0])
            for j, r in enumerate(g):
                for i, c in enumerate(r):
                    if c == '#': k = (slice(j * 16, j * 16 + 16), slice(i * 16, i * 16 + 16)); s.solid[l][k] = (s.rooms[l][k] != c0).any(-1)
        s.rig = rig; s.boss = Player(rig, x, y, face); s.pals = pals; s.scr = Screen(); s.frames = []
        s.x, s.y, s.vy, s.left = float(hero), 0., 0., False; s.anim, s.at = 'idle', 0; s.q = []; s.now = None; s.shots = []; s.white = 0; s.shake = 0; s.clock = 0; s.cam = 0.; s.spawn = lambda st, cue: None; s.under = lambda st, back: back; s.over = lambda st: []; s.cover = None; s.ground = 0; s.size = 2; s.moods = {}; s.log = []
    # ---- the hero's list of things to do ----
    def do(s, *q): s.q += list(q); return s
    def now_do(s, *q): s.now = None; s.q = list(q); return s
    def act(s):
        if not s.now and s.q: s.now = [*s.q.pop(0)]; s.k = 0
        n = s.now; s.k += 1; anim = 'idle'
        if n:
            w = n[0]
            if w == 'wait':
                if s.k >= n[1]: s.now = None
            elif w == 'until':
                if n[1](s): s.now = None
            elif w == 'to':
                d = n[1] - s.x; s.left = d < 0; anim = 'run'; s.x += max(-1.75, min(1.75, d))
                if abs(d) < 2: s.now = None
            elif w == 'face': s.left = n[1] < 0; s.now = None
            elif w == 'roll':
                if s.k == 1: s.left = n[1] < 0
                anim = 'roll'; s.x += 2.7 * n[1]
                if s.k >= 24: s.now = None
            elif w == 'slash':
                k = (s.k - 1); seq = ['slash_a', 'slash_b', 'slash_c']; T = [13, 13, 24]; i = 0
                while k >= T[i % 3]: k -= T[i % 3]; i += 1
                if i >= n[1]: s.now = None
                else:
                    anim = seq[i % 3]
                    if k == (7 if i % 3 == 2 else 1): s.hit()
            elif w == 'jump':
                if s.k == 1: s.vy = -3.4
                s.y += s.vy; s.vy += .16; s.x += n[1]; anim = 'rise' if s.vy < -.8 else 'top' if s.vy < .8 else 'fall'
                if len(n) > 2 and s.k == n[2]: s.vy = -3.0
                if len(n) > 3 and n[3] <= s.k < n[3] + 12: anim = 'dash'; s.vy = 0; s.x += 3.5 * np.sign(n[1] or 1) - n[1]
                if s.y >= s.ground and s.vy > 0: s.y = s.ground; s.now = None
            elif w == 'fire':
                anim = n[2] if len(n) > 2 else 'fire'
                if s.k % 8 == 1 and anim == 'fire_up': s.shots.append(dict(k='bullet', x=s.x + (-2 if s.left else 2), y=s.y - 34, vx=0, vy=-4, t=0, life=30))
                elif s.k % 8 == 1: s.shots.append(dict(k='bullet', x=s.x + (-18 if s.left else 18), y=s.y - 15, vx=-4 if s.left else 4, vy=0, t=0, life=40))
                if s.k >= n[1]: s.now = None
            elif w == 'pose':
                anim = n[1]
                if s.k >= n[2]: s.now = None
            elif w == 'call': n[1](s); s.now = None
        if anim != s.anim: s.anim, s.at = anim, 0
        else: s.at += 1
        s.x = max(20, min(s.wide - 20, s.x))
    def hit(s):
        fx = s.x + (-26 if s.left else 26); s.shots.append(dict(k='hit', x=fx, y=s.y - 18, t=0, life=9))
        if s.boss.step[7]: s.white = 6; s.shake = 3
    def tick(s):
        s.clock += 1; s.act(); b = s.boss; s.b_cue = b.tick()
        if s.b_cue: s.spawn(s, s.rig.cues[s.b_cue])
        if b.step[5] & SHAKE: s.shake = max(s.shake, 2)
        s.white -= 1; s.shake -= 1; sp = []; dust = []; hp = KNIGHT.sprites(s.anim, s.at, int(s.x), int(s.y), s.left, s.size); bs = b.sprites(0)
        for q in s.shots:
            q['t'] += 1; q['x'] += q.get('vx', 0); q['y'] += q.get('vy', 0); q['vy'] = q.get('vy', 0) + q.get('g', 0)
            if q['k'] == 'hit': sp += KNIGHT.fx(36 + min(2, q['t'] // 3), int(q['x']), int(q['y']))
            elif q['k'] == 'bullet': sp += [(x, y, a, p, q['vx'] < 0) for x, y, a, p, _ in KNIGHT.fx(q['t'] // 4 % 2 + 2 * (q['vx'] == 0), int(q['x']), int(q['y']))]
            elif 'pics' in q:
                f = q['pics']; n = b.r_pic(f, q['t'], q.get('hold', 6), q.get('loop', 1)); pc = s.rig.pics[n]
                for (sx, sy), t in zip(pc['spots'], pc['tiles']): (sp if pc['pal'] == 2 or q.get('dust') else dust).append((int(q['x']) + (-8 - sx if q.get('flip') else sx), int(q['y']) + sy, t, 4 + pc['pal'], bool(q.get('flip'))))
        s.shots = [q for q in s.shots if q['t'] < q['life'] and not (q.get('floor') and q['y'] >= 0)]
        want = min(max((s.x * 2 + (b.x >> 8)) / 3 - 80, 0), s.wide - 160); s.cam += (want - s.cam) * .1; c = int(s.cam); sh = (0, 1, -1, 2, -2)[s.shake % 5] if s.shake > 0 else 0
        back = s.under(s, s.rooms[s.lit]); layer = [(x - c, y + FLOOR + sh, a, p, f) for x, y, a, p, f in hp + sp + s.over(s) + bs + dust]                # what only decorates goes last, so it is the first to be dropped
        pal = {i: p for i, p in enumerate(KNIGHT.pal)}
        for i in range(4): pal[4 + i] = WHITE if s.white > 0 and i in (1, 3) else s.pals[i]
        solid = (s.solid[s.lit] | s.cover(s))[:, c:c + 160] if s.cover else s.solid[s.lit][:, c:c + 160]
        im = s.scr.show(np.roll(back[:, c:c + 160], sh, 0), np.roll(solid, sh, 0), layer, pal); s.frames.append(im); s.log.append((s.scr.line, s.rig.names[b.step[0]], s.anim, s.count(bs), s.count(hp), s.scr.lost))
    def count(s, sp):
        n = np.zeros(400, int)
        for q in sp: n[q[1] + 200:q[1] + 216] += 1
        return int(n[:200].max())
    def worst(s, n=12):
        d = {}
        for i, (l, p, a, bs, hp, lost) in enumerate(s.log):
            if l > 10: d.setdefault((p, a), []).append((l, bs, hp, i))
        print('frames over ten on a line:', sum(map(len, d.values())), 'of', len(s.log)); [print('  ', k, len(v), 'frames, worst', max(v)) for k, v in sorted(d.items(), key=lambda q: -len(q[1]))[:n]]
        top = {}
        for l, p, a, bs, hp, _ in s.log: top[p] = max(top.get(p, 0), bs)
        print('boss alone on a line:', top); print('lost lines', s.scr.lost, 'of about', sum(16 * 24 for _ in s.log), 'most sprites', s.scr.oam, 'late pictures', s.boss.late)
    def play(s, move, aim=None, then=None, most=900):
        s.boss.start(move, aim); n = 0
        while not s.boss.done and n < most: s.tick(); n += 1
        return s
    def rest(s, n):
        for _ in range(n): s.tick()
Player.r_pic = lambda s, f, t, hold, loop: (lambda ids: ids[(t // hold) % len(ids) if loop else min(t // hold, len(ids) - 1)] + s.half * 0)([s.r.ids[n] for n in f])
def film(ims, f, step=24, cols=7):
    s = ims[::step]; o = np.zeros((-(-len(s) // cols) * 130, cols * 162, 3), np.uint8)
    for i, q in enumerate(s): o[i // cols * 130:i // cols * 130 + 128, i % cols * 162:i % cols * 162 + 160] = q
    Image.fromarray(o).save(f); print(f, len(ims), 'frames', o.shape)
def gif(ims, f, scale=3):
    from show_bugs import save
    save([Image.fromarray(ims[int(i * 1.2)]) for i in range(int(len(ims) / 1.2))], f, scale)
