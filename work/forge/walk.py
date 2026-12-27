"""Run the linked seed walk, checking each forge on both hands before leaving it."""

from collections import Counter

import seeds as walk
from klib import REST

visit = walk.visit
totals = Counter()


def forge():
    visit()
    if not walk.r("forge_open"):
        return
    before = walk.state()
    for hand in (0, 1):
        assert walk.call("forge", hand)
        cards = [walk.r("cards", i) for i in range(3)]
        assert cards[0] < 8 and cards[2] == 255
        if cards[1] >= 8:
            assert cards[1] == 8 + 8 * hand and walk.r("kind") == REST
            offers[hand].append(walk.r("step"))
    walk.restore(before)


walk.visit = forge
walk.invoke = walk.build()
rom = walk.Cart()
try:
    for i in range(10000):
        walk.seed = i * 40503 & 65535
        walk.cart = rom if i < 320 else None
        walk.seen, walk.failed = {}, set()
        offers = [[], []]
        walk.run()
        assert not walk.failed, (walk.seed, walk.failed)
        assert offers[0] == offers[1] and len(offers[0]) == 1, (walk.seed, offers)
        totals[offers[0][0]] += 1
finally:
    rom.close()
print("One offer on both starter weapons, by rest", totals, walk.totals)
