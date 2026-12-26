"""What came after the six places: the anvil, the golden crawler, two more gifts and the suits.

anvil(), gold()   {animation: (loops, [(Frame, ticks), ...])}, like the creatures in creatures.py
gifts()           {name: [(Frame, ticks), ...]}, like gifts.py
SUITS             four palettes to put in place of commons.SPRITES[SUIT]; the first is today's"""
from kit import *
import creatures, gifts as six
from creatures import Doll, pair, L, T


# ---- the anvil: a poor thing under an iron block. Flat on top as nothing else is, so that's where boots go ----

PLATE = '33333333333333 33333333333333 22222222222222 22222222222222 .222222222222.'


def anvil_pose(top, feet=(0, 0), shut=False):
    """`top` is the row of the plate's bright edge. The body is black and hardly half as wide, a pixel forward of the middle, and all
    you see of it is eyes, their outer corners pulled down with worry. `feet` are how far each is lifted."""
    d = Doll(STEEL)
    d.poly([(-4, top + 5), (5, top + 5), (5, -3), (-4, -3)], 1)
    for x, up in zip((-5, 2), feet): d.rows(x, -3 - up, '.222 2222' if x < 0 else '222. 2222')
    for x in (-3, 1):
        if shut: d.rows(x, top + 8, '333')
        else: d.rows(x, top + 6, '.33 313 333' if x < 0 else '33. 313 333')
    d.rows(-7, top, PLATE)
    return d.ink()


def anvil_death(k):
    if k == 2:                                                               # the same drops as everyone's, in iron
        f = creatures.drops(); f.layers = [(STEEL, *q[1:]) for q in f.layers]
        return f
    d = Doll(STEEL)
    if k == 0: d.rows(-7, -6, PLATE)
    else: d.rows(-11, -12, '.....33 ...3333 .333322 3332222 222222. .2222.. .22....')
    return d.ink().frame() if k == 0 else pair(d)


def anvil():
    walk = [anvil_pose(-14, (0, 1)), anvil_pose(-13), anvil_pose(-14, (1, 0)), anvil_pose(-13, shut=True)]
    return dict(walk=(True, [(d.frame(), 6) for d in walk]), death=(False, [(anvil_death(k), 4) for k in range(3)]))


def gold():
    """One crawler in a great many is gold."""
    return {n: (loops, [(Frame(*[(FIRE, a, x, y) for _, a, x, y in f.layers]), t) for f, t in fs]) for n, (loops, fs) in creatures.crawler().items()}


# ---- gifts ----

GIFTS = dict(
    shield=(FIRE, """
33333333333333
32222222222223
32222233222223
32222233222223
32222333322223
32222333322223
32223333332223
32223333332223
32223322332223
.322233332223.
.322222222223.
..3222222223..
...33222233...
.....3333.....
""", {2: '32222222222223', 3: '32222233222223', 4: '32222233222223'}),
    crates=(FIRE, """
...........33.
..........3333
..........3333
...33.....1111
....33....2332
33333.....2332
312223....1111
3212223.......
32212223......
32221112333...
32212221223...
32122222123...
31222222213...
33333333333...
""", {0: '..............', 1: '...........33.', 2: '..........3333', 3: '..........3333', 4: '...33.....1111', 5: '33333.....2332', 6: '312223....2332', 7: '3212223...1111'}),
)


def gifts(): return {n: [(six.gift(p, r), 24)] + ([(six.gift(p, r, c), 8)] if c else []) for n, (p, r, c) in GIFTS.items()}


# ---- suits: edge light, white, cloth ----

SUITS = [
    [None, (13, 16, 25), (31, 31, 31), (2, 2, 5)],         # midnight
    [None, (9, 21, 13), (31, 31, 31), (0, 5, 3)],          # bottle green
    [None, (21, 13, 25), (31, 31, 31), (5, 1, 6)],         # plum velvet
    [None, (28, 24, 12), (31, 31, 31), (1, 1, 2)],         # black tie, piped in gold
]
