"""What a fight shows: status bar, boss bar, pick-up card (all in the engine's palette 7), and the sprites: points, style words, flares, glints."""
from ui import *
I = lambda t: np.array([[int(c) for c in r] for r in t.split()], np.uint8)
HUD = {
 'health': I('11121111 11122111 11333311 11333011 11333011 11333011 11333011 11111111'),
 'health_smoulder': I('11110111 11101111 11212111 11121211 11212111 11121211 11212111 11111111'),   # the smoke of a wick just out, and embers in the wax
 'health_empty': I('11111111 11111111 11000011 11011011 11011011 11011011 11000011 11111111'),
 'flame': I('11121111 11122111 11222111 12232211 12333211 12333211 11222111 11111111'),
 'wax': I('11131111 11131111 11333111 11333111 13333311 13033311 11333111 11111111'),
 'times': I('11111111 11111111 11111111 12111211 11212111 11121111 11212111 12111211'),
}
def cells(l, r):
    """Two glow cells. '+' lit, '-' empty, 'x' lost, ' ' not there."""
    a = np.ones((8, 8), np.uint8)
    for k, c in enumerate((l, r)):
        q = a[1:7, k * 4:k * 4 + 3]
        if c == '+': q[:] = 2; q[0] = 3
        if c == '-': q[:] = 0; q[1:5, 1] = 1
        if c == 'x': q[[0, 1, 4, 5], [0, 0, 2, 2]] = 0; q[[2, 3], [1, 1]] = 0
    return a
GLOW = ['++', '+-', '--', '+x', '-x', 'xx', '+ ', '- ', 'x ']
for g in GLOW: HUD['glow_' + g.replace('+', 'on_').replace('-', 'off_').replace('x', 'lost_').replace(' ', 'none').strip('_')] = cells(*g)
HUD['pip'] = I('11111111 11100111 11011011 10111101 10111101 11011011 11100111 11111111'); HUD['pip_full'] = I('11111111 11133111 11322311 13222231 13222231 11322311 11133111 11111111')
HUD['bar_same'] = I('33333331 33333331 33333331 33333331 33333331 33333331 11111111 11111111')
HUD['bar_more'] = I('22222221 23333321 23333321 23333321 23333321 22222221 11111111 11111111')
HUD['bar_less'] = I('01010101 10101011 01010101 10101011 01010101 10101011 11111111 11111111')
HUD['bar_none'] = I('11111111 11111111 11111111 11101111 11111111 11111111 11111111 11111111')
HUD['edge'] = I('00000000 01010101 10101010 11111111 11111111 11111111 11111111 11111111')
def hud_arm(n, lit=False):
    """A weapon's 16x16 on black in the bar's colours; blades are steel, embers orange. Lit: all white, for 'slash now'."""
    a = ICONS['arm_%d' % n][0]; b = np.where(a == 0, 1, a)
    if lit: return np.where(b > 1, 3, b).astype(np.uint8)
    return (np.where(b == 2, 0, b) if n < 8 else b).astype(np.uint8)
def digit(n):
    a = tall(str(n)); return np.where(a > 1, 2, a).astype(np.uint8)          # all orange, so it never reads as one more digit of wax
