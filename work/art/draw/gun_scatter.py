"""Art generator for Scatter (weapon 9, the steel-barrelled shotgun).

    python3 gun_scatter.py [preview.png]   renders visual inspection sheets
    python3 gun_scatter.py --write         writes art into knight_gun_scatter.blood,
                                           knight_weapons.blood, and knight_ui.blood

Generates:
  1. Held gun sprites for ALL 7 levels (I..VII), 3 directions (right, up, down),
     3 animation states (0=rest, 1=firing white-hot kicked back, 2=cooling),
     each <= 3 sprites of 8x16 (<= 4 limit, zero PALM overlap, zero crowd loss!).
     - I:   One short steel tube, brass grip
     - II:  Wide flared mouth, twin steel bands
     - III: Two steel barrels side by side
     - IV:  Two ribbed steel barrels
     - V:   Three steel barrels, middle one sticking out
     - VI:  Three steel barrels with spiked mouths
     - VII: Four blackened steel barrels in a spiked iron crown with white-hot
            mouths that blow open when it fires (NO dragon!)
  2. Blast BG tiles (8 tiles of 8x8 each, VRAM bank 0 tiles 74..81):
     - 4 tiers (I-II: 1 tongue, III-IV: 2 tongues, V-VI: 3-tongue wall of fire,
       VII: enormous roar) x 3 active stages (0=burst, 1=peak, 2=billow) x 2 dirs (H, V)
     - 2 shared cooling stages (3=breaking plumes, 4=rising ash wisps) x 2 dirs (H, V)
     Total: 28 sets x 128 B = 3,584 B
  3. OBJ sprite sheet (18 sprites of 8x16 = 576 B, VRAM bank 1 tiles 82..117):
     - 0,1: white-hot nozzle core (H, V)
     - 2,3: thick leading shock wavefront (H, V)
     - 4,5: huge 16x16 crit burst star + thick expanding fireburst (NO thin rings!)
     - 6,7: blazing banking coals (2 frames)
     - 8,9: chunky flying ember coals (2 frames)
     - 10,11: cooling smoke/ash puffs (2 frames)
     - 12,13: Level VII burning floor flames (2 lively animated frames)
     - 14..17: thick sprite-only fallback cone pieces (H mid/mouth, V mid/mouth)
  4. UI art (weapon 9 only):
     - 16x16 floor icon (ICON_SCATTER_EMBER)
     - 16x16 rack slot on dithered slab (SLOTS_HEX[9])
     - 32x32 big plinth / card / shelf picture on dithered slab (BIG_HEX[9], CARD_ART_HEX[9])
     - 16x16 HUD arm icon (ARMS_HEX[9])
"""
import math, os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../..")
SCATTER_BLOOD = os.path.join(ROOT, "knight_gun_scatter.blood")
WEAPONS_BLOOD = os.path.join(ROOT, "knight_weapons.blood")
UI_BLOOD = os.path.join(ROOT, "knight_ui.blood")


# ==============================================================================
# Helpers
# ==============================================================================

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w), np.uint8)

    def dot(self, x, y, c):
        xi, yi = int(math.floor(x + 0.5)), int(math.floor(y + 0.5))
        if 0 <= xi < self.w and 0 <= yi < self.h:
            self.a[yi, xi] = c
        return self

    def blob(self, cx, cy, rx, ry, c, ang=0.0):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for y in range(self.h):
            for x in range(self.w):
                dx, dy = x - cx, y - cy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / max(rx, 0.3)) ** 2 + (v / max(ry, 0.3)) ** 2 <= 1.0:
                    if c == 0 or c > self.a[y, x]:
                        self.a[y, x] = c
        return self

    def tongue(self, x0, y0, x1, y1, r, bend=0.0, core=1.0, top=3):
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for c, k, far in ((1, 1.0, 1.0), (2, 0.72, 0.85), (3, 0.40 * core, 0.64)):
            if c > top or k * r < 0.45:
                continue
            for t in np.linspace(0.0, far, 36):
                b = math.sin(t * math.pi) * bend
                rad = ((1.0 - t / far) ** 0.70) * r * k + 0.35
                self.blob(x0 + (x1 - x0) * t + nx * b, y0 + (y1 - y0) * t + ny * b, rad, rad, c)
        return self

    def tile8(self, tx, ty):
        return self.a[ty * 8 : ty * 8 + 8, tx * 8 : tx * 8 + 8].copy()


def rot_up_8(tile):
    """Rotate a right-pointing 8x8 tile 90 deg CCW so right -> up."""
    return np.rot90(tile, 1).copy()


def outline_dark(arr):
    h, w = arr.shape
    out = arr.copy()
    for y in range(h):
        for x in range(w):
            if arr[y, x] >= 2:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and arr[ny, nx] == 0:
                        out[y, x] = 1
                        break
    return out


def encode_2bpp_8x8(tile):
    out = bytearray()
    for y in range(8):
        lo = hi = 0
        for x in range(8):
            v = int(tile[y, x]) & 3
            lo = (lo << 1) | (v & 1)
            hi = (hi << 1) | ((v >> 1) & 1)
        out.append(lo)
        out.append(hi)
    return bytes(out)


def encode_2bpp_8x16(spr):
    return encode_2bpp_8x8(spr[0:8, :]) + encode_2bpp_8x8(spr[8:16, :])


def hex_block(data, per_line=32):
    hx = data.hex().upper()
    lines = [hx[i : i + per_line * 2] for i in range(0, len(hx), per_line * 2)]
    return "\n".join("    " + l for l in lines)


# ==============================================================================
# 1. HELD GUN SPRITES — ALL 7 LEVELS x 3 DIRECTIONS x 3 STATES (<= 3 sprites!)
# ==============================================================================
# Palette values in sprite tuples:
#   FIRE_PAL = 3  (HERO_PALETTES[2]: warm amber/gold/cream brass grip)
#   STEEL_PAL = 4 (HERO_PALETTES[3]: dark navy/steel-blue/white steel barrels)
FIRE_PAL = 3
STEEL_PAL = 4

# Brass stock (8x16, covers x=0..7 of sprite 0, exact match to STOCK2 cols 3..10!)
BRASS_STOCK_R = [
    "........",
    "........",
    "........",
    "........",
    "........",
    ".1111111",
    "12222222",
    "13333322",
    "13222222",
    "12211112",
    "1221.112",
    "1221..11",
    "1221....",
    ".111....",
    "........",
    "........",
]

# Brass grip for UP aim (8x16, chunky vertical brass grip matching spo.png!)
BRASS_STOCK_U = [
    "...12321",
    "...12321",
    "...12321",
    "...12321",
    "..122321",
    ".1223321",
    "12233221",
    "1233221.",
    "122221..",
    "12221...",
    ".111....",
    "........",
    "........",
    "........",
    "........",
    "........",
]

# Brass grip for DOWN aim (8x16, chunky vertical brass grip matching spo.png!)
BRASS_STOCK_D = [
    "........",
    "........",
    "........",
    "........",
    "........",
    ".111....",
    "12221...",
    "122221..",
    "1233221.",
    "12233221",
    ".1223321",
    "..122321",
    "...12321",
    "...12321",
    "...12321",
    "...12321",
]


def parse_grid(rows_str):
    a = np.zeros((len(rows_str), len(rows_str[0])), np.uint8)
    for y, r in enumerate(rows_str):
        for x, ch in enumerate(r):
            if ch in "123":
                a[y, x] = int(ch)
    return a


def draw_barrel(g, y, h, x0, x1, flare=0, hot=False, band=(), hole=True, dark=False):
    """Exact port of approved guns.py barrel(), with optional blackened-steel mode for lv7."""
    for x in range(x0, x1 + 1):
        f = max(0, flare - (x1 - x)) if flare else 0
        H = h + 2 * f
        for q in range(y - 1 - f, y + h + 1 + f):
            if not (0 <= q < 16):
                continue
            d = q - (y - f)
            if dark:
                c = 1 if (d < 0 or d >= H) else (2 if d == 0 else 1)
            else:
                c = 1 if (d < 0 or d >= H) else (3 if d == (1 if H > 4 else 0) else 2)
            if x in band and 0 <= d < H:
                c = 3 if d < H // 2 else 2
            if (x - 1 in band or x + 1 in band) and 0 <= d < H:
                c = 1
            if x >= x1 - 1 and 0 <= d < H:
                c = 3
            if hole and x1 - 2 <= x < x1 and 0 < d < H - 1:
                c = 3 if hot else 1
            if x == x1 and (d in (0, H - 1)):
                c = 1 if h > 3 else 3
            g[q, x] = c


