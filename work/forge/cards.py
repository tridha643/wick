"""Exercise the menu, both hands, the old cabinet reward and the actual smoke."""

from pages import (
    ARMS,
    CARD,
    TEMPER,
    alignment,
    finish,
    line,
    read,
    rest,
    shelf,
    shot,
    stacks,
    tap,
    turn,
    visit,
    weapon,
)
from proofs import BLADES, LAMP, LAMPS, SMOKE, WEAPON, G, beat, die, node_of, ram, rootwell


def deal(w, third=False, bits=0, level=1):
    g = rest()
    hand = "blade" if w in BLADES else "ember"
    g.w(hand, w)
    g.w("run_step", 2)
    g.w("run_seed", 2)
    g.w("run_up", int(third), 6)
    g.w(f"run_{hand}_temper", bits)
    g.w(f"run_{hand}_level", level)
    g.w("marks_due", 1)
    visit(g, 3)
    if w not in BLADES:
        turn(g, "right")
    tap(g, "a")
    shot(g, TEMPER)
    return g


def check():
    for w, name in (
        (0, "WAVE"), (1, "SEW"), (2, "FUSE"), (3, "SNIP"), (4, "PAIR"), (5, "BRIAR"),
        (6, "QUAKE"), (7, "TOSS"), (17, "RISE"), (8, "FORK"),

        (9, "BANK"),
        (10, "POOL"),
        (11, "REEL"),
        (12, "SPLIT"),
        (13, "TWIN"),
        (14, "FORK"),
        (15, "DIVE"),
    ):
        for third, bits, level in ((False, 0, 1), (True, 1, 3), (True, 5, 5)):
            g = deal(w, third, bits, level)
            assert read(g, "pg_count") == (1 if bits == 5 else 2 + third)
            shelf(g)
            if bits != 5:
                turn(g, "right")
            assert line(g, 12).strip().startswith("+ " + name), line(g, 12)
            alignment(g, TEMPER, name)
            tap(g, "a", 16)
            shot(g, None)
            key = "run_blade" if w in BLADES else "run_ember"
            assert g.r(key + "_level") == 128 + min(5, level + 1)
            assert g.r(key + "_temper") == bits and not g.r("run_forge_open")
            image = ram(g)
            finish(g)
            h = G(ram=image, boot=180)
            assert (
                h.r(key + "_level") == 128 + min(5, level + 1)
                and h.r(key + "_temper") == bits
            )
            h.p.stop(False)
    g = deal(0, True)
    turn(g, "right")
    turn(g, "right")
    card = read(g, "run_cards", 2)
    tap(g, "a", 16)
    assert card < 8 and g.r("run_blade_temper") == 1 << card
    finish(g)
    for w, level in ((16, 1), (0, 130)):
        g = deal(w, False, 0, level)
        assert read(g, "run_cards", 1) < 8
        tap(g, "a", 16)
        assert g.r("run_ember_level" if w == 16 else "run_blade_level") == level + 1
        finish(g)
    assert max(stacks) <= 24
    print(
        "All move cards, third choice, two occupied pips, no doubles, bow excluded, reboot, stack",
        max(stacks),
    )


def swaps():
    g = rootwell()
    for h in ["blade", "ember"]:
        g.w(f"run_{h}_level", 131)
        g.w(f"run_{h}_temper", 5)
    g.step(5)
    tap(g, "start")
    turn(g, "right")
    alignment(g, ARMS, "Rack")
    assert "+" in line(g, 14)
    tap(g, "b", 16)
    for w in (1, 9):
        g.clear()
        weapon(g, w)
        for side in (0, 1):
            g.step(6)
            tap(g, "start")
            alignment(g, CARD, "Swap")
            assert "+" in line(g, 12)[side * 10 : side * 10 + 10], line(g, 12)
            tap(g, "up", 16)
            assert g.p.memory[0xDD02] == (131, 3)[side]
    g.clear()
    g.step(2)
    die(g)
    assert g.r("run_smoke_blade_level") == g.r("run_smoke_ember_level") == 131
    image = ram(g)
    g.p.stop(False)
    g = G(ram=image, boot=180)
    g.crossing(1)
    g.walk(node_of(g, LAMPS))
    lamp = g.find(LAMP)[0]
    g.w("px", g.a(lamp, "x"))
    g.w("py", g.a(lamp, "y"))
    g.w("vy", 0)
    g.step()
    beat(g, g.find(SMOKE)[0])
    drops = [
        (g.a(i, "hits"), *g.p.memory[0xDD02 + 16 * i : 0xDD04 + 16 * i])
        for i in g.find(WEAPON)
    ]
    assert sorted(drops) == [(0, 131, 5), (8, 131, 5)], drops
    g.p.stop(False)
    print("Both weapons swapped twice, died, reloaded, recovered", drops)


if __name__ == "__main__":
    check()
    swaps()