# The five flares: one outline each, the same on the floor and in the bar.
F1, F2 = ('wildfire', 'white_heat', 'hard_wax', 'quicksilver', 'magnet'), 3
FLARE_NAMES = ['WILDFIRE', 'WHITE HEAT', 'HARD WAX', 'QUICKSILVER', 'MAGNET']
FLARE_PALS = [[(19, 6, 1), (31, 15, 2), (31, 28, 12)], [(12, 13, 17), (25, 27, 31), (31, 31, 31)], [(14, 8, 1), (30, 22, 4), (31, 31, 18)], [(2, 6, 19), (7, 19, 31), (26, 31, 31)], [(2, 10, 5), (9, 26, 9), (27, 31, 17)]]
def flare(n, f):
    b = Bug(16); s = [0, 1, -1][f]; t = [0, .8, -.6][f]
    if n == 0:   # a ragged fire with three tongues
        b.poly([(2, 15), (1, 10), (2 + s * .4, 4 - t), (4.6, 8), (6, 4), (8 + s, -.4 + t), (10, 5), (11.4, 8), (14 + s * .5, 3 + t), (15, 10), (14, 15)], 2); b.poly([(4.6, 15), (4.6, 11.4), (6.4, 12), (8 + s * .5, 6 + t), (9.8, 12), (11.4, 11), (11.6, 15)], 3)
    if n == 1:   # a four-pointed star
        k = [0, 1, -1][f] * .7; b.poly([(8, -.4 - k), (9.9, 6.1), (16.4 + k, 8), (9.9, 9.9), (8, 16.4 + k), (6.1, 9.9), (-.4 - k, 8), (6.1, 6.1)], 2); b.ell(8, 8, 2.9 + k * .6, 2.9 + k * .6, 3)
        for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)): f and b.dot((x + s * (1 if x < 8 else -1) * .5, y), c=3)
    if n == 2:   # a shield of wax
        b.poly([(1.4, 2.6), (8, .8), (14.6, 2.6), (14, 9), (11.4, 13), (8, 15.4), (4.6, 13), (2, 9)], 2); b.poly([(8, 3 + t), (10.4, 7), (10, 10.4), (8, 11.6), (6, 10.4), (5.6, 7.6)], 3); b.line([(3, 4), (3, 8)], 3)
    if n == 3:   # a comet lying down, its tail streaming
        b.poly([(16, 8), (13, 12), (9, 12.6), (4, 11.4 + s * .5), (0 - s * .6, 13.4), (3, 9.4), (-.6 + s, 8), (3, 6.6), (0 + s * .7, 3), (5, 4.6), (9, 3.4), (13, 4)], 2); b.ell(10.6, 8, 3.4, 2.4, 3)
    if n == 4:   # a horseshoe with a flame on each end
        b.poly([(2, 6), (5.4, 6), (5.4, 10), (8, 12), (10.6, 10), (10.6, 6), (14, 6), (14, 11), (11, 15.2), (5, 15.2), (2, 11)], 2)
        for x, k in ((3.7, s), (12.3, -s)): b.poly([(x - 1.9, 5.6), (x + k * .5, -.2 + abs(k) * .6), (x + 1.9, 5.6)], 3)
        b.line([(3, 9), (3, 11), (5, 13)], 3)
    a = b.done(); return a
def flare_bar(n, left):
    """8x16 for the bar, on black in the bar's own colours, burnt down to `left` of 8 steps. What has burnt stays as an outline."""
    T = ["""...2.... ...22... ..222.2. 2.22222. 22232222 22333222 22333322 23333322 23333332 22333322 .222222.""",
         """...2.... ...2.... ...2.... ..222... ..232... .23332.. 2333332. .23332.. ..232... ..222... ...2.... ...2.... ...2....""",
         """2222222. 2333332. 2323232. 2333332. 2323232. 2322232. 2232322. .23332.. .22322.. ..222... ...2....""",
         """2..222.. .222222. 22223332 .2233332 22223332 .222222. 2..222..""",
         """3.....3. 33...33. 33...33. .......  22...22. 22...22. 22...22. 22...22. 22222222 .222222. ..2222..""".replace('.......  ', '........ ').replace('22222222', '2222222.').replace('.222222.', '.22222..').replace('..2222..', '..222...')][n]
    r = rows(' '.join(q.ljust(8, '.') for q in T.split())); a = np.ones((16, 8), np.uint8); y0 = 2 + (12 - len(r)) // 2; m = np.zeros((16, 8), bool); m[y0:y0 + len(r)] = r > 0; v = np.zeros((16, 8), np.uint8); v[y0:y0 + len(r)] = r
    cut = 2 + round((8 - left) * 12 / 8); inside = m & ~(grow(~m)) ; yy = np.mgrid[0:16, 0:8][0]; a[m] = 0; a[inside] = 1; k = m & (yy >= cut); a[k] = v[k]; return a
