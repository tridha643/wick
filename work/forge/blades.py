"""Forged blades on a real cartridge. Run with work/engine/tools on PYTHONPATH."""

import sys

from blows import armed, bench
from proofs import BRUTE, CRAWLER, FLY, GREAT_HALL, K, WEAPON, YARD, poolview

BLADES = (1, 2, 3, 4, 5, 7, 17)
# The first target is beyond the ordinary edge except for the rising punch.
DIST = {1: (-39, 25), 2: (70, -59), 3: (65, 23), 4: (71, 36), 5: (62, 55), 7: (68, 20), 17: (25, 42)}


def hall(w, d, forged=True):
    g = armed(w, forged, d)
    x = 144 if d else 96
    g.goto(GREAT_HALL, x, 176)
    g.clear()
    for key, value in dict(waves=0, layout=1, inv=129, dir=d, face=d).items():
        g.w(key, value)
    g.step(3)
    return g


def ready(g, w):
    if w == 17:
        g.w("cut_next", 2)
        g.w("chain_wait", 32)
    g.step()


def swing(g, w, f, d):
    keys = ["a"] if f == 0 or (w == 2 and f in range(12, 44, 2)) or (w == 4 and f == 25) else []
    if w == 2 and 11 <= f <= 19:
        keys.append("right" if d else "left")
    g.hold(*keys)
    g.w("inv", 129)
    g.step()


def strikes(w, d, air=False):
    g = hall(w, d)
    x = g.r("px")
    sign = 1 - 2 * d
    if air:
        g.press("up", n=6)
        g.step(2)
    y = g.r("py")
    for i, dx in enumerate(DIST[w]):
        high = w == 5 and i == 0
        g.put(i, FLY if high or air else CRAWLER, x + dx * sign, y - (46 if high else 0), 200, 1 - d)
        g.a(i, "open", 200)
    ready(g, w)
    log = []
    for f in range(58):
        swing(g, w, f, d)
        if w == 5 and g.r("forge_age") & 128:
            # The bottom row of each briar is inked. Use the sprite list for
            # this pose, before the LCD receives it on the next blank.
            sprites = bytes(g.p.memory[0xC000:0xC000 + g.r("oam_i")])
            root = max(y + 16 for y, x, t, flags in zip(*(sprites[i::4] for i in range(4)))
                       if 200 <= t < 212 and not flags & 8)
            lift = g.r("feet_y") - root
            assert (lift == 0 if g.r("ground") else 0 < lift <= 12), (d, f, lift)
        log.append((g.r("forge_age"), g.r("ground"), g.r("sewn"), g.a(0, "hits"),
                    g.a(1, "hits"), (g.a(0, "x") - x) * sign, g.a(0, "y"), g.r("forge_west")))
    g.p.stop(False)
    active = [r for r in log if r[0] & 128]
    assert active and (not air or not active[0][1]), (w, d, air, active[:1])
    if air:
        assert any(not r[1] and min(r[3:5]) < 200 for r in log), (w, d, log[:12])
        return
    first = next((r for r in log if r[3] < 200), None)
    assert first and log[-1][4] < 200, (w, d, first, log[-1])
    if w == 1:
        assert max(r[2] for r in log) == 2
    if w == 2:
        assert 5 <= first[7] <= 8, first
    if w == 3:
        assert first[7] == 11, first
    if w == 4:
        assert log[24][5] < 48 and log[30][3:5] == (160, 160), log[24:31]
    if w == 5:
        assert first[6] <= y - 40
    if w == 7:
        assert first[7] == 24, first
    if w == 17:
        assert min(r[6] for r in log) <= y - 32 and all(r[5] == 25 for r in log[:30])


