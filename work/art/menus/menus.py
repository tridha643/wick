"""Wick's menu pages as designs, 160x144, drawn from the game's own tiles, letters and palettes.
`python menus.py` draws every page, checks it against the Game Boy Color and the alignment rules, and prints what is new.
Colours in a tile: 0 the palette's dark shade, 1 black, 2 body, 3 light."""
import os
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'draw'))
os.chdir(HERE.parent / 'draw')          # the drawing tools read their font from beside them
from ui_pack import *                   # noqa: E402,F403
from ui_screens import *                # noqa: E402,F403
from ui_menus import *                  # noqa: E402,F403
import emblems as EM                    # noqa: E402
from PIL import ImageDraw               # noqa: E402

LABEL, VALUE = BACK, STEEL              # dim and bright: no new palette
EMPTY = np.ones((8, 8), np.uint8)


# ---- shared by every page ----

def page(title=None, tab_at=None, area=None):
    """The heading, the brass edge, the five beads and the arrows. The rest is black."""
    s = Page()
    edge = np.ones((8, 160), np.uint8)
    edge[0] = 2
    edge[2, ::2] = 0
    edge[3, 1::2] = 0
    s.tiles(0, 2, edge, GOLD)
    if title:
        s.big((20 - len(title)) // 2, 0, title, GOLD)
    if area:
        art, _ = EM.E[area]
        w = art.shape[1] // 8
        s.tiles((20 - w) // 2, 0, np.where(art == 0, 1, art), GOLD, True)
        s.a[:2] = 1
    if tab_at is not None:
        tabs(s, tab_at)         # the beads, and an arrow each side
    return s


def right(s, x, y, t, pal=VALUE):
    """Text that ends in column x."""
    s.text(x + 1 - len(t), y, t, pal, True)


def middle(s, y, t, pal=VALUE):
    """Centred. An odd word sits half a cell off, so it needs tiles of its own."""
    w = len(t)
    if w % 2 == 0:
        s.text((20 - w) // 2, y, t, pal, True)
    else:
        s.tiles((19 - w) // 2, y, between(word_strip(t)), pal, True)


# ---- the map: a house seen in section ----

FIRST, SECOND = 5, 10                   # the first row of tiles of the way through, on each floor


def spot_of(col):
    """Six rooms along the upper floor, then back from right to left below, so the way through never breaks."""
    return (1 + col * 3, FIRST) if col < 6 else (1 + (11 - col) * 3, SECOND)


def map_new(area, nodes, here, **now):
    """nodes: (column, row, kind, been). Row 1 is the way through; 0 and 2 are the fork's rooms and the side rooms.
    On the lower floor a side room sits above its host, so the map ends on row 11. Only under the fork's lower room, where it
    would look like a way through, it hangs below."""
    s = page(None, 0, area)
    been = {}
    for c, _, _, b in nodes:
        been[c] = been.get(c) or b
    branch = [c for c, r, k, _ in nodes if k == 'fork']
    for c in range(max(been)):
        lit = GOLD if been[c] and been[c + 1] else BACK
        x, y = spot_of(c)
        gap_x = x + 2 if c < 6 else x - 1
        if c in branch:
            s.tiles(gap_x, y - 2, FORKED, lit, True)
        elif c - 1 in branch:
            s.tiles(gap_x, y - 2, FORKED[:, ::-1], lit, True)
        elif c == 5:
            s.tiles(gap_x, y, BEND[:, ::-1], lit, True)
        else:
            s.tiles(gap_x, y, STRAIGHT, lit, True)
    def under_fork(c):
        return any(11 - c == q + 1 for q in branch)

    for c, r, k, b in nodes:
        x, y = spot_of(c)
        at_here = (c, r) == here
        pal = FIRE if at_here else GOLD if b else BACK
        if k in CLOSET:
            below = r == 2 if c < 6 else under_fork(c)
            s.tiles(x, y + 2 if below else y - 1, closet(None if b else k, below), pal, True)
            continue
        y += (r - 1) * 2
        s.tiles(x, y, room('room' if at_here or b and k not in KEPT else k), pal, True)
        if at_here:
            s.spr.append((x * 8 + 4, y * 8 - 2, candle(0), CURSOR))
    readout(s, **now)
    return s


def readout(s, health, glow, wax, points=0, chain=0, flare_now=None, bank=None, night=None):
    """What he has, in three columns: left edge, middle, right edge. A picture says what each number is."""
    s.tiles(1, 14, HUD['flame'], FIRE)
    s.text(2, 14, '%d/%d' % health, VALUE, True)
    s.tiles(1, 16, SPARK, FIRE)
    s.text(2, 16, str(glow), VALUE, True)
    if chain:
        s.text(8, 14, 'x%d' % chain, VALUE, True)
    s.tiles(12, 14, HUD['wax'], GOLD)
    s.tiles(12, 16, PURSE if bank is not None else CROWN, GOLD)
    right(s, 18, 14, '%04d' % wax)
    right(s, 18, 16, '%06d' % points if bank is None else '%04d' % bank)
    if flare_now:
        n, left = flare_now
        s.spr += [(54 + i * 8, 122, flare(n, 0)[:, i * 8:i * 8 + 8], FLARE_PALS[n]) for i in range(2)]
        s.text(9, 16, '%d' % left, VALUE, True)
    if night:
        s.text(1, 12, 'COLDER NIGHT %d' % night, VALUE, True)
        s.tiles(18, 12, KEY['A'], FIRE)


# ---- the weapons ----

def weapons_new(found, held, at, level=0, temps=()):
    """All sixteen, and the one you're on. Down walks down a column: two of blades, two of embers. The rows step by 20 pixels,
    and the slab is exactly three of them high, the tempers the fourth."""
    s = page('WEAPONS', 1)
    for i in range(16):
        x, top = 1 + i // 4 * 3, 28 + i % 4 * 20
        a = plinth_icon('arm_%d' % i)[0] if i in found else SLOPE
        s.tiles(x, top // 8, lowered(a) if top % 8 else a, (STEEL if i < 8 else FIRE) if i in found else GREY, True)
        if i in held:
            s.spr.append((x * 8 + 9, top + 8, LIT, CURSOR))
        if i == at:
            select(s, x * 8, top, 16, 16)
    pal = ICONS['arm_%d' % at][1]
    s.tiles(13, 3, board(), pal, True)
    s.tiles(14, 5, big_icon('arm_%d' % at)[0], pal, True)
    for i, t in enumerate(temps):
        q = ICONS['temper_%d' % t]
        s.tiles(13 + i * 4, 11, solid(q[0]), q[1], True)
    s.text(1, 14, (BLADES + EMBERS)[at].upper(), GOLD, True)
    if at in held:
        right(s, 18, 14, 'I' * level)
    s.text(1, 16, arms.SAYS[at], VALUE, True)
    return s


# ---- the controls ----

# Feet on the left, hands on the right. `hold` after a key: keep it pressed. `wall` and `shelf`: where it works.
MOVES = [('JUMP', 'jump', 'SLASH', 'A'), ('HIGHER', 'jump jump', 'SHOOT', 'shoot'), ('BOUNCE', 'down A', 'HEAL', 'down A hold'), ('ROLL', 'down B', 'TAKE', 'take'),
         ('DASH', 'side side', 'LOOK', 'START'), ('SLIDE', 'wall side hold', 'DROP', 'shelf down B'), ('KICK', 'wall jump', 'HOLD', 'hold')]
SCHEMES = [dict(jump='B', shoot='A hold', take='up'), dict(jump='up', shoot='B', take='SELECT')]


def keys(s, right_edge, names):
    """Keys that end in one column."""
    tiles_ = []
    for n in names.split():
        if n in BAR_KEYS:
            tiles_ += [(BAR_KEYS[n][:, i * 8:i * 8 + 8], STEEL) for i in range(BAR_KEYS[n].shape[1] // 8)]
        else:
            tiles_.append((KEY[n], KEY_PAL.get(n, GOLD if n == 'shelf' else GREY if n == 'wall' else STEEL)))
    for i, (a, pal) in enumerate(tiles_):
        s.tiles(right_edge + 1 - len(tiles_) + i, s.at_row, a, pal, True)


def controls_new(scheme):
    s = page('CONTROLS', 4)
    s.tiles(15, 1, KEY['A'], FIRE)
    right(s, 18, 1, '%d/2' % (scheme + 1))
    for i, (left_word, left_keys, right_word, right_keys) in enumerate(MOVES):
        s.at_row = 3 + i * 2
        for x, edge, move_, names in ((1, 9, left_word, left_keys), (11, 18, right_word, right_keys)):
            s.text(x, s.at_row, move_, LABEL if move_ == 'HOLD' else VALUE)
            keys(s, edge, ' '.join(SCHEMES[scheme].get(n, n) for n in names.split()))
    return s


# ---- the combos ----

def combos_new(done, leaf, fresh=()):
    """Three to a leaf, five rows each: the name with what it pays, its moves right under it, then clear air. Eight leaves."""
    s = page('COMBOS', 3)
    s.tiles(15, 1, KEY['down'], STEEL)
    right(s, 18, 1, '%d/8' % (leaf + 1))
    for r, (name_, pays, moves) in enumerate(CB.BOOK[leaf * 3:leaf * 3 + 3]):
        y, known = 3 + r * 5, leaf * 3 + r in done
        s.text(1, y, name_ if known else '???', FIRE if leaf * 3 + r in fresh else VALUE if known else GREY, True)
        if pays:
            right(s, 18, y, '+%d' % pays, GOLD if known else GREY)
        for i, m in enumerate(moves.split()):
            shown_ = known or i == 0
            s.tiles(1 + i * 3, y + 1, lowered(CB.move_slot(CB.M[m]) if shown_ else SLOPE), CB.MOVE_PAL[CB.M[m]] if known else GREY, True)
    return s


# ---- comparing ----

def compare_new(held, floor, take='up'):
    """What he holds on the left, what lies there on the right, both blades or both embers, each (weapon, level, tempers, power). Labels between, values on the edges."""
    s = Page()
    for side, (n, level, temps, power) in enumerate((held, floor)):
        x, pal = 1 + side * 12, STEEL if n < 8 else FIRE

        def edge(y, word_, colour):
            s.text(19 - len(word_) if side else 1, y, word_, colour, True)

        s.tiles(x, 1, small_board(), pal, True)
        s.tiles(x + 1, 2, big_icon('arm_%d' % n)[0], pal, True)
        for i, t in enumerate(temps):
            s.tiles(x + (4 - i * 4 if side else i * 4), 7, MENU_ART['tempers_low'][t], ICONS['temper_%d' % t][1], True)
        for i, w in enumerate((BLADES + EMBERS)[n].upper().split()):
            edge(10 + i * 2, w, GOLD)
        edge(14, ('I', 'II', 'III', 'IV', 'V')[level - 1], VALUE)
        bar = power_bar(power)
        s.tiles(x, 16, bar[:, ::-1] if side else bar, GREEN if power > (floor, held)[side][3] else VALUE, True)
    s.spr.append((48, 46, LIT, CURSOR))
    middle(s, 14, 'LEVEL', LABEL)
    middle(s, 16, 'POWER', LABEL)
    if take == 'up':
        s.tiles(9, 2, between(KEY['up']), STEEL, True)
    else:
        s.tiles(8, 2, between(BAR_KEYS['SELECT']), STEEL, True)
    middle(s, 4, 'TAKE', VALUE)
    s.tiles(8, 6, SWAP, GOLD, True)
    return s


# ---- the stall ----

def shelf_at(s, y):
    s.tiles(1, y, np.tile(plank(), (1, 18)), GOLD)


def shop_new(goods, at, wax):
    """Goods stand on one shelf with their prices under it. (icon, price, can he pay) or None for a bare spot."""
    s = page('CHANDLER')
    aw = shop_page().a[24:40]
    s.tiles(0, 2, aw, GOLD)
    shelf_at(s, 8)
    for i, g in enumerate(goods):
        if g is None:
            continue
        n, cost, can = g
        a, pal = ICONS[n]
        x = 1 + i * 4
        s.tiles(x, 6, solid(a), pal if can else GREY, True)
        s.text(x, 10, '%2d' % cost, GOLD if can else GREY, True)
        if i == at:
            select(s, x * 8, 48, 16, 16)
    n = goods[at][0]
    name_, line_ = said_of(n)
    s.text(1, 12, name_, GOLD if goods[at][2] else GREY, True)
    s.text(1, 14, line_, VALUE, True)
    s.tiles(14, 16, HUD['wax'], GOLD)
    right(s, 18, 16, '%04d' % wax)
    return s


def said_of(n):
    kind, i = n.split('_') if '_' in n else (n, 0)
    i = int(i)
    return {'arm': lambda: ((BLADES + EMBERS)[i].upper(), arms.SAYS[i]), 'oil': lambda: OILS[i][:2], 'health': lambda: ('HEAL', 'RESTORE ONE HEALTH'), 'up': lambda: UP[i][:2]}[kind]()


# ---- the cabinet ----

def cabinet_new(have, at, cost, bank, shards=None):
    """A real cupboard, two shelves of four. Bought steps burn under each thing."""
    s = page('CABINET')
    s.tiles(1, 3, cupboard(), GOLD)
    for i in range(8):
        x, y = 3 + i % 4 * 4, 4 + i // 4 * 4
        icon(s, x, y, 'up_%d' % i, UP[i][2] if have[i] else GREY)
        s.tiles(x, y + 2, low_steps(MAX[i], have[i]), GOLD, True)
        if i == at:
            select(s, x * 8, y * 8, 16, 16)
    name_, line_ = UP[at][:2]
    s.text(1, 13, name_, GOLD, True)
    right(s, 18, 13, str(cost), GOLD if cost <= bank else GREY)
    s.tiles(14, 1, PURSE, GOLD)
    right(s, 18, 1, '%04d' % bank)
    if shards is not None:
        for i in range(4):
            s.tiles(1 + i, 1, SHARD[i < shards], GOLD, True)
    s.text(1, 15, line_, VALUE, True)
    return s


# ---- death and the title: one picture, one thing to do ----

def painted(name_):
    pg = PX.made(name_)[1]
    s = Page()
    s.a, s.p, s.pals = pg.a.copy(), pg.p.copy(), pg.pals
    s.cast = PX.PICTURES[name_][1]
    return s


def death_new(candle_, killer, banked):
    """The picture says he's out. Under it: by whom, what he kept, and the one button that matters."""
    s = painted('death')
    s.a[88:], s.p[11:] = 1, STEEL
    if len(killer) <= 10:
        s.text(1, 12, 'FELL TO', GREY, True)
        right(s, 18, 12, killer)
    else:
        s.text(1, 12, killer, VALUE, True)
    s.text(1, 14, 'BANKED', GREY, True)
    s.tiles(14, 14, PURSE, GOLD)
    right(s, 18, 14, '%04d' % banked, GOLD)
    s.text(1, 16, 'LIGHT CANDLE %d' % (candle_ + 1), FIRE)
    s.tiles(18, 16, KEY['A'], FIRE)
    return s


BURNING = 5             # the title's own palette 5: its light is a deep orange
FLAMES_AT = [(40, 112), (14, 50), (86, 138)]        # each side of CONTINUE, NEW and ERASE


def title_new(at, saved=True, hold=0):
    """What nearly everyone wants is big. Holding A burns the word letter by letter."""
    s = painted('title')
    s.a[101:], s.p[13:] = 1, STEEL
    if at == 0:
        s.big(6, 13, 'CONTINUE' if saved else 'NEW GAME', GOLD, True)
    else:
        s.text(6, 14, 'CONTINUE', GREY, True)
    if saved:
        for i, (x, w) in enumerate(((3, 'NEW'), (12, 'ERASE')), 1):
            for k, c in enumerate(w):
                s.text(x + k, 16, c, BURNING if at == i and k < hold else VALUE if at == i else GREY, True)
    for x in FLAMES_AT[at]:
        s.spr.append((x, 107 if at == 0 else 127, LIT, CURSOR))
    return s


# ---- a few big things on a shelf: oils, forge, tempers, an old friend ----

def shelf_new(title, names, at, name_, line_, level=None, new_one=None, tab_at=None):
    """Two or three big pictures standing on the shop's shelf; None is an empty place."""
    s = page(title, tab_at)
    shelf_at(s, 9)
    for i, n in enumerate(names):
        x = 2 + i * 6 if len(names) == 3 else 4 + i * 8
        if n:
            a, pal = big_icon(n)
            s.tiles(x, 5, a if n in OIL_SHELF else solid(a), pal, True)
        else:
            s.tiles(x, 5, slope(48, 48)[8:40, 8:40], GREY, True)
        if i == at:
            select(s, x * 8, 40, 32, 32)
    s.text(1, 12, name_, GOLD, True)
    if level:
        s.text(1, 14, 'LEVEL', VALUE)
        s.text(19 - len(level), 14, level, GOLD)
    else:
        s.text(1, 14, line_, VALUE, True)
    if new_one:
        s.text(1, 16, 'TAKE', GREY)
        right(s, 18, 16, new_one)
    return s


def prizes_new(open_, at):
    """The two doors, on the same shelf. One he has earned is lit, the other dark."""
    s = page('PRIZES')
    shelf_at(s, 11)
    for i, n in enumerate(('clock', 'skull')):
        x = 3 + i * 8
        a, sign = door(open_[i]), scale2x(ICONS[n][0])
        inside = a[16:48, 8:40]
        inside[sign > 0] = sign[sign > 0]
        s.tiles(x, 3, a, GOLD if open_[i] else GREY)
        if i == at:
            select(s, x * 8, 26, 48, 62)
    name_, line_ = (('IN TIME', 'BEAT THE AREA TIME'), ('NO HITS', '15 IN A ROW UNHURT'))[at]
    s.text(1, 13, name_, GOLD if open_[at] else GREY, True)
    s.text(1, 15, line_, VALUE, True)
    return s


# ---- the mirror and the dawn: a picture and what it's about ----

def mirror_new(coat, how=None, state='can wear'):
    """state: 'worn', 'can wear', 'new' or 'locked'."""
    s = painted('mirror')
    s.a[104:], s.p[13:] = 1, STEEL
    s.text(1, 6, '<', GOLD)
    s.text(18, 6, '>', GOLD)
    s.text(1, 14, coat, {'locked': GREY, 'new': FIRE}.get(state, VALUE), True)
    if state == 'locked':
        s.text(1, 16, how, VALUE, True)
    elif state != 'worn':
        s.tiles(18, 14, KEY['A'], FIRE)
    return s


def dawn_new(points, time, complete, coat=None):
    s = painted('dawn')
    s.a[92:], s.p[12:] = 1, STEEL
    s.tiles(1, 12, CROWN, GOLD)
    s.text(2, 12, '%06d' % points, VALUE)
    right(s, 18, 12, time)
    if coat:
        s.text(1, 14, 'NEW', GREY)
        right(s, 18, 14, coat)
    else:
        s.text(1, 14, 'COMPLETE', GREY)
        right(s, 18, 14, '%d%%' % complete)
    s.text(1, 16, 'CREDITS', FIRE)
    s.tiles(18, 16, KEY['A'], FIRE)
    return s


# ---- checks ----

STORED = {v[i:i + 16] for k, v in B.items() if len(v) % 16 == 0 and k not in MENU_BLOCKS for i in range(0, len(v), 16)} | {v[i:i + 16] for _, _, _, v, _ in WORKS for i in range(0, len(v), 16)}
FLIPS = (lambda t: t, lambda t: t[:, ::-1], lambda t: t[::-1], lambda t: t[::-1, ::-1])


WIDE = {'shop': 4, 'death': 11, 'title': 13, 'mirror': 13, 'dawn': 12}     # the rows a full-width picture may fill


def measure(name, s):
    """New tiles, palettes, sprites; and the frame: columns 1 to 18, nothing below row 16."""
    known = {small(c).tobytes() for c in CHARS} | {v.tobytes() for v in HUD.values()} | {EMPTY.tobytes()}
    seen, total = [], 0
    for y in range(18):
        for x in range(20):
            t = s.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            if t.tobytes() not in known:
                cut(t, seen)
            if y >= WIDE.get(name.split()[0], 3) and (t != 1).any() and (x in (0, 19) or y > 16):
                raise AssertionError((name, 'outside the frame', x, y))
    lines = Counter(q for x, y, a, _ in s.spr for q in range(y, y + 16))
    assert len(s.spr) <= 40 and max(lines.values(), default=0) <= 10, (name, len(s.spr), lines.most_common(1))
    used = sorted({int(p) for y in range(18) for x in range(20) for p in [s.p[y, x]] if (s.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8] != 1).any()})
    assert len(used) <= 8 and len(seen) <= 256
    fresh = sum(not any(enc(f(t)) in STORED for f in FLIPS) for t in seen)
    print('%-10s tiles beside the letters %3d, of them new art %3d; palettes %d; sprites %d (%d a line)' % (
        name, len(seen), fresh, len(used), len(s.spr), max(lines.values(), default=0)))


ROOTWELL = [(0, 1, 'entrance', 1), (1, 1, 'room', 1), (1, 2, 'chest', 0), (2, 1, 'room', 1), (3, 1, 'fork', 1), (4, 0, 'shop', 1), (4, 2, 'room', 0),
            (5, 1, 'ambush', 1), (6, 1, 'shrine', 0), (7, 1, 'lamp', 0), (8, 1, 'boss', 0), (9, 1, 'rest', 0)]
MOTHWOOD = [(0, 1, 'entrance', 1), (1, 1, 'room', 1), (1, 0, 'trial', 0), (2, 1, 'room', 1), (3, 1, 'fork', 1), (4, 0, 'shop', 0), (4, 2, 'room', 1),
            (5, 1, 'ambush', 1), (6, 1, 'shrine', 1), (7, 1, 'room', 1), (7, 2, 'chest', 1), (8, 1, 'ambush', 1), (9, 1, 'lamp', 0), (10, 1, 'boss', 0), (11, 1, 'rest', 0)]
HAS = dict(health=(4, 6), glow=4, wax=148, points=12450, chain=7)


def designs():
    return {
        'map': map_new('rootwell', ROOTWELL, (5, 1), **HAS),
        'map full': map_new('mothwood', MOTHWOOD, (8, 1), **{**HAS, 'flare_now': (3, 9)}),
        'map crossing': map_new('crossing', [(0, 1, 'entrance', 1), (1, 1, 'room', 1), (2, 1, 'room', 0)], (1, 1), health=(5, 5), glow=4, wax=0, bank=60, night=2),
        'weapons': weapons_new({0, 1, 2, 4, 5, 6, 8, 9, 11, 13}, {2, 11}, 2, 3, (0, 5)),
        'weapons 2': weapons_new({0, 1, 2, 4, 5, 6, 8, 9, 11, 13}, {2, 11}, 1),
        'combos': combos_new({0, 1, 2}, 0),
        'combos 2': combos_new({12, 14}, 4, {14}),
        'combos 3': combos_new({15, 17}, 5),
        'compare': compare_new((2, 3, (0, 5), 4), (7, 1, (), 6)),
        'compare 2': compare_new((9, 2, (), 3), (12, 2, (3,), 3), 'select'),
        'shop': shop_new([('arm_4', 25, True), ('arm_13', 40, True), None, ('health', 15, True), ('oil_7', 50, False)], 1, 47),
        'cabinet': cabinet_new([2, 1, 1, 0, 0, 0, 0, 0], 0, 240, 940, 2),
        'death': death_new(14, 'CRAWLER', 148),
        'death 2': death_new(9, 'TOUGH SHIELD GUARD', 1480),
        'title': title_new(0),
        'title 2': title_new(2, hold=3),
        'title 3': title_new(0, saved=False),
        'oils': shelf_new('OILS', ['oil_0', 'oil_1', None], 1, *OILS[1][:2], tab_at=2),
        'choose': shelf_new('CHOOSE OIL', ['oil_0', 'oil_1', 'oil_2'], 1, *OILS[1][:2]),
        'replace': shelf_new('GIVE UP ONE', ['oil_6', 'oil_7', 'oil_4'], 0, *OILS[6][:2], new_one=OILS[0][0]),
        'forge': shelf_new('FORGE', ['arm_0', 'arm_8'], 0, 'PIN', None, level='II>III'),
        'temper': shelf_new('TEMPER', ['temper_6', 'temper_5'], 0, *TEMPERS[6][:2]),
        'prizes': prizes_new((True, False), 0),
        'mirror': mirror_new('BLACK SUIT'),
        'mirror 2': mirror_new('BEESWAX', 'BANK 500 WAX', 'locked'),
        'dawn': dawn_new(531000, '12:40', 31),
        'dawn 2': dawn_new(531000, '12:40', 31, 'BURNT OUT'),
        'controls': controls_new(0),
        'controls 2': controls_new(1),
    }


def picture_of(s):
    """The page, and over a painting its own sprites as well."""
    im = s.image()
    if getattr(s, 'cast', None):
        from gb import Screen
        im = Image.fromarray(Screen(160, 144).show(np.array(im), np.zeros((144, 160), bool), *s.cast(0)))
    return im


def sheet(names, path, scale=3):
    """Old on the left, new on the right."""
    w, h, gap, top = 160 * scale, 144 * scale, 16, 22
    o = Image.new('RGB', (w * 2 + gap * 3, len(names) * (h + top) + gap), (34, 34, 40))
    pen = ImageDraw.Draw(o)
    for i, (n, label) in enumerate(names):
        y = i * (h + top)
        for k, where in enumerate(('old', 'new')):
            x = gap + k * (w + gap)
            pen.text((x, y + 6), '%s, %s' % (label, where), fill=(230, 225, 210))
            o.paste(Image.open(HERE / where / (n + '.png')).convert('RGB').resize((w, h), 0), (x, y + top))
    o.save(path)


if __name__ == '__main__':
    for n, s in designs().items():
        measure(n, s)
        picture_of(s).save(HERE / 'new' / (n.replace(' ', '_') + '.png'))
    sheet([('map', 'Pause map'), ('weapons', 'Weapons'), ('compare', 'Compare'), ('shop', 'Shop'), ('cabinet', 'Cabinet'), ('combos', 'Combos'),
           ('controls', 'Controls'), ('death', 'Death'), ('title', 'Title')], HERE / 'sheet.png')
    sheet([('oils', 'Oils'), ('choose', 'Choose an oil'), ('replace', 'Replace an oil'), ('forge', 'Forge'), ('temper', 'Temper'), ('prizes', 'Prize doors'),
           ('mirror', 'Mirror'), ('dawn', 'Dawn')], HERE / 'sheet_2.png')