# ---- small numbers and words, as sprites ----
D4 = dict(zip('0123456789', '.33. 3..3 3..3 3..3 3..3 3..3 .33.|..3. .33. ..3. ..3. ..3. ..3. .333|.33. 3..3 ...3 ..3. .3.. 3... 3333|333. ...3 ...3 .33. ...3 ...3 333.|3..3 3..3 3..3 3333 ...3 ...3 ...3|3333 3... 333. ...3 ...3 3..3 .33.|.33. 3... 3... 333. 3..3 3..3 .33.|3333 ...3 ..3. ..3. .3.. .3.. .3..|.33. 3..3 3..3 .33. 3..3 3..3 .33.|.33. 3..3 3..3 .333 ...3 ...3 .33.'.split('|')))
D4['K'] = W4K = '3..3 3..3 3.3. 33.. 3.3. 3..3 3..3'
D3 = dict(zip('0123456789K', '333 3.3 3.3 3.3 3.3 3.3 333|.3. 33. .3. .3. .3. .3. 333|333 ..3 ..3 333 3.. 3.. 333|333 ..3 ..3 .33 ..3 ..3 333|3.3 3.3 3.3 333 ..3 ..3 ..3|333 3.. 3.. 333 ..3 ..3 333|333 3.. 3.. 333 3.3 3.3 333|333 ..3 ..3 .3. .3. .3. .3.|333 3.3 3.3 .3. 3.3 3.3 333|333 3.3 3.3 333 ..3 ..3 333|3.3 3.3 33. 3.. 33. 3.3 3.3'.split('|')))
W4 = {c: r for c, r in zip('BODYCLASHEWK', '333. 3..3 3..3 333. 3..3 3..3 333.|.33. 3..3 3..3 3..3 3..3 3..3 .33.|333. 3..3 3..3 3..3 3..3 3..3 333.|3.3 3.3 3.3 .3. .3. .3. .3.|.33. 3..3 3... 3... 3... 3..3 .33.|3.. 3.. 3.. 3.. 3.. 3.. 333|.33. 3..3 3..3 3333 3..3 3..3 3..3|.333 3... 3... .33. ...3 ...3 333.|3..3 3..3 3..3 3333 3..3 3..3 3..3|333 3.. 3.. 333 3.. 3.. 333|3...3 3...3 3...3 3.3.3 3.3.3 33.33 3...3|3..3 3..3 3.3. 33.. 3.3. 3..3 3..3'.split('|'))}
for f in (D3, D4): f['+'] = '... ... .3. 333 .3. ... ...'; f['-'] = '... ... ... 333 ... ... ...'
B5 = dict(zip('0123456789', '.333. 33.33 33.33 33.33 33.33 33.33 .333.|.33. 333. .33. .33. .33. .33. 3333|3333. ...33 ...33 .333. 33... 33... 33333|3333. ...33 ...33 .333. ...33 ...33 3333.|33.33 33.33 33.33 33333 ...33 ...33 ...33|33333 33... 3333. ...33 ...33 ...33 3333.|.333. 33... 3333. 33.33 33.33 33.33 .333.|33333 ...33 ...33 ..33. ..33. .33.. .33..|.333. 33.33 33.33 .333. 33.33 33.33 .333.|.333. 33.33 33.33 .3333 ...33 ...33 .333.'.split('|')))
B5['+'] = D3['+']; B5['-'] = D3['-']
# Everything that pops wears a palette whose ink is dark, so it reads on lit walls too: the hero's HEAD (1 ink, 2 wax white, 3 orange), STEEL (2 grey) or DANGER (2 red).
WHITE, ORANGE = 2, 3
def little(t, font, wide, top=ORANGE, low=ORANGE):
    """Small letters with ink all round, centred in `wide` sprites."""
    g = [rows(font[c]) for c in t]; w = sum(q.shape[1] + 1 for q in g) - 1; assert w <= wide * 8, (t, w); a = np.zeros((16, wide * 8), np.uint8); x = (wide * 8 - w) // 2
    for q in g: a[4:11, x:x + q.shape[1]][q > 0] = low; a[4:9, x:x + q.shape[1]][q[:5] > 0] = top; x += q.shape[1] + 1
    return ink(a)