def make_barrel_block_r(lv, k=0):
    """Build the 16x16 steel barrel block (local x=0..15 -> canvas x=11..26) for level 1..7, state k=0,1,2.
    k=0: rest, k=1: firing (white-hot mouths / crown blown open), k=2: cooling.
    Returns (grid_16x16, front_pal) where front_pal is STEEL_PAL (or FIRE_PAL on lv7 k=1 open roar!).
    """
    hot = k == 1
    cool = k == 2
    g = np.zeros((16, 16), np.uint8)
    front_pal = STEEL_PAL

    if lv == 1:
        # I: One short steel tube with 1 band
        draw_barrel(g, 6, 5, 0, 13, flare=1, hot=hot, band=(4,))
        if cool:
            g[7:10, 11:13] = 2
    elif lv == 2:
        # II: Wide flared mouth, 2 bands
        draw_barrel(g, 6, 5, 0, 15, flare=3, hot=hot, band=(4, 7))
        if cool:
            g[6:11, 13:15] = 2
    elif lv == 3:
        # III: Two barrels side by side, 1 band
        draw_barrel(g, 2, 5, 0, 15, flare=1, hot=hot, band=(4,))
        draw_barrel(g, 9, 5, 0, 15, flare=1, hot=hot, band=(4,))
        if cool:
            g[3:6, 13:15] = 2
            g[10:13, 13:15] = 2
    elif lv == 4:
        # IV: Two ribbed steel barrels (3 bands -> unmistakable ribbed steel!)
        draw_barrel(g, 2, 5, 0, 15, flare=1, hot=hot, band=(3, 7, 11))
        draw_barrel(g, 9, 5, 0, 15, flare=1, hot=hot, band=(3, 7, 11))
        if cool:
            g[3:6, 13:15] = 2
            g[10:13, 13:15] = 2
    elif lv == 5:
        # V: Three steel barrels, middle one sticking out!
        for y in (1, 6, 11):
            x1 = 15 if y == 6 else 13
            draw_barrel(g, y, 4, 0, x1, flare=0, hot=hot, band=(4,))
            if cool:
                g[y + 1 : y + 3, x1 - 2 : x1] = 2
    elif lv == 6:
        # VI: Three steel barrels, 2 bands, spiked mouths!
        for y in (1, 6, 11):
            x1 = 15 if y == 6 else 13
            draw_barrel(g, y, 4, 0, x1, flare=0, hot=hot, band=(4, 9))
            if cool:
                g[y + 1 : y + 3, x1 - 2 : x1] = 2
        # Sharp steel spikes projecting from top & bottom mouths (matching guns.py lv=6!)
        for y in (1, 11):
            g[y + 1, 14] = 3
            g[y + 2, 14] = 3
            g[y + 1 if y > 5 else y + 2, 15] = 3
            g[y, 14] = 1
            g[y + 3, 14] = 1
    else:
        # VII: Four SOLID BLACK steel barrels with one crisp light edge each,
        # wrapped in ONE THICK IRON CROWN RING with FOUR BIG FORWARD SPIKES
        # and clear WHITE-HOT MOUTHS that blow open when it fires! (NO dragon!)
        # Fewer, bigger shapes so it reads unmistakably at 1x right beside VI!
        #
        # 4 solid black barrels (x=0..8), NO vertical straps/comb bars:
        #   B1: y=1..3 (light edge y=1, solid black y=2..3)
        #   B2: y=4..6 (light edge y=4, solid black y=5..6)
        #   clean dark breech channel y=7..8
        #   B3: y=9..11 (light edge y=9, solid black y=10..11)
        #   B4: y=12..14 (light edge y=12, solid black y=13..14)
        for top_y, b1, b2 in ((1, 2, 3), (4, 5, 6), (9, 10, 11), (12, 13, 14)):
            g[top_y, 0:9] = 2      # ONE crisp steel light edge along each barrel
            g[b1, 0:9] = 1         # solid black steel barrel body
            g[b2, 0:9] = 1         # solid black steel barrel body
        g[7:9, 0:9] = 1            # solid dark breech uniting upper & lower pairs
        g[1:15, 0] = 1             # clean dark rear outline

        # ONE THICK IRON CROWN RING wrapping all 4 barrels (x=8..11):
        # Heavy continuous vertical iron collar: dark rim (x=8), thick steel band (x=9..10), dark inner edge (x=11)
        g[1:15, 8] = 1
        g[1:15, 9] = 2
        g[1:15, 10] = 2
        g[1:15, 11] = 1
        # Crisp bright bevel highlight along the iron ring so it reads as solid forged iron
        g[2:4, 9] = 3
        g[6:10, 9] = 3
        g[12:14, 9] = 3

        if hot:
            # BLOWN OPEN WHITE-HOT CROWN (k=1 firing!):
            # Thick iron ring stays STEEL, big top & bottom crown spikes flare wide open,
            # and the white-hot maw blows open in a jagged blazing semicircle (not a flat box)!
            front_pal = STEEL_PAL
            # Top flared big iron spike pointing forward & slightly up (y=0..1, x=9..15)
            g[0, 9] = 1; g[0, 10:12] = 2; g[0, 12:16] = 3
            g[1, 10:13] = 2; g[1, 13:15] = 3; g[1, 15] = 1
            # Bottom flared big iron spike pointing forward & slightly down (y=14..15, x=9..15)
            g[15, 9] = 1; g[15, 10:12] = 2; g[15, 12:16] = 3
            g[14, 10:13] = 2; g[14, 13:15] = 3; g[14, 15] = 1
            # Blown-open white-hot blazing furnace maw (y=2..13, x=11..15) with iron jaws at top/bottom
            g[2:14, 11] = 2
            g[2:14, 12:15] = 3
            g[4:12, 15] = 3
            g[2, 11] = 1; g[13, 11] = 1
            g[3, 15] = 2; g[12, 15] = 2
        else:
            # Rest (k=0) or Cooling (k=2):
            # 4 BIG CHUNKY FORWARD-POINTING IRON SPIKES (2-px thick bases, sharp white tips at x=15):
            #   Spike 1 (top crown):    y=0..1, x=10..15
            #   Spike 2 (upper-mid):    y=4..5, x=11..15 (between mouth 1 & mouth 2!)
            #   Spike 3 (lower-mid):    y=10..11, x=11..15 (between mouth 3 & mouth 4!)
            #   Spike 4 (bottom crown): y=14..15, x=10..15
            # Clear WHITE-HOT MOUTHS (2x2 solid bright blocks) glowing inside the crown:
            #   Mouth 1: y=2..3, x=11..13
            #   Mouth 2: y=6..7, x=11..13
            #   Mouth 3: y=8..9, x=11..13
            #   Mouth 4: y=12..13, x=11..13
            # Wait: separate M2 (y=6) & M3 (y=9) with a dark bar at y=7..8 so all 4 mouths count cleanly!
            # Mouths (clear 2-px tall or 2x2 white-hot openings):
            #   Mouth 1: y=2..3, x=11..13
            #   Mouth 2: y=6..7, x=11..12 (or y=6, x=11..13) -> put Spike 2 at y=4..5, dark center at y=7..8,
            #   let's align 4 big spikes cleanly at y=0..1, y=5..6 (Wait: center is y=7..8!).
            # Even cleaner: 4 symmetric big spikes at y=0..1, y=6..7 (Wait: 6..7 & 8..9 touch!).
            # Exact symmetric spacing for 4 BIG spikes + 4 CLEAR white-hot mouths across y=0..15:
            #   y=0..1:  BIG SPIKE 1 (top, x=10..15)
            #   y=2..3:  WHITE-HOT MOUTH 1 (x=11..13, solid white 3x2!)
            #   y=4:     thin dark rim (x=11..12)
            #   y=5..6:  WHITE-HOT MOUTH 2 (x=11..13, solid white 3x2!)
            #   y=7..8:  CENTER IRON CROWN DOUBLE-SPIKE? No, user asked for FOUR big spikes pointing forward:
            #            Put Spike 2 at y=4 (base y=4..5 at x=11..12 -> tip y=4 at x=14..15)
            #            and Spike 3 at y=11 (base y=10..11 at x=11..12 -> tip y=11 at x=14..15)!
            #   Let's check every row y=0..15!
            #     y=0:  . . . . . . . . . 1 2 2 3 3 3 1   <- BIG SPIKE 1 (top!)
            #     y=1:  1 2 2 2 2 2 2 2 1 2 2 2 3 3 1 .   <- B1 top + SPIKE 1 base
            #     y=2:  1 1 1 1 1 1 1 1 1 3 2 3 3 3 1 .   <- B1 black + MOUTH 1 (3x2 white!)
            #     y=3:  1 1 1 1 1 1 1 1 1 3 2 3 3 2 1 .   <- B1 black + MOUTH 1
            #     y=4:  1 2 2 2 2 2 2 2 1 2 2 1 2 3 3 3   <- B2 top + BIG SPIKE 2!
            #     y=5:  1 1 1 1 1 1 1 1 1 2 2 1 2 2 1 .   <- B2 black + SPIKE 2 base
            #     y=6:  1 1 1 1 1 1 1 1 1 3 2 3 3 3 1 .   <- B2 black + MOUTH 2 (3x2 white!)
            #     y=7:  1 1 1 1 1 1 1 1 1 3 2 3 3 2 1 .   <- breech + MOUTH 2
            #     y=8:  1 1 1 1 1 1 1 1 1 3 2 3 3 2 1 .   <- breech + MOUTH 3
            #     y=9:  1 2 2 2 2 2 2 2 1 3 2 3 3 3 1 .   <- B3 top + MOUTH 3 (3x2 white!)
            #     y=10: 1 1 1 1 1 1 1 1 1 2 2 1 2 2 1 .   <- B3 black + SPIKE 3 base
            #     y=11: 1 1 1 1 1 1 1 1 1 2 2 1 2 3 3 3   <- B3 black + BIG SPIKE 3!
            #     y=12: 1 2 2 2 2 2 2 2 1 3 2 3 3 2 1 .   <- B4 top + MOUTH 4
            #     y=13: 1 1 1 1 1 1 1 1 1 3 2 3 3 3 1 .   <- B4 black + MOUTH 4 (3x2 white!)
            #     y=14: 1 1 1 1 1 1 1 1 1 2 2 2 3 3 1 .   <- B4 black + SPIKE 4 base
            #     y=15: . . . . . . . . . 1 2 2 3 3 3 1   <- BIG SPIKE 4 (bottom!)
            #
            # Clear white-hot mouths (4 glowing 3x2 blocks — dim slightly on cooling k=2? Keep bright white-hot!):
            m_tip = 3 if not cool else 2
            # Mouth 1 (y=2..3)
            g[2, 11:14] = 3; g[3, 11:13] = 3; g[3, 13] = m_tip; g[2:4, 14] = 1
            # Mouth 2 (y=6..7) — put dark divider at y=7 bottom? Keep M2 at y=6..7? Separate M2 & M3 cleanly:
            # Make M2 at y=6 (x=11..13 = 3) & y=7 (x=11..12 = 3, x=13 = 1)? Even cleaner: M2 at y=6, dark split y=7..8?
            # No, M2 at y=6..7 and M3 at y=8..9 merge into one 4-px white block if both are 3!
            # Keep a crisp 1-px dark divider at y=7..8 -> wait:
            #   Spike 1: y=0..1 (x=10..15)
            #   Mouth 1: y=2..3 (x=11..13)
            #   Spike 2: y=4..5 (x=11..15)
            #   Mouth 2: y=6..7? -> make Mouth 2 = y=6 (2x3 white at y=6, x=11..13) + dark divider y=7..8?
            #   OR even better: put the 4 mouths at y=2..3, y=6, y=9, y=12..13 — NO, make ALL 4 MOUTHS EQUAL:
            #   Mouth 1: y=2..3, Mouth 2: y=5..6, Dark bar: y=7..8 (with center tooth?), Mouth 3: y=9..10, Mouth 4: y=12..13!
            #   And 4 BIG SPIKES pointing forward at:
            #     Spike 1 (top):        y=0..1, x=9..15
            #     Spike 2 (upper-mid):  y=4,    x=11..15 (Wait: 2 px thick at base y=3..4? No, keep Mouth 1 clean!)
            #     Actually: Spike 1 (y=0..1, x=9..15), Spike 2 (y=4..5? Then M2 is y=6..7 -> 1 px dark gap at y=7/8!):
            #     Check row count if M1=y=2..3, Spike2=y=4..5, M2=y=6, dark=y=7..8, M3=y=9, Spike3=y=10..11, M4=y=12..13, Spike4=y=14..15!
            #     Wait: at 1x on GBC, 1 px tall white mouth (y=6) surrounded by solid black IS super crisp AND makes all 4 mouths clearly distinct!
            #     Let's check: M1 at y=2..3 (2 px), M2 at y=6 (1 px -> make M1=y=2, M2=y=6, M3=y=9, M4=y=13? No, 2 px tall mouths are much bolder!).
            #     Wait: we have 16 rows (0..15):
            #       y=0..1:  BIG SPIKE 1 (2 px tall base, tip at y=0, x=15)
            #       y=2..3:  WHITE-HOT MOUTH 1 (2 px tall x 3 px wide, x=11..13)
            #       y=4..5:  BIG SPIKE 2 (2 px tall base at x=11..12, sharp tip at y=4..5, x=14..15)
            #       y=6..7:  WHITE-HOT MOUTH 2 (y=6 full bright 3, y=7 upper-dim 2/1 -> crisp dark edge at y=7!)
            #       y=8..9:  WHITE-HOT MOUTH 3 (y=8 dark edge 1, y=9 full bright 3!)
            #       y=10..11: BIG SPIKE 3 (2 px tall base at x=11..12, sharp tip at y=10..11, x=14..15)
            #       y=12..13: WHITE-HOT MOUTH 4 (2 px tall x 3 px wide, x=11..13)
            #       y=14..15: BIG SPIKE 4 (2 px tall base, tip at y=15, x=15)
            #     WAIT A SECOND! LOOK HOW CLEAN THAT IS:
            #     - 4 BIG 2-px-thick iron spikes pointing forward at y=0..1, y=4..5, y=10..11, y=14..15!
            #     - 4 clearly separated white-hot mouths at y=2..3, y=6, y=9, y=12..13 (with solid dark center bar y=7..8 between M2 & M3)!
            #     - 4 solid black barrels at y=1..3, y=4..6, y=9..11, y=12..14 each with 1 crisp light top edge!
            #     - 1 thick continuous iron crown ring at x=8..11!
            # Clear area x=11..15 first so there's zero leftover noise:
            g[:, 11:16] = 0
            g[1:15, 11] = 1
            # 4 CLEAR WHITE-HOT MOUTHS (bright 3 inside dark iron sockets):
            # Mouth 1 (y=2..3)
            g[2, 11:14] = 3; g[3, 11:13] = 3; g[3, 13] = m_tip
            # Mouth 2 (y=6, with subtle heat glow at y=5? No, keep Spike 2 sharp!)
            g[6, 11:14] = 3; g[7, 11:13] = 2 if not cool else 1
            # Crisp dark center bar between Mouth 2 and Mouth 3 (y=7..8)
            g[7, 13] = 1; g[8, 13] = 1
            # Mouth 3 (y=9)
            g[9, 11:14] = 3; g[8, 11:13] = 2 if not cool else 1
            # Mouth 4 (y=12..13)
            g[13, 11:14] = 3; g[12, 11:13] = 3; g[12, 13] = m_tip

            # 4 BIG FORWARD-POINTING IRON SPIKES (fewer, bigger shapes!):
            # Spike 1 (top, y=0..1, x=9..15)
            g[0, 9] = 1; g[0, 10:12] = 2; g[0, 12:15] = 3; g[0, 15] = 3
            g[1, 10:13] = 2; g[1, 13:15] = 3; g[1, 15] = 1
            # Spike 2 (upper-mid, y=4..5, x=11..15)
            g[4, 11] = 1; g[4, 12:14] = 2; g[4, 14:16] = 3
            g[5, 11:13] = 1; g[5, 13:15] = 2
            # Spike 3 (lower-mid, y=10..11, x=11..15)
            g[11, 11] = 1; g[11, 12:14] = 2; g[11, 14:16] = 3
            g[10, 11:13] = 1; g[10, 13:15] = 2
            # Spike 4 (bottom, y=14..15, x=9..15)
            g[15, 9] = 1; g[15, 10:12] = 2; g[15, 12:15] = 3; g[15, 15] = 3
            g[14, 10:13] = 2; g[14, 13:15] = 3; g[14, 15] = 1

    return g, front_pal


