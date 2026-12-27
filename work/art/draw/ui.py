"""Wick's status bar, cards, menus and pickups. Every tile holds one palette, whose colours run: 0 dark shade, 1 black, 2 body, 3 light.
1 is black everywhere so that text and the bar cover sprites (colour 0 never does), and so that ink means the same in a sprite and in a panel."""
import re, sys
from ui_icons import *
from kit import Image, to8, BAYER
from bugs import Bug
import arms
P1 = 'font_source.txt'        # a copy of the project's art.blood: the game's own 5x7 letters
K = (0, 1, 2)
BAR = [(9, 11, 14), K, (31, 18, 4), (30, 28, 23)]                                  # the engine's palette 7, unchanged
PALS = [[(3, 5, 9), K, (6, 10, 15), (12, 19, 22)], [(6, 8, 13), K, (14, 18, 23), (30, 28, 23)], [(13, 6, 2), K, (31, 18, 4), (31, 28, 14)], [(5, 5, 6), K, (10, 10, 12), (17, 17, 19)],
        [(12, 7, 2), K, (25, 18, 6), (31, 29, 20)], [(3, 9, 5), K, (12, 22, 9), (27, 31, 16)], [(8, 4, 13), K, (20, 12, 28), (29, 25, 31)], [(3, 6, 14), K, (10, 20, 30), (28, 31, 31)]]
# ---- letters ----
_f = ''.join(re.search(r'FONT: str = """(.*?)"""', open(P1).read(), re.S).group(1).split()); _f = [int(_f[i:i + 2], 16) for i in range(0, len(_f), 2)]
LETTERS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'; MARKS = ",.'!?+-:/%()x<>"
GLYPH = {c: np.array([[_f[i * 7 + r] >> 4 - b & 1 for b in range(5)] for r in range(7)], np.uint8) for i, c in enumerate(LETTERS)}
GLYPH.update({k: rows(v) for k, v in {
    ',': '..... ..... ..... ..... ..33. ..33. .33..', '.': '..... ..... ..... ..... ..... .33.. .33..', "'": '..33. ..33. .33.. ..... ..... ..... .....', '!': '..33. ..33. ..33. ..33. ..... ..33. ..33.',
    '?': '.333. 3...3 ....3 ..33. ..3.. ..... ..3..', '+': '..... ..3.. ..3.. 33333 ..3.. ..3.. .....', '-': '..... ..... ..... .333. ..... ..... .....', ':': '..... .33.. .33.. ..... .33.. .33.. .....',
    '/': '....3 ....3 ...3. ..3.. .3... 3.... 3....', '%': '33..3 33..3 ...3. ..3.. .3... 3..33 3..33', '(': '...3. ..3.. ..3.. ..3.. ..3.. ..3.. ...3.', ')': '.3... ..3.. ..3.. ..3.. ..3.. ..3.. .3...',
    'x': '..... ..... 3...3 .3.3. ..3.. .3.3. 3...3', '<': '...3. ..33. .333. 3333. .333. ..33. ...3.', '>': '.3... .33.. .333. .3333 .333. .33.. .3...'}.items()})
CHARS = LETTERS + MARKS
def small(c): t = np.ones((8, 8), np.uint8); t[:7, 1:6][GLYPH[c] > 0] = 3; return t
def tall(c):
    """The same letter made two tiles high: heavy uprights, light above and body colour below."""
    g = GLYPH[c] > 0; g = np.repeat(np.repeat(g, [2, 2, 2, 2, 2, 2, 2], 0), [2, 1, 1, 1, 2], 1); t = np.ones((16, 8), np.uint8); t[1:15, :7][g] = 3; t[9:15, :7][g[8:]] = 2; return t
