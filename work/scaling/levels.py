"""Both weapons go up a level at every region, by every route: WORK=<build> levels.py [SHEET.png]

From the Crossing into Rootwell nothing changes. From a rest room each hand gains one, never past VII, a forged move stays,
and a region reached by a gate lifts them to one short of what lies there. He sees it over his head either way."""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "../engine/tools")
sys.path.insert(0, TOOLS)
OUT = os.path.abspath(sys.argv[1]) if sys.argv[1:] else None
os.chdir(TOOLS)
from klib import G, REST
from PIL import Image

FOUND = [1, 1, 3, 3, 5, 6]
MOVE = 128
shots = []


def hands(g):
    return g.r("run_blade_level"), g.r("run_ember_level")


def ready(g, lit=0):
    for name, value in dict(abilities=15, lit=lit, run_met=255, run_novice=0).items():
        g.w(name, value)


def through(g, area, side):
    g.walk(0x80 + area, side, wait=0)
    for _ in range(120):
        g.step(1)
        if g.r("run_area") == area:
            return
    raise AssertionError(f"never came to {area}")


def row(g, wide):
    """The icons are up for a while, that many sprites wide."""
    seen = 0
    for i in range(90):
        g.step(1)
        if g.r("power_pop") == 7 and g.r("pw_life"):
            seen += 1
            assert g.r("pw_wide") == wide, g.r("pw_wide")
            if seen == 40:
                shots.append(g.p.screen.image.convert("RGB").copy())
    assert seen >= 40, seen


def walk_on(route, start, blade=1, ember=8, lit=0):
    g = G(boot=150)
    ready(g, lit)
    g.crossing(1)
    assert hands(g) == (1, 1) and not g.r("pw_life"), "Rootwell starts plain"
    g.w("blade", blade)
    g.w("ember", ember)
    g.w("run_blade_level", start[0])
    g.w("run_ember_level", start[1])
    want = list(start)
    for area in route:
        rest = next(n for n, (kind, _) in g.nodes().items() if kind == REST)
        g.walk(rest)
        side = next(i for i in range(4) if g.r("run_exits", i) == 0x80 + area)
        through(g, area, side)
        assert (g.r("run_area"), g.r("run_level")) == (area, FOUND[area])
        g.step(8)
        want = [min(7, max((w & 127) + 1, FOUND[area] - 1)) | w & MOVE for w in want]
        assert hands(g) == tuple(want), (area, hands(g), want)
        row(g, 5)
        # What he holds hits that hard at once.
        power = 3 + (want[1] & 127)
        assert g.r("e_damage") % power == 0, (g.r("e_damage"), power)
    print("route", *route, "from", *start, "ends with", *hands(g), flush=True)
    g.p.stop(save=False)


def gate(area):
    g = G(boot=150)
    ready(g)
    g.crossing(None)
    g.w("lit", 63)
    node, side = {2: (0, 2), 3: (2, 3), 4: (2, 1), 5: (1, 2)}[area]
    g.walk(node)
    through(g, area, side)
    assert hands(g) == (FOUND[area] - 1,) * 2, (area, hands(g))
    row(g, 5 + (4 if area == 5 else 2))
    print("gate", area, "gives", *hands(g), flush=True)
    g.p.stop(save=False)


if __name__ == "__main__":
    walk_on((2, 4, 5), (1, 1), lit=30)
    walk_on((3, 4, 2, 5), (4 | MOVE, 1), 17, 16)
    for area in (2, 3, 4, 5):
        gate(area)
    if OUT:
        sheet = Image.new("RGB", (640, 144 * -(-len(shots) // 4)))
        for i, shot in enumerate(shots):
            sheet.paste(shot, (i % 4 * 160, i // 4 * 144))
        sheet.resize((sheet.width * 2, sheet.height * 2), 0).save(OUT)