def make_held_pose(lv, direction, k=0):
    """Build list of sprites [(dx, dy, pal, arr_8x16), ...] for held Scatter gun.
    direction: 0=RIGHT, 1=UP, 2=DOWN. k: 0=rest, 1=firing, 2=cooling.
    At most 3 sprites! Anchor is hero's hand (p_x, p_y).
    """
    barrels_r, front_pal = make_barrel_block_r(lv, k)
    kick = -2 if k == 1 else -1 if k == 2 else 0

    if direction == 0:
        # RIGHT: Sprite 0 = brass stock (dx=-2+kick, dy=-11),
        #        Sprite 1 = steel barrels back (dx=6+kick, dy=-11),
        #        Sprite 2 = steel barrels front (dx=14+kick, dy=-11)
        stock = parse_grid(BRASS_STOCK_R)
        b0 = barrels_r[:, 0:8].copy()
        b1 = barrels_r[:, 8:16].copy()
        sprites = [
            (-2 + kick, -11, FIRE_PAL, stock),
            (6 + kick, -11, STEEL_PAL, b0),
            (14 + kick, -11, front_pal, b1),
        ]
        return sprites

    elif direction == 1:
        # UP: Rotate barrels 90 deg CCW so right -> up!
        # Barrels become 16 wide x 16 tall pointing UP.
        barrels_u = np.rot90(barrels_r, 1).copy()
        stock_u = parse_grid(BRASS_STOCK_U)
        dy_kick = -kick  # kicking downward when firing UP!
        if lv <= 2:
            # Single barrel (centered in columns 4..11): only 1 steel sprite needed!
            # Crop 8 centered columns around the barrel (cols 4..11)
            b_mid = barrels_u[:, 4:12].copy()
            return [
                (-6, -12 + dy_kick, FIRE_PAL, stock_u),
                (-4, -27 + dy_kick, STEEL_PAL, b_mid),
            ]
        else:
            # 2, 3, or 4 barrels: 2 steel sprites side by side (16x16 total!)
            # Note: on lv7 k=1, top half of barrels_u (rows 0..7) is the blown-open mouth;
            # since sprites are 8x16 vertical strips, both left & right strips carry the crown & mouths!
            pal_u = front_pal if (lv == 7 and k == 1) else STEEL_PAL
            return [
                (-6, -12 + dy_kick, FIRE_PAL, stock_u),
                (-8, -27 + dy_kick, pal_u, barrels_u[:, 0:8].copy()),
                (0, -27 + dy_kick, pal_u, barrels_u[:, 8:16].copy()),
            ]

    else:
        # DOWN: Rotate barrels 90 deg CW so right -> down!
        barrels_d = np.rot90(barrels_r, -1).copy()
        stock_d = parse_grid(BRASS_STOCK_D)
        dy_kick = kick  # kicking upward when firing DOWN!
        if lv <= 2:
            b_mid = barrels_d[:, 4:12].copy()
            return [
                (-6, -6 + dy_kick, FIRE_PAL, stock_d),
                (-4, 9 + dy_kick, STEEL_PAL, b_mid),
            ]
        else:
            pal_d = front_pal if (lv == 7 and k == 1) else STEEL_PAL
            return [
                (-6, -6 + dy_kick, FIRE_PAL, stock_d),
                (-8, 9 + dy_kick, pal_d, barrels_d[:, 0:8].copy()),
                (0, 9 + dy_kick, pal_d, barrels_d[:, 8:16].copy()),
            ]


