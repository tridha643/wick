"""The hero as a posable rig, drawn at pixel size. Faces right. The body's 16x16 box sits at (OX, OY) in a 64x56 canvas."""
from tempfile import gettempdir
from kit import *
W, H, OX, OY = 64, 56, 24, 24


def dil(m):
    n = m.copy()
    n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    return n


class Canvas:
    def __init__(s): s.a = np.zeros((H, W), np.uint8)

    def layer(s, px, ink=True):
        """px: {(x, y): colour} in box coordinates. Each layer gets its own dark outline, so shapes never merge."""
        m = np.zeros((H, W), bool)
        for (x, y) in px:
            if 0 <= y + OY < H and 0 <= x + OX < W: m[y + OY, x + OX] = True
        if ink: s.a[dil(m)] = 1
        for (x, y), c in px.items():
            if 0 <= y + OY < H and 0 <= x + OX < W: s.a[y + OY, x + OX] = c


def line(x0, y0, x1, y1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    return [(int(np.floor(x0 + (x1 - x0) * i / max(n, 1) + .5)), int(np.floor(y0 + (y1 - y0) * i / max(n, 1) + .5))) for i in range(n + 1)]


def path(pts):
    out = []
    for a, b in zip(pts, pts[1:]): out += line(*a, *b)
    return out


def _pin(x, y, ang, n=11):
    """A sewing pin: a round head at the hand (x, y), the shaft pointing along `ang` degrees (0 right, 90 down)."""
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    px = {q: 2 for q in line(x, y, x + c * n, y + s * n)}
    hx, hy = int(round(x - c * 1.2)), int(round(y - s * 1.2))
    for q in ((0, 0), (1, 0), (0, 1), (1, 1)): px[(hx + q[0], hy + q[1])] = 3
    px[(hx, hy)] = 2
    return px


def pose(h=9, w=8, lean=0, x=7, foot=14, up=2, eyes='open', look=0, tail=None, near=None, far=None, hand=None, aim=None, behind=False, drip=None, wings=None, face=1, rows=None, fist=True):
    """h, w: body size. `foot` is the row the feet stand on, `up` the gap between it and the body.
    tail: the long drip at the back, as offsets from the lip. near/far: feet as (x, y) offsets from the hips.
    hand: where a weapon is held. aim: the way it points, in eighths of a turn from right (0) through down (2)."""
    c = Canvas()
    if rows: h, w = len(rows), max(rows)
    else: h += 1
    bot = foot - up
    top = bot - h + 1
    span = {}
    for i in range(h):
        t = (h - 1 - i) / max(1, h - 1)
        ww = rows[i] if rows else w - 2 if i == 0 and h > 3 else w if i < 2 or h < 6 else w - 1
        mid = x + .5 + lean * t
        l = int(np.ceil(mid - ww / 2)); span[top + i] = (l, l + ww - 1)
    if wings:
        for side, pts, fill in wings: c.layer({q: 2 for q in fill} | {q: 3 for q in pts})
    if far:
        q = path([(x + 2, bot), (x + 2 + far[0], foot + far[1])])
        c.layer({p: 3 for p in q} | {(x + 3 + far[0], foot + far[1]): 3})
    lipl = span[top + min(1, h - 1)][0]
    if tail:
        if not lean < -2: tail = [(a - 1 if a in (-1, -2) and dy > 0 else a, dy) for a, dy in tail]
        q = path([(lipl + 1, top + 1)] + [(lipl + a, top + 1 + b) for a, b in tail])
        c.layer({p: 2 for p in q} | {q[-1]: 3})
    if hand and behind and fist: c.layer({hand: 2, (hand[0], hand[1] + 1): 3})
    body = {}
    for y, (l, r) in span.items():
        i = y - top
        for xx in range(l, r + 1): body[(xx, y)] = 2
        if h > 5 and i >= 2: body[(l, y)] = 3
        if i >= h - 1 and h > 2:
            for xx in range(l, r + 1): body[(xx, y)] = 3
    if h > 5 and not rows:  # the lip's shadow, broken by one short drip and one long one
        y = top + 2; l, r = span[y]
        for xx in range(l, r + 1): body[(xx, y)] = 3
        if face == 1: body[(l + 2, y)] = 2; body[(r - 2, y)] = 2; body[(l + 2, y + 1)] = 2
    if drip is not None and drip < h: body[(span[top + drip][0] + 1, top + drip)] = 3
    c.layer(body)
    if near:
        q = path([(x - 2, bot + 1), (x - 2 + near[0], foot + near[1])])
        c.layer({p: 2 for p in q} | {(x - 1 + near[0], foot + near[1]): 2})
        for xx in range(x - 3, x + 1):
            if (xx, bot) in body: c.a[bot + OY, xx + OX] = body[(xx, bot)]
    ey = top + (3 if h >= 7 else 2 if h >= 6 else 1)
    l, r = span[min(ey, bot)]
    ex = [r - 4 + look, r - 1 + look] if face == 1 else [l + 2, r - 2]
    tall = 3 if h >= 9 else 2 if h >= 5 else 1
    for k, e in enumerate(ex):
        if eyes == 'open': dots = [(e, ey + j) for j in range(tall)]
        elif eyes == 'up': dots = [(e, ey - 1 + j) for j in range(2)]
        elif eyes == 'down': dots = [(e, ey + 1 + j) for j in range(2)]
        elif eyes == 'wide': dots = [(e + d, ey + j) for j in range(tall) for d in ((-1, 0) if k == 0 else (0, 1))]
        elif eyes == 'shut': dots = [(e, ey + 1), (e - 1, ey + 1)]
        elif eyes == 'mean': dots = [(e, ey + 1), (e, ey), (e - 1, ey)] if k == 0 else [(e, ey + 1), (e, ey)]
        elif eyes == 'wince': dots = [(e, ey), (e - 1 if k else e + 1, ey + 1), (e, ey + 2)]
        else: dots = []
        for q in dots:
            if q in body: c.a[q[1] + OY, q[0] + OX] = 1
    if hand and not behind and fist: c.layer({hand: 2, (hand[0] + 1, hand[1]): 2, (hand[0], hand[1] + 1): 3, (hand[0] + 1, hand[1] + 1): 3})
    l, r = span[top]
    c.wick, c.down, c.hand, c.aim, c.behind = ((l + r + 1) // 2, top), False, hand, aim, behind
    ny = min(ey + tall, bot)
    l, r = span[ny]
    c.neck = ((l + r + 1) // 2 + (1 if face == 1 else 0), ny)
    dx, dy = tail[-1] if tail else (0, 5)
    c.sway = 2 if dy <= -2 else 1 if dx <= -4 and dy < 4 else 0
    c.squat = h < 7 or bool(rows)
    return c


def tumble(c):
    """Head over heels: the flame points at the floor."""
    c.a[OY - 8:OY + 24] = c.a[OY - 8:OY + 24][::-1].copy()
    c.wick, c.down = (c.wick[0], 15 - c.wick[1]), True
    c.neck = (c.neck[0], 15 - c.neck[1])
    if c.hand: c.hand = (c.hand[0], 15 - c.hand[1]); c.aim = None if c.aim is None else (8 - c.aim) % 8
    return c


HANG = [(-1, 2), (-1, 6)]
def wing(kind):
    """Wings of soft wax, one behind each shoulder."""
    pts = {'up': [(-1, 0), (-5, -7), (-9, -9), (-8, -4), (-6, 0), (-2, 3)], 'mid': [(-1, 0), (-7, -4), (-12, -2), (-9, 1), (-6, 2), (-2, 4)], 'down': [(-1, 0), (-6, 1), (-10, 7), (-6, 6), (-3, 5), (-1, 4)]}[kind]
    out = []
    for sx, bx in ((1, 5), (-1, 10)):
        p = Pic(64, 64, 0)
        m = p.poly([(32 + sx * a + .5, 32 + b + .5) for a, b in pts])
        fill = [(int(u) - 32 + bx, int(v) - 32 + 6) for v, u in zip(*np.nonzero(m))]
        rim = []
        for k in (2, 3, 4):
            q = line(0, 0, sx * pts[k][0] * .8, pts[k][1] * .8)
            rim += [(a + bx, b + 6) for a, b in q[2:]]
        out.append((sx, [q for q in rim if q in fill], fill))
    return out


F = {}
def f(name, **k): F[name] = pose(**k)

# --- standing. The weapon is a walking stick. ---
ST = dict(near=(0, 0), far=(0, 0), aim=2)
f('idle_1', tail=HANG, hand=(12, 5), **ST)
f('idle_2', tail=[(-1, 2), (-2, 6)], hand=(12, 5), drip=4, **ST)
f('idle_3', h=8, w=9, tail=[(-1, 2), (-2, 5)], hand=(12, 5), drip=5, **ST)
f('idle_4', h=8, w=9, tail=[(-1, 1), (-2, 4)], hand=(12, 5), drip=6, **ST)
f('blink', h=8, w=9, tail=[(-1, 1), (-2, 4)], hand=(12, 5), eyes='shut', **ST)
# Rare: it looks up at its own flame, gets nervous, and shakes itself.
f('fidget_1', lean=-1, tail=HANG, hand=(12, 5), eyes='up', **ST)
f('fidget_2', h=11, w=7, lean=-1, tail=[(-1, 2), (-2, 7)], hand=(12, 5), eyes='up', look=-1, **ST)
f('fidget_3', h=7, w=10, lean=-1, tail=[(-3, -1), (-4, 0)], hand=(12, 5), eyes='shut', look=-1, **ST)
f('fidget_4', h=7, w=10, lean=1, tail=[(-1, 3), (1, 5)], hand=(12, 5), eyes='shut', look=1, **ST)
# --- run: the weapon trails, the drip streams, the body bobs twice a stride. ---
RUN = [dict(up=2, near=(-4, -1), far=(4, 0), tail=[(-2, 1), (-4, 3)], h=9, w=8, hand=(2, 10)),
       dict(up=1, near=(-3, -3), far=(1, 0), tail=[(-2, 0), (-4, 1)], h=8, w=9, hand=(2, 11)),
       dict(up=3, near=(1, -2), far=(-3, 0), tail=[(-2, 0), (-4, -1)], h=10, w=7, hand=(3, 9)),
       dict(up=2, near=(6, 0), far=(-6, -1), tail=[(-2, 1), (-4, 3)], h=9, w=8, hand=(2, 10)),
       dict(up=1, near=(3, 0), far=(-6, -3), tail=[(-2, 0), (-4, 1)], h=8, w=9, hand=(2, 11)),
       dict(up=3, near=(-2, 0), far=(-1, -2), tail=[(-2, 0), (-4, -1)], h=10, w=7, hand=(3, 9))]
for i, r in enumerate(RUN):
    f(f'run_{i + 1}', x=6, lean=3, aim=4, behind=True, **r)
    f(f'run_fire_{i + 1}', x=6, lean=1, aim=4, behind=True, eyes='mean', **r)
f('turn', w=9, h=8, lean=-2, x=8, face=0, tail=[(-1, 2), (0, 5)], near=(-3, 0), far=(3, 0), hand=(12, 10), aim=1)
# --- air ---
AIR = dict(behind=True)
f('take_off', h=12, w=6, lean=2, up=3, near=(-1, 1), far=(0, 1), tail=[(-1, 3), (-1, 8)], hand=(3, 9), aim=3, **AIR)
f('rise_1', h=11, w=7, lean=2, up=3, near=(-1, 0), far=(-1, -1), tail=[(-1, 3), (-2, 7)], hand=(3, 9), aim=3, **AIR)
f('rise_2', h=10, w=7, lean=2, up=3, near=(-2, 0), far=(0, -2), tail=[(-1, 3), (-2, 6)], hand=(3, 9), aim=3, **AIR)
f('top', h=8, w=9, lean=2, up=4, near=(-1, -1), far=(1, -2), tail=[(-2, 1), (-3, 3)], hand=(2, 8), aim=4, **AIR)
f('fall_1', h=9, w=8, lean=1, up=3, near=(-2, -1), far=(2, -1), tail=[(-2, -2), (-3, -4)], hand=(2, 8), aim=5, **AIR)
f('fall_2', h=10, w=7, lean=1, up=3, near=(-2, 0), far=(2, -2), tail=[(-2, -3), (-3, -6)], hand=(2, 7), aim=5, **AIR)
f('land_1', h=5, w=13, up=1, near=(-3, 0), far=(4, 0), tail=[(-1, -2), (-1, -4)], hand=(0, 10), aim=4, **AIR)
f('land_2', h=7, w=10, up=2, near=(-2, 0), far=(2, 0), tail=[(-2, 1), (-3, 3)], hand=(1, 10), aim=4, **AIR)
# --- blades. The strike comes on the first frame, with no weapon in hand because the arc carries it. ---
LUNGE = dict(near=(-3, 0), far=(3, 0))
f('quick_1', h=8, w=9, lean=3, x=6, tail=[(-2, 0), (-3, -1)], hand=(12, 9), eyes='mean', **LUNGE)
f('quick_2', h=7, w=10, lean=3, x=6, tail=[(-2, -1), (-3, 0)], hand=(12, 10), aim=1, eyes='mean', **LUNGE)
f('quick_3', h=9, w=8, lean=3, x=6, tail=[(-2, 1), (-3, 3)], hand=(12, 6), eyes='mean', **LUNGE)
f('quick_4', h=10, w=7, lean=2, x=6, tail=[(-1, 2), (-3, 5)], hand=(12, 5), aim=7, eyes='mean', **LUNGE)
f('quick_5', h=8, w=9, lean=1, x=6, tail=[(-1, 2), (-2, 5)], hand=(12, 9), aim=1, near=(-2, 0), far=(2, 0))
f('thrust_1', h=7, w=10, lean=3, x=6, tail=[(-2, 0), (-3, -1)], hand=(12, 9), aim=0, eyes='mean', near=(-3, 0), far=(4, 0))
f('thrust_2', h=8, w=9, lean=3, x=6, tail=[(-2, 0), (-4, 1)], hand=(12, 9), aim=0, eyes='mean', **LUNGE)
f('thrust_3', h=8, w=9, lean=-1, x=7, tail=[(-1, 2), (-2, 5)], hand=(9, 10), aim=0, near=(-3, 0), far=(2, 0))
f('heavy_1', h=8, w=10, lean=-4, x=8, tail=[(-1, 3), (0, 6)], hand=(1, 3), aim=5, eyes='mean', near=(-3, 0), far=(4, 0), look=1)
f('heavy_2', h=7, w=11, lean=4, x=6, tail=[(-1, -2), (-2, -4)], hand=(12, 10), eyes='mean', near=(-3, 0), far=(4, 0))
f('heavy_3', h=6, w=11, lean=4, x=6, tail=[(-1, -3), (1, -5)], hand=(12, 11), aim=1, eyes='shut', near=(-3, 0), far=(4, 0))
f('heavy_4', h=8, w=9, lean=2, x=7, tail=[(-1, 2), (-3, 4)], hand=(13, 10), aim=1, near=(-3, 0), far=(3, 0))
f('up_1', h=11, w=7, lean=1, near=(-2, 0), far=(2, 0), tail=[(-1, 3), (-2, 7)], hand=(12, 3), eyes='up')
f('up_2', h=10, w=7, near=(-2, 0), far=(2, 0), tail=[(-1, 2), (-3, 5)], hand=(12, 4), aim=7, eyes='up')
f('up_3', h=8, w=9, near=(-1, 0), far=(1, 0), tail=[(-1, 2), (-2, 5)], hand=(12, 7), aim=0)
f('down_1', h=9, w=8, up=4, foot=13, near=(-3, -2), far=(3, -3), tail=[(-1, -2), (-2, -5)], hand=(8, 10), eyes='down')
f('down_2', h=8, w=9, up=4, foot=13, near=(-3, -3), far=(3, -3), tail=[(-2, -2), (-3, -4)], hand=(8, 10), aim=2, eyes='down')
f('down_3', h=9, w=8, up=3, foot=13, near=(-2, -1), far=(2, -2), tail=[(-2, -1), (-3, -3)], hand=(3, 9), aim=3, behind=True)
f('bounce', h=6, w=11, up=5, foot=13, near=(-1, -3), far=(1, -3), tail=[(-1, 2), (-2, 5)], hand=(8, 10), aim=2)
# --- gun: the candle spits embers from its own flame. ---
f('fire_1', h=8, w=9, lean=-2, x=8, tail=[(-1, 2), (-1, 4)], near=(-2, 0), far=(3, 0), hand=(2, 10), aim=4, behind=True, eyes='mean', look=1)
f('fire_2', h=9, w=8, lean=0, x=7, tail=[(-1, 2), (-2, 5)], near=(-3, 0), far=(3, 0), hand=(2, 10), aim=4, behind=True, eyes='mean')
f('fire_up_1', h=7, w=10, tail=[(-1, 2), (-2, 4)], near=(-2, 0), far=(2, 0), hand=(1, 10), aim=4, behind=True, eyes='up')
f('fire_up_2', h=10, w=7, tail=[(-1, 2), (-2, 6)], near=(-2, 0), far=(2, 0), hand=(2, 10), aim=4, behind=True, eyes='up')
f('fire_air_1', h=8, w=9, lean=-2, x=8, up=3, tail=[(-1, -1), (-2, -3)], near=(-2, -1), far=(3, -2), hand=(2, 9), aim=4, behind=True, eyes='mean', look=1)
f('fire_air_2', h=9, w=8, lean=0, up=3, tail=[(-2, -1), (-3, -3)], near=(-2, 0), far=(2, -2), hand=(2, 9), aim=4, behind=True, eyes='mean')
f('fire_down_1', h=7, w=10, up=4, near=(-3, -1), far=(3, -2), tail=[(-2, 1), (-3, 3)], hand=(1, 9), aim=4, behind=True, eyes='mean'); tumble(F['fire_down_1'])
f('fire_down_2', h=9, w=8, up=3, near=(-2, 0), far=(2, -1), tail=[(-2, 1), (-3, 4)], hand=(2, 9), aim=4, behind=True, eyes='mean'); tumble(F['fire_down_2'])
# --- abilities ---
f('dash_1', h=6, w=13, lean=4, x=6, up=3, near=(-5, -2), far=(-5, -1), tail=[(-3, 0), (-6, 1)], hand=(13, 9), aim=0, eyes='mean')
f('dash_2', h=7, w=11, lean=4, x=6, up=3, near=(-4, -1), far=(-4, 0), tail=[(-3, 0), (-5, 2)], hand=(12, 9), aim=0)
f('cling_1', h=10, w=7, lean=1, x=10, near=(2, -1), far=(1, -4), tail=[(-1, 3), (-2, 7)], hand=(11, 3), aim=0, eyes='up')
f('cling_2', h=11, w=6, lean=1, x=10, foot=15, near=(2, -1), far=(1, -3), tail=[(-1, 2), (-1, 6)], hand=(11, 3), aim=0, eyes='up')
f('wings_1', h=8, w=9, up=3, near=(-1, -1), far=(1, -2), wings=wing('up'), hand=(8, 11), aim=2, eyes='mean')
f('wings_2', h=11, w=7, up=3, near=(-1, 1), far=(0, 0), wings=wing('mid'), hand=(8, 11), aim=2)
f('wings_3', h=10, w=7, up=3, near=(-1, 1), far=(0, 1), wings=wing('down'), hand=(8, 11), aim=2)
KN = dict(up=1, near=(-2, 0), far=(3, 0), aim=2)
f('heal_1', h=7, w=9, lean=1, tail=[(-1, 2), (-2, 4)], hand=(12, 7), eyes='shut', **KN)
f('heal_2', h=6, w=11, lean=1, tail=[(-1, 2), (-2, 3)], hand=(12, 8), eyes='shut', **KN)
f('heal_3', h=8, w=8, lean=1, tail=[(-2, 1), (-4, 0)], hand=(12, 6), eyes='shut', **KN)
f('heal_4', h=10, w=7, lean=0, tail=[(-2, 0), (-3, -3)], hand=(12, 5), eyes='open', **KN)
f('hurt_1', h=7, w=10, lean=-4, x=8, up=3, near=(-1, -3), far=(5, -3), tail=[(1, -2), (3, -4)], hand=(13, 5), aim=7, eyes='wince')
f('hurt_2', h=9, w=8, lean=-3, x=8, up=3, near=(-2, -1), far=(4, -2), tail=[(-1, -2), (0, -5)], hand=(13, 8), aim=0, eyes='wince')
f('sit_1', h=8, w=9, x=6, up=0, foot=13, near=(5, 1), far=(6, 1), tail=[(-1, 3), (-2, 6)], eyes='shut')
f('sit_2', h=7, w=10, x=6, up=0, foot=13, near=(5, 1), far=(6, 1), tail=[(-1, 3), (-2, 5)], eyes='shut')
# --- death: the wax gives way from the top down. ---
f('melt_1', h=9, w=9, lean=1, up=1, near=(-1, 0), far=(1, 0), tail=[(-1, 3), (-1, 7)], hand=(12, 8), aim=2, eyes='wide')
f('melt_2', rows=[5, 8, 9, 9, 9, 10, 12], up=0, tail=[(-1, 3), (-2, 5)], hand=(13, 9), aim=2)
f('melt_3', rows=[4, 8, 10, 12, 14], up=0, eyes='shut', hand=(13, 11), aim=1)
f('melt_4', rows=[5, 10, 14, 16], up=0, eyes='shut')
f('melt_5', rows=[4, 11, 18], up=0, eyes='none')
f('melt_6', rows=[9, 20], up=0, eyes='none')


def flame(size, curve, stretch=1.0, fat=1.0, hot=0, tip=0):
    """A 16x16 flame, its base at (8, 15). size: 1 low .. 3 full. curve: how far the tip leans, in pixels."""
    p = Pic(16, 16, 0)
    ht = min(16, {1: 6, 2: 8.5, 3: 11}[size] * stretch)
    wd = {1: 2, 2: 2.7, 3: 3.4}[size] * fat
    m = np.zeros((16, 16), bool); core = m.copy(); mid = m.copy()
    for y in range(16):
        t = (15.5 - y) / ht
        if not 0 <= t <= 1: continue
        w = wd * np.sin(np.pi * ((t + .1) / 1.1) ** .62) ** (1.0 if t < .35 else 1.25)
        cx = 8 + curve * t ** 1.4 + tip * np.sin(t * 5)
        dx = np.abs(p.X[y] - cx)
        m[y] = dx < max(w, .55); mid[y] = dx < w - .8
        core[y] = (dx < w * (.5 + .22 * hot)) & (t < .42 + .25 * hot)
    p.a[m] = 1; p.a[mid | (m & (p.Y > 14))] = 2; p.a[core] = 3
    return p


# mood: (tip lean, stretch, width, waver) per frame, then how long each frame is held.
MOODS = dict(calm=([(0, 1, 1, 0), (.8, 1.08, .95, .5), (0, .94, 1.05, 0), (-.8, 1.04, .95, -.5)], 7),
             run=([(-4.5, .95, 1, .4), (-6, .88, 1, -.4), (-5, 1, .95, 0)], 4),
             rise=([(-1, 1.4, .82, 0), (-1.5, 1.28, .85, .4)], 4), fall=([(1, 1.42, .8, .8), (-1, 1.5, .78, -.8)], 3),
             rush=([(-1, 1.45, 1.1, .6), (.8, 1.36, 1.15, -.6), (-.6, 1.42, 1.1, 0)], 4), swing=([(-2.5, 1.05, 1, .4), (-2, .95, 1, 0)], 4),
             land=([(0, .45, 1.6, 0), (0, .75, 1.25, 0)], 4), dash=([(-8, .72, 1.1, 0), (-8, .62, 1.05, .5)], 3),
             flare=([(0, 1.45, 1.35, 0), (0, 1.2, 1.2, .5)], 4), spit=([(7, .72, 1.25, 0), (3.5, .9, 1.05, 0)], 4),
             spit_up=([(0, 1.3, .9, 0), (0, .8, 1.15, 0)], 4), duck=([(0, .5, .85, 0), (0, .42, .9, 0)], 6))
FL = {}
for size in (1, 2, 3):
    for mood, (fr, hold) in MOODS.items():
        for i, (cv, st, ft, tp) in enumerate(fr):
            FL[f'{mood}_{i + 1}', size] = flame(size, cv * (.6 + size * .13), st, ft, mood in ('flare', 'spit', 'spit_up') and i == 0, tp)
# The end of the flame: a curl of smoke, the same at every size.
for i, r in enumerate(["....... ....... ....... ...1... ..1.... ..1.... ...1... ....1..", "..1.... ...1... ....1.. ....1.. ...1... ....... ...1... .......", ".1..... ..1.... ....... ...1... ....... ....... ....... ......."]):
    for size in (1, 2, 3):
        p = Pic(16, 16, 0); p.text(5, 7, r); FL[f'out_{i + 1}', size] = p
MOODS['out'] = ([0] * 3, 8)

# animation: flame mood, loops, [(frame, screen frames held)]
A = {}
def anim(name, mood, loops, *steps): A[name] = (mood, loops, [(steps[i], steps[i + 1]) for i in range(0, len(steps), 2)])
anim('idle', 'calm', 1, 'idle_1', 14, 'idle_2', 14, 'idle_3', 14, 'idle_4', 12, 'blink', 5, 'idle_4', 5)
anim('fidget', 'calm', 0, 'fidget_1', 20, 'fidget_2', 26, 'fidget_3', 4, 'fidget_4', 4, 'fidget_3', 4, 'fidget_4', 4, 'idle_3', 10)
anim('run', 'run', 1, *sum(([f'run_{i}', 4] for i in range(1, 7)), []))
anim('run_fire', 'spit', 1, *sum(([f'run_fire_{i}', 4] for i in range(1, 7)), []))
anim('turn', 'calm', 0, 'turn', 4)
anim('take_off', 'rise', 0, 'take_off', 4)
anim('rise', 'rise', 1, 'rise_1', 6, 'rise_2', 6)
anim('top', 'calm', 0, 'top', 6)
anim('fall', 'fall', 1, 'fall_1', 5, 'fall_2', 5)
anim('land', 'land', 0, 'land_1', 4, 'land_2', 5)
anim('quick_a', 'swing', 0, 'quick_1', 3, 'quick_2', 5, 'quick_5', 6)
anim('quick_b', 'swing', 0, 'quick_3', 3, 'quick_4', 5, 'quick_5', 6)
anim('thrust', 'swing', 0, 'thrust_1', 5, 'thrust_2', 4, 'thrust_3', 5)
anim('heavy', 'flare', 0, 'heavy_1', 7, 'heavy_2', 4, 'heavy_3', 8, 'heavy_4', 7)
anim('execute', 'flare', 0, 'heavy_1', 4, 'fire_1', 5, 'heavy_2', 4, 'heavy_3', 10, 'heavy_4', 6)
anim('up', 'rise', 0, 'up_1', 3, 'up_2', 5, 'up_3', 6)
anim('down', 'fall', 0, 'down_1', 4, 'down_2', 5, 'down_3', 6)
anim('bounce', 'land', 0, 'bounce', 6)
anim('fire', 'spit', 1, 'fire_1', 4, 'fire_2', 4)
anim('fire_up', 'spit_up', 1, 'fire_up_1', 4, 'fire_up_2', 4)
anim('fire_air', 'spit', 1, 'fire_air_1', 4, 'fire_air_2', 4)
anim('fire_down', 'spit_up', 1, 'fire_down_1', 4, 'fire_down_2', 4)
anim('dash', 'dash', 0, 'dash_1', 8, 'dash_2', 4)
anim('cling', 'fall', 1, 'cling_1', 12, 'cling_2', 12)
anim('wings', 'rise', 0, 'wings_1', 4, 'wings_2', 5, 'wings_3', 7)
anim('heal', 'duck', 0, 'heal_1', 12, 'heal_2', 18, 'heal_3', 14, 'heal_4', 10)
anim('hurt', 'duck', 0, 'hurt_1', 8, 'hurt_2', 10)
anim('sit', 'calm', 1, 'sit_1', 34, 'sit_2', 34)
anim('melt', 'duck', 0, 'melt_1', 14, 'melt_2', 9, 'melt_3', 8, 'melt_4', 8, 'melt_5', 8, 'melt_6', 60)

INK, WAX, SHADE = (3, 1, 3), (31, 28, 20), (25, 14, 8)
HERO = [INK, WAX, SHADE]
FIRE = [(19, 7, 1), (31, 19, 3), (31, 31, 24)]

STEEL = [(2, 2, 5), (18, 22, 27), (31, 31, 31)]
# Outfits: body palette, flame palette, palette of the worn piece, and the piece hanging, streaming back and blown up.
# Each piece is 8 wide; the neck anchor is at its fifth column, first row.
PLAIN = ("""
3......3 ........ ........ ........ ........ ........""",) * 3
OUTFITS = {
    'plain': ([INK, WAX, SHADE], FIRE, None, None),
    'suit': ([(16, 18, 24), (3, 3, 6), (8, 8, 13)], FIRE, [(27, 4, 6), (31, 31, 31), (20, 21, 26)],
             (".22122.. ..212... ...1.... ...1....", ".22122.. ..212... ..1..... .1......", ".22122.. ..212... ...11... ........")),
    'bees': ([(8, 3, 1), (31, 23, 6), (22, 11, 2)], FIRE, [(6, 1, 4), (31, 29, 22), (23, 5, 6)],
             (".332233. .222332. .33..... .22..... .33..... ..2.....", "2332233. 3223322. 33...... ........ ........ ........", ".332233. .223322. 2....... ........ ........ ........")),
    'bell': ([(2, 2, 9), (15, 21, 31), (6, 10, 23)], FIRE, [(2, 2, 9), (9, 11, 26), (31, 25, 8)],
             ("1222222. .122221. ...33... ...33... ........", "1222222. 2122221. ...33... ...33... ........", "1222222. .122221. ...33... ........ ........")),
    'moth': ([(4, 1, 5), (20, 11, 21), (11, 4, 13)], FIRE, [(5, 2, 6), (29, 25, 20), (19, 14, 13)],
             ("2222222. 23232322 .2.3.2.. ........", "2222222. 32323232 2.3.2... ........", "2.2.2.2. 2322322. .22222.. ........")),
    'burnt': ([(2, 1, 2), (10, 9, 11), (27, 6, 3)], [(3, 5, 22), (8, 20, 31), (28, 31, 31)], [(14, 2, 2), (31, 13, 3), (31, 27, 12)],
              ("...2.... ..23.... ...22... ....1... ...1....",) * 3),
}


def piece(r):
    p = Pic(8, 16, 0)
    for y, l in enumerate(r.split()):
        for x, c in enumerate(l): p.a[y, x] = 0 if c == '.' else int(c)
    return p
OUTFITS = {k: (b, fl, wp, [piece(r) for r in w] if w else None) for k, (b, fl, wp, w) in OUTFITS.items()}

# --- the pin, held three ways; flips give the other five. (art, where the hand goes) ---
def held(rows):
    p = pic(0, rows); n = p.a > 0; q = dil(n); p.a[q & ~n] = 1
    return p
PIN = {'right': (held("""
................ .33............. .3322222222223.. .22............. ................ ................ ................ ................
................ ................ ................ ................ ................ ................ ................ ................"""), (3, 2)),
       'diag': (held("""
................ .33............. .332............ .2222........... ....2........... .....2.......... ......2......... .......2........
........2....... .........2...... ..........3..... ................ ................ ................ ................ ................"""), (4, 4)),
       'down': (held("""
........ ..332... ..322... ...2.... ...2.... ...2.... ...2.... ...2....
...2.... ...2.... ...3.... ........ ........ ........ ........ ........"""), (3, 2))}


def paint(im, a, x, y, pal, flip=False, vflip=False):
    a = a[:, ::-1] if flip else a
    a = a[::-1] if vflip else a
    for j, i in zip(*np.nonzero(a)):
        if 0 <= x + i < im.width and 0 <= y + j < im.height: im.putpixel((int(x + i), int(y + j)), to8(pal[a[j, i] - 1]))


AIM = {0: ('right', 0, 0), 1: ('diag', 0, 0), 2: ('down', 0, 0), 3: ('diag', 1, 0), 4: ('right', 1, 0), 5: ('diag', 1, 1), 6: ('down', 0, 1), 7: ('diag', 0, 1)}


def draw(im, name, mood, x, y, flip=False, outfit='plain', weapon=PIN, size=3, pal=None):
    """Draws the body box's top left at (x, y). `pal` recolours everything, for afterimages."""
    c = F[name]
    body, fire, wp, worn = OUTFITS[outfit]
    mir = lambda ox, w: 16 - ox - w if flip else ox
    def arm():
        if c.hand is None or c.aim is None or not weapon: return
        kind, fx, fy = AIM[c.aim]
        p, (gx, gy) = weapon[kind]
        gx, gy = p.w - 1 - gx if fx else gx, p.h - 1 - gy if fy else gy
        paint(im, p.a, x + mir(c.hand[0] - gx, p.w), y + c.hand[1] - gy, pal or STEEL, bool(fx) != flip, bool(fy))
    if c.behind: arm()
    if mood:
        wx, wy = c.wick
        paint(im, FL[mood, size].a, x + mir(wx - 8, 16), y + (wy + 1 if c.down else wy - 16), pal or fire, flip, c.down)
    paint(im, c.a, x + mir(-OX, W), y - OY, pal or body, flip)
    if worn and not pal and not c.squat:
        q = worn[c.sway]
        paint(im, q.a, x + mir(c.neck[0] - 4, 8), y + (c.neck[1] - 15 if c.down else c.neck[1]), wp, flip, c.down)
    if not c.behind: arm()


def columns(a):
    """Covers art with 8x16 sprites: the shift that needs the fewest on any line, then the fewest in all."""
    best = None
    for ox in range(8):
        out = []
        for x in range(ox - 8, a.shape[1], 8):
            rows = np.nonzero(a[:, max(x, 0):x + 8].any(1))[0]
            y = -1
            for r in rows:
                if r > y: out.append((x, r)); y = r + 15
        line = [sum(y <= r < y + 16 for _, y in out) for r in range(a.shape[0])]
        k = (max(line), len(out))
        if best is None or k < best[0]: best = (k, out)
    return best


if __name__ == '__main__':
    wide = [(k, *columns(c.a)[0]) for k, c in F.items() if columns(c.a)[0][0] > 2]
    print(len(F), 'frames', len(A), 'animations; more than 2 on a line:', wide)
    bgs = [(2, 7, 9), (21, 12, 2), (3, 4, 10), (24, 17, 6), (4, 4, 5), (4, 17, 17), (2, 5, 4), (12, 14, 3)]
    def sheet_of(todo, cols, f):
        out = Image.new('RGB', (cols * 40, -(-len(todo) // cols) * 36))
        for i, (k, m, n, o) in enumerate(todo):
            c = Image.new('RGB', (40, 36), to8(bgs[(i // cols) % 8]))
            draw(c, n, f'{m}_{i % len(MOODS[m][0]) + 1}', 12, 17, outfit=o)
            out.paste(c, (i % cols * 40, i // cols * 36))
        out.resize((out.width * 5, out.height * 5), 0).save(f)
    sheet_of([(k, m, n, 'plain') for k, (m, l, st) in A.items() for n in dict.fromkeys(q for q, _ in st)], 10, f'{gettempdir()}/hero.png')
    look = [('idle', 'calm', 'idle_1'), ('run', 'run', 'run_1'), ('run', 'run', 'run_3'), ('rise', 'rise', 'rise_1'), ('fall', 'fall', 'fall_2'), ('q', 'swing', 'quick_2'), ('h', 'flare', 'heavy_1'), ('f', 'spit', 'fire_1'), ('d', 'spit_up', 'fire_down_1'), ('d', 'dash', 'dash_1')]
    sheet_of([(*l, o) for o in OUTFITS for l in look], 10, f'{gettempdir()}/outfits.png')
