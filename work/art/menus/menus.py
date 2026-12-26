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
    """Centred to the pixel: an odd length would sit half a cell off, so its letters are shifted 4 pixels."""
    w = len(t)
    x = (20 - w) // 2
    if w % 2 == 0:
        s.text(x, y, t, pal, True)
        return
    strip = np.ones((8, (w + 1) * 8), np.uint8)
    strip[:, 4:4 + w * 8] = np.hstack([small(c) if c != ' ' else EMPTY for c in t])
    s.tiles(x, y, strip, pal, True)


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


def readout(s, health, glow, wax, points=0, chain=0, flare_now=None, bank=None):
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
        s.spr += [(54 + i * 8, 124, flare(n, 0)[:, i * 8:i * 8 + 8], FLARE_PALS[n]) for i in range(2)]
        s.text(9, 16, '%d' % left, VALUE, True)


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


# ---- checks ----

STORED = {v[i:i + 16] for k, v in B.items() if len(v) % 16 == 0 and k not in MENU_BLOCKS for i in range(0, len(v), 16)} | {v[i:i + 16] for _, _, _, v, _ in WORKS for i in range(0, len(v), 16)}
FLIPS = (lambda t: t, lambda t: t[:, ::-1], lambda t: t[::-1], lambda t: t[::-1, ::-1])


def measure(name, s, wide=()):
    """New tiles, palettes, sprites; and the frame: columns 1 to 18, nothing below row 16."""
    known = {small(c).tobytes() for c in CHARS} | {v.tobytes() for v in HUD.values()} | {EMPTY.tobytes()}
    seen, total = [], 0
    for y in range(18):
        for x in range(20):
            t = s.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            if t.tobytes() not in known:
                cut(t, seen)
            if y > 2 and (t != 1).any() and (x in (0, 19) or y > 16) and name not in wide:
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
        'map crossing': map_new('crossing', [(0, 1, 'entrance', 1), (1, 1, 'room', 1), (2, 1, 'room', 0)], (1, 1), health=(5, 5), glow=4, wax=0, bank=60),
        'weapons': weapons_new({0, 1, 2, 4, 5, 6, 8, 9, 11, 13}, {2, 11}, 2, 3, (0, 5)),
        'weapons 2': weapons_new({0, 1, 2, 4, 5, 6, 8, 9, 11, 13}, {2, 11}, 1),
    }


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
        s.image().save(HERE / 'new' / (n.replace(' ', '_') + '.png'))
    sheet([('map', 'Pause map'), ('weapons', 'Weapons')], HERE / 'sample.png')