# ==============================================================================
# 2. BLAST BG TILES — 4 TIERS BY LEVEL + SHARED BREAK/ASH (8 tiles each)
# ==============================================================================
# Horizontal top-half canvas is 48x16 (y=15.5 is the centerline; bottom half V-flips!).
# Tile mapping for stages 1 & 2 (cols 0..5, with col 3 repeated for wider/crit cones):
#   Row 0 (outer, y=0..7):  .    T0(1)  T1(2)  T1(3)  T2(4)  T3(5)
#   Row 1 (inner, y=8..15): T4(0) T5(1) T5(2)  T6(3)  T6(4)  T7(5)
# Stage 0 (muzzle burst, cols 0..3 -> 32x32):
#   Row 0: .  T0(1) T1(2) T3(3)
#   Row 1: T4(0) T5(1) T6(2) T7(3)

def scatter_tier_h(tier, stage):
    """Build 8 horizontal 8x8 BG tiles [T0..T7] for tier 0..3 and stage 0..2.
    tier 0 (Lv I-II):   ONE short focused tongue (2 rows = 16 px tall! T4..T7 on dy=-1, V-flip on dy=0)
    tier 1 (Lv III-IV): TWO longer tongues (4 rows = 26-28 px visual, starting cleanly at each barrel mouth!)
    tier 2 (Lv V-VI):   THREE tongues forming a tall WALL of fire (4 rows = 32 px, starting at all 3 mouths!)
    tier 3 (Lv VII):    ENORMOUS screen-wide ROAR (6 rows = 48 px = 2x body height! T0..T3 crest, T4..T7 interior!)
    """
    if stage == 0:
        # FIRST FIRE FRAME: Fire erupts DIRECTLY out of each barrel's own mouth at col 0!
        # NO stubs above/below barrels, NO floating gaps!
        c = Canvas(32, 16)
        if tier == 0:
            # 1 tight focused blazing tongue erupting straight from the single barrel mouth (row 1 only, y=8..15!)
            for x in range(32):
                if x < 22:
                    h = 3.2 + 0.16 * x
                else:
                    t = (x - 22) / 9.8
                    h = 6.7 * max(0.0, 1.0 - t * t) ** 0.55
                h = min(7.4, h)
                for y in range(8, 16):
                    d = 15.5 - y
                    if d <= h:
                        c.a[y, x] = 3 if d <= h * 0.65 else 2 if d <= h * 0.88 else 1
            c.tongue(16, 13, 31, 13, 3.2, bend=0.0, core=1.2)
            c.blob(6, 15.5, 7, 3.6, 3)
        elif tier == 1:
            # 2 distinct tongues starting right at the 2 barrel mouths (y=11 at x=0 -> fanning to y=8 at x=31!)
            # ZERO pixels in col 0 row 0 (x<8, y<8) so nothing sticks above/below the barrels!
            for x in range(32):
                cy = 11.4 - 0.11 * x
                if x < 22:
                    rad = 2.6 + 0.14 * x
                else:
                    t = (x - 22) / 9.8
                    rad = 5.6 * max(0.0, 1.0 - t * t) ** 0.55
                for y in range(16):
                    if x < 8 and y < 8:
                        continue
                    d = abs(y - cy)
                    if d <= rad:
                        c.a[y, x] = 3 if d <= rad * 0.65 else 2 if d <= rad * 0.88 else 1
            c.tongue(18, 9, 31, 7, 3.2, bend=-0.6, core=1.1)
            # Crisp centerline cleft right from x=0 so TWO distinct tongues erupt from TWO mouths!
            c.a[15, 0:32] = 0
            c.a[14, 4:32] = np.minimum(c.a[14, 4:32], 1)
        elif tier == 2:
            # 3 connected tongues starting right at all 3 barrel mouths at x=0 (center y=15, upper y=10 -> fanning to y=5!)
            # ZERO pixels in col 0 row 0 (x<8, y<8)!
            for x in range(32):
                h_mid = 3.2 + 0.08 * x if x < 22 else 5.0 * max(0.0, 1.0 - ((x - 22) / 9.8) ** 2) ** 0.55
                cy_top = 10.2 - 0.18 * x
                r_top = 2.4 + 0.10 * x if x < 22 else 4.6 * max(0.0, 1.0 - ((x - 22) / 9.8) ** 2) ** 0.55
                for y in range(16):
                    if x < 8 and y < 8:
                        continue
                    dm = 15.5 - y
                    dt = abs(y - cy_top)
                    v = 0
                    if dm <= h_mid:
                        v = max(v, 3 if dm <= h_mid * 0.70 else 2 if dm <= h_mid * 0.90 else 1)
                    if dt <= r_top:
                        v = max(v, 3 if dt <= r_top * 0.65 else 2 if dt <= r_top * 0.88 else 1)
                    c.a[y, x] = v
            c.tongue(18, 6, 31, 4, 3.0, bend=-0.7, core=1.0)
            c.tongue(18, 15, 31, 15, 3.6, bend=0.0, core=1.2)
            # Subtle groove between center & upper tongue so all 3 tongues read clearly from frame 0!
            for x in range(6, 28):
                if c.a[11, x] >= 2:
                    c.a[11, x] = 1
        else:
            # Tier 3 (Lv VII): Huge connected white-hot roar erupting directly from the blown-open iron crown!
            for x in range(32):
                if x < 8:
                    h = 6.8 + 0.12 * x
                elif x < 22:
                    h = 7.8 + 0.52 * (x - 8)
                else:
                    t = (x - 22) / 9.8
                    h = 15.2 * max(0.0, 1.0 - t * t) ** 0.45
                h = min(15.4, h)
                for y in range(16):
                    if x < 8 and y < 8:
                        continue
                    d = 15.5 - y
                    if d <= h:
                        c.a[y, x] = 3 if d <= h * 0.78 else 2 if d <= h * 0.92 else 1
            c.tongue(18, 4, 31, 2, 3.8, bend=-1.0, core=1.1)
            c.tongue(18, 12, 31, 11, 4.6, bend=-0.2, core=1.3)
        c.a = outline_dark(c.a)
        coords0 = [(1, 0), (2, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1)]
        return [c.tile8(tx, ty) for tx, ty in coords0]

    # Stages 1 (peak) and 2 (turbulent billow)
    peak = (stage == 1)

    if tier == 0:
        # TIER 0 (Lv I-II): ONE short, punchy 16-px tall tongue (2 BG rows: dy=-1, V-flip dy=0)!
        # Uses T4 (col 0 mouth), T5 (col 1 body), T6 (col 2..mid body), T7 (rounded flame tip)!
        c = Canvas(48, 16)
        for x in range(48):
            if x < 12:
                half_h = 3.6 + 0.25 * x
            elif x < 36:
                wob = (0.5 if peak else 0.9) * math.sin((x - 12) * math.pi / 4.0 + (0.0 if peak else 0.9))
                half_h = 6.5 + 0.03 * (x - 12) + wob
            else:
                t = (x - 36) / 11.8
                half_h = 7.2 * max(0.0, 1.0 - t * t) ** 0.55
            half_h = min(7.6, half_h)
            for y in range(8, 16):
                d = 15.5 - y
                if d <= half_h:
                    eddy = 0.0 if peak else math.sin(x * 0.45 + y * 0.4) * 0.8
                    core_k = 0.66 if peak else 0.42
                    core_h = max(0.0, (half_h * core_k + eddy) * max(0.0, 1.0 - max(0.0, (x - 26) / 18.0)))
                    mid_h = half_h * (0.86 if peak else 0.78) + eddy * 0.3
                    c.a[y, x] = 3 if d <= core_h else 2 if d <= mid_h else 1
        c.tongue(32, 13, 47, 13, 3.6, bend=0.0, core=1.1 if peak else 0.6)
        if peak:
            c.blob(12, 15.5, 13, 4.2, 3)
        c.a = outline_dark(c.a)
        coords = [(1, 0), (2, 0), (4, 0), (5, 0), (0, 1), (1, 1), (3, 1), (5, 1)]
        return [c.tile8(tx, ty) for tx, ty in coords]

    elif tier == 1:
        # TIER 1 (Lv III-IV): TWO longer blazing tongues (26-28 px across 4 BG rows)!
        # Starts cleanly inside row 1 at col 0 (right at the 2 barrel mouths!) and fans smoothly outward!
        c = Canvas(48, 16)
        for x in range(48):
            cy = 11.2 - 0.14 * x if x < 24 else 7.8 - 0.06 * (x - 24)
            if x < 16:
                rad = 2.6 + 0.20 * x
            elif x < 38:
                wob = (0.6 if peak else 1.1) * math.sin(x * 0.45 + (0.0 if peak else 1.1))
                rad = 5.8 + 0.04 * (x - 16) + wob
            else:
                t = (x - 38) / 9.8
                rad = 6.6 * max(0.0, 1.0 - t * t) ** 0.55
            for y in range(16):
                if x < 8 and y < 8:
                    continue
                d = abs(y - cy)
                if d <= rad:
                    core_k = 0.66 if peak else 0.40
                    core_r = rad * core_k * max(0.0, 1.0 - max(0.0, (x - 28) / 18.0))
                    mid_r = rad * (0.86 if peak else 0.78)
                    c.a[y, x] = 3 if d <= core_r else 2 if d <= mid_r else 1
        c.tongue(32, 6, 47, 3, 3.6, bend=-1.0, core=0.9 if peak else 0.5)
        c.tongue(34, 9, 47, 9, 3.4, bend=0.3, core=0.8 if peak else 0.4)
        # Keep centerline split crisp right from col 0 so TWO tongues read unmistakably!
        c.a[15, 0:48] = 0
        c.a[14, 6:48] = np.where(c.a[14, 6:48] > 1, 1, 0)
        if peak:
            c.blob(14, 9.2, 12, 3.0, 3)
        c.a = outline_dark(c.a)
        coords = [(1, 0), (2, 0), (4, 0), (5, 0), (0, 1), (1, 1), (3, 1), (5, 1)]
        return [c.tile8(tx, ty) for tx, ty in coords]

    elif tier == 2:
        # TIER 2 (Lv V-VI): THREE tongues forming a TALL WALL OF FIRE (32 px tall across 4 BG rows)!
        c = Canvas(48, 16)
        for x in range(48):
            h_mid = (3.8 + 0.08 * x) if x < 38 else 6.6 * max(0.0, 1.0 - ((x - 38) / 9.8) ** 2) ** 0.55
            h_mid = min(6.2, h_mid)
            cy_top = 10.0 - 0.28 * x if x < 16 else 5.5 - 0.06 * (x - 16)
            r_top = (2.4 + 0.17 * x) if x < 16 else (5.0 + 0.02 * (x - 16)) if x < 38 else 5.4 * max(0.0, 1.0 - ((x - 38) / 9.8) ** 2) ** 0.55
            r_top = min(5.4, r_top)
            for y in range(16):
                if x < 8 and y < 8:
                    continue
                dm = 15.5 - y
                dt = abs(y - cy_top)
                val = 0
                if dm <= h_mid:
                    ck = 0.70 if peak else 0.44
                    v = 3 if dm <= h_mid * ck else 2 if dm <= h_mid * 0.88 else 1
                    val = max(val, v)
                if dt <= r_top:
                    ck = 0.62 if peak else 0.38
                    v = 3 if dt <= r_top * ck else 2 if dt <= r_top * 0.86 else 1
                    val = max(val, v)
                if x >= 12 and x < 42 and 7 <= y <= 11 and val == 0:
                    val = 1
                c.a[y, x] = val
        c.tongue(33, 3, 47, 1, 3.8, bend=-1.1, core=0.85 if peak else 0.45)
        c.tongue(35, 14, 47, 14, 4.5, bend=0.0, core=1.1 if peak else 0.6)
        for x in range(8, 44):
            if c.a[9, x] >= 2:
                c.a[9, x] = 1
            if c.a[10, x] == 3:
                c.a[10, x] = 2
        c.a = outline_dark(c.a)
        coords = [(1, 0), (2, 0), (4, 0), (5, 0), (0, 1), (1, 1), (3, 1), (5, 1)]
        return [c.tile8(tx, ty) for tx, ty in coords]

    else:
        # TIER 3 (Lv VII): LUMPY BOILING FIREBALL CLOUD (NO straight edges > 8 px, NO horizontal bars, NO polka dots!).
        # Built from 16px-wide multi-tile rolling cloud domes & curved billows:
        #   T0, T1 = 16x8 big billowing forward-leaning cloud dome with sweeping 6-10 px flame tongue
        #   T2     = 8x8 curved billowing ramp/saddle connecting domes smoothly
        #   T3     = 8x8 big lush forward-shooting front flame tongue tip
        #   T4     = 8x8 blazing white-cream muzzle throat (col 0)
        #   T5     = 8x8 pure boiling white-cream heart (near mouth)
        #   T6     = 8x8 smooth rich rounded orange cloud interior (merges into 16px rounded lobes via flip!)
        #   T7     = 8x8 big curved white-cream to orange rounded lobe boundary
        tiles = []

        dome = Canvas(16, 8)
        if peak:
            dome.blob(6.5, 6.8, 6.2, 5.2, 1)
            dome.blob(10.5, 5.6, 4.6, 4.2, 1)
            dome.tongue(8.0, 4.0, 15.4, 0.8, 3.0, bend=-0.8, core=0.6, top=3)
            dome.blob(6.8, 7.2, 5.2, 4.0, 2)
            dome.blob(10.2, 6.2, 3.8, 3.2, 2)
            dome.blob(7.0, 7.8, 4.2, 2.4, 3)
            dome.blob(10.5, 7.6, 2.8, 1.8, 3)
            dome.a[7, 0:15] = np.maximum(dome.a[7, 0:15], 2)
            dome.a[6, 1:14] = np.maximum(dome.a[6, 1:14], 2)
            dome.a[7, 15] = 1
        else:
            dome.blob(5.5, 6.4, 5.8, 5.4, 1)
            dome.blob(11.0, 5.8, 4.6, 4.4, 1)
            dome.tongue(9.0, 4.2, 15.4, 1.2, 2.8, bend=-1.0, core=0.4, top=2)
            dome.blob(5.8, 7.0, 4.6, 4.0, 2)
            dome.blob(10.8, 6.4, 3.6, 3.2, 2)
            dome.blob(6.5, 7.8, 3.4, 2.0, 3)
            dome.a[7, 0:15] = np.maximum(dome.a[7, 0:15], 2)
            dome.a[6, 1:14] = np.maximum(dome.a[6, 1:14], 2)
            dome.a[7, 15] = 1
        dome.a = outline_dark(dome.a)
        tiles.extend([dome.tile8(0, 0), dome.tile8(1, 0)])

        c2 = Canvas(8, 8)
        if peak:
            c2.blob(7.2, 6.0, 6.6, 5.4, 1)
            c2.blob(2.5, 7.2, 3.4, 2.4, 1)
            c2.blob(7.2, 6.5, 5.4, 4.2, 2)
            c2.blob(2.8, 7.5, 2.8, 1.8, 2)
            c2.blob(7.0, 7.6, 4.2, 2.6, 3)
        else:
            c2.blob(7.0, 5.8, 6.4, 5.4, 1)
            c2.blob(2.0, 7.0, 3.2, 2.4, 1)
            c2.blob(7.0, 6.4, 5.0, 4.0, 2)
            c2.blob(2.4, 7.4, 2.6, 1.8, 2)
            c2.blob(6.8, 7.6, 3.4, 2.2, 3)
        c2.a[7, :] = np.maximum(c2.a[7, :], 2)
        c2.a = outline_dark(c2.a)
        tiles.append(c2.a)

        c3 = Canvas(8, 8)
        if peak:
            c3.tongue(0.0, 4.2, 7.5, 2.2, 4.2, bend=-0.6, core=0.85, top=3)
            c3.blob(0.5, 4.5, 3.2, 4.0, 2)
            c3.blob(0.5, 4.5, 2.2, 3.0, 3)
        else:
            c3.tongue(0.0, 4.6, 7.5, 2.8, 4.0, bend=-0.8, core=0.55, top=3)
            c3.tongue(0.0, 2.2, 5.2, 0.8, 2.2, bend=-0.4, core=0.2, top=2)
            c3.blob(0.5, 4.5, 3.0, 3.8, 2)
            c3.blob(0.5, 4.8, 1.8, 2.4, 3)
        c3.a = outline_dark(c3.a)
        tiles.append(c3.a)

        c4 = Canvas(8, 8)
        c4.a[:, :] = 3
        c4.a[0, 0:4] = [0, 1, 1, 2]
        c4.a[1, 0:2] = [1, 2]
        if not peak:
            c4.a[0, 4:7] = 2
        tiles.append(c4.a)

        c5 = Canvas(8, 8)
        c5.a[:, :] = 3
        if not peak:
            c5.blob(7.6, 0.4, 2.2, 2.0, 2)
        tiles.append(c5.a)

        c6 = Canvas(8, 8)
        c6.a[:, :] = 2
        if peak:
            c6.blob(0.8, 7.2, 5.2, 4.8, 3)
            c6.blob(7.6, 0.4, 2.0, 1.8, 1)
        else:
            c6.blob(0.8, 7.2, 4.0, 3.6, 3)
            c6.blob(7.2, 0.8, 3.0, 2.8, 1)
            c6.blob(7.6, 0.4, 1.8, 1.6, 2)
        tiles.append(c6.a)

        c7 = Canvas(8, 8)
        c7.a[:, :] = 2
        if peak:
            c7.blob(0.5, 4.0, 5.8, 5.6, 3)
        else:
            c7.blob(0.5, 4.0, 4.6, 4.4, 3)
            c7.blob(7.4, 0.8, 2.2, 2.0, 1)
        tiles.append(c7.a)

        return tiles


