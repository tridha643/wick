"""The only things that ever show during play (SCREEN.md): little sprites beside what just happened, and the boss's line. HEAD: 1 ink, 2 wax white, 3 orange. STEEL: 1 ink, 2 grey, 3 white."""
from ui_hud import *
# A whole alphabet, 7 high, as narrow as it can be and still read on a lit wall.
_A = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ'- ", """.33. 3..3 3..3 3333 3..3 3..3 3..3|333. 3..3 3..3 333. 3..3 3..3 333.|.33. 3..3 3... 3... 3... 3..3 .33.|333. 3..3 3..3 3..3 3..3 3..3 333.|333 3.. 3.. 333 3.. 3.. 333|333 3.. 3.. 333 3.. 3.. 3..|.33. 3..3 3... 3.33 3..3 3..3 .33.
|3..3 3..3 3..3 3333 3..3 3..3 3..3|3 3 3 3 3 3 3|..3 ..3 ..3 ..3 ..3 3.3 .3.|3..3 3..3 3.3. 33.. 3.3. 3..3 3..3|3.. 3.. 3.. 3.. 3.. 3.. 333|3...3 33.33 3.3.3 3.3.3 3...3 3...3 3...3|3..3 33.3 33.3 3.33 3.33 3..3 3..3|.33. 3..3 3..3 3..3 3..3 3..3 .33.
|333. 3..3 3..3 333. 3... 3... 3...|.33. 3..3 3..3 3..3 3..3 3.33 .333|333. 3..3 3..3 333. 33.. 3.3. 3..3|.333 3... 3... .33. ...3 ...3 333.|333 .3. .3. .3. .3. .3. .3.|3..3 3..3 3..3 3..3 3..3 3..3 .33.|3.3 3.3 3.3 3.3 3.3 3.3 .3.
|3...3 3...3 3...3 3.3.3 3.3.3 33.33 3...3|3..3 3..3 .33. .33. .33. 3..3 3..3|3.3 3.3 3.3 .3. .3. .3. .3.|333 ..3 ..3 .3. 3.. 3.. 333|3 3 3 . . . .|.. .. .. 33 .. .. ..|.. .. .. .. .. .. ..""".replace('\n', '').split('|')))
def line_width(t): return sum(rows(_A[c]).shape[1] + 1 for c in t) - 1
def line_art(t, top=WHITE, low=ORANGE): n = -(-(line_width(t) + 2) // 8); return little(t, _A, n, top, low)
WEAPONS_ = [n.upper() for n in BLADES + EMBERS]
COMBOS_ = ['TRIPLE', 'BEHIND YOU', 'UPPERCUT', 'JUGGLE', 'HANGTIME', 'PINBALL', 'DRIVE-BY', 'SKEET', 'NO LOOK', 'RAIN', 'ONE TWO BANG', 'DOUBLE TAP', 'DANCE', 'BOWLING', 'CURTAIN CALL']
STYLES = ['WARM', 'LIT', 'BURNING', 'BLAZING', 'WICKED']
NAMES_ = [(n, line_art(n, WHITE, WHITE)) for n in WEAPONS_] + [(n, line_art(n)) for n in COMBOS_ + STYLES]; assert max(a.shape[1] for _, a in NAMES_) <= 64
def arrow(up):
    """Better: up, orange, for HEAD. Worse: down, grey, for STEEL."""
    a = np.zeros((16, 8), np.uint8); r = rows('...3.... ..333... .33333.. ..333... ..333... ..333...'); a[4:10] = r if up else r[::-1]
    if up: a[4:6][a[4:6] > 0] = WHITE
    else: a[a > 0] = 2
    return ink(a)
MARKS_ = [arrow(True), arrow(False), little('NEW', _A, 2, ORANGE, ORANGE)]
def times(n):
    """What the chain multiplied a kill by, to stand right of its number: x2 to x9."""
    a = np.zeros((16, 16), np.uint8); a[7:10, 1:4] = np.where(rows('3.3 .3. 3.3') > 0, WHITE, 0); d = rows(B5[str(n)]) > 0; a[4:11, 5:5 + d.shape[1]][d] = ORANGE; a[4:7, 5:5 + d.shape[1]][d[:3]] = WHITE; return ink(a)
# ---- health, over his head for a second when it changes: little candles, two to a sprite ----
TINY = {' ': '....', 'l': '.3.. .3.. 333. 323. 323. .3.. 222. 222. 222.', 'u': '.... .... .... .... .... .1.. 222. 222. 222.', 's': '.... 2... .2.. 2... .... .3.. 232. 222. 222.'}
def tiny(l, r):
    a = np.zeros((16, 8), np.uint8)
    for k, c in enumerate((l, r)):
        if c != ' ': a[4:13, k * 4:k * 4 + 4] = rows(TINY[c])
    q = np.zeros((16, 24), np.uint8); q[:, 8:16] = a; q[:, 4:7] = (q[:, 8:11] > 0) & (l != ' '); q[:, 16:19] = (q[:, 8:11] > 0) & (r != ' ')                 # neighbours lend their ink at the seams
    q = ink(np.where(q > 0, q, 0)); return np.where((a == 0) & (q[:, 8:16] == 1), 1, a).astype(np.uint8)
STATES = ' lus'; TINIES = [tiny(a, b) for a in STATES for b in STATES]
# ---- the gun: full again, and empty ----
def full(f):
    """A glint that slides up his flame, STEEL, 16x16."""
    a = np.zeros((16, 16), np.uint8); cy = [11, 8, 5, 3][f]; r = [2, 6, 7, 3][f]; k = [1, 2.2, 1.2, .8][f]
    y, x = np.mgrid[0:16, 0:16]; x = np.abs(x - 7.5) - .5; y = np.abs(y - cy); m = (x * y < k) & (x + y < r); a[m] = 2; a[(x * y < k * .5) & (x + y < r - 1.5)] = 3; return ink(a)
def empty(f):
    """A dry puff from the muzzle, STEEL, 16x16: it swells, rises, and leaves in fewer, smaller puffs."""
    a = np.zeros((16, 16), np.uint8); y, x = np.mgrid[0:16, 0:16] + .5
    for cx, cy, r in [[(4, 11, 2.4)], [(5, 10, 3.6), (9, 11, 2.4)], [(6, 8, 3.8), (11, 10, 2.8), (4, 11, 2)], [(6, 5, 2.8), (12, 8, 2)], [(7, 3, 1.7), (13, 5, 1.1)]][f]:
        m = (x - cx) ** 2 + (y - cy) ** 2 < r * r; a[m] = 2; a[(x - cx + .8) ** 2 + (y - cy + .9) ** 2 < (r * .55) ** 2] = 3
    return a
# ---- the boss's line: three pixels along the very top, background, in the bar's palette 7 ----
def line_tile(n, tick):
    """n of 8 pixels left. With a tick: a change of phase falls on this tile's left edge."""
    a = np.ones((8, 8), np.uint8); a[0, :n] = 3; a[1, :n] = 2; a[0, n:] = 0; a[1, n:] = 0
    if tick: a[0:3, 0] = 1; a[0:2, 1] = 3; a[2, 1] = 2 if n else 0
    return a
for n in range(9): HUD['line_%d' % n] = line_tile(n, 0)
for n in range(9): HUD['tick_%d' % n] = line_tile(n, 1)
HUD['points'] = I('11131111 11131111 11333111 33333331 13333311 11333111 13313311 13111311')
def boss_line(hp, ticks=(10,)):
    """160x3. hp 0 to 1."""
    n = round(hp * 160) if hp <= 0 else max(1, round(hp * 160)); return np.hstack([line_tile(max(0, min(8, n - i * 8)), i in ticks) for i in range(20)])[:3]
# ---- under the map: everything the bar used to say ----
def strip(s, y=15, points=0, flare_name='', **k):
    s.tiles(0, y, HUD['points'], 7); s.text(1, y, str(points), 7, True); s.text(20 - len(flare_name), y, flare_name, 7, True) if flare_name else None; status(s, y + 1, **k)