def points(v):
    """'+' and the number: the wide digits up to three of them, else narrower ones; from 100 up three sprites."""
    t = '+' + (str(v) if v < 10000 else f'{v // 1000}K'); wd = lambda f: sum(rows(f[c]).shape[1] + 1 for c in t) - 1
    f, n = (B5, 2) if len(t) < 4 else (B5, 3) if len(t) == 4 and 'K' not in t else (D3, 2) if wd(D3) <= 15 else (D4, 3); return little(t, f, n, WHITE, ORANGE)
def health_pop(up):
    """+1 and a flame, white over orange, for HEAD; or -1 and a torn one, red, for DANGER. 16x16."""
    t = '+1' if up else '-1'; a = np.zeros((16, 16), np.uint8); a[4:11, 0:3] = rows(B5[t[0]]); a[4:11, 4:8] = rows(B5['1']); a[a > 0] = 2; a = ink(a); h = heart(not up); m = h > 0; a[:, 8:][m] = h[m]; return a
def pair(t, warm):
    """Two of 0-9, + and - in one 8x16 sprite, for any number up to a sign and three digits: `+2` `50`. The ink of one runs into the next."""
    a = np.zeros((16, 24), np.uint8); x = 8
    for q in t:
        if q != ' ': g = rows(D3[q]) > 0; a[4:11, x:x + 3][g] = ORANGE if warm else 2; a[4:9 if warm else 7, x:x + 3][g[:5 if warm else 3]] = WHITE if warm else 3
        x += 4
    return ink(a)[:, 8:16]
PAIRS = ['%02d' % i for i in range(100)] + [' %d' % i for i in range(10)] + ['+%d' % i for i in range(10)] + ['-%d' % i for i in range(10)]
from ui_icons import half
def coin(f):
    """A coin of wax, turning."""
    return np.vstack([np.zeros((4, 8), np.uint8), rows(['..1111.. .133331. 13322331 13233231 13233231 13333331 .133331. ..1111..', '..1111.. ..1331.. .132331. .132331. .133331. .133331. ..1331.. ..1111..', '...11... ...131.. ..1231.. ..1231.. ..1331.. ..1331.. ...131.. ...11...', '..1111.. ..1331.. .133231. .133231. .133331. .133331. ..1331.. ..1111..'][f]), np.zeros((4, 8), np.uint8)])
def heart(bad):
    """The flame that stands for one health. Lost: red, bent over and torn."""
    t = '.....1.. ....131. ...1331. ..13331. .133231. 1332231. 1322231. 1322331. .13331.. ..111...' if not bad else '........ .11..... 1221.1.. 122212 1. .1222221 ..123221 .1233221 .1223221 ..12221. ...111..'.replace('122212 1.', '1222121.')
    a = np.zeros((16, 8), np.uint8); r = rows(t); a[3:3 + len(r)] = r; return a
POUCH = [half('..11.... ..131... ..1331.1 ...13313 ....1333 .....111 .....133 ....1233 ....1233 ...12333 ...12333 ...12333 ...13333 ....1333 .....133 ......11'),
         half('........ ........ ........ ........ ........ ...11... ..1331.1 ...13313 ....1333 ...11111 .1123333 12223333 12333333 13333333 13333333 .1111111'),
         half('........ ........ ..11.... ..1331.1 ...13313 ....1333 .....111 ....1233 ...12233 ..122333 ..123333 .1233333 .1233333 .1333333 ..133333 ...11111')]
def pouch(f):
    """A purse handed over: falling, squashed as it lands, settled."""
    a = POUCH[f].copy(); y = [9, 12, 11][f]; a[y, 7:9] = 1; a[y + 1, 6:10] = 1; a[y + 2, 7:9] = 1 if f != 1 else a[y + 2, 7:9]; return a
def stamp2(n, part=0):
    """The chain digit at twice its size, 16x32. part 1 and 2 are the two pieces of the cracked one, which wear colour 2 (red or grey)."""
    a = tall(str(n)); m = np.repeat(np.repeat(a[1:15, :7] > 1, 2, 0), 2, 1); f = np.zeros((32, 16), np.uint8); q = f[2:30, 1:15]
    if part:
        y, x = np.mgrid[0:28, 0:14]; z = 13 + (x - 7) * .55 + np.array([0, 2, 1, -1, -2, 0, 2, 3, 1, -1, 0, 2, 1, -1])[x]; m &= (y < z - .6) if part == 1 else (y > z + .6)
    q[m] = 2 if part else ORANGE
    if not part: hi = m & ~np.roll(m, 1, 0); hi |= np.roll(hi, 1, 0) & m; q[hi] = WHITE
    return ink(f)