def scatter_cool_h(stage):
    """Shared breaking plumes (stage=3: BIG 12-16 px uneven clumps!) and shrinking drifting clumps/ash (stage=4)."""
    tiles = []
    if stage == 3:
        # Stage 3: BIG UNEVEN 12-16 px BOILING FIRE CLUMPS (NEVER tiny printed dots in rows!)
        #   T0, T1, T2, T3 = 4 quadrants of a BIG 16x16 ragged boiling fire clump!
        #   T4, T5         = left & right halves of a 16x8 wide uneven fire cloud!
        #   T6             = 8x8 chunky medium-large ragged clump!
        #   T7             = 8x8 smaller uneven flaming puff!
        big = Canvas(16, 16)
        big.blob(7.5, 8.2, 6.8, 6.2, 1)
        big.blob(5.5, 6.5, 5.0, 4.6, 1)
        big.blob(10.8, 9.5, 4.6, 4.4, 1)
        big.tongue(9.0, 6.0, 14.5, 1.5, 3.2, bend=-0.9, core=0.5, top=2)
        big.tongue(5.0, 10.0, 1.2, 13.8, 2.6, bend=0.6, core=0.3, top=2)
        big.blob(7.6, 8.0, 5.2, 4.6, 2)
        big.blob(5.8, 6.8, 3.6, 3.2, 2)
        big.blob(10.4, 9.2, 3.2, 3.0, 2)
        big.blob(7.2, 7.6, 3.0, 2.6, 3)
        big.blob(10.0, 8.8, 1.6, 1.5, 3)
        big.a = outline_dark(big.a)
        tiles.extend([big.tile8(0, 0), big.tile8(1, 0), big.tile8(0, 1), big.tile8(1, 1)])

        wide = Canvas(16, 8)
        wide.blob(6.0, 4.2, 5.6, 3.4, 1)
        wide.blob(11.2, 3.8, 4.4, 3.0, 1)
        wide.tongue(10.0, 3.5, 15.2, 1.2, 2.2, bend=-0.5, core=0.4, top=2)
        wide.blob(6.2, 4.2, 4.2, 2.4, 2)
        wide.blob(10.8, 3.8, 3.0, 2.0, 2)
        wide.blob(6.8, 4.0, 2.2, 1.4, 3)
        wide.a = outline_dark(wide.a)
        tiles.extend([wide.tile8(0, 0), wide.tile8(1, 0)])

        # T6: chunky 8x8 ragged medium-large clump (fills 7x7 unevenly)
        c6 = Canvas(8, 8)
        c6.blob(3.8, 4.2, 3.5, 3.2, 1).tongue(4, 4, 7.2, 0.8, 2.1, bend=-0.6, core=0.4, top=2)
        c6.blob(3.6, 4.2, 2.4, 2.2, 2).blob(3.5, 4.0, 1.3, 1.2, 3)
        tiles.append(outline_dark(c6.a))

        # T7: smaller 6x5 uneven glowing ember puff
        c7 = Canvas(8, 8)
        c7.blob(4.2, 3.6, 2.8, 2.4, 1).blob(4.2, 3.5, 1.8, 1.5, 2).dot(4, 3, 3)
        tiles.append(outline_dark(c7.a))
        return tiles
    else:
        # Stage 4: Shrinking uneven drifting clumps (8-12 px -> 4-6 px wisps, varied sizes, NEVER rows!)
        #   T0, T1 = 12x8 shrinking uneven clump (left + right halves)
        #   T2     = 7x6 medium shrinking clump
        #   T3     = 6x5 uneven curling puff
        #   T4     = 5x4 smaller glowing ember clump
        #   T5     = 4x4 compact dying cinder
        #   T6     = 5x3 wispy rising smoke curl
        #   T7     = 3x3 tiny dying spark
        sh = Canvas(16, 8)
        sh.blob(6.5, 4.2, 4.6, 3.1, 1).blob(10.2, 3.4, 3.2, 2.4, 1)
        sh.blob(6.8, 4.2, 3.2, 2.0, 2).blob(10.0, 3.4, 2.0, 1.4, 2).blob(7.2, 4.0, 1.4, 1.0, 3)
        sh.a = outline_dark(sh.a)
        tiles.extend([sh.tile8(0, 0), sh.tile8(1, 0)])

        specs = [
            lambda c: c.blob(4.0, 4.2, 3.3, 2.8, 1).blob(4.2, 4.0, 2.1, 1.7, 2).dot(4, 4, 3),
            lambda c: c.tongue(1.5, 6.2, 6.2, 1.5, 2.4, bend=-0.8, core=0.3, top=2).blob(3.0, 4.8, 2.2, 1.9, 1).blob(3.2, 4.6, 1.3, 1.1, 2),
            lambda c: c.blob(3.6, 3.8, 2.4, 2.0, 1).blob(3.8, 3.6, 1.4, 1.1, 2).dot(4, 3, 3),
            lambda c: c.blob(4.6, 4.4, 2.0, 1.8, 1).dot(5, 4, 2).dot(4, 4, 2),
            lambda c: c.blob(3.0, 2.8, 2.5, 1.5, 1).blob(3.2, 2.8, 1.3, 0.9, 2),
            lambda c: c.blob(4.2, 3.4, 1.6, 1.4, 1).dot(4, 3, 2),
        ]
        for fn in specs:
            c = Canvas(8, 8)
            fn(c)
            tiles.append(c.a)
        return tiles