# ---- the canvas ----
class Page:
    def __init__(s, h=18, w=20): s.w, s.h = w, h; s.a = np.ones((h * 8, w * 8), np.uint8); s.p = np.full((h, w), 1); s.spr = []; s.live = np.zeros((h, w), bool); s.pals = PALS
    def tiles(s, x, y, a, pal, live=False):
        h, w = a.shape[0] // 8, a.shape[1] // 8; s.a[y * 8:y * 8 + h * 8, x * 8:x * 8 + w * 8] = a; s.p[y:y + h, x:x + w] = pal; s.live[y:y + h, x:x + w] = live
    def text(s, x, y, t, pal=STEEL, live=False):
        for i, c in enumerate(t):
            if c != ' ': s.tiles(x + i, y, small(c), pal, live)
            else: s.tiles(x + i, y, np.ones((8, 8), np.uint8), pal, live)
    def big(s, x, y, t, pal=GOLD, live=False):
        for i, c in enumerate(t): s.tiles(x + i, y, tall(c) if c != ' ' else np.ones((16, 8), np.uint8), pal, live)
    def black(s, x, y, w, h, pal=STEEL): s.tiles(x, y, np.ones((h * 8, w * 8), np.uint8), pal)
    def image(s, scale=1, pals=None, sprites=True):
        pals = pals or s.pals
        im = np.zeros((s.h * 8, s.w * 8, 3), np.uint8)
        for y in range(s.h * 8):
            for x in range(s.w * 8): im[y, x] = to8(pals[s.p[y // 8, x // 8]][s.a[y, x]])
        if sprites:
            for x, y, a, pal in s.spr:
                for j, i in np.argwhere(a > 0):
                    if 0 <= y + j < s.h * 8 and 0 <= x + i < s.w * 8: im[y + j, x + i] = to8(pal[a[j, i] - 1])
        im = Image.fromarray(im); return im.resize((im.width * scale, im.height * scale), 0) if scale > 1 else im
def bay(h, w): return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
def slope(h, w, top=.85, end=.05):
    """Dithered from the shade at the upper left to black at the lower right."""
    y, x = np.mgrid[0:h, 0:w]; v = top + (end - top) * (x / max(1, w - 1) + y / max(1, h - 1)) / 2; return np.where(v > bay(h, w), 0, 1).astype(np.uint8)
SLOPE = slope(16, 16)
def plinth_icon(name):
    a, p = ICONS[name]
    # Loose gifts use these tiles as sprites. The slab's dots would show through as fire.
    if name.startswith('oil_') or name in ('bottle', 'anvil', 'wings', 'shard', 'health'):
        return a, p
    return np.where(a > 0, a, SLOPE), p
def backdrop(s, y0=0, y1=18, deep=1.0):
    """Layer one: black at the top falling to deep blue, in BACK."""
    h = (y1 - y0) * 8; y = np.mgrid[0:h, 0:s.w * 8][0]; v = (y / h) ** 1.2 * 1.9 * deep; b = bay(h, s.w * 8); a = np.where(v > 1, np.where(v - 1 > b, 2, 0), np.where(v > b, 0, 1)); s.tiles(0, y0, a.astype(np.uint8), BACK)
def shadow(s, x, y, w, h, n=4):
    """A checkered shadow, n pixels, falling right and down over whatever is there. Pixels."""
    for j in range(y, y + h):
        for i in range(x, x + w):
            if 0 <= i < s.w * 8 and 0 <= j < s.h * 8 and (i + j) % 2: s.a[j, i] = 1
def plinth(s, x, y, w, h, pal, rim=3, soft=2):
    """Layer two, in tiles: a dithered slab with a bright rim on top and left, and its shadow."""
    a = slope(h * 8, w * 8); a[0, :] = rim; a[:, 0] = rim; a[-1, :] = 1; a[:, -1] = 1; a[1, 1:-1] = soft if soft != 1 else a[1, 1:-1]; a[1:-1, 1] = soft
    shadow(s, x * 8 + 4, (y + h) * 8, w * 8, 4); shadow(s, (x + w) * 8, y * 8 + 4, 4, h * 8 - 4); s.tiles(x, y, a, pal)
def panel(s, x, y, w, h, pal=BACK):
    """Black, for words to sit on, with a thin edge."""
    a = np.ones((h * 8, w * 8), np.uint8); a[0, :] = 2; a[:, 0] = 2; a[-1, :] = 0; a[:, -1] = 0; s.tiles(x, y, a, pal)
def grid(s, x, y, cols, rws, pal_of):
    """Slots of 16x16 with 8 between, each with a rim above and left and a shadow right and down. (x, y) is the first icon; the grid needs one tile of black all round."""
    s.black(x - 1, y - 1, cols * 3 + 1, rws * 3 + 1, STEEL)
    for r in range(rws):
        for c in range(cols):
            p = pal_of(r * cols + c); X, Y = (x + c * 3) * 8, (y + r * 3) * 8
            s.a[Y - 1, X - 1:X + 16] = 2; s.a[Y - 1:Y + 16, X - 1] = 2
            for j in range(Y + 2, Y + 19):
                for i in range(X + 2, X + 19):
                    if (i >= X + 16 or j >= Y + 16) and (i + j) % 2: s.a[j, i] = 0
            s.p[y + r * 3 - 1, x + c * 3 - 1:x + c * 3 + 2] = p; s.p[y + r * 3:y + r * 3 + 2, x + c * 3 - 1] = p
def scale2x(a):
    a = np.pad(a, 1); n, w, e, d, c = a[:-2, 1:-1], a[1:-1, :-2], a[1:-1, 2:], a[2:, 1:-1], a[1:-1, 1:-1]; o = np.zeros((32, 32), np.uint8); k = (n != d) & (w != e)
    o[::2, ::2] = np.where(k & (w == n), w, c); o[::2, 1::2] = np.where(k & (n == e), e, c); o[1::2, ::2] = np.where(k & (w == d), w, c); o[1::2, 1::2] = np.where(k & (d == e), e, c); return o
WAX_BOMB = rows("""
    .........................131.... ........................1331.... .......................133321... ...............11111..1333321...
    ..............1222221133333221.. .............13322222123333221.. ............13321111222233221... ..........11132111..11112221....
    .........1333333321.....111..... .......11132222222111........... ......1333333333322221.......... .....133333333333322221.........
    ....13333333333333322221........ ...1333322333333333322221....... ..133332222333333333222221...... ..133222222233223333222221......
    .13322222222332223322222221..... .13322222222332223322222221..... .13222222222222222222222221..... .13222222222222222222222221.....
    .13222222222222222222222221..... .12222222222222222222222221..... .12222222222222222222222221..... ..122222222222222222222221......
    ..122222222222222222222221...... ...1222222222222222222221....... ....12222222222222222221........ .....122222222222222221.........
    ......1122222222222211.......... ........112222222211............ ..........11111111.............. ................................""")
def big_icon(name, on=None):
    """32x32 for a plinth 48x48 at that same place: the slope behind it is cut from the plinth's."""
    a, p = ICONS[name]
    if name in OIL_SHELF: return OIL_SHELF[name], p
    b = WAX_BOMB if name == "arm_12" else scale2x(a)
    return np.where(b > 0, b, slope(48, 48)[8:40, 8:40]), p
def bracket():
    """The corner of the yellow selection frame, one sprite; flips give the other three."""
    a = np.zeros((16, 8), np.uint8); a[0:3, :] = 1; a[0:8, 0:3] = 1; a[1, 1:7] = 3; a[1:7, 1] = 3; return a
CURSOR = [(13, 6, 2), (31, 18, 4), (31, 28, 14)]
def select(s, x, y, w, h):
    """Brackets just outside a box in pixels."""
    b = bracket(); s.spr += [(x - 3, y - 3, b, CURSOR), (x + w - 5, y - 3, b[:, ::-1], CURSOR), (x - 3, y + h - 13, b[::-1], CURSOR), (x + w - 5, y + h - 13, b[::-1, ::-1], CURSOR)]
def icon(s, x, y, name, pal=None): a, p = plinth_icon(name); s.tiles(x, y, a, p if pal is None else pal, True)
def uniq(s, live=False):
    """Tiles this page needs of its own: what isn't letters, and what isn't put there while playing."""
    base = {small(c).tobytes() for c in CHARS} | {np.ones((8, 8), np.uint8).tobytes()}; seen = set(); n = 0
    for y in range(s.h):
        for x in range(s.w):
            if s.live[y, x] and not live: continue
            t = s.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            if t.tobytes() in base or any(v.tobytes() in seen for v in (t, t[:, ::-1], t[::-1], t[::-1, ::-1])): continue
            seen.add(t.tobytes()); n += 1
    return n