def terrain(w, d, wall):
    g = hall(w, d)
    x = g.r("px")
    sign = (-1 if w == 1 else 1) * (1 - 2 * d)
    # A solid column across the path, or empty space below the same edge.
    for col in range(16):
        if (col * 16 - x) * sign >= 32:
            for row in (range(6, 12) if wall else range(12, 16)):
                g.q.append((0xC700 + 16 * row + col, 128 if wall else 0))
    if wall:
        g.put(0, CRAWLER, x + sign * 70, 176, 200, 1 - d)
        g.a(0, "open", 200)
    ready(g, w)
    seen = []
    for f in range(24):
        swing(g, w, f, d)
        if g.r("forge_age") & 128:
            seen.append((g.r("forge_east") - x - 8) * sign)
    if wall:
        assert all(a < 32 for a in seen) and g.a(0, "hits") == 200, (w, d, seen)
    else:
        assert max(seen) >= 30, (w, d, seen)
    g.p.stop(False)


def cancel(w, d):
    g = hall(w, d)
    ready(g, w)
    for f in range(24):
        swing(g, w, f, d)
        if g.r("forge_age") & 128 and (w != 2 or g.r("fuse_one")):
            break
    assert g.r("forge_age") & 128
    g.press("down", "b", n=3)
    assert g.r("roll_time") and not any(g.r(k) for k in ("forge_age", "fuse_one", "fuse_two")), (w, d)
    g.step(45)
    g.w("layout", 0)
    g.clear()
    g.put(0, WEAPON, g.r("px"), g.r("py"), 0)
    g.q.append((0xDD02, 1))
    g.step(3)
    for blade, level in ((0, 1), (w, 129)):
        g.press("up", n=2)
        g.step(8)
        assert g.r("blade") == blade and g.r("run_blade_level") == level, (w, d, g.r("blade"))
        assert g.p.memory[0xDD02] == 130 - level and not g.r("forge_age")
    g.p.stop(False)


def bodies(w, d):
    sign = 1 - 2 * d
    g = hall(w, d)
    g.put(0, BRUTE, g.r("px") + sign * 25, 176, 240, 1 - d)
    g.a(0, "open", 200)
    ready(g, w)
    for f in range(30):
        swing(g, w, f, d)
        assert g.a(0, "y") == 176 and not g.r("fi_lift"), (w, d, f)
    assert g.a(0, "hits") < 240, (w, d)
    g.goto(YARD, 100, 144)
    for key, value in dict(inv=129, dir=d, face=d, boss_x=100+25*sign, boss_y=176, boss_dir=1-d).items():
        g.w(key, value)
    ready(g, w)
    hp = g.r("boss_hp")
    for f in range(30):
        swing(g, w, f, d)
    assert g.r("boss_hp") < hp and g.r("boss_y") == 176, (w, d, hp, g.r("boss_hp"), g.r("boss_y"))
    g.p.stop(False)


def dash(w, d):
    rows = []
    for forged in (False, True):
        g = hall(w, d, forged)
        rows.append([])
        for f in range(42):
            g.hold(*(["left" if d else "right"] if f in (0, 1, 4, 5) else ["a"] if f == 8 else []))
            g.step()
            assert not g.r("forge_age")
            fields = ("dash_time", "cut", "arm_arc", "px", "hit_on", "cut_next")
            rows[-1].append(tuple(g.r(k) for k in fields))
        if forged:
            assert g.r("run_blade_level") == 129
            if w in (0, 17):
                g.w("cut_next", 2)
                g.w("chain_wait", 32)
            g.step()
            g.press("a")
            for _ in range(22):
                g.step()
                if g.r("forge_age"):
                    break
            assert g.r("forge_age"), (w, d, g.r("arm_arc"))
        g.p.stop(False)
    assert rows[0] == rows[1] and any(a and b for a, b, *_ in rows[0])


def door():
    # Plant two fuses facing away from the exit, then finish the chain in Fallen Log.
    g = armed(2, True)
    g.w("run_seed", 0)
    g.w("run_seed", 132, 1)
    g.crossing(4)
    gate = poolview.number("garden gate")
    assert g.r("room") == gate and g.r("room_flip")
    g.clear()
    for key, value in dict(px=14, py=96, dir=0, face=0, vy=0, layout=0).items():
        g.w(key, value)
    g.step(4)
    for f in range(44):
        if f in (0, 14):
            g.hold("b")
        elif f >= 17 and g.r("room") == gate:
            g.hold("left")
        else:
            g.hold()
        g.step()
        if f == 30:
            assert g.r("fuse_one") and g.r("fuse_two")
    assert g.r("room") == poolview.number("fallen log")
    target, = g.find(K["spitter"])
    hp = g.a(target, "hits")
    g.press("b")
    g.step(7)
    assert g.r("heavy") and g.a(target, "hits") == hp
    assert not g.r("fuse_one") and not g.r("fuse_two")
    g.p.stop(False)
    print("PASS the chain crosses the door without its fuses")