VALUES = sorted({b * m for b in (10, 50, 100, 1000) for m in range(1, 19)})
WORDS = ['BODY', 'CLASH', 'BELL', 'WALL', 'BACK']
def word_art(w): return little(w, W4, 3, WHITE, ORANGE)
def glint(f):
    """'Slash now': white, three frames of 16x16."""
    r = [2, 5, 7][f]; b = np.zeros((16, 16), np.uint8)
    for j in range(16):
        for i in range(16):
            x, y = abs(i - 7.5), abs(j - 7.5)
            if x * y < [1.2, 2.4, 1.0][f] and x + y < r + 1.5: b[j, i] = 3 if x * y < [1.2, 1.2, .5][f] else 2
    return ink(b)
GLINT_PAL = [(4, 6, 10), (22, 26, 31), (31, 31, 31)]
# ---- the bar itself, as the engine lays it out ----
def status(s, y, blade=0, ember=8, health=5, smoulder=0, most=5, glow=6, glow_most=9, lost=0, wax=0, chain=0, flare_on=None, left=8, lit=False):
    s.black(0, y, 20, 2, 7)
    s.tiles(0, y, hud_arm(blade, lit), 7, True); s.tiles(2, y, hud_arm(ember), 7, True)
    for i in range(most): s.tiles(4 + i, y, HUD['health' if i < health else 'health_smoulder' if i < health + smoulder else 'health_empty'], 7)
    s.tiles(4, y + 1, HUD['flame'], 7); st = ['+' if i < glow else 'x' if i >= glow_most - lost else '-' for i in range(glow_most)] + [' '] * 2
    for i in range((glow_most + 1) // 2): s.tiles(5 + i, y + 1, cells(st[i * 2], st[i * 2 + 1]), 7)
    if flare_on is not None: s.tiles(13, y, flare_bar(flare_on, left), 7, True)
    t = str(wax); s.tiles(14 + 4 - len(t), y, HUD['wax'], 7); s.text(15 + 4 - len(t), y, t, 7)
    if chain > 1:
        s.tiles(19, y, digit(chain), 7, True); s.tiles(18, y + 1, HUD['times'], 7)
def card(new, held, level, tempers, mine, yours):
    """The pick-up card: 160x69. mine and yours are POWER, SPEED, REACH of 8, held weapon first."""
    s = Page(9); a = ICONS['arm_%d' % new][0]; pl = slope(48, 48); pl[0] = 3 if new < 8 else 2; pl[:, 0] = pl[0, 0]; pl[47] = 1; pl[:, 47] = 1; b = scale2x(a); b = np.where(b == 2, 0, b) if new < 8 else b; m = scale2x(a) > 0; pl[8:40, 8:40][m] = b[m]; s.p[:] = 7
    s.tiles(0, 1, pl, 7); s.live[2:6, 1:5] = True; n, line = (BLADES + EMBERS)[new].upper(), arms.SAYS[new]
    s.big(7, 0, n, 7, True); s.text(7, 2, 'BLADE' if new < 8 else 'EMBER', 7); s.text(13, 2, ['I', 'II', 'III', 'IV', 'V'][level - 1], 7, True)
    for i in range(2): s.tiles(17 + i, 2, HUD['pip_full' if i < tempers else 'pip'], 7)
    for r, w in enumerate(('POWER', 'SPEED', 'REACH')):
        s.text(6, 3 + r, w, 7)
        for i in range(8): s.tiles(12 + i, 3 + r, HUD['bar_same' if i < min(mine[r], yours[r]) else 'bar_more' if i < yours[r] else 'bar_less' if i < mine[r] else 'bar_none'], 7)
    s.text((20 - len(line)) // 2, 7, line, 7, True)
    for i in range(20): s.tiles(i, 8, HUD['edge'], 7)
    return s
