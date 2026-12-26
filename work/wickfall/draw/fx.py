"""Wickfall's effects: shots, flashes, smoke, dust, splinters and numbers. Each is drawn round its own point (0, 0).

Pictures are typed out, 1 outline, 2 body, 3 light. `twin` lays one half and its mirror, so the second half costs no tiles."""
from kit import *


def pic(t): return art(t)


def one(pal, a, x=None, y=None):
    """A picture on its point: centred, or with its top left corner at (x, y)."""
    h, w = a.shape
    return Frame((pal, a, -(w // 2) if x is None else x, -(h // 2) if y is None else y))


def twin(pal, half, y, gap=0):
    """The left half and its mirror. The half is 8 wide, with a pixel in its first and its last column, so both cut into the same tile."""
    assert half.shape[1] == 8 and half[:, 0].any() and half[:, 7].any(), 'half'
    return Frame((pal, half, -8 - gap, y), (pal, half[:, ::-1], gap, y))


def parts(pal, *at):
    """Several small pictures, each (picture, x, y of its top left corner), or with a 1 more to mirror it."""
    f = Frame()
    for q in at: f.add(pal, q[0][:, ::-1] if len(q) > 3 else q[0], q[1], q[2])
    return f


SLUG = pic("..1..... .....1.. ...11... ..1221.. .122221. 11111111 12333321 12333321 12333321 12333321 12333321 .123321. ..1331.. ...11...")
SLANT = pic("11...... .121.... .1221... ..12221. ..123321 .1233331 .1233331 .1233331 ..123331 ...12221 ....111.")
SIDE = pic("..1111.. .122221. 12333321 23333332 23333332 12333321 .122221. ..1111..")
SIDE_TAIL = pic("...11 .1.12 ..122 1..12 ..122 .1.12 ...11")

FLASH = [pic("1.122333 .1222333 .1223333 11223333 .1222333 ..122333 .1.12233 1..12233 ...11223 ....1223 .....122 ....1.12 ......12 .......1"),
         pic("1.....12 .1.11223 ..122233 .1122333 11..1223 1....122 .....112 ...1..12 .......1 ......1. .......1"),
         pic("1......1 .1...... .....1.1 ..1....2 ...1...1 1....... .......1")]

SHELL = [pic(".11. 1331 1231 1231 1221 .11."), pic("..11. .1331 12321 1221. .11.."), pic(".1111. 133331 122111 .1111.")]

EMBER = pic("...1.... ..121... ..121.1. .1221121 .1221221 11222221 12233221 12333321 12333321 12233211 .1222211 1122121. 121121.. 1.1.11.. ....1...")

SPARK = [pic("...2... ...3... .1.3.1. 2333332 .1.3.1. ...3... ...2..."), pic("1...1 .2.2. ..... .2.2. 1...1")]

# Smoke: a ball, a bigger one, one with a hole, and what's left of it.
PUFF = [pic(".1111. 133221 133221 122221 122211 .1111."),
        pic("..1111.. .133221. 13332221 13322221 13222221 12222211 .122211. ..1111.."),
        pic("..111... .13321.. 1332.121 132...21 12....21 121.1221 .122221. ..1111.."),
        pic(".11..... 1321.... 121..... .1....1. .....121 ..1..121 .121..1. ..1.....")]

DUST = [pic("....1111 .1113321 13321221 12221221 11111111"), pic("..111... .13321.. 13332111 12221321 11111221 1....111")]

# Three pieces of one plank, lit from above.
PLANK = [pic("11111111 12222221 13331331 13133331 11111111"), pic("......11 ....1121 ..112231 .1223331 12333311 133311.. 1311.... 11......"), pic("..111 .1231 .1231 .1231 12331 12311 1231. 1231. 111..")]

CHIP = [pic("1......1 .2.11.2. ..2332.. .133331. .133331. ..2332.. .2.11.2. 1......1"), pic("2..1..2. ...2.... .2...2.1 1..3..2. ...2.... .2...1.. 1.....2.")]

STAR = pic("1......1 .1.....2 ..2....3 ...32..3 ....3333 11223333 ....3333 ...32..3 ..2....3 .1.....2 1......1")
RING = [pic("......11 ...11222 .1122233 12233311 1223311. 12233311 .1122233 ...11222 ......11"), pic("11111111 22222222 33333333 11111111 ........ 11111111 22222222 22222222 11111111"),
        pic("....1122 ..122211 .1221... 1221.... 121..... 1221.... .1221... ..122... ......11")]
ARC = pic("......11 ...122.. ..12.... .12..... 11...... .1...... ........ ...1.... ......11")

POP = [pic("1......2 .2.....3 ..32..33 ..333333 ...33333 ..233333 12333333 ...33333 ..333333 ..32..33 .2.....3 1......2"),
       pic("1....122 ..122233 .12333.. .233.... 1233.... 123..... 1233.... .233.... .12333.. ..122233 1....122"),
       pic("1......2 ..12.... .12...1. 12...... ........ 1......1 ........ 12...... .12...1. ..12.... 1......2")]

HEART = pic("....1... ...12... ...121.. ..1221.. .122221. .1223221 12233321 12333321 12333321 .123321. ..1111..")
GLINT = pic("..3.. ..... 3.3.3 ..... ..3..")

WISP = [pic("...12... ...12... ....12.. ....12.. ....12.. ...12... ...12... ..12.... ..12.... ..12.... ...12... ...12... ....12.. ....12.. ...12... ...12..."),
        pic("....12.. .....12. .....12. ....12.. ...12... ..12.... .12..... .12..... ..12.... ...12... ....12.. .....12. .....12. ....12.. ...12... ...1...."),
        pic("..12.... .1..12.. .1...12. ..12.12. ....12.. ........ ...12... ..1..... .12..... ..12.... ........ ....12.. ....12.. ........ ........ ...1....")]


DIGITS = [pic(t) for t in (
    ".111111. 13333331 13333331 13311331 13311331 12211221 12211221 12222221 12222221 .111111.",
    ".11111.. 133331.. 133331.. 113331.. .13331.. .12221.. 11222111 12222221 12222221 11111111",
    "1111111. 13333331 13333331 11111331 13333331 12222221 12211111 12222221 12222221 11111111",
    "1111111. 13333331 13333331 11111331 .1333331 .1222221 11111221 12222221 12222221 1111111.",
    "11111111 13311331 13311331 13311331 13333331 12222221 11111221 ....1221 ....1221 ....1111",
    "11111111 13333331 13333331 13311111 1333333. 12222221 11111221 12222221 12222221 1111111.",
    ".1111111 13333331 13333331 13311111 13333331 12222221 12211221 12222221 12222221 .111111.",
    "11111111 13333331 13333331 11111331 ...13331 ..12221. ..1221.. .12221.. .1221... .1111...",
    ".111111. 13333331 13333331 13311331 .133331. 12222221 12211221 12222221 12222221 .111111.",
    ".111111. 13333331 13333331 13311331 13333331 12222221 11111221 12222221 12222221 1111111.")]


def digits(): return [Frame((WAX, a, 0, 0)) for a in DIGITS]
def times(): return Frame((WAX, pic(".11.11. 1331331 1333331 .13331. .12221. 1222221 1221221 .11.11."), 0, 2))


def effects():
    m = lambda q: q[:, ::-1]                                              # a mirrored picture costs no tiles if it's 8 wide
    a, b, s = PLANK; bit = SHELL[2]
    return dict(
        bullet=[(one(FIRE, SLUG, -4, -8), 3), (one(FIRE, m(SLUG), -4, -8), 3)],
        bullet_right=[(one(FIRE, SLANT), 3)], bullet_left=[(one(FIRE, m(SLANT)), 3)],
        blast=[(parts(FIRE, (SIDE, -1, -4), (SIDE_TAIL, -6, -4)), 3), (parts(FIRE, (SIDE, -1, -4), (SIDE_TAIL, -5, -3)), 3)],
        flash=[(twin(FIRE, h, y), 2) for h, y in zip(FLASH, (0, 1, 3))],
        shell=[(one(FIRE, SHELL[i]), 3) for i in (0, 1, 2, 1)],
        ember=[(one(DANGER, EMBER, -4, -8), 4), (one(DANGER, m(EMBER), -4, -8), 4)],
        spark=[(one(FIRE, SPARK[0]), 3), (one(FIRE, SPARK[1]), 3)],
        puff=[(one(STEEL, q), t) for q, t in zip(PUFF, (4, 5, 5, 5))],
        dry=[(one(STEEL, PUFF[0], -3, 0), 3), (parts(STEEL, (PUFF[0], -5, 3), (PUFF[0], 0, 7)), 3), (one(STEEL, PUFF[3], -4, 7), 4)],
        dust=[(twin(STEEL, DUST[0], -5, 1), 3), (twin(STEEL, DUST[1], -6, 4), 4), (parts(STEEL, (PUFF[0], -18, -7), (PUFF[0], 12, -7)), 4), (parts(STEEL, (PUFF[3], -21, -10), (m(PUFF[3]), 13, -10)), 4)],
        splinters=[(parts(WAX, (a, -9, -7), (b, 1, -8), (s, -2, -2), (a, 0, 3)), 3),
                   (parts(WAX, (m(b), -13, -10), (s, 5, -13), (a, 5, 0), (b, -9, 3)), 4),
                   (parts(WAX, (s, -16, -9), (m(b), 8, -12), (a, -12, 9), (s, 11, 5), (bit, -2, -3)), 4),
                   (parts(WAX, (a, -20, -4), (s, 14, -6), (b, -13, 16), (bit, 15, 13), (bit, -2, 6)), 4)],
        chip=[(one(FIRE, CHIP[0]), 2), (one(FIRE, CHIP[1]), 3), (one(FIRE, SPARK[1]), 3)],
        ring=[(twin(FIRE, STAR, -6), 3), (parts(FIRE, (RING[0], -12, -5), (RING[1], -4, -5), (m(RING[0]), 4, -5)), 3), (twin(FIRE, RING[2], -5, 6), 4), (twin(FIRE, ARC, -5, 11), 4)],
        pop=[(twin(FIRE, h, -(h.shape[0] // 2)), t) for h, t in zip(POP, (3, 3, 4))] + [(parts(FIRE, *((SPARK[1], x, y) for x in (-10, 5) for y in (-8, 4))), 4)],
        heart=[(one(FIRE, HEART, -4, -6), 5), (one(FIRE, m(HEART), -4, -11), 5), (one(FIRE, SPARK[1], -2, -14), 4)],
        glint=[(one(FIRE, GLINT), 3), (one(FIRE, SPARK[0]), 4), (one(FIRE, GLINT), 3)],
        smoke=[(one(STEEL, w), 6) for w in WISP] + [(one(STEEL, PUFF[3], -4, -9), 6)])


def tiles():
    """Every different 8x16 sprite in here, mirrored ones counted once."""
    seen = {}
    fr = [(n, f) for n, v in effects().items() for f, _ in v] + [('digits', f) for f in digits() + [times()]]
    for n, f in fr:
        for _, _, px, _ in f.sprites():
            if not any(q.tobytes() in seen for q in (px, px[:, ::-1])): seen[px.tobytes()] = n
    return seen


if __name__ == '__main__':
    from collections import Counter
    t = tiles(); print(len(t), 'sprites of 48:', dict(Counter(t.values())))
    for n, v in effects().items():
        most = [int(max(sum(y <= k < y + 16 for _, y, _, _ in f.sprites()) for k in range(-40, 60))) for f, _ in v]
        print(n, 'drawings', len(v), 'most on a line', most)
