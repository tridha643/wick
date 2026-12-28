#!/usr/bin/env python3
"""Generate all 7 levels of Match Spear sprites and UI art for knight_spear.blood.

Follows the owner-approved drawing in spear3/tr.py (t_7.png, t_f.png, t_t.png, t_st.png):
  Lv 1: steel pole, brass collar, slim tapered steel blade
  Lv 2: + pair of swept-back steel barbs
  Lv 3: + glowing hot spine & tip, longer barbs, two swept flame tongues
  Lv 4: + second pair of steel barbs
  Lv 5: + wavy flame-forged blade (FIRE palette), bigger flame tongues
  Lv 6: + blade at both ends (rear blade at butt + front barbed flaming blade)
  Lv 7: + wide winged split flame blade, fire down the middle, long swept wings, glowing bands, comet tail
"""
import math
from pathlib import Path
from PIL import Image

LEN = {1: 19, 2: 19, 3: 19, 4: 19, 5: 18, 6: 17, 7: 17}
TIP = {1: 12, 2: 13, 3: 14, 4: 14, 5: 15, 6: 14, 7: 16}

# Preview RGB colors matching Wick's GBC palettes (STEEL + FIRE)
PREVIEW_COL = {
    '1': (16, 16, 40),
    '2': (136, 168, 224),
    '3': (248, 248, 248),
    'a': (208, 72, 16),
    'b': (248, 168, 24),
    'c': (248, 248, 192),
}


def tongues(g, P):
    """Small flame tongues: (x, y, dx, dy, r) in palette 'a','b','c'."""
    for k, c in enumerate('abc'):
        for x, y, dx, dy, r in P:
            n = max(4, int(math.hypot(dx, dy) * 1.5))
            far = (1.0, 0.8, 0.5)[k]
            for i in range(n + 1):
                u = i / n * far
                q = r * (1 - 0.72 * u / far) * (1.0, 0.68, 0.36)[k]
                cx = x + dx * u
                cy = y + dy * u
                if q < 0.35:
                    continue
                for a in range(-int(q) - 1, int(q) + 2):
                    for b in range(-int(q) - 1, int(q) + 2):
                        if a * a + b * b <= q * q + 0.2:
                            g[round(cx) + a, round(cy) + b] = c


def outline(g, c='1'):
    for x, y in list(g):
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g.setdefault((x + i, y + j), c)