# ==============================================================================
# 3. OBJ SPRITES (18 sprites of 8x16 = 576 B, VRAM bank 1 tiles 82..117)
# ==============================================================================

def make_scatter_sprites():
    out = []

    # 0: Blinding white-hot nozzle core (horizontal, pointing right)
    c = Canvas(8, 16)
    c.blob(2.5, 8, 3.8, 6.4, 1)
    c.blob(3.2, 8, 3.4, 5.4, 2)
    c.blob(4.0, 8, 3.2, 4.2, 3)
    c.tongue(3, 4, 7, 1, 2.1, bend=-0.6, core=1.2)
    c.tongue(3, 12, 7, 15, 2.1, bend=0.6, core=1.2)
    out.append(c.a)

    # 1: Blinding white-hot nozzle core (vertical, pointing up)
    c = Canvas(8, 16)
    c.blob(3.5, 11.5, 3.8, 4.6, 1)
    c.blob(3.5, 10.5, 3.4, 4.3, 2)
    c.blob(3.5, 9.5, 2.9, 3.9, 3)
    c.tongue(2, 9, 0.5, 2, 1.9, bend=-0.5, core=1.2)
    c.tongue(5, 9, 6.5, 2, 1.9, bend=0.5, core=1.2)
    out.append(c.a)

    # 2: BANK coal fiery trail — frame 0 (tapered fiery comet tail behind a moving coal, pointing right!)
    c = Canvas(8, 16)
    c.tongue(7, 8, 0.5, 7.5, 3.2, bend=-0.3, core=0.6, top=3)
    c.tongue(7, 8, 2.0, 10.0, 2.4, bend=0.3, core=0.3, top=2)
    c.blob(6.8, 8, 2.5, 3.6, 2)
    c.blob(7.2, 8, 1.8, 2.4, 3)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 3: BANK coal fiery trail — frame 1 (flickering alternate comet tail!)
    c = Canvas(8, 16)
    c.tongue(7, 8, 0.5, 8.5, 3.2, bend=0.3, core=0.5, top=3)
    c.tongue(7, 8, 2.0, 6.0, 2.4, bend=-0.3, core=0.3, top=2)
    c.blob(6.8, 8, 2.5, 3.4, 2)
    c.blob(7.2, 8, 1.8, 2.2, 3)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 4: Point-blank CRITICAL huge chunky solid burst star (left half, 16x16 with H-flip! NO thin lines!)
    c = Canvas(8, 16)
    c.blob(7.5, 7.5, 5.5, 5.5, 1)
    c.blob(7.5, 7.5, 4.6, 4.6, 2)
    c.blob(7.5, 7.5, 3.6, 3.6, 3)
    c.tongue(7, 7.5, 1.5, 1.5, 2.8, bend=-0.3, core=1.1)
    c.tongue(7, 7.5, 0.5, 7.5, 3.2, bend=0.0, core=1.2)
    c.tongue(7, 7.5, 1.5, 13.5, 2.8, bend=0.3, core=1.1)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 5: Point-blank CRITICAL thick expanding fireburst plume (NO thin ring!! Chunky flame lobes!)
    c = Canvas(8, 16)
    c.tongue(7, 8, 1, 2, 3.2, bend=-0.8, core=0.9)
    c.tongue(7, 8, 0, 8, 3.5, bend=0.0, core=1.0)
    c.tongue(7, 8, 1, 14, 3.2, bend=0.8, core=0.9)
    c.blob(6.5, 8, 3.2, 4.8, 3)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 6: BIG 8-12px blazing banking coal — frame 0 (full 8x11 chunky burning coal with bright white-hot core!)
    c = Canvas(8, 16)
    c.blob(3.8, 8, 4.2, 5.6, 1)
    c.blob(4.0, 8, 3.6, 4.6, 2)
    c.blob(4.4, 8, 2.6, 3.3, 3)
    c.tongue(4, 5, 0.5, 2.5, 2.0, bend=-0.4, core=0.0, top=2)
    c.tongue(4, 11, 0.5, 13.5, 2.0, bend=0.4, core=0.0, top=2)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 7: BIG 8-12px blazing banking coal — frame 1 (chunky tumbling flaming coal!)
    c = Canvas(8, 16)
    c.blob(3.8, 8, 4.2, 5.4, 1, 18)
    c.blob(4.0, 8, 3.5, 4.3, 2, 18)
    c.blob(4.3, 7.8, 2.4, 3.0, 3)
    c.tongue(3.5, 4.5, 0.5, 3.0, 2.2, bend=0.3, core=0.0, top=2)
    c.tongue(3.5, 11.5, 0.5, 13.0, 2.2, bend=-0.3, core=0.0, top=2)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 8: Chunky flying coals / glowing embers (frame A — solid 3x3 & 2x2 blocks, NO thin lines!)
    c = Canvas(8, 16)
    c.blob(5.0, 4.0, 1.8, 1.6, 1).blob(5.0, 4.0, 1.0, 1.0, 3)
    c.blob(2.2, 9.0, 2.0, 1.8, 1).blob(2.4, 9.0, 1.2, 1.0, 2).dot(2, 9, 3)
    c.blob(5.5, 13.0, 1.7, 1.5, 1).dot(5, 13, 2).dot(6, 13, 2)
    out.append(c.a)

    # 9: Smaller chunky embers & sparks (frame B)
    c = Canvas(8, 16)
    c.blob(2.5, 4.5, 1.5, 1.4, 1).dot(2, 4, 2).dot(3, 4, 3)
    c.blob(5.5, 9.5, 1.7, 1.5, 1).dot(5, 9, 2).dot(6, 9, 3)
    c.blob(2.5, 13.5, 1.4, 1.2, 1).dot(2, 13, 2)
    out.append(c.a)

    # 10: Cooling ash & smoke puff A
    c = Canvas(8, 16)
    c.blob(4, 6, 3.2, 3.0, 1).blob(4.3, 5.6, 1.9, 1.8, 2)
    c.blob(2.5, 11, 2.3, 2.1, 1).dot(3, 10, 2)
    out.append(c.a)

    # 11: Cooling ash & smoke puff B (dissipating)
    c = Canvas(8, 16)
    c.blob(3.2, 4.5, 2.2, 2.0, 1).dot(3, 4, 2)
    c.blob(5.4, 10.2, 2.2, 2.0, 1).dot(5, 10, 2)
    out.append(c.a)

    # 12: Level VII BURNING FLOOR FLAMES — frame A (thick roaring tongues standing on floor y=15!)
    c = Canvas(8, 16)
    c.tongue(3.5, 15, 2.5, 3, 3.6, bend=-1.1, core=1.1)
    c.tongue(5.5, 15, 6.5, 6, 2.6, bend=0.7, core=0.8)
    c.blob(4.0, 14.2, 3.8, 2.2, 2)
    c.blob(3.8, 14.5, 2.4, 1.6, 3)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 13: Level VII BURNING FLOOR FLAMES — frame B (licking the other way!)
    c = Canvas(8, 16)
    c.tongue(4.2, 15, 5.5, 2, 3.5, bend=1.2, core=1.1)
    c.tongue(2.0, 15, 1.0, 7, 2.6, bend=-0.6, core=0.8)
    c.blob(3.8, 14.2, 3.8, 2.2, 2)
    c.blob(4.2, 14.5, 2.4, 1.6, 3)
    c.a = outline_dark(c.a)
    out.append(c.a)

    # 14..17: Thick sprite-only fallback cone pieces (for boss-bg & chase rooms)
    # 14: Solid fire cone body mid (H, 8x16)
    c = Canvas(8, 16)
    c.blob(4, 8, 4.5, 7.6, 1).blob(4, 8, 4.2, 6.2, 2).blob(4, 8, 3.8, 4.0, 3)
    out.append(c.a)

    # 15: Solid fire cone mouth flare (H, 8x16)
    c = Canvas(8, 16)
    c.tongue(0, 5, 7, 1, 3.4, bend=-1.0, core=0.7)
    c.tongue(0, 8, 7, 8, 4.4, bend=0.0, core=1.0)
    c.tongue(0, 11, 7, 15, 3.4, bend=1.0, core=0.7)
    out.append(c.a)

    # 16: Solid fire cone body mid (V, 8x16)
    c = Canvas(8, 16)
    c.blob(4, 8, 3.8, 8.2, 1).blob(4, 8, 3.0, 7.6, 2).blob(4, 8, 2.0, 6.8, 3)
    out.append(c.a)

    # 17: Solid fire cone mouth flare (V, pointing up, 8x16)
    c = Canvas(8, 16)
    c.tongue(4, 15, 1, 1, 3.2, bend=-0.8, core=0.8)
    c.tongue(4, 15, 7, 2, 3.2, bend=0.8, core=0.8)
    c.tongue(4, 15, 4, 0, 3.6, bend=0.0, core=1.0)
    out.append(c.a)

    assert len(out) == 18
    return out


