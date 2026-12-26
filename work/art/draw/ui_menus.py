"""New art for the menu pages: the map drawn as a house in section, the shifted drawers and the slab of the weapons page, small signs.
Designs and notes: ../menus. Colours: 0 the palette's shade, 1 black, 2 body, 3 light."""
from ui_hud import *
from combos import move
from ui_screens import steps


# ---- the map: a house seen in section ----

def art(t, wide=16):
    """A 16-wide icon from rows of up to 16, blank rows added above and below."""
    r = [q.ljust(wide, '.')[:wide] for q in t.split()]
    left = (wide - max(len(q.rstrip('.')) for q in r)) // 2
    a = np.zeros((16, 16), np.uint8)
    top = (16 - len(r)) // 2
    for j, q in enumerate(r):
        q = q.rstrip('.')
        for i, c in enumerate(q):
            if c != '.':
                a[top + j, left + i] = int(c)
    return a


INSIDE = {
    'room': np.zeros((16, 16), np.uint8),
    'entrance': art('..3333.. .333333. 33311333 33111133 33111133 33111133 33111133 33111133'),
    'ambush': art('333 333 333 333 .3. .3. ... 333 333'),
    'shop': art('....33.... 3333333333 .3..33..3. .3..33..3. 333.33.333 333.33.333 ....33.... ...3333... ..333333..'),
    'chest': art('.33333333. 3333333333 3333333333 1111331111 3333113333 3333333333 3333333333 3333333333'),
    'trial': art('.33333. 3333333 33...33 ....333 ...333. ...33.. ....... ...33.. ...33..'),
    'shrine': art('....33.... ...3333... ..332233.. .332..233. 332....233 32..33..23 32..33..23 32.3333.23 32.2332.23 3333333333'),
    'lamp': art('...33... ..3333.. .33..33. 33333333 .3....3. .3.3..3. .3333.3. .333333. .3....3. 33333333'),
    'boss': art('3........3 33.3333.33 .33333333. .33333333. .31133113. .31133113. .33333333. ..333333.. ..3.33.3..'),
    'rest': art('...3.... ..33.... ..332... ...2.... ..333... ..332... ..332.33 ..332..3 33333333 .33333..'),
    'chase': art('..33333.. .3333333. 333...333 33..3..33 33.33..33 33.333333 33..3333. .33...... ..333333.'),
}
INSIDE['fork'] = INSIDE['room']
ROOM_OF = ['room', 'ambush', 'fork', 'chest', 'trial', 'lamp', 'entrance', 'shrine', 'boss', 'rest', 'shop', 'chase']


# A room he has been in keeps its picture only if he might come back for it.
KEPT = ('shop', 'rest')
CLOSET = {'chest': rows('....33333333.... ...3333333333... ...1111331111... ...3333223333... ...2333333332...'),
          'trial': rows('......3333...... .....33..33..... .......333...... ................ .......33.......')}


def room(kind):
    """16x16: a wall all round, the floor in shade."""
    a = INSIDE[kind].copy()
    a[0], a[-1], a[:, 0], a[:, -1] = 2, 2, 2, 2
    a[[0, 0, 15, 15], [0, 15, 0, 15]] = 1
    return a


def closet(kind, below):
    """16x8: a side room, one tile high, hung above or below the room it opens from, with a bright door on that side."""
    a = np.zeros((8, 16), np.uint8)
    if kind:
        a[2 if below else 1:][:5] = CLOSET[kind]
    a[0], a[-1], a[:, 0], a[:, -1] = 2, 2, 2, 2
    a[[0, 0, 7, 7], [0, 15, 0, 15]] = 1
    a[0 if below else 7, 6:10] = 3
    return a


# Corridor tiles, 8 wide. The way in from the left, and everything below the middle, are these turned over.
PIPE = {
    'across': I('11111111 11111111 11111111 11111111 11111111 22222222 00000000 00000000'),
    'corner': I('11111111 11111111 11111111 11111111 11111111 11222222 12200000 12000000'),
    'turn': I('12000000 12000000 12000222 12000211 12000211 12000211 12000211 12000211'),
    'shaft': I('12000211 12000211 12000211 12000211 12000211 12000211 12000211 12000211'),
    'meet': I('12000211 12000211 12000211 12000211 12000211 22000211 00000211 00000211'),
}


def column(names):
    """Corridor pieces one above the other. A trailing v turns one upside down."""
    return np.vstack([PIPE[n[:-1]][::-1] if n.endswith('v') else PIPE[n] for n in names.split()])


STRAIGHT = column('across acrossv')
FORKED = column('corner turn meet meetv turnv cornerv')
BEND = column('corner turn shaft shaft shaft turnv cornerv')


