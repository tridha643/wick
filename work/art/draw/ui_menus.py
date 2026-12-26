"""New art for the menu pages: the map drawn as a house in section, the shifted drawers and the slab of the weapons page, small signs.
Designs and notes: ../menus. Colours: 0 the palette's shade, 1 black, 2 body, 3 light."""
from ui_hud import *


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
    'shrine': art('....33.... ...3333... ..333333.. .333..333. 333....333 ....33.... ...3333... ..333333.. .333..333. 333....333'),
    'lamp': art('...33... ..3..3.. .333333. 33333333 33111133 33133133 33133133 33111133 33333333 .333333.'),
    'boss': art('3........3 33.3333.33 .33333333. .33333333. .31133113. .31133113. .33333333. ..333333.. ..3.33.3..'),
    'rest': art('...3.... ..33.... ...3.... ........ ..333... ..333... ..333... ..333... 3333333. .33333..'),
    'chase': art('..33333.. .3333333. 333...333 33..3..33 33.33..33 33.333333 33..3333. .33...... ..333333.'),
}
INSIDE['fork'] = INSIDE['room']
ROOM_OF = ['room', 'ambush', 'fork', 'chest', 'trial', 'lamp', 'entrance', 'shrine', 'boss', 'rest', 'shop', 'chase']


# A room he has been in keeps its picture only if he might come back for it.
KEPT = ('shop', 'rest')
CLOSET = {'chest': rows('...3333333333... ...3333333333... ...1111331111... ...3333113333... ...3333333333...'),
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

# label -> what is in it, for ui_pack
MENU_ART = {
    'rooms': [room(k) for k in ROOM_OF],
    'closets': [closet(k, below) for k in ('chest', 'trial', None) for below in (True, False)],
    'pipes': [STRAIGHT, FORKED, BEND],
    'signs_small': [SPARK, CROWN, PURSE],
    'rack': [lowered(plinth_icon('arm_%d' % i)[0]) for i in range(0, 16, 2)] + [lowered(SLOPE)],
    'board': [board()],
}
MENU_SPRITES = {'candle': [candle(0), candle(1)], 'lit': [LIT]}
MENU_BLOCKS = {'ui_' + k for k in (*MENU_ART, *MENU_SPRITES)}
