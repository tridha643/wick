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


def bullet():
    """A hot slug, nose down."""
    a = pic("...1.... ..12.... ..121... .1221... .12221.. .122221. 12233221 12333321 12333321 12333321 12333321 .123321. ..1221.. ...11...")
    b = pic("....1... ....21.. ...121.. ...1221. ..12221. .122221. 12233221 12333321 12333321 12333321 12333321 .123321. ..1221.. ...11...")
    return [(one(FIRE, a, -4, -9), 3), (one(FIRE, b, -4, -9), 3)]


def flash():
    """Under his soles, spreading down."""
    a = pic("1.122333 .1222333 .1223333 11223333 .1222333 ..122333 .1.12233 1..12233 ...11223 ....1223 .....122 ....1.12 ......12 .......1")
    b = pic("1.....12 .1.11223 ..122233 .1122333 11..1223 1....122 .....112 ...1..12 .......1 ......1. .......1")
    c = pic("1......1 .1...... .....1.1 ..1....2 ...1...1 1....... .......1")
    return [(twin(FIRE, a, 0), 2), (twin(FIRE, b, 1), 2), (twin(FIRE, c, 3), 2)]


def effects():
    return dict(bullet=bullet(), flash=flash())