def blade(B, x0, T, W, ink, wave=0, dirn=1):
    for i in range(T + 1):
        u = i / T
        h = (0 if i < 1 else 1 if i < 2 else W) if u < 0.4 else max(0, round(W * (1 - (u - 0.4) / 0.42)))
        if wave and 0.1 < u < 0.75:
            up, dn = h + (i // 2 % 2), h + ((i // 2 + 1) % 2)
        else:
            up = dn = h
        for y in range(-up, dn + 2):
            if u > 0.86 and y > 0:
                continue
            B[x0 + dirn * i, y] = ink[2] if y <= 0 else ink[1]


def barb(B, x0, L, s, ink, y0=1.4, sl=0.4):
    for i in range(L):
        y = (0 if s < 0 else 1) + s * round(y0 + i * sl)
        c = ink[2] if s < 0 else ink[1]
        B[x0 - i, y] = c
        if i < L * 0.6:
            B[x0 - i, y - s] = c


def spear_base(lv, f=0):
    """Horizontal spear pointing right, shaft on y=0..1, butt at x=0, tip at x=LEN[lv]+TIP[lv].
    Colors: '1','2','3' = STEEL (outline, mid, highlight), 'a','b','c' = FIRE (orange, yellow, white).
    """
    g = {}
    L = LEN[lv]
    T = TIP[lv]
    B = {}
    F = {}
    w = lambda i, n=3: (f + i) % n
    hot = lv >= 5
    ink = ('a', 'b', 'c') if hot else ('1', '2', '3')

    # Thin pole, 2px tall
    for x in range(L + 1):
        g[x, 0] = '3' if lv < 7 else '2'
        g[x, 1] = '2' if lv < 7 else '1'
        if lv == 7 and (x + f) % 5 < 2:
            g[x, 0] = 'c'
            g[x, 1] = 'b'
    # Brass collar(s) and butt cap (keep butt cap steel on lv 3-4 so tongues+spine stay compact in 3 FIRE sprites)
    for x0 in ((L - 4,) if lv < 3 else (L - 4, L - 8)):
        for x in (x0, x0 + 1):
            g[x, 0] = 'c'
            g[x, 1] = 'b'
    if lv in (1, 2, 5):
        for x in (0, 1):
            g[x, 0] = 'c'
            g[x, 1] = 'b'

    blade(B, L, T, 2 if lv == 7 else 1, ink, lv == 5)
    if lv in (2, 3):
        for s in (-1, 1):
            barb(B, L + 3, 5 if lv == 2 else 7, s, ink)
    if lv == 4:
        for s in (-1, 1):
            barb(B, L + 5, 8, s, ink)
            barb(B, L - 1, 5, s, ink, 1.5)
    if lv == 6:
        blade(B, 1, 6, 1, ink, 0, -1)
        for s in (-1, 1):
            barb(B, L + 4, 8, s, ink, 1.4)
    if lv == 7:
        for s in (-1, 1):
            barb(B, L + 6, 12, s, ink, 1.8, 0.34)
        for i in range(2, T - 3):
            B[L + i, 0] = 'a' if (i + f) % 3 == 0 else 'b'
    if lv in (3, 4):
        for i in range(1, T - 2):
            B[L + i, 0] = 'c'
            B[L + i, 1] = 'b'
        for i in range(T - 3, T + 1):
            for y in (-1, 0, 1):
                if (L + i, y) in B:
                    B[L + i, y] = 'c' if y < 1 else 'b'
        tongues(F, [(L - 1, s * 2, -6 - w(0 if s < 0 else 1), s * (1 + w(2)), 1.45) for s in (-1, 1)])
    if lv >= 5:
        tongues(F, [(L - 1, s * 2, -(8 if lv < 7 else 10) - w(0 if s < 0 else 1) * 2, s * (1.3 + w(2)), 1.7) for s in (-1, 1)])

    # Separate crisp outlines by layer so STEEL sprites only cover steel and FIRE sprites cover the hot blade!
    S_steel = {q: c for q, c in g.items() if c in '123'}
    for q, c in B.items():
        if c in '123':
            S_steel[q] = c
    S_fire = {q: c for q, c in g.items() if c in 'abc'}
    for q, c in B.items():
        if c in 'abc':
            S_fire[q] = c
    outline(S_steel, '1')
    if hot:
        # Crisp fiery dark-red rim ('a') around the blazing Lv 5-7 blades
        outline(S_fire, 'a')
    o = dict(S_steel)
    for q, c in S_fire.items():
        o[q] = c
    for q, c in F.items():
        if q not in B and q not in g and (q not in o or q[0] < L - 1):
            o[q] = c
    return o


def upright(g):
    return {(y, -x): c for (x, y), c in g.items()}


def down_rot(g):
    return {(-y, x): c for (x, y), c in g.items()}


def flip_x(g):
    return {(-x, y): c for (x, y), c in g.items()}


def add_streak(g, lv, f=0, length=16, comet=False):
    """Add trailing fire streak (and Lv 7 comet + wing trails) behind horizontal spear."""
    o = dict(g)
    xs = [x for x, _ in o]
    x0 = min(xs)
    L = LEN[lv]
    for i in range(length):
        u = i / max(1, length - 1)
        r = (1.6 + lv * 0.16) * (1 - u * 0.8)
        if comet:
            r = (3.4 if lv == 7 else 2.2) * (1 - u * 0.65)
        cx = x0 + 4 - i * (1.2 if comet and lv == 7 else 1.4)
        cy = 0.5 + math.sin(f * 1.9 - i * 0.65) * (1.3 if comet else 0.5)
        for dy in range(-int(r) - 1, int(r) + 2):
            d = abs(dy)
            if d <= r:
                c = 'c' if (d < r * 0.38 and u < 0.5) else 'b' if (d < r * 0.72 and u < 0.82) else 'a'
                o.setdefault((round(cx), round(cy) + dy), c)
    if comet and lv == 7:
        for s in (-1, 1):
            for i in range(15):
                u = i / 14
                cx = L - 2 - i * 1.7
                cy = 0.5 + s * (5.2 + u * 1.1 + math.sin(f * 1.7 - i * 0.7) * 0.7)
                c = 'c' if u < 0.3 else 'b' if u < 0.7 else 'a'
                for dy in (0, -s if u < 0.6 else 0):
                    o.setdefault((round(cx), round(cy) + dy), c)
    return o


def add_vert_streak(g, lv, up=True):
    o = dict(g)
    ys = [y for _, y in o]
    y_edge = max(ys) if up else min(ys)
    sgn = 1 if up else -1
    length = 9 + lv
    for i in range(length):
        u = i / max(1, length - 1)
        r = (1.3 + lv * 0.12) * (1 - u * 0.8)
        cy = y_edge - sgn * 2 + sgn * i
        for dx in range(-int(r) - 1, int(r) + 2):
            if abs(dx) <= r:
                c = 'c' if abs(dx) < 0.5 and u < 0.4 else 'b' if u < 0.75 else 'a'
                o.setdefault((dx, cy), c)
    return o


def split_layers(g):
    steel = {q: int(c) for q, c in g.items() if c in '123'}
    fire = {q: (ord(c) - ord('a') + 1) for q, c in g.items() if c in 'abc'}
    return steel, fire


def pack_layer(pts, max_sprites):
    """Pack points into minimum number of 8x16 sprites (trying aligned strips + greedy fallback)."""
    if not pts:
        return [], 0
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    def try_grid(x0, y0):
        boxes = {}
        for x, y in pts:
            gx = (x - x0) // 8
            gy = (y - y0) // 16
            boxes.setdefault((gx, gy), []).append((x, y))
        out = []
        for (gx, gy), p_list in sorted(boxes.items()):
            # Tighten each box to start at min x, min y of its cluster
            bx = min(p[0] for p in p_list)
            by = min(p[1] for p in p_list)
            out.append((bx, by))
        return out

    best = None
    # Try grid offsets
    for ox in range(min(8, max_x - min_x + 1)):
        for oy in range(min(16, max_y - min_y + 1)):
            cand = try_grid(min_x - ox, min_y - oy)
            if best is None or len(cand) < len(best):
                best = cand
                if len(best) <= 1:
                    break
        if best and len(best) <= 1:
            break

    # Also try greedy exact cover from edges (often beats grid when shape is T- or +-shaped!)
    def try_greedy():
        rem = set(pts.keys())
        spots = []
        while rem and len(spots) < max_sprites + 2:
            # Pick the most extreme uncovered pixel to anchor, or global best
            rxs = sorted({x for x, _ in rem})
            rys = sorted({y for _, y in rem})
            cx = sorted(set(rxs) | {x - 7 for x in rxs})
            cy = sorted(set(rys) | {y - 15 for y in rys})
            if len(cx) > 24:
                cx = cx[:12] + cx[-12:]
            if len(cy) > 24:
                cy = cy[:12] + cy[-12:]
            b_box = None
            b_cov = -1
            for sx in cx:
                for sy in cy:
                    cov = sum(1 for x, y in rem if sx <= x < sx + 8 and sy <= y < sy + 16)
                    if cov > b_cov:
                        b_cov = cov
                        b_box = (sx, sy)
            spots.append(b_box)
            sx, sy = b_box
            rem = {(x, y) for x, y in rem if not (sx <= x < sx + 8 and sy <= y < sy + 16)}
        return spots, len(rem)

    g_spots, g_rem = try_greedy()
    if g_rem == 0 and (best is None or len(g_spots) < len(best)):
        best = g_spots

    if len(best) <= max_sprites:
        return best, 0
    # Otherwise keep the `max_sprites` boxes that cover the most pixels
    rem = set(pts.keys())
    kept = []
    pool = list(best)
    for _ in range(max_sprites):
        pool.sort(key=lambda b: sum(1 for x, y in rem if b[0] <= x < b[0] + 8 and b[1] <= y < b[1] + 16), reverse=True)
        b = pool.pop(0)
        kept.append(b)
        rem = {(x, y) for x, y in rem if not (b[0] <= x < b[0] + 8 and b[1] <= y < b[1] + 16)}
    return kept, len(rem)


def pack_picture(g, max_total, prefer_tip_right=False, prefer_tip_up=False, prefer_tip_down=False):
    """Pack a 2-palette (STEEL + FIRE) picture into <= max_total sprites.
    Returns list of (sx, sy, is_fire) ordered so core blade/tip comes FIRST and trailing fire LAST.
    """
    st, fi = split_layers(g)
    sp_st, rem_st = pack_layer(st, max_total)
    sp_fi, rem_fi = pack_layer(fi, max_total)
    # If total > max_total, trim fire first (tail/outline) or tighten steel
    if len(sp_st) + len(sp_fi) > max_total:
        # Try reducing fire budget
        fire_cap = max(1, max_total - len(sp_st))
        sp_fi, rem_fi = pack_layer(fi, fire_cap)
        if len(sp_st) + len(sp_fi) > max_total:
            st_cap = max_total - len(sp_fi)
            sp_st, rem_st = pack_layer(st, st_cap)
    # Order sprites: blade/tip first!
    combined = [(sx, sy, False) for sx, sy in sp_st] + [(sx, sy, True) for sx, sy in sp_fi]
    if prefer_tip_right:
        # Rightmost (blade/tip) first, leftmost (tail) last!
        combined.sort(key=lambda s: (-s[0], s[2]))
    elif prefer_tip_up:
        combined.sort(key=lambda s: (s[1], s[2]))
    elif prefer_tip_down:
        combined.sort(key=lambda s: (-s[1], s[2]))
    else:
        # Upright held: top first, steel before fire
        combined.sort(key=lambda s: (s[1], s[2]))
    return combined, rem_st, rem_fi


def clamp_y(g, lo, hi):
    return {(x, max(lo, min(hi, y))): c for (x, y), c in g.items()}


def trim_to_sprites(g, sprites):
    """Remove any uncovered pixels cleanly if a huge Lv 7 comet slightly exceeded budget."""
    out = {}
    for (x, y), c in g.items():
        is_f = c in 'abc'
        if any(sx <= x < sx + 8 and sy <= y < sy + 16 and sf == is_f for sx, sy, sf in sprites):
            out[(x, y)] = c
    return out


def encode_sprite_tile(g, sx, sy, is_fire, prior_same_layer):
    """Encode 32 bytes for one 8x16 GBC sprite at (sx, sy) for STEEL or FIRE layer."""
    out = []
    for v in range(16):
        lo = 0
        hi = 0
        for u in range(8):
            x, y = sx + u, sy + v
            c = 0
            ch = g.get((x, y))
            if ch is not None:
                if not is_fire and ch in '123':
                    c = int(ch)
                elif is_fire and ch in 'abc':
                    c = ord(ch) - ord('a') + 1
            if c and any(px <= x < px + 8 and py <= y < py + 16 for px, py in prior_same_layer):
                c = 0
            lo = (lo << 1) | (c & 1)
            hi = (hi << 1) | (c >> 1)
        out.append(lo)
        out.append(hi)
    return bytes(out)


def build_ui_art():
    """Build Match Spear UI art:
      - icon_16: 16x16 sprite (0=transparent, 1=outline, 2=mid, 3=bright) for floor pickup & weapon_icons
      - big_32:  32x32 silhouette (0=slab, 1=outline(black), 2=mid, 3=bright) for ui_big / ui_shelf
      - rack_16x24: 16x24 silhouette for ui_rack (half a tile lower on slab)
      - slot_16: 16x16 silhouette for ui_slots (on slab, also copied to supplies banner)
    """
    # 16x16 slim diagonal spear pointing up-right: sharp barbed spearhead + brass collar + thin pole
    icon_16 = """
    .............33.
    ...........3323.
    .........332231.
    ........322231..
    .......322331...
    ........13313...
    .......13211....
    ......1321......
    .....1321.......
    ....1321........
    ...1321.........
    ..1321..........
    .1321...........
    1321............
    121.............
    .1..............
    """
    # Clean crisp 16x16 icon with full black outline
    icon_grid = {}
    # Draw slim diagonal spear from (1,14) to (14,1)
    for i in range(14):
        x, y = 1 + i, 14 - i
        if i < 8:  # slim pole
            icon_grid[x, y] = 3
            icon_grid[x + 1, y] = 2
        elif i == 8:  # collar + tiny barbs
            icon_grid[x, y] = 3
            icon_grid[x - 1, y - 1] = 3
            icon_grid[x + 1, y + 1] = 2
        else:  # tapered sharp spearhead
            icon_grid[x, y] = 3
            if i < 12:
                icon_grid[x, y - 1] = 3
                icon_grid[x + 1, y] = 2
            if i < 11:
                icon_grid[x - 1, y - 1] = 2
                icon_grid[x + 1, y + 1] = 2
    # Add 1px outline around icon_grid within 0..15
    outlined_16 = dict(icon_grid)
    for (x, y) in list(icon_grid):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 16 and 0 <= ny < 16:
                outlined_16.setdefault((nx, ny), 1)

    # 32x32 big picture: crisp streamlined diagonal spear with barbs & small flame wisps at collar!
    big_grid = {}
    # Slim pole from (2, 29) to (16, 15)
    for i in range(15):
        x, y = 2 + i, 29 - i
        big_grid[x, y] = 3
        big_grid[x + 1, y] = 2
    # Butt cap
    big_grid[2, 29] = 3
    big_grid[3, 29] = 2
    big_grid[2, 28] = 2
    # Brass collar at (15, 16)
    for k in (-1, 0, 1):
        big_grid[15 + k, 16 + k] = 3 if k <= 0 else 2
    # Streamlined slim spearhead from (16, 15) to (29, 2)
    for i in range(14):
        x, y = 16 + i, 15 - i
        w = 1 if i == 0 else 2 if i < 6 else 1 if i < 11 else 0
        for d in range(-w, w + 1):
            big_grid[x + d, y + d] = 3 if d <= 0 else 2
            if d < w:
                big_grid[x + d + 1, y + d] = 3 if d < 0 else 2
    # Two sharp swept-back barbs at base of blade!
    for i in range(5):
        big_grid[16 - i, 12 - i // 2] = 3
        big_grid[16 - i, 13 - i // 2] = 2
        big_grid[19 + i // 2, 15 + i] = 2
        big_grid[18 + i // 2, 15 + i] = 3
    # Crisp flame tongues trailing off collar
    for (fx, fy, fc) in [
        (12, 14, 2), (13, 15, 3), (11, 16, 2), (10, 17, 2),
        (17, 19, 3), (16, 20, 2), (15, 21, 2), (14, 22, 2),
    ]:
        big_grid.setdefault((fx, fy), fc)

    # 1px black border around big_grid (encoded as color 0 on slab -> `1` in mask meaning "paint black")
    big_mask = dict(big_grid)
    for (x, y) in list(big_grid):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 32 and 0 <= ny < 32:
                big_mask.setdefault((nx, ny), 1)  # 1 = dark outline pixel (color 0 over slab!)

    return outlined_16, big_mask


# At rest the spear is slim. When he strikes or throws it, its head is a dragon's, one for each level.
# Facing right, with the end of the pole at column 6. 2 mid, 3 light, o a hole that stays one: the eye and the mouth.
DRAGON = {
    1: (-3, """
..........33333...........
......33333333333.........
......33333oo333333333....
......33333oo3333333333...
......2222222oooooooo3....
......22222222222222222...
.......2222222222222......
"""),
    2: (-5, """
.33333....................
...333333.................
......33333333............
......333333333333........
......33333oo33333333.....
......33333oo33333333333..
......2222233333333333....
......222222oooooooo3.....
.......222222222222222....
.........2222222222.......
"""),
    3: (-6, """
33333.....................
..3333333.................
....333333333.............
......33333333333.........
......33333oo33333333.....
......33333oo3333333333...
......22223333333333333...
......222222oo3ooo3oo.....
......22222oooooooooo.....
......222222ooo2oo2o......
.......22222222222222.....
.........22222222222......
"""),
    4: (-6, """
33333333..................
...333333333..............
33....3333333333..........
.33333333333333333........
...3333333oo3333333333....
......3333oo333333333333..
......222333333333333333..
..22222222oo33oo33oo3.....
....222222oooooooooooo....
.22222222ooo22oo22oo2.....
...22222222222222222222...
......222222222222222.....
"""),
    5: (-6, """
.33...33...33.............
..333.333.3333............
3..33333333333333.........
.333333333333333333.......
..33333333oo33333333333...
333333333.oo333333333333..
.2222233333333333333333...
..22222222oo33oo33oo3.....
22222222.ooooooooooooo....
..2222222ooo22oo22oo2.....
.22222222222222222222222..
22..222222222222222222....
"""),
    6: (-6, """
333333....................
..33333333333.............
.....33333333333..........
3333333333333333333.......
..33333333oo33333333333...
.....33333oo333333333333..
.....222233333333333333...
.....222222ooo33oo33o3....
..22222222oooooooooooo....
22222222222ooo22oo22o.....
.....222222222222222222...
.......2222222222222......
"""),
    7: (-6, """
33333333..................
..33333333333.............
33...33333333333..........
.333333333333333333.......
...33333333ooo333333333...
.....333333ooo33333333333.
.3333333333333333333333333
...2222222oo333oo33oo33oo.
22222222oooooooooooooooo..
.222222222ooo22ooo22oo22..
...2222222222222222222222.
22..2222222222222222222...
.2222..22222222222........
"""),
}


def dragon(lv, x0, ink):
    """That head with its neck at `x0`, and its holes."""
    top, rows = DRAGON[lv]
    cells = {(x0 + x - 6, top + y): c for y, row in enumerate(rows.split()) for x, c in enumerate(row)}
    return ({q: ink[int(c) - 1] for q, c in cells.items() if c in '23'}, [q for q, c in cells.items() if c == 'o'])


def spear_attack_lv7(f=0):
    """Full-size horizontal Level VII spear for combat (46 px long, 14 px thick at swept wings).
    Uses single FIRE palette ('a'=deep orange outline/core, 'b'=bright orange-gold, 'c'=white-cream edge/bands)
    so it fits in 6 non-overlapping 8x16 OAM sprites AND renders cleanly on BG Palette 6!
    Origin: butt at x=0, tip at x=45, shaft centered at y=0..1, wings spanning y=-6..+7 (14 px thick).
    """
    L = 25
    T = 20
    B = {}
    F = {}
    # Glowing banded shaft (3px thick with crisp 'a' dark-orange rim -> strong readable shaft)
    for x in range(L + 1):
        hot_band = (x + f) % 5 < 2
        B[x, -1] = 'a'
        B[x, 0] = 'c' if hot_band else 'b'
        B[x, 1] = 'b' if hot_band else 'a'
        B[x, 2] = 'a'
    # Butt finial & double brass/white collars
    for x in (0, 1, 2):
        B[x, -1] = 'b' if x == 1 else 'a'
        B[x, 0] = 'c'
        B[x, 1] = 'b'
        B[x, 2] = 'a'
    for cx in (L - 7, L - 3):
        for dx in (0, 1):
            B[cx + dx, -2] = 'a'
            B[cx + dx, -1] = 'c'
            B[cx + dx, 0] = 'c'
            B[cx + dx, 1] = 'b'
            B[cx + dx, 2] = 'b'
            B[cx + dx, 3] = 'a'
    head, holes = dragon(7, L, 'abc')
    B.update(head)
    # Flame tongues licking back from the collar
    w = lambda i, n=3: (f + i) % n
    tongues(F, [
        (L - 1, -3, -10 - w(0) * 2, -2 - w(2), 1.9),
        (L - 1, 4, -10 - w(1) * 2, 2 + w(2), 1.9),
    ])
    # Crisp dark-orange ('a') outline around blade + shaft + wings
    S = dict(B)
    outline(S, 'a')
    # Clamp strictly within 16px vertical band y=-7..+8
    o = {q: c for q, c in S.items() if -7 <= q[1] <= 8}
    for q, c in F.items():
        if -7 <= q[1] <= 8 and q not in B and (q not in o or q[0] < L - 1):
            o[q] = c
    for q in holes:
        o.pop(q, None)
    return o


def spear_attack(lv, f=0):
    """Full-size horizontal combat spear for Levels 1..7 (44..46 px long, visibly growing from slim Lv 1 steel to massive 14px-thick Lv 7 winged split blade!).
    Origin: butt at x=0, tip at x=43..45, shaft centered at y=0..1.
    - Lv 1..2: pure STEEL ('1','2','3') — slim steel blade (Lv 1), + pair of swept barbs (Lv 2)
    - Lv 3..4: hot-edge/fire-trimmed ('a','b','c' on BG / steel+fire in OAM) — longer barbs + hot spine + collar flame tongues (Lv 3), + 2nd pair of barbs (Lv 4)
    - Lv 5..6: blazing FIRE ('a','b','c') — wavy flame blade (Lv 5), double-ended blade at both ends + barbs (Lv 6)
    - Lv 7:    widest 14px winged split flame blade + glowing banded shaft + long flame tongues (APPROVED!)
    """
    if lv == 7:
        return spear_attack_lv7(f)
    L = {1: 26, 2: 26, 3: 26, 4: 26, 5: 25, 6: 25}[lv]
    T = {1: 18, 2: 18, 3: 19, 4: 19, 5: 20, 6: 20}[lv]
    hot = lv >= 5
    ink = ('a', 'b', 'c') if hot else ('1', '2', '3')
    B = {}
    F = {}
    # Crisp 2px-core + outline pole (x = 0..L)
    for x in range(L + 1):
        B[x, 0] = 'c' if (hot and (x + f) % 7 == 0) else ink[2]
        B[x, 1] = ink[1]
    # Butt finial & collar(s)
    for x in (0, 1):
        B[x, 0] = 'c' if lv >= 3 else '3'
        B[x, 1] = 'b' if lv >= 3 else '2'
    for cx in ((L - 4,) if lv < 3 else (L - 4, L - 8)):
        for dx in (0, 1):
            B[cx + dx, -1] = 'c' if lv >= 3 else '3'
            B[cx + dx, 0] = 'c' if lv >= 3 else '3'
            B[cx + dx, 1] = 'b' if lv >= 3 else '2'
            B[cx + dx, 2] = 'b' if lv >= 3 else '2'
    head, holes = dragon(lv, L, ink)
    B.update(head)
    if lv == 6:
        # A blade at the other end too
        blade(B, 2, 10, 2, ink, 0, -1)
    # Flame tongues at the collar on Lv 3-6
    w = lambda i, n=3: (f + i) % n
    if lv in (3, 4):
        tongues(F, [(L - 1, s * 2, -8 - w(0 if s < 0 else 1), s * (1.2 + w(2) * 0.5), 1.6) for s in (-1, 1)])
    elif lv in (5, 6):
        tongues(F, [(L - 1, s * 2, -10 - w(0 if s < 0 else 1) * 2, s * (1.4 + w(2) * 0.5), 1.8) for s in (-1, 1)])
    # Outline cleanly by layer
    S_st = {q: c for q, c in B.items() if c in '123'}
    S_fi = {q: c for q, c in B.items() if c in 'abc'}
    outline(S_st, '1')
    if hot:
        outline(S_fi, 'a')
    o = {q: c for q, c in S_st.items() if -6 <= q[1] <= 7}
    for q, c in S_fi.items():
        if -6 <= q[1] <= 7:
            o[q] = c
    for q, c in F.items():
        if -6 <= q[1] <= 7 and q not in B and (q not in o or q[0] < L - 1):
            o[q] = c
    for q in holes:
        o.pop(q, None)
    return o


def build_bg_art_all():
    """Generate BG tiles for ALL 7 levels (each 3 variants [stab, fly_out, fly_ret] x 4 shifts [0, 2, 4, 6] x 16 tiles = 3072 B):
      - BG_SPEAR_LO (Levels 1..4 = 12288 B): Lv 1-2 steel-white spear & streak, Lv 3-4 hot-edged barbed spear & bright streak
      - BG_SPEAR_HI (Levels 5..7 = 9216 B):  Lv 5 wavy flame spear & fire streak, Lv 6 double-ended flame spear & fire streak, Lv 7 winged split spear & comet!
      - BG_FX_A, BG_FX_B: 2 animation frames x 18 tiles (109..126) for 16px standing flames, floor fire, and 32x32 explosions!
    """
    cmap_all = {'1': 1, '2': 2, '3': 3, 'a': 1, 'b': 2, 'c': 3}

    def encode_bg_tile(grid, tx, ty):
        out = bytearray()
        for y in range(8):
            lo = 0
            hi = 0
            for x in range(8):
                v = grid.get((tx + x, ty + y), 0)
                lo = (lo << 1) | (v & 1)
                hi = (hi << 1) | (v >> 1)
            out.append(lo)
            out.append(hi)
        return bytes(out)

    def make_spear_canvas(lv, variant, f=0):
        """Return dict (x, y) -> 1..3 inside 64x16 (x=0..63, y=0..15)."""
        s = spear_attack(lv, f)
        g = {}
        # Level-scaled streak thickness: Lv 1-4 crisp tapering steel-white/bright streak; Lv 5-6 roaring fire; Lv 7 HUGE comet + twin wing trails!
        if variant == 0:  # stab: tapering streak behind butt + full 44..46px spear (butt at x=16, tip at x=60..62)
            ox = 16
            r0 = 2.0 if lv <= 2 else 2.5 if lv <= 4 else 2.9 if lv <= 6 else 3.2
            for i in range(20 if lv < 7 else 22):
                u = i / (19 if lv < 7 else 21)
                r = r0 * (1 - u * 0.80)
                cx = ox + 4 - i * 1.0
                cy = 6.5 + (math.sin(i * 0.7) * 0.8 if lv >= 5 else 0.0)
                for dy in range(-4, 5):
                    d = abs(dy)
                    if d <= r:
                        v = 3 if (d < r * 0.42 and u < 0.50) else 2 if (d < r * 0.78 and u < 0.85) else 1
                        xx, yy = round(cx), round(cy) + dy
                        if 0 <= xx < 64 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
            for (x, y), c in s.items():
                xx, yy = ox + x, 6 + y
                if 0 <= xx < 64 and 0 <= yy < 16:
                    g[xx, yy] = cmap_all[c]
        elif variant == 1:  # fly_out: thick tapering streak (steel-white I..IV, fire V..VI, HUGE comet+wings VII) + full spear!
            ox = 17
            r0 = 2.8 if lv <= 2 else 3.4 if lv <= 4 else 4.2 if lv <= 6 else 5.4
            for i in range(30 if lv < 7 else 32):
                u = i / (29 if lv < 7 else 31)
                r = r0 * (1 - u * 0.75)
                cx = ox + 12 - i * 0.95
                cy = 6.5 + (math.sin(f * 1.6 - i * 0.45) * (1.3 if lv == 7 else 0.7 if lv >= 5 else 0.0))
                for dy in range(-6, 7):
                    d = abs(dy)
                    if d <= r:
                        v = 3 if (d < r * 0.40 and u < 0.55) else 2 if (d < r * 0.75 and u < 0.85) else 1
                        xx, yy = round(cx), round(cy) + dy
                        if 0 <= xx < 64 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
            if lv == 7:
                for sgn in (-1, 1):
                    for i in range(56):
                        u = i / 55
                        r = 2.2 * (1 - u * 0.72)
                        cx = ox + 26 - i * 0.72
                        cy = 6.5 + sgn * (5.0 + u * 0.6 + math.sin(f * 1.8 - i * 0.25) * 0.7)
                        for dy in range(-3, 4):
                            if abs(dy) <= r:
                                v = 3 if (u < 0.30 and abs(dy) < 0.85) else 2 if u < 0.72 else 1
                                xx, yy = round(cx), round(cy) + dy
                                if 0 <= xx < 64 and 0 <= yy < 16:
                                    g[xx, yy] = max(g.get((xx, yy), 0), v)
            for (x, y), c in s.items():
                xx, yy = ox + x, 6 + y
                if 0 <= xx < 64 and 0 <= yy < 16:
                    g[xx, yy] = cmap_all[c]
        else:  # fly_ret: full spear pointing forward + thick tapering return streak trailing behind to the right!
            ox = 1
            r0 = 2.6 if lv <= 2 else 3.2 if lv <= 4 else 4.0 if lv <= 6 else 5.4
            for i in range(42 if lv < 7 else 44):
                u = i / (41 if lv < 7 else 43)
                r = r0 * (1 - u * 0.75)
                cx = ox + 30 + i * 0.78
                cy = 6.5 + (math.sin(f * 1.7 + i * 0.28) * (1.2 if lv == 7 else 0.7 if lv >= 5 else 0.0))
                for dy in range(-6, 7):
                    d = abs(dy)
                    if d <= r:
                        v = 3 if (d < r * 0.40 and u < 0.55) else 2 if (d < r * 0.75 and u < 0.85) else 1
                        xx, yy = round(cx), round(cy) + dy
                        if 0 <= xx < 64 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
            if lv == 7:
                for sgn in (-1, 1):
                    for i in range(44):
                        u = i / 43
                        r = 2.1 * (1 - u * 0.70)
                        cx = ox + 29 + i * 0.78
                        cy = 6.5 + sgn * (5.0 + math.sin(f * 1.8 + i * 0.26) * 0.7)
                        for dy in range(-3, 4):
                            if abs(dy) <= r:
                                v = 3 if (u < 0.32 and abs(dy) < 0.85) else 2 if u < 0.72 else 1
                                xx, yy = round(cx), round(cy) + dy
                                if 0 <= xx < 64 and 0 <= yy < 16:
                                    g[xx, yy] = max(g.get((xx, yy), 0), v)
            for (x, y), c in s.items():
                xx, yy = ox + x, 6 + y
                if 0 <= xx < 64 and 0 <= yy < 16:
                    g[xx, yy] = cmap_all[c]
        return g

    lo_bytes = bytearray()
    hi_bytes = bytearray()
    spear_previews = {}
    for lv in range(1, 8):
        target = lo_bytes if lv <= 4 else hi_bytes
        spear_previews[lv] = []
        for variant in range(3):
            base = make_spear_canvas(lv, variant, f=variant % 2)
            spear_previews[lv].append(base)
            for sh in (0, 2, 4, 6):
                shifted = {}
                for (x, y), v in base.items():
                    nx = x + sh - 2
                    if 0 <= nx < 64:
                        shifted[nx, y] = v
                for ty in (0, 8):
                    for tx in range(0, 64, 8):
                        target.extend(encode_bg_tile(shifted, tx, ty))

    # Build 2 animated FX frames (18 tiles each: 109..126) — unchanged from approved Lv VII!
    _, fx_a, fx_b, _, fx_previews = build_bg_art_lv7()
    return bytes(lo_bytes), bytes(hi_bytes), fx_a, fx_b, spear_previews, fx_previews


def build_bg_art_lv7():
    """Generate Level VII BG tiles (Palette 6: 0=transparent room BG, 1=deep orange, 2=bright orange-gold, 3=white-cream):
      - BG_SPEAR_LV7: 3 variants (stab, fly_out, fly_ret) x 4 horizontal pixel shifts (0, 2, 4, 6) x 16 tiles (8 cols x 2 rows = 64x16 px)
      - BG_FX_A, BG_FX_B: 2 animation frames x 18 tiles (109..126):
          109..112: 16x16 tall standing enemy flame
          113..114: 16x8 blazing floor fire / comet wake
          115..118: 2x2 mirrored -> 32x32 Explosion Phase D (white-hot blast, frames 0..2)
          119..122: 2x2 mirrored -> 32x32 Explosion Phase E (huge billowing orange fireball, frames 3..9)
          123..126: 2x2 mirrored -> 32x32 Explosion Phase F (dissolving ember ring & sparks, frames 10..13)
    """
    cmap = {'a': 1, 'b': 2, 'c': 3}

    def encode_bg_tile(grid, tx, ty):
        out = bytearray()
        for y in range(8):
            lo = 0
            hi = 0
            for x in range(8):
                v = grid.get((tx + x, ty + y), 0)
                lo = (lo << 1) | (v & 1)
                hi = (hi << 1) | (v >> 1)
            out.append(lo)
            out.append(hi)
        return bytes(out)

    def make_spear_canvas(variant, f=0):
        """Return dict (x, y) -> 1..3 inside 64x16 (x=0..63, y=0..15)."""
        s = spear_attack_lv7(f)
        g = {}
        if variant == 0:  # stab: 16px fiery thrust streak + full 46px Lv7 spear (butt at x=16, tip at x=61)
            ox = 16
            # Thick fiery thrust streak behind butt & wings
            for i in range(22):
                u = i / 21
                r = 3.2 * (1 - u * 0.78)
                cx = ox + 4 - i * 1.0
                cy = 6.5 + math.sin(i * 0.7) * 0.8
                for dy in range(-4, 5):
                    d = abs(dy)
                    if d <= r:
                        v = 3 if (d < r * 0.38 and u < 0.45) else 2 if (d < r * 0.75 and u < 0.82) else 1
                        xx, yy = round(cx), round(cy) + dy
                        if 0 <= xx < 64 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
            for (x, y), c in s.items():
                xx, yy = ox + x, 6 + y
                if 0 <= xx < 64 and 0 <= yy < 16:
                    g[xx, yy] = cmap[c]
        elif variant == 1:  # fly_out: roaring 22px comet tail + twin wing fire trails + full 46px spear (butt at x=17, tip at x=62)
            ox = 17
            # Main thick tapering blazing comet tail (fills 0..ox+12!)
            for i in range(32):
                u = i / 31
                r = 5.4 * (1 - u * 0.72)
                cx = ox + 12 - i * 0.95
                cy = 6.5 + math.sin(f * 1.6 - i * 0.45) * 1.3
                for dy in range(-6, 7):
                    d = abs(dy)
                    if d <= r:
                        v = 3 if (d < r * 0.35 and u < 0.55) else 2 if (d < r * 0.72 and u < 0.85) else 1
                        xx, yy = round(cx), round(cy) + dy
                        if 0 <= xx < 64 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
            # Twin blazing fire trails peeling off top & bottom swept wings (smooth continuous streaks!)
            for sgn in (-1, 1):
                for i in range(56):
                    u = i / 55
                    r = 2.2 * (1 - u * 0.72)
                    cx = ox + 26 - i * 0.72
                    cy = 6.5 + sgn * (5.0 + u * 0.6 + math.sin(f * 1.8 - i * 0.25) * 0.7)
                    for dy in range(-3, 4):
                        if abs(dy) <= r:
                            v = 3 if (u < 0.30 and abs(dy) < 0.85) else 2 if u < 0.72 else 1
                            xx, yy = round(cx), round(cy) + dy
                            if 0 <= xx < 64 and 0 <= yy < 16:
                                g[xx, yy] = max(g.get((xx, yy), 0), v)
            # Lay full 46px winged spear cleanly on top of comet fire!
            for (x, y), c in s.items():
                xx, yy = ox + x, 6 + y
                if 0 <= xx < 64 and 0 <= yy < 16:
                    g[xx, yy] = cmap[c]
        else:  # fly_ret: full 46px spear (pointing right, butt at x=1, tip at x=46) + roaring return comet wake to the right (x=34..63)!
            ox = 1
            for i in range(44):
                u = i / 43
                r = 5.4 * (1 - u * 0.70)
                cx = ox + 30 + i * 0.78
                cy = 6.5 + math.sin(f * 1.7 + i * 0.28) * 1.2
                for dy in range(-6, 7):
                    d = abs(dy)
                    if d <= r:
                        v = 3 if (d < r * 0.35 and u < 0.52) else 2 if (d < r * 0.74 and u < 0.85) else 1
                        xx, yy = round(cx), round(cy) + dy
                        if 0 <= xx < 64 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
            for sgn in (-1, 1):
                for i in range(44):
                    u = i / 43
                    r = 2.1 * (1 - u * 0.70)
                    cx = ox + 29 + i * 0.78
                    cy = 6.5 + sgn * (5.0 + math.sin(f * 1.8 + i * 0.26) * 0.7)
                    for dy in range(-3, 4):
                        if abs(dy) <= r:
                            v = 3 if (u < 0.32 and abs(dy) < 0.85) else 2 if u < 0.72 else 1
                            xx, yy = round(cx), round(cy) + dy
                            if 0 <= xx < 64 and 0 <= yy < 16:
                                g[xx, yy] = max(g.get((xx, yy), 0), v)
            for (x, y), c in s.items():
                xx, yy = ox + x, 6 + y
                if 0 <= xx < 64 and 0 <= yy < 16:
                    g[xx, yy] = cmap[c]
        return g

    # Pack 3 variants x 4 pixel shifts (0, 2, 4, 6) into 16 tiles each (row-major: row 0 cols 0..7, row 1 cols 0..7)
    spear_bg_bytes = bytearray()
    spear_previews = []
    for variant in range(3):
        base = make_spear_canvas(variant, f=variant % 2)
        spear_previews.append(base)
        for sh in (0, 2, 4, 6):
            # Shift right by `sh` pixels inside 64x16 (for fly_ret shift left/right cleanly within 64px)
            shifted = {}
            for (x, y), v in base.items():
                nx = x + sh - 2
                if 0 <= nx < 64:
                    shifted[nx, y] = v
            for ty in (0, 8):
                for tx in range(0, 64, 8):
                    spear_bg_bytes.extend(encode_bg_tile(shifted, tx, ty))

    # Build 2 animated FX frames (18 tiles each: 109..126)
    def make_standing_flame(f):
        """16x16 tall standing flame pillar behind an enemy (full 16px tall tongues, matching f7.png!)."""
        g = {}
        # Three flickering vertical tongues at x=3, 8, 13 rising from y=15 up to y=0..2!
        specs = [
            (3, 15, 13 if f == 0 else 11, 2.5, -0.5 if f == 0 else 0.6),
            (8, 15, 15 if f == 0 else 14, 3.0, 0.4 if f == 0 else -0.5),
            (13, 15, 11 if f == 0 else 13, 2.4, -0.4 if f == 0 else 0.5),
        ]
        for bx, by, h, r0, sway in specs:
            for j in range(h + 1):
                u = j / h
                r = r0 * (1 - u * 0.78)
                cx = bx + math.sin(u * 3.8 + f * 2.2) * sway * 2.0
                yy = by - j
                for dx in range(-4, 5):
                    d = abs(dx)
                    if d <= r:
                        v = 3 if (u < 0.35 and d < r * 0.45) else 2 if (u < 0.72 and d < r * 0.78) else 1
                        xx = round(cx) + dx
                        if 0 <= xx < 16 and 0 <= yy < 16:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
        # Tiny rising embers near top
        for ex, ey in ([(2, 1), (11, 0), (14, 2)] if f == 0 else [(5, 0), (10, 1), (1, 3)]):
            g.setdefault((ex, ey), 2 if ey == 1 else 1)
        return g

    def make_floor_fire(f):
        """16x8 roaring floor burning path."""
        g = {}
        peaks = [(2, 7), (6, 6), (10, 7), (14, 5)] if f == 0 else [(1, 6), (5, 7), (9, 6), (13, 7)]
        for bx, h in peaks:
            for j in range(h + 1):
                u = j / max(1, h)
                r = 2.4 * (1 - u * 0.75)
                cx = bx + math.sin(u * 3.0 + f * 2.0) * 0.7
                yy = 7 - j
                for dx in range(-3, 4):
                    d = abs(dx)
                    if d <= r:
                        v = 3 if (u < 0.32 and d < r * 0.5) else 2 if u < 0.68 else 1
                        xx = (round(cx) + dx) & 15
                        if 0 <= yy < 8:
                            g[xx, yy] = max(g.get((xx, yy), 0), v)
        return g

    def make_boom_quad(phase, f):
        """Top-left 16x16 quadrant (mirrored X & Y to form a HUGE billowing 32x32 fireball explosion!)
        Center of the 32x32 explosion is at (15.5, 15.5) in quadrant coords!
        phase 0 (D): White-hot blast (frames 0..2) — blazing puffy Color 3 core + bright Color 2 rim
        phase 1 (E): Huge billowing orange fireball (frames 3..9) — fluffy multi-puff cloud; f=1 has dark hollow center!
        phase 2 (F): Dissolving ember ring & sparks (frames 10..13) — round hollow ring of fiery puffs
        """
        g = {}
        cx, cy = 15.5, 15.5
        if phase == 0:  # WHITE-HOT 32x32 BILLOWING BLAST!
            lobes = [
                (15.5, 15.5, 11.5), (10.5, 8.0, 5.2), (7.5, 13.5, 5.0), (14.5, 5.5, 4.4), (5.5, 15.0, 3.8)
            ] if f == 0 else [
                (15.5, 15.5, 12.5), (9.5, 7.5, 5.6), (6.5, 12.8, 5.4), (14.0, 4.8, 4.6), (4.8, 14.5, 4.2)
            ]
            for y in range(16):
                for x in range(16):
                    best = max(lr - math.hypot(x - lx, y - ly) for lx, ly, lr in lobes)
                    if best >= 0:
                        g[x, y] = 3 if best >= 1.7 else 2
        elif phase == 1:  # HUGE BILLOWING ORANGE 32x32 FIREBALL (fluffy round cloud puffs, NO square corners!)
            # Overlapping round cloud puffs arranged radially at varied angles
            puffs = [
                (15.5, 15.5, 11.2), (10.2, 7.2, 5.4), (6.8, 11.8, 5.2),
                (14.8, 4.5, 4.3), (4.5, 15.0, 4.2), (8.8, 14.8, 4.6), (13.2, 9.8, 5.0),
            ] if f == 0 else [
                (15.5, 15.5, 11.8), (9.4, 6.4, 5.6), (5.8, 11.2, 5.4),
                (14.2, 3.8, 4.4), (3.8, 14.8, 4.3), (8.2, 14.2, 4.8), (12.8, 9.2, 5.2),
            ]
            for y in range(16):
                for x in range(16):
                    margins = [lr - math.hypot(x - lx, y - ly) for lx, ly, lr in puffs]
                    best = max(margins)
                    d_center = math.hypot(x - cx, y - cy)
                    if best >= 0:
                        if f == 1 and d_center < 5.6:
                            # Dramatic dark smoke hollow in center (matches f7.png bottom row!)
                            continue
                        # Fluffy puff shading: outer rim = deep orange (1), body = bright orange-gold (2),
                        # inner hot puff centers = cream-white (3) on f=0!
                        if f == 0 and d_center < 6.2:
                            g[x, y] = 3 if (d_center < 4.4 or (x + y) % 2 == 0 and d_center < 5.4) else 2
                        elif best < 1.8:
                            g[x, y] = 1
                        elif f == 0 and best >= 3.3 and d_center < 10.0:
                            g[x, y] = 3 if d_center < 7.8 else 2
                        elif f == 1 and d_center < 7.0:
                            g[x, y] = 1
                        else:
                            # Subtle internal puff shading
                            g[x, y] = 2 if best >= 2.2 else 1
        else:  # DISSOLVING 32x32 ROUND EMBER RING & SCATTERED SPARKS!
            puffs = [
                (9.2, 6.2, 3.5), (5.8, 10.6, 3.4), (13.8, 4.0, 3.0), (4.0, 14.5, 3.0),
            ] if f == 0 else [
                (8.2, 5.2, 2.7), (4.8, 9.8, 2.6), (13.2, 3.2, 2.3), (3.2, 14.2, 2.3),
            ]
            for y in range(16):
                for x in range(16):
                    d_center = math.hypot(x - cx, y - cy)
                    if d_center < (7.8 if f == 0 else 9.2):
                        continue
                    best = max(lr - math.hypot(x - lx, y - ly) for lx, ly, lr in puffs)
                    if best >= 0:
                        if (x * 3 + y * 5 + f) % 4 == 0 and best < 1.1:
                            continue
                        g[x, y] = 2 if (best >= 1.6 and f == 0) else 1
            for ex, ey in ([(5, 5), (2, 8), (8, 2), (11, 1), (1, 12)] if f == 0 else [(4, 4), (1, 7), (7, 1), (10, 0)]):
                g[ex, ey] = 1
        return g

    fx_frames = []
    fx_previews = []
    for f in (0, 1):
        buf = bytearray()
        sf = make_standing_flame(f)
        ff = make_floor_fire(f)
        b0 = make_boom_quad(0, f)
        b1 = make_boom_quad(1, f)
        b2 = make_boom_quad(2, f)
        fx_previews.append((sf, ff, b0, b1, b2))
        # 109..112: standing flame (2x2 row-major: (0,0),(8,0),(0,8),(8,8))
        for ty in (0, 8):
            for tx in (0, 8):
                buf.extend(encode_bg_tile(sf, tx, ty))
        # 113..114: floor fire (2x1: (0,0),(8,0))
        for tx in (0, 8):
            buf.extend(encode_bg_tile(ff, tx, 0))
        # 115..126: 3 explosion phases x 4 tiles (2x2 row-major: (0,0),(8,0),(0,8),(8,8))
        for bq in (b0, b1, b2):
            for ty in (0, 8):
                for tx in (0, 8):
                    buf.extend(encode_bg_tile(bq, tx, ty))
        assert len(buf) == 18 * 16
        fx_frames.append(bytes(buf))

    return bytes(spear_bg_bytes), fx_frames[0], fx_frames[1], spear_previews, fx_previews


def render_bg_preview(spear_previews, fx_previews, out_path):
    BG = (16, 48, 64)
    PAL6 = {1: (208, 64, 16), 2: (248, 160, 24), 3: (248, 248, 232)}
    im = Image.new('RGB', (220, 150), BG)
    px = im.load()

    def blit(g, ox, oy, fx=False, fy=False, w=16, h=16):
        for (x, y), v in g.items():
            if v == 0:
                continue
            xx = ox + (w - 1 - x if fx else x)
            yy = oy + (h - 1 - y if fy else y)
            if 0 <= xx < im.width and 0 <= yy < im.height:
                px[xx, yy] = PAL6[v]

    # Row 1: stab, fly_out, fly_ret (each 64x16)
    for i, sp in enumerate(spear_previews):
        blit(sp, 6 + i * 70, 8, w=64, h=16)

    # Row 2 & 3: Frame A and Frame B of standing flame, floor fire, and FULL 32x32 mirrored explosions D, E, F!
    for f, (sf, ff, b0, b1, b2) in enumerate(fx_previews):
        y0 = 36 + f * 52
        blit(sf, 8, y0 + 8)
        blit(ff, 32, y0 + 16, w=16, h=8)
        blit(ff, 48, y0 + 16, fx=True, w=16, h=8)
        for k, bq in enumerate((b0, b1, b2)):
            bx = 76 + k * 44
            blit(bq, bx, y0, fx=False, fy=False)
            blit(bq, bx + 16, y0, fx=True, fy=False)
            blit(bq, bx, y0 + 16, fx=False, fy=True)
            blit(bq, bx + 16, y0 + 16, fx=True, fy=True)

    im.resize((im.width * 3, im.height * 3), 0).save(out_path)


def build_all():
    held = {}
    strokes = {}
    for lv in range(1, 8):
        # 1. Held Upright (t_7.png exact silhouette!)
        for f in (0, 1):
            s = spear_base(lv, f)
            u = upright(s)
            y_shift = 9 if lv != 6 else 5
            u = {(x, y + y_shift): c for (x, y), c in u.items() if y + y_shift <= 10}
            # Allow up to 6 sprites total (3 in HAND, up to 3 in PALM)
            sp, rst, rfi = pack_picture(u, 6, prefer_tip_up=True)
            if rst > 0 or rfi > 0:
                u = trim_to_sprites(u, sp)
            held[(lv, f'up{f}')] = (u, sp, rst, rfi)

        # 2. Held Horizontal Forward (pointing right from hand)
        s = spear_base(lv, 0)
        fwd = {(x - 10, y - 1): c for (x, y), c in s.items()}
        if lv == 7:
            fwd = clamp_y(fwd, -8, 7)
        sp, rst, rfi = pack_picture(fwd, 6, prefer_tip_right=True)
        if rst > 0 or rfi > 0:
            # Keep blade tip & rear blade (lv 6) 100% intact!
            fwd_trim = {}
            for (x, y), c in fwd.items():
                # On lv 5-6 shorten bare pole slightly by 3px on horizontal carry so steel fits in 2 sprites (16px)
                # leaving 4 full sprites for the blazing fire blade + tongues + rear blade!
                if lv in (5, 6) and x < -7 and c in '123':
                    continue
                if lv in (1, 2, 5) and x < -5 and c in 'abc':
                    fwd_trim[x, y] = '3'
                elif lv in (3, 4) and x < 5 and c in 'abc':
                    fwd_trim[x, y] = '3'
                elif lv == 6 and 0 <= x <= 4 and c in 'abc':
                    fwd_trim[x, y] = '3'
                elif lv == 7 and x < -5 and c in 'abc':
                    fwd_trim[x, y] = '2'
                else:
                    fwd_trim[x, y] = c
            sp, rst, rfi = pack_picture(fwd_trim, 6, prefer_tip_right=True)
            if rst > 0 or rfi > 0:
                fwd_trim = trim_to_sprites(fwd_trim, sp)
            fwd = fwd_trim
        held[(lv, 'fwd')] = (fwd, sp, rst, rfi)

        # 3. Held Horizontal Backward (pointing left from hand)
        bck = flip_x(fwd)
        sp, rst, rfi = pack_picture(bck, 6)
        if rst > 0 or rfi > 0:
            bck = trim_to_sprites(bck, sp)
        held[(lv, 'back')] = (bck, sp, rst, rfi)

        # 4. Held Down (pointing down from hand)
        dn = down_rot(s)
        dn = {(x, y - 10): c for (x, y), c in dn.items()}
        sp, rst, rfi = pack_picture(dn, 6, prefer_tip_down=True)
        if rst > 0 or rfi > 0:
            dn = trim_to_sprites(dn, sp)
        held[(lv, 'dn')] = (dn, sp)

        # 5. Strokes (STROKE slot, up to 10 sprites, origin = hero feet!)
        # ALL 7 levels use the FULL-SIZE 44..46px horizontal spear held right in his hands (ZERO gap!)
        s0 = spear_attack(lv, 0)
        s1 = spear_attack(lv, 1)
        # Wind-up: full spear pulled back through his hands
        wind = {(x - 18, y - 8): c for (x, y), c in s0.items()}
        sp, rst, rfi = pack_picture(wind, 8, prefer_tip_right=True)
        if rst > 0 or rfi > 0:
            wind = trim_to_sprites(wind, sp)
        strokes[(lv, 'wind')] = (wind, sp)

        # Poke: FULL 44..46px spear thrust straight through both hands (butt at -2, tip at +43..45!)
        poke = {(x - 2, y - 9): c for (x, y), c in s0.items()}
        if lv in (3, 4):
            poke = {q: ('a' if q[0] >= 22 and c == '1' else c) for q, c in poke.items()}
        sp, rst, rfi = pack_picture(poke, 8, prefer_tip_right=True)
        if rst > 0 or rfi > 0:
            poke = trim_to_sprites(poke, sp)
        strokes[(lv, 'poke')] = (poke, sp)

        # Flying Spear: FULL spear + streak in OAM (for boss fights & arms.pixels!)
        for f, sf in ((0, s0), (1, s1)):
            fly = add_streak(sf, lv, f=f, length=(10 + lv if lv < 7 else 18), comet=(lv >= 5))
            if lv in (3, 4):
                fly = {q: ('a' if q[0] >= 22 and c == '1' else c) for q, c in fly.items()}
            fly = {(x - 22, y + 6): c for (x, y), c in fly.items()}
            fly = clamp_y(fly, -2, 13)
            sp, rst, rfi = pack_picture(fly, 10, prefer_tip_right=True)
            if rst > 0 or rfi > 0:
                fly = trim_to_sprites(fly, sp)
            strokes[(lv, f'fly{f}')] = (fly, sp)

        # Up & Down pokes with full-size spear
        up_s = add_vert_streak(upright(s0), lv, up=True)
        up_s = {(x, y - 10): c for (x, y), c in up_s.items()}
        sp, rst, rfi = pack_picture(up_s, 9, prefer_tip_up=True)
        if rst > 0 or rfi > 0:
            up_s = trim_to_sprites(up_s, sp)
        strokes[(lv, 'up')] = (up_s, sp)

        dn_s = add_vert_streak(down_rot(s0), lv, up=False)
        dn_s = {(x, y - 16): c for (x, y), c in dn_s.items()}
        sp, rst, rfi = pack_picture(dn_s, 9, prefer_tip_down=True)
        if rst > 0 or rfi > 0:
            dn_s = trim_to_sprites(dn_s, sp)
        strokes[(lv, 'down')] = (dn_s, sp)

    return held, strokes


def render_preview(held, strokes, icon_16, big_32, out_path):
    BG = (16, 48, 64)
    im = Image.new('RGB', (7 * 72, 260), BG)
    px = im.load()

    def draw_g(g, ox, oy):
        for (x, y), c in g.items():
            xx, yy = ox + x, oy + y
            if 0 <= xx < im.width and 0 <= yy < im.height:
                px[xx, yy] = PREVIEW_COL[c]

    for lv in range(1, 8):
        cx = (lv - 1) * 72 + 36
        # Row 1: Upright held
        draw_g(held[(lv, 'up0')][0], cx, 42)
        # Row 2: Horizontal held
        draw_g(held[(lv, 'fwd')][0], cx - 6, 82)
        # Row 3: Poke with streak
        draw_g(strokes[(lv, 'poke')][0], cx - 26, 130)
        # Row 4: Flying spear (with comet on Lv 7!)
        draw_g(strokes[(lv, 'fly0')][0], cx + 8, 165)
        # Row 5: Up poke
        draw_g(strokes[(lv, 'up')][0], cx - 12, 245)

    # Bottom right: UI 16x16 icon and 32x32 big picture
    ui_cols = {0: (24, 32, 48), 1: (12, 12, 24), 2: (144, 176, 216), 3: (248, 248, 248)}
    for (x, y), v in icon_16.items():
        px[10 + x, 200 + y] = ui_cols[v]
    for y in range(32):
        for x in range(32):
            v = big_32.get((x, y), 0)
            px[40 + x, 200 + y] = ui_cols[v]

    im.resize((im.width * 3, im.height * 3), 0).save(out_path)


# The fire he trails while he flies to his spear: two pictures of 24x16, three sprites, his side on the right.
RUSH_STREAK = ("""
........................
........................
.................11.....
...........11..1112211..
.....11..11222222222222.
.........222222333333332
..1112222222333333333333
.11222222333333333333333
111222223333333333333333
...112222222333333333333
......11122222223333333.
...11.....1122222222222.
.............111..11221.
.........11.............
........................
........................
""", """
........................
.............11.........
........11.....1111.....
...........111222222211.
....1112.222222222333322
.......22222223333333333
11.112222233333333333333
..1222222223333333333333
.11112222222233333333333
.....1112222222333333333
.11.......12222222223332
.......11...11222222211.
................1111....
............11..........
........................
........................
""")


def rush_streak():
    out = bytearray()
    for text in RUSH_STREAK:
        rows = text.split()
        assert len(rows) == 16 and all(len(r) == 24 for r in rows), [len(r) for r in rows]
        for x in (16, 8, 0):
            for r in rows:
                cell = [0 if c == '.' else int(c) for c in r[x:x + 8]]
                for plane in (1, 2):
                    out.append(sum(bool(c & plane) << 7 - i for i, c in enumerate(cell)))
    return bytes(out)


def hex_lines(data, per_line=64):
    h = data.hex().upper()
    return '\n'.join('    ' + h[i:i + per_line * 2] for i in range(0, len(h), per_line * 2))


def build_blood_art():
    """Return Blood source string for the generated art constants & tables."""
    held, strokes = build_all()
    icon_16, big_32 = build_ui_art()

    # 1. Floor pickup icon (16x16 -> 4 tiles column-first: (0,0),(0,8),(8,0),(8,8)) + white version
    def tile_8x8(grid, tx, ty, white=False):
        out = bytearray()
        for y in range(8):
            lo = 0
            hi = 0
            for x in range(8):
                v = grid.get((tx + x, ty + y), 0)
                if white and v > 0:
                    v = 3 if v > 1 else 1
                lo = (lo << 1) | (v & 1)
                hi = (hi << 1) | (v >> 1)
            out.append(lo)
            out.append(hi)
        return bytes(out)

    icon_norm = b''.join(tile_8x8(icon_16, tx, ty, False) for tx in (0, 8) for ty in (0, 8))
    icon_white = b''.join(tile_8x8(icon_16, tx, ty, True) for tx in (0, 8) for ty in (0, 8))

    # 2. UI masks (2 bits per pixel packed? Simpler: 1 byte per 4 pixels -> 64B slot, 96B rack, 256B big!)
    # Values: 0=keep slab, 1=black outline (color 0), 2=mid (color 2), 3=bright (color 3)
    def pack_mask(grid, w, h, oy=0):
        out = bytearray()
        for y in range(h):
            for x in range(0, w, 4):
                b = 0
                for k in range(4):
                    v = grid.get((x + k, y - oy), 0)
                    b = (b << 2) | (v & 3)
                out.append(b)
        return bytes(out)

    ui_slot_mask = pack_mask(icon_16, 16, 16, oy=0)
    ui_rack_mask = pack_mask(icon_16, 16, 24, oy=4)  # rack sits 4px (half a tile) lower!
    ui_big_mask = pack_mask(big_32, 32, 32, oy=0)

    # 3. Held pictures: 7 levels * 5 poses (up0, up1, fwd, back, dn) * 2 parts (A=sprites[:3], B=sprites[3:6])
    #    PALETTE indices: STEEL=4 (HERO_PALETTES[3]), FIRE=3 (HERO_PALETTES[2])
    held_tiles = bytearray()
    held_meta = []   # (tile_byte_offset, count, [(y, x, tile_idx, pal), ...])
    HELD_POSES = ['up0', 'up1', 'fwd', 'back', 'dn']
    for lv in range(1, 8):
        for pose in HELD_POSES:
            g = held[(lv, pose)][0]
            sprites = held[(lv, pose)][1]
            # Encode sprites with de-duplication per layer across the WHOLE pose (parts A & B together)
            prior_st = []
            prior_fi = []
            encoded = []
            for sx, sy, is_fire in sprites:
                prior = prior_fi if is_fire else prior_st
                tbytes = encode_sprite_tile(g, sx, sy, is_fire, prior)
                prior.append((sx, sy))
                encoded.append((sx, sy, is_fire, tbytes))
            for part_idx, chunk in enumerate((encoded[:3], encoded[3:6])):
                off = len(held_tiles)
                slist = []
                for k, (sx, sy, is_fire, tbytes) in enumerate(chunk):
                    held_tiles.extend(tbytes)
                    pal = 3 if is_fire else 4
                    slist.append((sy & 255, sx & 255, k * 2, pal))
                held_meta.append((off, len(chunk), slist))

    # 4. Stroke & flight pictures: 7 levels * 6 poses (wind, poke, fly0, fly1, up, down)
    stroke_tiles = bytearray()
    stroke_meta = []  # (tile_byte_offset, count, firm_count, [(y, x, tile_idx, pal), ...])
    STROKE_POSES = ['wind', 'poke', 'fly0', 'fly1', 'up', 'down']
    for lv in range(1, 8):
        for pose in STROKE_POSES:
            g, sprites = strokes[(lv, pose)]
            prior_st = []
            prior_fi = []
            off = len(stroke_tiles)
            slist = []
            for k, (sx, sy, is_fire) in enumerate(sprites):
                prior = prior_fi if is_fire else prior_st
                tbytes = encode_sprite_tile(g, sx, sy, is_fire, prior)
                prior.append((sx, sy))
                stroke_tiles.extend(tbytes)
                pal = 3 if is_fire else 4
                slist.append((sy & 255, sx & 255, k * 2, pal))
            # Core spear sprites (blade + shaft) come first; trailing fire streak/comet yields in crowds!
            firm = min(len(sprites), 2)
            stroke_meta.append((off, len(sprites), firm, slist))

    bg_spear_lo, bg_spear_hi, bg_fx_a, bg_fx_b, _, _ = build_bg_art_all()

    lines = [
        '// ---- generated by work/weapons/spear_art.py ----',
        '',
        'const UI_ICON_NORM_HEX: str = """',
        hex_lines(icon_norm, 32),
        '    """',
        'const UI_ICON_WHITE_HEX: str = """',
        hex_lines(icon_white, 32),
        '    """',
        'const UI_SLOT_MASK_HEX: str = """',
        hex_lines(ui_slot_mask, 32),
        '    """',
        'const UI_RACK_MASK_HEX: str = """',
        hex_lines(ui_rack_mask, 32),
        '    """',
        'const UI_BIG_MASK_HEX: str = """',
        hex_lines(ui_big_mask, 32),
        '    """',
        '',
        'const HELD_TILES_HEX: str = """',
        hex_lines(bytes(held_tiles), 48),
        '    """',
        '',
        'const STROKE_TILES_HEX: str = """',
        hex_lines(bytes(stroke_tiles), 48),
        '    """',
        'const RUSH_TILES_HEX: str = """',
        hex_lines(rush_streak(), 48),
        '    """',
        '',
    ]
    # Emit compact metadata arrays for held (70 entries) and strokes (42 entries):
    # Held meta: [tile_off_lo, tile_off_hi, count] * 70, plus flat list bytes
    h_meta_bytes = bytearray()
    h_list_bytes = bytearray()
    for off, cnt, slist in held_meta:
        h_meta_bytes.extend([off & 255, (off >> 8) & 255, cnt])
        for y, x, t, pal in slist:
            h_list_bytes.extend([y, x, t, pal])
    s_meta_bytes = bytearray()
    s_list_bytes = bytearray()
    for off, cnt, firm, slist in stroke_meta:
        s_meta_bytes.extend([off & 255, (off >> 8) & 255, cnt, firm])
        for y, x, t, pal in slist:
            s_list_bytes.extend([y, x, t, pal])

    lines += [
        'const HELD_META_HEX: str = """',
        hex_lines(bytes(h_meta_bytes), 48),
        '    """',
        'const HELD_LISTS_HEX: str = """',
        hex_lines(bytes(h_list_bytes), 48),
        '    """',
        'const STROKE_META_HEX: str = """',
        hex_lines(bytes(s_meta_bytes), 48),
        '    """',
        'const STROKE_LISTS_HEX: str = """',
        hex_lines(bytes(s_list_bytes), 48),
        '    """',
        '',
        'const BG_SPEAR_LO_HEX: str = """',
        hex_lines(bg_spear_lo, 48),
        '    """',
        'const BG_SPEAR_HI_HEX: str = """',
        hex_lines(bg_spear_hi, 48),
        '    """',
        'const BG_FX_A_HEX: str = """',
        hex_lines(bg_fx_a, 48),
        '    """',
        'const BG_FX_B_HEX: str = """',
        hex_lines(bg_fx_b, 48),
        '    """',
    ]
    print(f'Art sizes: held_tiles={len(held_tiles)}B, stroke_tiles={len(stroke_tiles)}B, bg_lo={len(bg_spear_lo)}B, bg_hi={len(bg_spear_hi)}B, bg_fx={len(bg_fx_a)*2}B')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    import sys
    held, strokes = build_all()
    icon_16, big_32 = build_ui_art()
    _, _, _, sp_prev, fx_prev = build_bg_art_lv7()
    render_bg_preview(sp_prev, fx_prev, '/tmp/lv7_bg_preview.png')
    print('Saved /tmp/lv7_bg_preview.png')
    for lv in range(1, 8):
        print(
            f'Lv {lv}: '
            f'up={len(held[(lv,"up0")][1])}(rem={held[(lv,"up0")][2]},{held[(lv,"up0")][3]}) '
            f'fwd={len(held[(lv,"fwd")][1])}(rem={held[(lv,"fwd")][2]},{held[(lv,"fwd")][3]}) '
            f'dn={len(held[(lv,"dn")][1])} | '
            f'wind={len(strokes[(lv,"wind")][1])} '
            f'poke={len(strokes[(lv,"poke")][1])} '
            f'fly={len(strokes[(lv,"fly0")][1])} '
            f'up={len(strokes[(lv,"up")][1])} '
            f'down={len(strokes[(lv,"down")][1])}'
        )
    render_preview(held, strokes, icon_16, big_32, '/tmp/spear_art_preview.png')
    print('Saved /tmp/spear_art_preview.png')
    if '--write' in sys.argv:
        art_src = build_blood_art()
        target = Path('knight_spear.blood')
        marker = '// ---- generated by work/weapons/spear_art.py ----'
        src = target.read_text()
        assert marker in src, 'Marker missing in knight_spear.blood'
        target.write_text(src.split(marker)[0] + art_src)
        print('Updated knight_spear.blood')
