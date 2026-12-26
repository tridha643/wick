"""The title, the camp and the card that comes up when he dies, on the same 8 pixel grid as everything else.

The title and the camp are walls of a room (128x128 between the shaft's sides), so the game is played in front of them.
Name, best score and buttons share two edges, x 8 and 120, round the candle's own centre line at 64. Palette GLOW is wall, brown, orange, cream."""
from kit import *
import gifts

FONT = gifts.font()
INK, EMBER = 0, 1


def write(p, x, y, words, step=8):
    """Words in the 8x8 letters, on the bar's colours."""
    for i, c in enumerate(words):
        if c != ' ': p.a[y:y + 8, x + i * step + 1:x + i * step + 8] = FONT[c][:, 1:]


# ---- big letters ----
# Strokes on a 12x20 body: 4 wide, with cut corners. (x, y, w, h) boxes, then boxes cut out.
BIG = {
    'W': ([(0, 0, 4, 20), (6, 7, 3, 13), (11, 0, 4, 20), (0, 16, 15, 4)], [(0, 19, 1, 1), (14, 19, 1, 1)], 15),
    'I': ([(0, 6, 6, 14)], [], 6),
    'C': ([(0, 0, 4, 20), (0, 0, 12, 4), (0, 16, 12, 4)], [(0, 0, 1, 1), (0, 19, 1, 1)], 12),
    'K': ([(0, 0, 4, 20), (4, 8, 5, 4), (7, 6, 4, 3), (8, 0, 4, 8), (7, 11, 4, 3), (8, 12, 4, 8)], [], 12),
    'F': ([(0, 0, 4, 20), (0, 0, 12, 4), (0, 8, 10, 4)], [(0, 0, 1, 1)], 12),
    'A': ([(0, 0, 4, 20), (8, 0, 4, 20), (0, 0, 12, 4), (0, 10, 12, 4)], [(0, 0, 1, 1), (11, 0, 1, 1)], 12),
    'L': ([(0, 0, 4, 20), (0, 16, 11, 4)], [(0, 19, 1, 1)], 11),
}


def logo(p, y, gap=3):
    word = 'WICKFALL'
    wide = sum(BIG[c][2] for c in word) + gap * (len(word) - 1)
    x = (128 - wide) // 2
    m = np.zeros((p.h, p.w), bool)
    wick = None
    for c in word:
        on, off, w = BIG[c]
        for bx, by, bw, bh in on: m[y + by:y + by + bh, x + bx:x + bx + bw] = True
        for bx, by, bw, bh in off: m[y + by:y + by + bh, x + bx:x + bx + bw] = False
        if c == 'I': wick = x + 3
        x += w + gap
    return m, wick, wide


def big_text(words):
    """Card headlines: 8 wide, 16 high, from the small letters stretched twice as tall and shaded."""
    p = Pic(len(words) * 8, 16)
    for i, c in enumerate(words):
        if c == ' ': continue
        t = (FONT[c] == 3).repeat(2, 0)
        p.a[:, i * 8:i * 8 + 8][t] = 3
        p.a[9:, i * 8:i * 8 + 8][t[9:]] = 2
    return p.a


FLAME = art("""
...1....
..12....
..122...
.1232...
.12332..
.123321.
.123321.
..1221..
""")


def halo(p, cx, cy, r, tight=1.0, only=True):
    """Light on the wall: brown, then orange close to it, dithered out to nothing. The same left and right, which halves the tiles."""
    p.bay[:, 64:] = p.bay[:, :64][:, ::-1]
    d = np.sqrt((p.X - cx) ** 2 + ((p.Y - cy) * 1.05) ** 2) / r
    p.a[only & (p.a == 0) & (p.bay < np.clip((1 - d) * 1.9, 0, 1))] = 1
    p.a[only & (p.a == 1) & (p.bay < np.clip((.36 * tight - d) * 2.2, 0, .5))] = 2


def button(c):
    """A round button with its letter."""
    t = np.zeros((8, 8), np.uint8)
    t[0:7, 1:7] = 2; t[1:6, 0:8] = 2
    letter = {'A': ['.11.', '1..1', '1111', '1..1', '1..1']}[c]
    for y, r in enumerate(letter):
        for x, v in enumerate(r):
            if v == '1': t[1 + y, 2 + x] = 0
    return t


LEFT, WIDE = 8, 112     # name, best score and buttons all share these two edges
BEST = 72, 32           # where the best score's four digits go