def candle(f):
    """You are here: himself, an inch high. Two frames; only the flame moves."""
    flame_ = ['...2.... ..22.... ..232... .22332.. .23332.. ..232...', '....2... ...22... ..232... ..2332.. .23332.. ..232...'][f]
    a = rows(flame_ + ' .333333. .313313. .313313. .333333. .333333. .333333.')
    return np.vstack([np.zeros((16 - len(a), 8), np.uint8), a])


# ---- small signs for the numbers ----

SPARK = I('11131111 11131111 11222111 33232331 11222111 11131111 11131111 11111111')
PURSE = I('11131311 11113111 11333311 13322331 13333331 13333331 11333311 11111111')
CROWN = I('11111111 13113113 13313133 13333333 13333333 12222222 11111111 11111111')


# ---- the weapons ----

def lowered(a):
    """The same picture half a tile lower, padded with black: every second row of the rack sits there."""
    return np.pad(a, 4, constant_values=1)[:, 4:-4]


def board():
    """The slab behind the big picture, 6x8 tiles, 4 lines down, 56 high. Its middle is exactly the shade the pictures of `ui_big` carry."""
    y, x = np.mgrid[-4:52, 0:48]
    v = .85 - .4 * (x / 47 + np.clip(y, 0, 47) / 47)
    a = np.where(v > BAYER[y % 4, x % 4], 0, 1).astype(np.uint8)
    a[0], a[-1], a[:, 0], a[:, -1] = 2, 2, 2, 2
    a[[0, 0, -1, -1], [0, -1, 0, -1]] = 1
    return lowered(a)


LIT = np.zeros((16, 8), np.uint8)       # a small flame: this one is in his hand
LIT[1:7, 1:6] = rows('..2.. .22.. .232. 23332 23332 .222.')
LIT = ink(LIT)

# ---- buttons ----

# Tiny letters, 3x5, only for the engraving on keys.
TINY3 = dict(zip('ABCELRST', ('.3. 3.3 333 3.3 3.3|33. 3.3 33. 3.3 33.|.33 3.. 3.. 3.. .33|333 3.. 33. 3.. 333|3.. 3.. 3.. 3.. 333|33. 3.3 33. 3.3 3.3|.33 3.. .3. ..3 33.|333 .3. .3. .3. .3.').split('|')))
ARROW = '..3.. .333. 33333 ..3.. ..3..'


def blank_key(w):
    """A raised key, w pixels wide, nothing on it yet."""
    k = np.full((8, w), 2, np.uint8)
    k[0] = 3
    k[7] = 0
    k[[0, 0, 7, 7], [0, w - 1, 0, w - 1]] = 1
    return k


def key(a):
    """One tile: a key with its sign cut into it. Orange for A, blue for B, steel for the pad: the palette says which."""
    k = blank_key(8)
    h, w = a.shape
    y, x = 1 + (6 - h) // 2, (8 - w + 1) // 2
    k[y:y + h, x:x + w][a > 0] = 1
    return k