# ==============================================================================
# 4. UI ART FOR SCATTER (Weapon 9): Icon, Rack Slot, Big Plinth / Card / Shelf
# ==============================================================================

# 16x16 icon: iconic twin-barrel steel Scatter with heavy stock & dark mouths!
ICON_16_STR = """
    ................
    .....1111111111.
    ....133313333131
    ....122212222131
    ...111111111111.
    ..13333133333131
    .132222122222131
    132211111111111.
    1221.111........
    1221..11........
    121.............
    .11.............
    ................
    ................
    ................
    ................
"""

# 32x32 big plinth / pick-up card / forge shelf picture:
# Crisp twin-barrel steel shotgun (angled stock, trigger guard, steel bands, dark twin mouths)!
BIG_32_STR = """
    ................................
    ................................
    ................................
    ................................
    ................................
    ................................
    .............11111111111111111..
    ............1333313333333333131.
    ............12222122222222221131
    ............12222122222222221131
    ............12222122222222221131
    ............1111111111111111111.
    .....1111111111111111111111111..
    ...1133333331333313333333333131.
    ..133222222212222122222222221131
    .1322222222212222122222222221131
    .1322111122212222122222222221131
    .122111112221111111111111111111.
    .1221.111221....................
    .1221..1111.....................
    .1221...........................
    ..121...........................
    ..11............................
    ................................
    ................................
    ................................
    ................................
    ................................
    ................................
    ................................
    ................................
    ................................
"""


