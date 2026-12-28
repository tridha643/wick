"""Run the cartridge's own generator code against both paces on the same 1,000 seeds."""

from collections import Counter
from hall import root, sys, SYM

sys.path[:0] = [str(root / "work/final"), str(root / "tools")]
import seeds as s
from seeds import call, go, r, m, BOSS, REST, SHRINE, AMBUSH, FORK

s.invoke, s.cart = s.build(), None
counts = Counter()


def boundary(side):
    """At seven seconds a room he's lost the scent, even after a warning."""
    snap = s.state()
    for seconds, lit, expected in [(6, 1, False), (7, 3, False), (6, 3, True)]:
        s.restore(snap)
        m[SYM["lit"]] = lit
        m[SYM["run_area_time"]] = seconds
        go(side)
        assert bool(r("sold") & 32) == expected
        if expected:
            warned = s.state()
            for total in (13, 14, 256):
                s.restore(warned)
                m[SYM["run_area_time"] : SYM["run_area_time"] + 2] = total.to_bytes(2, "little")
                go(r("leave"))
                assert (r("room") == SYM["sh_room"]) == (total < 14)
                assert not r("sold") & 32
    s.restore(snap)


def run(seed, fast):
    s.seed = seed
    m[s.START : s.END] = bytes(s.END - s.START)
    m[SYM["run_seed"] : SYM["run_seed"] + 2] = seed.to_bytes(2, "little")
    m[SYM["run_opened"]] = m[SYM["lit"]] = 1
    m[SYM["run_found"] : SYM["run_found"] + 2] = b"\x01\x01"
    call("wake")
    go(3)
    seen, route = set(), []
    warned = False
    previous = None
    while True:
        area, node, kind = r("area"), r("node"), r("kind")
        if r("room") == SYM["sh_room"]:
            assert warned and previous not in (BOSS, REST, SHRINE, AMBUSH)
            assert area in (2, 3, 4) and area not in seen and node in (2, 3)
            seen.add(area)
            assert (r("visited") >> 6) == len(seen) <= 2
            assert r("sold") & 64 and r("locks") and r("locks", 1)
            m[SYM["run_sold"]] |= 128
            m[SYM["run_locks"] + 1] = 0
            go(1)
            assert r("node") == node and r("area") == area
            kind = r("kind")
            assert kind in (0, FORK) and not r("reward"), (area, node, kind, r("reward"))
        warned = bool(r("sold") & 32)
        if warned:
            assert area in (2, 3, 4) and node in (1, 2) and area not in seen
        route.append(
            (area, node, kind, r("room"), r("flip"), r("reward"), *(r("offer", i) for i in range(4)))
        )
        assert len(route) < 100
        previous = kind
        if kind == SHRINE:
            assert call("claim")
        if kind == BOSS:
            call("boss")
            if area == 5:
                break
        m[SYM["run_area_time"]] = 0 if fast else 75
        side = r("leave")
        if fast and area in (2, 3, 4) and node == 0 and not seen and (seed ^ seed >> 8) & 3:
            boundary(side)
        if kind == REST:
            sides = [i for i in range(4) if r("exits", i) != 255]
            side = sides[seed % len(sides)]
        go(side)
    counts[fast, len(seen)] += 1
    assert len(seen) == (2 if fast else int(((seed ^ seed >> 8) & 3) == 0)), (seed, fast, seen)
    return route


for index in range(int(sys.argv[1]) if len(sys.argv) > 1 else 1000):
    seed = index * 40503 & 65535
    assert run(seed, True) == run(seed, False), seed
print("identical itineraries and offers", dict(counts))