def bar_key(word):
    """START and SELECT, three tiles each."""
    g = np.hstack([np.pad(rows(TINY3[c]), ((0, 0), (0, 1))) for c in word])[:, :-1]
    w = -(-(g.shape[1] + 1) // 8) * 8
    k = blank_key(w)
    x = (w - g.shape[1]) // 2
    k[1:6, x:x + g.shape[1]][g > 0] = 1
    return k


UP_ARROW = rows(ARROW)
KEY = {
    'A': key(rows(TINY3['A'])), 'B': key(rows(TINY3['B'])),
    'up': key(UP_ARROW), 'down': key(UP_ARROW[::-1]), 'side': key(np.rot90(UP_ARROW, -1)),
    # after a key: keep it pressed
    'hold': I('11111111 11111111 11111111 22222231 22222231 11111111 11111111 11111111'),
    # before a key: against a wall, on a thin shelf
    'wall': I('11112220 11112220 11110000 11112202 11112202 11110000 11112220 11112220'),
    'shelf': I('11111111 11111111 11111111 33333333 22222222 01010101 11111111 11111111'),
}
KEY_PAL = dict(A=FIRE, B=BLUE)
BAR_KEYS = {w: bar_key(w) for w in ('START', 'SELECT')}


# ---- comparing: a bar of eight, as wide as the slab above it ----

def power_bar(n):
    """6 tiles. n of eight steps, 5 wide and 1 apart; the rest are dots."""
    a = np.ones((8, 48), np.uint8)
    for i in range(8):
        if i < n:
            a[1:7, i * 6:i * 6 + 5] = 3
            a[6, i * 6:i * 6 + 5] = 2
        else:
            a[3:5, i * 6 + 2:i * 6 + 4] = 0
    return a


# ---- the shop and the cabinet: furniture ----

def plank():
    """The edge of a shelf, one tile that repeats."""
    a = np.ones((8, 8), np.uint8)
    a[0] = 3
    a[1:3] = 2
    a[3] = 0
    a[4, ::2] = 0
    a[5, 1::4] = 0
    return a


def cupboard():
    """The cabinet's frame, 18x9 tiles: brass posts and three boards with four bays on each shelf."""
    a = np.ones((72, 144), np.uint8)
    y, x = np.mgrid[0:72, 0:144]
    under = ((y - 4) % 34 < 5) & (y > 3) & (y < 68)       # the shadow each board throws
    a[under & (np.minimum(x, 143 - x) > 5) & ((x + y) % 2 == 0)] = 0
    for top in (0, 34, 68):
        a[top] = 3
        a[top + 1:top + 3] = 2
        a[top + 3] = 0
    for left in (0, 140):
        a[4:68, left] = 3
        a[4:68, left + 1:left + 3] = 2
        a[4:68, left + 3] = 0
    a[[0, 0, 71, 71], [0, 143, 0, 143]] = 1
    return a


def low_steps(m, n):
    """The steps of an upgrade, two lines lower than `ui_steps`, clear of the brackets. One not bought is a full dark square: hollow ones read as zeros."""
    a = np.roll(steps(m, n), 2, 0)
    a[5:7][:, a[4] == 0] = 0
    return a


def small_board():
    """6x6 tiles, 48 high, for two weapons side by side. Its middle carries the shade of `ui_big` too."""
    a = slope(48, 48)
    a[0], a[-1], a[:, 0], a[:, -1] = 2, 2, 2, 2
    a[[0, 0, -1, -1], [0, -1, 0, -1]] = 1
    return a


def mapped(a):
    """A picture as its different tiles, and one byte a cell that says which."""
    seen, cells = [], []
    for y in range(0, a.shape[0], 8):
        for x in range(0, a.shape[1], 8):
            t = a[y:y + 8, x:x + 8].tobytes()
            if t not in seen:
                seen.append(t)
            cells.append(seen.index(t))
    return [np.frombuffer(t, np.uint8).reshape(8, 8) for t in seen], bytes(cells)


def solid(a):
    """The same on plain black: its shade taken out."""
    return np.where(a == 0, 1, a).astype(np.uint8)


def between(a):
    """Moved half a tile right, to centre an odd number of tiles on the screen."""
    return np.pad(a, ((0, 0), (4, 4)), constant_values=1)


def word_strip(t):
    return np.hstack([small(c) for c in t])


# From what lies there to what he holds, 4 tiles.
SWAP = rows('........................ ....22.................. ..2233.................. .22333333333333333333332 .22333333333333333333332 ..2233.................. ....22.................. ........................')
SWAP = between(solid(SWAP))

CUPBOARD, CUPBOARD_MAP = mapped(cupboard())

# label -> what is in it, for ui_pack
MENU_ART = {
    'rooms': [room(k) for k in ROOM_OF],
    'closets': [closet(k, below) for k in ('chest', 'trial', None) for below in (True, False)],
    'pipes': [STRAIGHT, FORKED, BEND],
    'signs_small': [SPARK, CROWN, PURSE],
    'rack': [lowered(plinth_icon('arm_%d' % i)[0]) for i in range(0, 16, 2)] + [lowered(SLOPE)],
    'board': [board()],
    'moves_low': [lowered(np.where(move(k) > 0, move(k), SLOPE).astype(np.uint8)) for k in range(12)],
    'small_board': [small_board()],
    'tempers_low': [lowered(solid(PLATE[y])) for _, _, y, _ in TEMPERS],
    'steps_low': [low_steps(m, n) for m in (1, 3, 4) for n in range(5)],
    'power': [power_bar(n) for n in range(9)],
    'plank': [plank()],
    'cupboard': CUPBOARD,
    'compare_words': [SWAP, between(KEY['up']), between(word_strip('LEVEL')), between(word_strip('POWER')), between(BAR_KEYS['SELECT'])],
    'keys': [*KEY.values(), *BAR_KEYS.values()],
}
MENU_SPRITES = {'candle': [candle(0), candle(1)], 'lit': [LIT]}
MENU_MAPS = {'cupboard_map': CUPBOARD_MAP}
MENU_BLOCKS = {'ui_' + k for k in (*MENU_ART, *MENU_SPRITES, *MENU_MAPS)}
