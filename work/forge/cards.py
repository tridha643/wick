"""Check offers and saves with work/{engine/tools,pages,weapons} on PYTHONPATH."""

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
from klib import BANK, REST, SYM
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


def picture(g, w):
    # Check all 16 visible tiles, including the separate fists sheet.
    m = g.p.memory
    label, offset = ("fists_shelf", 0) if w == 17 else ("ui_shelf", w * 256)
    x = 12 if read(g, "pg_count") == 2 else 8
    for i in range(16):
        cell = 0x9C00 + 32 * (5 + i // 4) + x + i % 4
        tile = m[0, cell]
        dest = 0x9000 + 16 * (tile if tile < 128 else tile - 256)
        src = SYM[label] + offset + i * 16
        assert m[(m[1, cell] >> 3) & 1, dest:dest+16] == m[BANK[label], src:src+16], (w, i)


def check():
    for w, name, description in (
        (0, "WAVE", "LAST CUT FLIES"),
        (1, "SEW", "STITCH BOTH SIDES"),
        (2, "FUSE", "PLANT A FUSE"),
        (3, "SNIP", "CUT ON THE RETURN"),
        (4, "PAIR", "REEL IN A PAIR"),
        (5, "BRIAR", "THORNS GROW UP"),
        (6, "QUAKE", "SLAM BOTH WAYS"),
        (7, "TOSS", "TOSS THE CAP"),
        (8, "LEAP", "JUMPS TO ONE MORE"),
        (9, "BANK", "BANK OFF WALLS"),
        (10, "POOL", "LEAVE A HOT POOL"),
        (11, "REEL", "FIRE AGAIN TO REEL"),
        (12, "SPLIT", "BURSTS INTO THREE"),
        (13, "TWIN", "TWO RINGS"),
        (14, "FORK", "FORK THE STREAM"),
        (15, "DIVE", "RELEASE TO DIVE"),
        (17, "RISE", "PUNCH THEM SKYWARD"),
    ):
        for third, bits, level in ((False, 0, 1), (True, 1, 3), (True, 5, 5)):
            g = deal(w, third, bits, level)
            assert read(g, "pg_count") == (1 if bits == 5 else 2 + third)
            shelf(g)
            if bits != 5:
                turn(g, "right")
            assert line(g, 12).strip().startswith("+ " + name), line(g, 12)
            assert read(g, "run_cards", read(g, "pg_choice")) == w + 8
            assert line(g, 14).strip() == description, (w, line(g, 14))
            picture(g, w)
            alignment(g, TEMPER, name)
            tap(g, "a", 16)
            shot(g, None)
            key = "run_blade" if w in BLADES else "run_ember"
            assert g.r(key + "_level") == 128 + min(7, level + 1)
            assert g.r(key + "_temper") == bits and not g.r("run_forge_open")
            image = ram(g)
            finish(g)
            h = G(ram=image, boot=180)
            assert h.r("blade" if w in BLADES else "ember") == w
            assert (
                h.r(key + "_level") == 128 + min(7, level + 1)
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


def boss_shelves():
    from rewards import cells, floor, restart, take, weapons

    for (x, y), w in zip(cells, weapons.values()):
        g = G(boot=150, ram=bytes(8192))
        g.w("lit", 30)
        g.w("run_wins", 1)
        g.w("run_met", 255)
        g.crossing()
        g.walk(1)
        spot = (16 * x, 16 * y)
        starter = take(g, spot, w)
        g = restart(g)
        assert floor(g)[spot] == starter
        take(g, spot, starter)
        g.walk(0)
        g.walk(1)
        take(g, spot, w)
        g.walk(0)
        g.walk(0x81, 3)
        g.walk(node_of(g, REST))
        g.w("run_step", 2 + (g.r("run_seed") & 1))
        visit(g, 3)
        hand = "blade" if w in BLADES else "ember"
        if hand == "ember":
            turn(g, "right")
        tap(g, "a")
        turn(g, "right")
        picture(g, w)
        tap(g, "a", 16)
        g = restart(g)
        level = "run_" + hand + "_level"
        assert g.r(hand) == w and g.r(level) == 130, (w, g.r(hand), g.r(level))
        g.clear()
        weapon(g, starter)
        g.press("up", n=2)
        g.step(8)
        assert g.r(hand) == starter and g.p.memory[0xDD02] == 130
        g.press("up", n=2)
        g.step(8)
        assert g.r(hand) == w and g.r(level) == 130
        g.p.stop(False)
        print("PASS shelf, forge, Continue and swap", w, flush=True)


if __name__ == "__main__":
    check()
    swaps()
    boss_shelves()