def picture(g, w):
    # The CGB draws the first ten sprites on each line. Check even the last nonempty
    # row of each forged tile, including on the six-body line during hit stop.
    m = g.p.memory
    oam = bytes(m[0xFE00:0xFEA0])
    rows = [0] * 160
    tiles = range(218, 240) if w == 17 else range(200, 212)
    seen = 0
    for y, x, t, flags in zip(*(oam[i::4] for i in range(4))):
        if not 0 < y < 160:
            continue
        blade = t in tiles and not flags & 8
        seen += blade
        for j in range(y, min(y + 16, 160)):
            if blade and rows[j] >= 10:
                at = 0x8000 + t * 16 + 2 * (j - y)
                assert not (m[0, at] | m[0, at + 1]), (w, g.r("forge_west"), x, j)
            rows[j] += 1
    assert seen >= 3, (w, g.r("forge_west"), seen)


def crowd(w, d):
    g = hall(w, d)
    for i, dx in enumerate((34, -38, 50, -20, 67, 24)):
        g.put(i, CRAWLER, g.r("px") + (1 - 2 * d) * dx, 176, 200, int(dx > 0) ^ d)
        g.a(i, "open", 200)
    ready(g, w)
    shown = set()
    for f in range(70 if w == 2 else 30):
        swing(g, w, f, d)
        if g.r("forge_age") & 128:
            picture(g, w)
            shown.add(g.r("forge_west"))
    assert shown, (w, d)
    g.p.stop(False)
    return shown


def snuff(d):
    g = hall(7, d)
    g.put(0, BRUTE, g.r("px") + (1 - 2 * d) * 68, 176, 200, 1 - d)
    g.a(0, "open", 200)
    g.step(3)
    g.a(0, "hits", 99)
    g.step()
    for f in range(22):
        swing(g, 7, f, d)
    assert g.a(0, "kind") == 0 or g.a(0, "state") in (5, 6), g.a(0, "hits")
    g.p.stop(False)


def damage():
    pack = (24, 46, 66, -46)
    for w in (16, *BLADES):
        for forged in ((False, True) if w != 16 else (False,)):
            rates = bench(w, forged, (24,)), bench(w, forged, pack), bench(w, forged, pack, True)
            print(w, forged, *rates, flush=True)
            if w == 16:
                bow = rates
            else:
                assert rates[0] < bow[0] and rates[1] < bow[1] and rates[2] <= bow[2]


if __name__ == "__main__":
    for group in sys.argv[1:] or ["contact", "edges", "rules", "dash", "door", "crowd", "damage"]:
        if group == "door":
            door()
            continue
        if group == "damage":
            damage()
            continue
        if group == "dash":
            for w in (*range(8), 17):
                for face in (0, 1):
                    dash(w, face)
            print("PASS all nine dash strikes and the next forged swing")
            continue
        if group == "crowd":
            for face in (0, 1):
                seen = set().union(*(crowd(w, face) for w in BLADES))
                assert seen == set(range(31)), seen
            print("PASS all 31 pictures in both directions")
            continue
        for weapon in BLADES:
            for face in (0, 1):
                if group == "contact":
                    strikes(weapon, face)
                    strikes(weapon, face, True)
                    if weapon == 7:
                        snuff(face)
                elif group == "edges":
                    terrain(weapon, face, True)
                    terrain(weapon, face, False)
                elif group == "rules":
                    bodies(weapon, face)
                    cancel(weapon, face)
                else:
                    raise ValueError(group)
            print("PASS", group, weapon, flush=True)