def _bayer(h, w):
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], float) / 16
    return np.tile(b, (h // 4 + 1, w // 4 + 1))[:h, :w]


def _slope(h, w, top=0.85, end=0.05):
    y, x = np.mgrid[0:h, 0:w]
    v = top + (end - top) * (x / max(1, w - 1) + y / max(1, h - 1)) / 2
    return np.where(v > _bayer(h, w), 0, 1).astype(np.uint8)


def parse_art_str(s):
    lines = [l.strip() for l in s.strip().splitlines() if l.strip()]
    a = np.zeros((len(lines), len(lines[0])), np.uint8)
    for y, l in enumerate(lines):
        for x, ch in enumerate(l):
            if ch in "123":
                a[y, x] = int(ch)
    return a


def encode_tiles_grid(arr):
    h, w = arr.shape
    out = bytearray()
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            out += encode_2bpp_8x8(arr[ty : ty + 8, tx : tx + 8])
    return bytes(out)


def make_ui_bytes():
    icon16 = parse_art_str(ICON_16_STR)
    big32 = parse_art_str(BIG_32_STR)
    # 1. Rack slot 16x16 on dithered slab (matches ui.py plinth_icon)
    slot16 = np.where(icon16 > 0, icon16, _slope(16, 16))
    # 2. Big plinth 32x32 on dithered slab (matches ui.py big_icon)
    big_plinth = np.where(big32 > 0, big32, _slope(48, 48)[8:40, 8:40])
    # 3. HUD arm 16x16 plain & white (matches ui_screens.py hud_arm: bg=1 black, icon 0->1, 1->1, 2->2, 3->3; white: >1 -> 3)
    arm_plain = np.where(icon16 == 0, 1, icon16).astype(np.uint8)
    arm_white = np.where(icon16 >= 2, 3, 1).astype(np.uint8)
    return {
        "icon16": icon16,
        "big32": big32,
        "slot_bytes": encode_tiles_grid(slot16),
        "big_bytes": encode_tiles_grid(big_plinth),
        "card_bytes": encode_tiles_grid(big_plinth),
        "arm_plain_bytes": encode_tiles_grid(arm_plain),
        "arm_white_bytes": encode_tiles_grid(arm_white),
    }


# ==============================================================================
# 5. GENERATE BLOOD DATA BLOCK FOR knight_gun_scatter.blood
# ==============================================================================

def build_held_pack():
    """Deduplicate 8x16 sprites across all 7x3x3 held gun poses and build:
      - tiles_bytes: deduplicated 8x16 sprite tiles (32 B each) -> Wait:
        show_picture / pictures[HAND] DMAs contiguous tiles (count*32 B) for each pose!
        So we pack each unique pose's contiguous tile sequence (deduplicating identical poses),
        and build row table (63 rows x 8 bytes) + deduplicated sprite lists!
    """
    pose_tiles_map = {}  # bytes -> offset in tiles_buf
    tiles_buf = bytearray()
    list_map = {}  # bytes -> offset in lists_buf
    lists_buf = bytearray()
    rows = []  # (tile_off, list_off, count) for index = (lv-1)*9 + dir*3 + k

    for lv in range(1, 8):
        for d in range(3):
            for k in range(3):
                sprites = make_held_pose(lv, d, k)
                assert 1 <= len(sprites) <= 3, (lv, d, k, len(sprites))
                tbytes = b"".join(encode_2bpp_8x16(sp[3]) for sp in sprites)
                if tbytes not in pose_tiles_map:
                    # 16-byte align for GDMA!
                    while len(tiles_buf) % 16 != 0:
                        tiles_buf.append(0)
                    pose_tiles_map[tbytes] = len(tiles_buf)
                    tiles_buf += tbytes
                toff = pose_tiles_map[tbytes]

                lbytes = bytearray()
                for n, (dx, dy, pal, _) in enumerate(sprites):
                    lbytes.append(dy & 0xFF)
                    lbytes.append(dx & 0xFF)
                    lbytes.append(n * 2)
                    lbytes.append(pal)
                lbytes = bytes(lbytes)
                if lbytes not in list_map:
                    list_map[lbytes] = len(lists_buf)
                    lists_buf += lbytes
                loff = list_map[lbytes]
                rows.append((toff, loff, len(sprites)))

    return bytes(tiles_buf), bytes(lists_buf), rows


def generate_blood_art():
    # 1. BG tiles: 4 tiers x 3 stages (0,1,2) x 2 dirs (H,V) = 24 sets,
    #    plus shared break(3) & ash(4) x 2 dirs = 4 sets -> 28 sets x 128 B = 3,584 B!
    #    Layout of sc_bg_tiles:
    #      tier t (0..3), dir v (0=H, 1=V), stage s (0..2): index = t*6 + v*3 + s  (0..23)
    #      shared break/ash: dir v (0=H, 1=V), stage 3->0, 4->1: index = 24 + v*2 + (s-3) (24..27)
    bg_bytes = bytearray()
    for tier in range(4):
        for v in (0, 1):
            for st in range(3):
                tiles = scatter_tier_h(tier, st)
                if v:
                    tiles = [rot_up_8(t) for t in tiles]
                for t in tiles:
                    bg_bytes += encode_2bpp_8x8(t)
    for v in (0, 1):
        for st in (3, 4):
            tiles = scatter_cool_h(st)
            if v:
                tiles = [rot_up_8(t) for t in tiles]
            for t in tiles:
                bg_bytes += encode_2bpp_8x8(t)
    assert len(bg_bytes) == 28 * 128

    # 2. OBJ sprites: 18 x 32 = 576 B
    obj_bytes = bytearray()
    for sp in make_scatter_sprites():
        obj_bytes += encode_2bpp_8x16(sp)
    assert len(obj_bytes) == 576

    # 3. Held guns: 63 poses (7 lv x 3 dir x 3 state)
    held_tiles, held_lists, held_rows = build_held_pack()

    row_lines = []
    for i, (toff, loff, cnt) in enumerate(held_rows):
        row_lines.append(f"    ({toff}u64, {loff}u64, {cnt}u8),")

    out = []
    out.append("// ---- drawn by work/art/draw/gun_scatter.py ----\n")
    out.append(f"const SC_HELD_ROWS: [(u64, u64, u8); {len(held_rows)}] = [\n" + "\n".join(row_lines) + "\n]\n")
    out.append('const SC_HELD_TILES_HEX: str = """\n' + hex_block(held_tiles) + '\n"""\n')
    out.append('const SC_HELD_LISTS_HEX: str = """\n' + hex_block(held_lists) + '\n"""\n')
    out.append('const SC_BG_HEX: str = """\n' + hex_block(bytes(bg_bytes)) + '\n"""\n')
    out.append('const SC_OBJ_HEX: str = """\n' + hex_block(bytes(obj_bytes)) + '\n"""\n')
    return "\n".join(out)


def write_ui_updates():
    ui = make_ui_bytes()
    # 1. Update ICON_SCATTER_EMBER in knight_weapons.blood (replace only its 16 rows)
    wtxt = open(WEAPONS_BLOOD).read()
    icon_lines = "\n".join("    " + l.strip() for l in ICON_16_STR.strip().splitlines())
    pat = r'(const ICON_SCATTER_EMBER: str = """\n).*?(\n    """)'
    new_wtxt, n = re.subn(pat, r"\g<1>" + icon_lines + r"\g<2>", wtxt, count=1, flags=re.S)
    assert n == 1, "ICON_SCATTER_EMBER not found"
    open(WEAPONS_BLOOD, "w").write(new_wtxt)

    # 2. Update weapon 9 lines in knight_ui.blood (BIG_HEX, SLOTS_HEX, CARD_ART_HEX, ARMS_HEX)
    utxt = open(UI_BLOOD).read()

    def replace_hex_entry(txt, const_name, entry_idx, lines_per_entry, new_bytes):
        m = re.search(rf'(const {const_name}: str = """\n)(.*?)(\n    """)', txt, flags=re.S)
        assert m, f"{const_name} not found"
        rows = m.group(2).splitlines()
        start = entry_idx * lines_per_entry
        hx = new_bytes.hex().upper()
        row_hex_len = len(rows[start].strip())
        assert len(hx) == row_hex_len * lines_per_entry, (const_name, len(hx), row_hex_len * lines_per_entry)
        for j in range(lines_per_entry):
            rows[start + j] = "    " + hx[j * row_hex_len : (j + 1) * row_hex_len]
        return txt[: m.start(2)] + "\n".join(rows) + txt[m.end(2) :]

    # BIG_HEX: 4 lines per item (256 B = 512 hex chars = 4 x 128)
    utxt = replace_hex_entry(utxt, "BIG_HEX", 9, 4, ui["big_bytes"])
    # SLOTS_HEX: 1 line per item (64 B = 128 hex chars)
    utxt = replace_hex_entry(utxt, "SLOTS_HEX", 9, 1, ui["slot_bytes"])
    # CARD_ART_HEX: 4 lines per item (256 B)
    utxt = replace_hex_entry(utxt, "CARD_ART_HEX", 9, 4, ui["card_bytes"])
    # ARMS_HEX: 2 lines per weapon (plain 64 B + white 64 B)
    utxt = replace_hex_entry(utxt, "ARMS_HEX", 9, 2, ui["arm_plain_bytes"] + ui["arm_white_bytes"])
    open(UI_BLOOD, "w").write(utxt)
    print("Updated ICON_SCATTER_EMBER in knight_weapons.blood and weapon 9 in knight_ui.blood")


# ==============================================================================
# 6. PREVIEW RENDERER (visual check!)
# ==============================================================================

def render_preview(out_path):
    BG = (16, 40, 52)
    STEEL_RGB = [BG, (14, 18, 36), (144, 178, 214), (248, 252, 255)]
    FIRE_RGB = [BG, (160, 56, 8), (248, 152, 24), (255, 248, 200)]
    FIRE_HOT = [BG, (180, 48, 8), (248, 160, 32), (255, 255, 232)]
    PALS_RGB = {FIRE_PAL: FIRE_RGB, STEEL_PAL: STEEL_RGB}

    img = np.zeros((280, 380, 3), np.uint8)
    img[:, :] = BG

    def blit_sprites(sprites, ox, oy):
        # Draw back-to-front so sprite 0 is on top (matches GB OAM priority)
        for dx, dy, pal, arr in reversed(sprites):
            rgb = PALS_RGB[pal]
            for y in range(16):
                for x in range(8):
                    v = int(arr[y, x])
                    if v:
                        px, py = ox + dx + x, oy + dy + y
                        if 0 <= px < img.shape[1] and 0 <= py < img.shape[0]:
                            img[py, px] = rgb[v]

    # Rows 0..2: All 7 levels held RIGHT (k=0 rest, k=1 fire, k=2 cool)
    for lv in range(1, 8):
        for k in range(3):
            blit_sprites(make_held_pose(lv, 0, k), 14 + (lv - 1) * 44, 18 + k * 24)
    # Row 3: All 7 levels UP (rest) & DOWN (rest)
    for lv in range(1, 8):
        blit_sprites(make_held_pose(lv, 1, 0), 16 + (lv - 1) * 32, 108)
        blit_sprites(make_held_pose(lv, 2, 0), 16 + (lv - 1) * 32, 128)
    # Level VII UP & DOWN firing!
    blit_sprites(make_held_pose(7, 1, 1), 250, 108)
    blit_sprites(make_held_pose(7, 2, 1), 282, 128)

    # UI icons (top right): 16x16 icon + 32x32 big plinth
    ui = make_ui_bytes()
    for y in range(16):
        for x in range(16):
            v = int(ui["icon16"][y, x])
            if v:
                img[10 + y, 330 + x] = STEEL_RGB[v]
    for y in range(32):
        for x in range(32):
            v = int(ui["big32"][y, x])
            if v:
                img[34 + y, 324 + x] = FIRE_RGB[v]

    # Rows 4..5: All 4 Blast Tiers (stage 1 peak & stage 2 billow) assembled 48x32!
    sc_map = [
        (0, 1, 4, False), (0, 2, 4, True),
        (1, 0, 0, False), (1, 1, 5, False), (1, 2, 5, True), (1, 3, 0, True),
        (2, 0, 1, False), (2, 1, 5, False), (2, 2, 5, True), (2, 3, 1, True),
        (3, 0, 1, False), (3, 1, 6, False), (3, 2, 6, True), (3, 3, 1, True),
        (4, 0, 2, False), (4, 1, 6, False), (4, 2, 6, True), (4, 3, 2, True),
        (5, 0, 3, False), (5, 1, 7, False), (5, 2, 7, True), (5, 3, 3, True),
    ]
    for tier in range(4):
        for st_i, st in enumerate((1, 2)):
            tiles = scatter_tier_h(tier, st)
            cone = np.zeros((32, 48), np.uint8)
            for col, row, ti, vf in sc_map:
                t = tiles[ti][::-1, :] if vf else tiles[ti]
                cone[row * 8 : row * 8 + 8, col * 8 : col * 8 + 8] = t
            ox = 8 + tier * 56
            oy = 162 + st_i * 38
            pal = FIRE_HOT if st == 1 else FIRE_RGB
            for y in range(32):
                for x in range(48):
                    v = int(cone[y, x])
                    if v:
                        img[oy + y, ox + x] = pal[v]

    # Bottom row: All 18 OBJ sprites
    for i, sp in enumerate(make_scatter_sprites()):
        ox = 8 + i * 16
        oy = 250
        for y in range(16):
            for x in range(8):
                v = int(sp[y, x])
                if v:
                    img[oy + y, ox + x] = FIRE_HOT[v]

    Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(out_path)
    ht, hl, hr = build_held_pack()
    print(f"Wrote {out_path} | held_tiles={len(ht)}B held_lists={len(hl)}B rows={len(hr)}")


if __name__ == "__main__":
    if "--write" in sys.argv:
        block = generate_blood_art()
        text = open(SCATTER_BLOOD).read()
        marker = "// ---- drawn by work/art/draw/gun_scatter.py ----"
        if marker in text:
            text = text[: text.index(marker)] + block
        else:
            text = text.rstrip() + "\n\n" + block
        open(SCATTER_BLOOD, "w").write(text)
        print(f"Updated {SCATTER_BLOOD} ({len(block)} chars of art)")
        write_ui_updates()
    else:
        out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/gun_scatter_preview.png"
        render_preview(out)