def title(wall):
    """The well's first room at night. His own light on the wall, the name above him, what to press below the floor."""
    p, g = Pic(128, 128), np.zeros((16, 16), int)
    p.a[:] = wall
    g[0:10] = GLOW
    p.a[0:80] = 0
    halo(p, 64, 60, 62)
    m, wick, wide = logo(p, 8)
    assert wide == WIDE
    # A dark gap round the letters, then the letters, cream above and orange below.
    near = m.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1, 2): near |= p.shift(m, dx, dy)
    p.a[near] = 0
    p.a[m] = 3
    p.a[m & (p.Y > 21)] = 2
    y0 = 6
    p.a[y0:y0 + 8, wick - 4:wick + 4] = np.where(FLAME > 0, FLAME, p.a[y0:y0 + 8, wick - 4:wick + 4])
    # The best score, on a plate of its own under the name.
    p.a[32:40, LEFT:LEFT + WIDE] = 0
    g[4, 1:15] = BAR
    write(p, 24, 32, 'BEST'); write(p, *BEST, '0000')
    # What to press, under the floor.
    p.a[104:128, LEFT:LEFT + WIDE] = 0
    g[13:16, 1:15] = BAR
    for y, words in ((107, 'JUMP'), (116, 'IN AIR SHOOT')):
        p.a[y + 1:y + 8, 16:24] = button('A')[:7]
        write(p, 28, y, words, 7)
    p.a[104, LEFT:LEFT + WIDE] = 1; p.a[127, LEFT:LEFT + WIDE] = 1
    return dict(back=p.a, pal=g)


def camp(wall):
    """Three lit recesses in the wall, one behind each gift, and lamps between them. A beam carries the stones above."""
    p, g = Pic(128, 128), np.zeros((16, 16), int)
    p.a[:] = wall
    g[4:12] = GLOW
    p.a[32:96] = 0
    for c in (16, 64, 112):
        arch = p.ell(c, 62, 14, 12) & (p.Y < 62) | p.rect(c - 14, 61.5, 28, 40) & (p.Y < 96)
        rim = arch.copy()
        for dx, dy in ((2, 0), (-2, 0), (0, -2), (1, -1), (-1, -1)): rim |= p.shift(arch, dx, dy)
        rim &= p.Y < 96
        p.a[rim] = 1
        p.a[p.edge(rim, 0, -1) | p.edge(rim, -1, 0) & (p.X < c) | p.edge(rim, 1, 0) & (p.X > c)] = 2
        p.a[arch] = 0
        d = np.sqrt((p.X - c) ** 2 + (p.Y - 84) ** 2) / 26
        p.a[arch & (p.bay < np.clip((1 - d) * 1.3, 0, 1))] = 1
        p.a[p.rect(c - 8, 93, 16, 3)] = 2
        p.a[p.rect(c - 8, 93, 16, 1)] = 3
    for c in (40, 88):
        halo(p, c, 60, 26, 1, np.abs(p.X - c) < 8)
        body = p.rect(c - 5, 50, 10, 16)
        p.a[p.rect(c - 1, 36, 2, 10)] = 1
        p.a[body | p.poly([(c - 6, 50), (c, 45), (c + 6, 50)])] = 1
        p.a[p.rect(c - 4, 51, 8, 13)] = 0
        for y, r in enumerate(FLAME):
            for x, v in enumerate(r):
                if v: p.a[54 + y, c - 4 + x] = v
        p.a[p.rect(c - 6, 49, 12, 1) | p.rect(c - 5, 65, 10, 1)] = 2
    p.a[32] = 2; p.a[33:36] = 1; p.a[33:36, 7::16] = 0
    return dict(back=p.a, pal=g)


HEADS = {'over': 'LIGHTS OUT', 'new': ' NEW BEST '}


def card():
    """20x10 tiles over the lower half of the screen: headline, two lines with the same two edges. In the bar's colours."""
    p = Pic(160, 80)
    p.a[0] = 2
    p.a[16:32, 40:120] = big_text(HEADS['over'])
    write(p, 32, 40, 'SCORE'); write(p, 96, 40, '0000')
    write(p, 32, 56, 'BEST'); write(p, 96, 56, '0000')
    p.a[52, 33:128:4] = 2
    return p.a


if __name__ == '__main__':
    import old_well, commons, hero
    place = old_well.place(); place['pal'][CRATE] = commons.WOOD
    out = []
    R = rooms()
    A = hero.animations()
    for page, room in ((title(place['back'][0]), R[17]), (camp(place['back'][0]), R[16])):
        q = dict(place, back=[page['back']] * 3, backpal=[page['pal']] * 3)
        sc = Screen(well(q, room + ['#........#'], pal=place['pal'])[:144])
        if room is R[17]: sc.frame(A['idle'][1][0][0], 80, 80)
        else:
            sc.frame(A['idle'][1][0][0], 58, 96)
            for x, n in zip((32, 80, 128), ('heal', 'triple', 'pierce')): sc.frame(gifts.gifts()[n][0][0], x, 94)
        im = np.array(sc.show(commons.SPRITES)); out.append(im)
    c = card(); im = out[0].copy() // 3; im[64:144] = np.array([to8(q) for q in place['pal'][BAR]], np.uint8)[c]; out.append(im)
    sheet(out, 3, 4).save(HERE / 'out/pages.png')
