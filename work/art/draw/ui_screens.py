"""The full-page screens. Each is a fixed page (its own tiles and map) with places the engine fills in: words, icons, prices. `fill` shows one with an example in it."""
from tempfile import gettempdir
from ui_hud import *
from play import *
from ui_icons import SIGN_PAL
def base(title=None, deep=1.0):
    s = Page(); backdrop(s, deep=deep); s.black(0, 0, 20, 3)
    edge = np.ones((8, 160), np.uint8); edge[0] = 2; edge[2, ::2] = 0; edge[3, 1::2] = 0; s.tiles(0, 2, edge, GOLD)
    if title: s.big((20 - len(title)) // 2, 0, title, GOLD)
    return s
def tabs(s, n):
    """Five beads under the title: which page of the pause you are on, with arrows for left and right."""
    s.text(0, 0, '<', FIRE); s.text(19, 0, '>', FIRE); a = np.ones((8, 48), np.uint8); a[0] = 2
    for i in range(5): a[1:8, 4 + i * 8:12 + i * 8] = tab(i == n)[1:]
    s.tiles(7, 2, a, GOLD)
def tab(on): return I('11111111 11111111 11133111 11333311 11333311 11133111 11111111 11111111') if on else I('11111111 11111111 11111111 11100111 11100111 11111111 11111111 11111111')
def words(s, y, h=5, line=True):
    a = np.ones((h * 8, 160), np.uint8); a[0] = 2 if line else 1; s.tiles(0, y, a, BACK)
def purse(s, y, n=None):
    s.tiles(14, y, HUD['wax'], GOLD)
    if n is not None: t = '%4d' % n; s.text(15, y, t, GOLD, True)
def price(s, x, y, n, can=True):
    t = str(n); s.text(x - len(t) // 2, y, t, GOLD if can else GREY, True)
# ---- the pause ----
KIND = ['room', 'ambush', 'fork', 'chest', 'trial', 'lamp', 'entrance', 'shrine', 'boss', 'rest', 'shop', 'chase']
def gap(kind):
    """The 8x48 strip between two columns: a path straight on, splitting to the rows above and below, or joining again."""
    a = np.ones((48, 8), np.uint8)
    def dot(x, y): a[y:y + 2, x] = 2
    if kind == 'straight':
        for x in (0, 1, 4, 5): dot(x, 23)
    else:
        for x, y in ((0, 23), (1, 23)): dot(x, y)
        for t in (-1, 1):
            for k in range(1, 9): dot(min(7, 2 + k * 5 // 8), 23 + t * k * 2) if k % 2 else None
            for x in (6, 7): dot(x, 23 + t * 16)
        if kind == 'join': a = a[:, ::-1].copy()
    return a
def node(k): a, p = ICONS[KIND[k]]; return np.where(a == 0, 1, a).astype(np.uint8)
def here_flame(f):
    """You are here: the hero's flame over a room, 8x16, two frames."""
    return ink(rows(['........ ........ ........ ........ ....2... ...22... ...22... ..2322.. ..2332.. .223322. .233332. .233332. ..2332.. ........ ........ ........', '........ ........ ........ ...2.... ...22... ...22... ..2232.. ..2332.. .223322. .233322. .233332. ..2332.. ........ ........ ........ ........'][f]))
def map_page(nodes=None, here=None, area='', **now):
    """nodes: (column, row, kind, state). Twelve columns, six to a band; rows 0 to 2 in each."""
    s = base(None); tabs(s, 0); s.black(0, 3, 20, 12); s.black(0, 15, 20, 3); strip(s, **{**dict(most=0, glow_most=0), **now})
    if area: s.big((20 - len(area)) // 2, 0, area, GOLD, True)
    s.p[15:18] = 7; s.pals = PALS[:7] + [BAR]
    if nodes:
        cols = {}
        for c, r, k, st in nodes: cols.setdefault(c, []).append((r, k, st))
        for c, r, k, st in nodes:
            x, y = 1 + c % 6 * 3, 3 + c // 6 * 6 + r * 2; s.tiles(x, y, node(k), GREY if st == 0 else GOLD if st == 2 else ICONS[KIND[k]][1], True)
        split = lambda c: sum(k == 0 and r != 1 for r, k, _ in cols.get(c, [])) == 2
        for c in range(max(cols)):
            seen = any(st for _, _, st in cols[c]) ; g = gap('split' if split(c + 1) else 'join' if split(c) else 'straight'); x = 3 + c % 6 * 3; y = 3 + c // 6 * 6
            s.tiles(x if c % 6 < 5 else 18, y, g if c % 6 < 5 else np.where(np.mgrid[0:48, 0:8][1] < 8, gap('straight'), 1).astype(np.uint8), GOLD if seen else GREY, True)
        if here: c, r = here; s.spr.append((8 + c % 6 * 24 + 4, 24 + c // 6 * 48 + r * 16 - 15, here_flame(0), CURSOR))
    return s
def weapons_page(found=None, at=0, level=1, temps=()):
    s = base('WEAPONS', .8); tabs(s, 1); grid(s, 1, 4, 4, 4, lambda i: STEEL if i % 4 < 2 else FIRE); plinth(s, 13, 4, 6, 6, STEEL)
    words(s, 16, 2); s.black(13, 11, 7, 5)
    if found is not None:
        for i in range(16):
            n = i // 4 * 2 + i % 4 % 2 + (8 if i % 4 > 1 else 0)
            icon(s, 1 + i % 4 * 3, 4 + i // 4 * 3, 'arm_%d' % n if n in found else 'unknown', None if n in found else GREY)
            if n == at: select(s, 8 + i % 4 * 24, 32 + i // 4 * 24, 16, 16)
        b, p = big_icon('arm_%d' % at); s.tiles(14, 5, b, p, True); s.p[4:10, 13:19] = p
        nm = (BLADES + EMBERS)[at].upper().split(); [s.text(13, 11 + i, w, GOLD, True) for i, w in enumerate(nm)]
        s.text(13, 13, 'LV ' + 'I' * level, STEEL, True)
        for i in range(2): s.tiles(13 + i * 3, 14, ICONS['temper_%d' % temps[i]][0] * 0 + np.where(ICONS['temper_%d' % temps[i]][0] == 0, 1, ICONS['temper_%d' % temps[i]][0]).astype(np.uint8), ICONS['temper_%d' % temps[i]][1], True) if i < len(temps) else None
        s.text(1, 17, arms.SAYS[at], STEEL, True)
    return s
def oils_page(held=None, at=0):
    s = base('OILS'); tabs(s, 2); shelf(s, 10)
    for i in range(3): plinth(s, 1 + i * 6, 4, 6, 6, STEEL)
    words(s, 13)
    if held is not None:
        for i in range(3):
            if i < len(held): b, p = big_icon('oil_%d' % held[i]); s.p[4:10, 1 + i * 6:7 + i * 6] = p; s.tiles(2 + i * 6, 5, b, p, True)
            else: s.p[4:10, 1 + i * 6:7 + i * 6] = GREY
        name(s, 14, OILS[held[at]][0], OILS[held[at]][1]); select(s, 8 + at * 48 + 2, 34, 44, 44)
    return s
def shelf(s, y):
    a = np.ones((16, 160), np.uint8); a[0] = 3; a[1:5] = 2; a[5] = 0; k = bay(10, 160); a[6:16][(np.linspace(.6, 0, 10)[:, None] > k)] = 0; s.tiles(0, y, a, GOLD)
def name(s, y, n, line): s.big((20 - len(n)) // 2, y, n, GOLD, True); s.text((20 - len(line)) // 2, y + 2, line, STEEL, True)
def pad():
    """The console's own buttons, 40x24 for the cross and 40x24 for B and A."""
    a = np.ones((24, 24), np.uint8); a[8:16, 1:23] = 2; a[1:23, 8:16] = 2; a[8, 1:8] = 3; a[8, 16:23] = 3; a[1, 8:16] = 3; a[1:8, 8] = 3; a[11:13, 11:13] = 0
    b = np.ones((16, 16), np.uint8); y, x = np.mgrid[0:16, 0:16] - 7.5; b[x * x + y * y < 58] = 2; b[(x * x + y * y < 58) & (x * x + y * y > 38) & (x + y < -3)] = 3; return a, b
def button(c):
    b = pad()[1]; g = np.repeat(np.repeat(GLYPH[c], 1, 0), 1, 1); b = b.copy(); b[4:11, 5:10][g > 0] = 1; return b
def up_key():
    """The cross with its top arm lit: press Up."""
    a = np.ones((16, 16), np.uint8); a[5:11, 1:15] = 0; a[1:15, 5:11] = 0; a[1:8, 5:11] = 2; a[1, 5:11] = 3; a[1:8, 5] = 3; a[3, 7:9] = 1; a[4, 6:10] = 1; return a
KEYS = {'UP': up_key, 'A': lambda: button('A'), 'B': lambda: button('B')}
LAYOUTS = [(('B', 'SLASH'), ('A', 'JUMP')), (('UP', 'JUMP'), ('A', 'SLASH'))]       # B shoots when held in both
ROLLS = ['DOWN + A: ROLL', 'DOWN + B: ROLL']
def layout_page(which=None):
    s = base('CONTROLS'); tabs(s, 4)
    for k in range(2):
        y = 4 + k * 6; pal = FIRE if which == k else STEEL; plinth(s, 1, y, 18, 5, pal); s.black(2, y + 1, 16, 3, pal)
        for x, (c, does) in zip((2, 11 - k), LAYOUTS[k]): b = KEYS[c](); s.tiles(x, y + 1, np.where((b == 0) & (c != 'UP'), 1, b).astype(np.uint8), pal); s.text(x + 3, y + 1, does, pal)
        s.text(2, y + 3, 'HOLD B: SHOOT', pal)
    words(s, 16, 2)
    if which is not None: s.text(1, 17, ROLLS[which], STEEL, True); select(s, 8, 32 + which * 48, 144, 40)
    return s
# ---- choosing ----
def choose_page(title=None, names=None, at=0, line=('', ''), empty=0, count=3):
    """Three things on slabs, a big name and one line. Oils in a rest room, temper cards at a forge, an old friend at the start."""
    s = base(None); shelf(s, 11)
    for i in range(count): x = 1 + i * 6 if count == 3 else 3 + i * 8; plinth(s, x, 5, 6, 6, STEEL)
    words(s, 13)
    if names:
        s.big((20 - len(title)) // 2, 0, title, GOLD, True)
        for i, n in enumerate(names):
            x = 1 + i * 6 if count == 3 else 3 + i * 8; b, p = big_icon(n); s.p[5:11, x:x + 6] = p; s.tiles(x + 1, 6, b, p, True)
            if i == at: select(s, x * 8 + 2, 42, 44, 44)
        name(s, 14, *line)
    return s
def shop_page(goods=None, at=0, line=('', ''), wax=0):
    """The chandler: up to three weapons, one health, one oil, with prices, under an awning."""
    s = base('CHANDLER'); aw = np.ones((16, 160), np.uint8); X = np.arange(160)
    for y in range(16):
        for x in range(160):
            i, k = x // 16, x % 16
            if y < 11 or (k - 7.5) ** 2 + (y - 10.5) ** 2 < 30: aw[y, x] = (3 if i % 2 else 2) if y < 11 else (2 if i % 2 else 0)
    s.tiles(0, 3, aw, GOLD); s.black(0, 6, 20, 6); grid(s, 2, 7, 1, 1, lambda i: STEEL)
    for i in range(5):
        X0 = 1 + i * 4; s.a[7 * 8 - 1, X0 * 8 - 1:X0 * 8 + 16] = 2; s.a[7 * 8 - 1:9 * 8, X0 * 8 - 1] = 2
    s.black(0, 6, 20, 6)
    for i in range(5): slab(s, 1 + i * 4, 7, [STEEL, STEEL, FIRE, GOLD, GREEN][i])
    words(s, 12, 6); purse(s, 12 + 5 - 0)
    if goods:
        for i, g in enumerate(goods):
            if g is None: continue
            n, c, ok = g; a, p = ICONS[n]; slab(s, 1 + i * 4, 7, p if ok else GREY); icon(s, 1 + i * 4, 7, n, None if ok else GREY); price(s, 2 + i * 4, 10, c, ok)
            if i == at: select(s, 8 + i * 32, 56, 16, 16)
        name(s, 13, *line); purse(s, 17, wax)
    return s
def slab(s, x, y, p):
    """One 16x16 slot with its rim and shadow, on black. Tiles; needs one free tile on every side."""
    t = np.ones((32, 32), np.uint8); t[7, 7:24] = 2; t[7:24, 7] = 2
    for j in range(10, 27):
        for i in range(10, 27):
            if (i >= 24 or j >= 24) and (i + j) % 2: t[j, i] = 0
    t[8:24, 8:24] = SLOPE; s.tiles(x - 1, y - 1, t, p)
MAX = [4, 3, 1, 1, 1, 1, 1, 1]
def cabinet_page(have=None, at=0, cost='', wax=0, shards=0):
    s = base('CABINET', .8); s.black(0, 3, 20, 15)
    for i in range(8): slab(s, 2 + i % 4 * 5, 4 + i // 4 * 5, UP[i][2])
    purse(s, 17)
    for i in range(8): pips(s, i, 0)
    if have is not None:
        for i in range(8):
            icon(s, 2 + i % 4 * 5, 4 + i // 4 * 5, 'up_%d' % i); pips(s, i, have[i])
            if i == at: select(s, 16 + i % 4 * 40, 32 + i // 4 * 40, 16, 16)
        name(s, 13, UP[at][0], UP[at][1]); s.text(1, 17, cost, FIRE, True); purse(s, 17, wax)
        for i in range(4): s.tiles(7 + i, 17, SHARD[i < shards], GOLD, True)
    return s
SHARD = {True: I('11113111 11133111 11332111 11322211 13322211 13222111 11221111 11111111'), False: I('11111111 11111111 11101111 11110111 11011111 11101111 11111111 11111111')}
def pips(s, i, n):
    """The steps of an upgrade under its slot: bought ones lit."""
    x, y = 2 + i % 4 * 5, 7 + i // 4 * 5
    s.tiles(x, y, steps(MAX[i], n), GOLD, True)
def steps(m, n):
    a = np.ones((8, 16), np.uint8)
    for k in range(m): X = 8 - m * 2 + k * 4; a[2:6, X:X + 3] = 3 if k < n else 0; a[3:5, X + 1] = 3 if k < n else 1
    return a
def doors_page(state=None, at=0):
    """Two prize doors: the clock (the area's time beaten) and the skull (15 in a row unhurt). Open ones glow, shut ones are grey."""
    s = base('PRIZES'); shelf(s, 11); s.black(0, 13, 20, 5); words(s, 13)
    for i, n in enumerate(('clock', 'skull')):
        ok = bool(state and state[i][0]); s.tiles(3 + i * 8, 3, door(ok), GOLD if ok else GREY, False)
        b = scale2x(ICONS[n][0]); q = s.a[40:72, (4 + i * 8) * 8:(8 + i * 8) * 8]; m = b > 0; q[m] = b[m]
    if state:
        t = state[at]; name(s, 14, t[1], t[2]); select(s, 24 + at * 64, 25, 48, 62)
    return s
def door(ok):
    a = np.ones((64, 48), np.uint8); y, x = np.mgrid[0:64, 0:48] + .5
    ar = lambda r: ((x - 24) ** 2 + (y - 26) ** 2 < r * r) | ((abs(x - 24) < r) & (y > 26)); a[ar(23)] = 2; a[ar(23) & ~ar(22) & (x + y < 60)] = 3; a[ar(19)] = 1; f = slope(64, 48, .8, .3); a[ar(18)] = f[ar(18)]
    for k in range(8, 64, 14): a[k:k + 1, :][:, (abs(x[0] - 24) > 18)] = np.where(a[k:k + 1, :][:, abs(x[0] - 24) > 18] > 1, 1, a[k:k + 1, :][:, abs(x[0] - 24) > 18])
    return a
def examples():
    path = [(0, 1, 6, 2), (1, 1, 0, 2), (1, 0, 3, 2), (2, 1, 0, 2), (3, 1, 2, 2), (4, 0, 0, 2), (4, 2, 0, 0), (5, 1, 1, 2), (6, 1, 7, 2), (7, 1, 0, 1), (8, 1, 1, 0), (8, 2, 4, 0), (9, 1, 5, 0), (10, 1, 8, 0), (11, 1, 9, 0)]
    e = {}
    e['map'] = map_page(path, (7, 1), 'ROOTWELL', points=12450, flare_name='QUICKSILVER', blade=2, ember=11, health=3, smoulder=1, most=5, glow=6, glow_most=9, wax=148, chain=7, flare_on=3, left=5); e['weapons'] = weapons_page({0, 1, 2, 4, 6, 8, 9, 11, 13}, 2, 3, (0, 5)); e['oils'] = oils_page([0, 7], 1); e['controls'] = layout_page(0)
    e['choose oil'] = choose_page('CHOOSE AN OIL', ['oil_3', 'oil_5', 'oil_8'], 2, OILS[8][:2]); e['forge hand'] = choose_page('THE FORGE', ['arm_2', 'arm_11'], 0, ('MATCH SPEAR', 'LEVEL III'), count=2)
    e['forge cards'] = choose_page('THE FORGE', ['temper_0', 'temper_6', 'temper_3'], 1, TEMPERS[6][:2]); e['shop'] = shop_page([('arm_4', 25, True), ('arm_13', 40, True), ('arm_6', 55, False), ('health', 15, True), ('oil_7', 50, True)], 1, ('HALO', arms.SAYS[13]), 52)
    e['cabinet'] = cabinet_page([2, 1, 1, 0, 0, 0, 0, 0], 5, '180', 212, 3); e['prizes'] = doors_page([(True, 'IN TIME', 'ROOTWELL IN 3:40'), (False, 'UNTOUCHED', '15 IN A ROW UNHURT')], 0)
    from combos import book_page
    e['combos'] = book_page({0, 1, 2, 5, 10, 12}, 0, 1, {1}); return e
if __name__ == '__main__':
    e = examples(); fl = [(14, 6, 1), (31, 19, 3), (31, 31, 24)]; ims = []
    for k, s in e.items():
        im = s.image(); print('%-12s own %3d with icons %3d' % (k, uniq(s), uniq(s, True)), 'sprites', len(s.spr)); im.save(f'{gettempdir()}/ui_{k.replace(" ", "_")}.png'); ims.append(im)
    W = 4; o = Image.new('RGB', (W * 164, -(-len(ims) // W) * 148), (60, 60, 60)); [o.paste(m, (i % W * 164, i // W * 148)) for i, m in enumerate(ims)]; o.save(f'{gettempdir()}/screens1.png'); o.resize((o.width * 3, o.height * 3), 0).save(f'{gettempdir()}/screens3.png')
