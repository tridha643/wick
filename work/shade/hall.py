"""Exercise real doors in an area dealt by the ROM."""

import os, sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
os.environ.setdefault("WORK", str(root))
sys.path.insert(0, str(root / "work/engine/tools"))
from klib import G, SYM, BANK

output = Path(os.getenv("SHADE_OUT", root / "build/shade"))
output.mkdir(parents=True, exist_ok=True)


def show(g):
    print(
        g.info(),
        {
            n: g.r(n)
            for n in "run_sold run_visited run_fork run_kind run_area_time boss boss_phase sh_watch sh_pose sh_shown bg_left bgq_n send_rows".split()
        },
    )


def enter(area=2, slow=False, equip=None):
    g = G(boot=150, ram=bytes(8192))
    if equip:
        g.p.hook_register(BANK["equip"], SYM["equip"], equip, g.p.memory)
    g.crossing()
    g.w("lit", 63)
    g.w("run_seed", 1)
    g.w("run_seed", 0, 1)
    g.walk({2: 0, 3: 2, 4: 2}[area])
    g.walk(128 + area, {2: 2, 3: 3, 4: 1}[area])
    g.w("run_area_time", 70 if slow else 0)
    g.shot()
    g.walk(1, g.r("run_leave"), 45)
    g.shot()
    assert bool(g.r("run_sold") & 32) != slow
    g.step(18)
    g.shot()
    target = g.r("run_nodes", 17)
    g.walk(2, g.r("run_leave"), 55)
    assert g.r("room") == (target if slow else SYM["sh_room"])
    return g, target


if __name__ == "__main__":
    for slow in (True, False):
        g, target = enter(slow=slow)
        show(g)
        if not slow:
            g.shot()
            g.hold("right")
            g.step(43)
            g.hold()
            show(g)
            g.shot()
            g.w("boss_hp", 1)
            g.w("boss_hp", 0, 1)
            for t in range(480):
                g.hold(*(["right"] if g.r("px") < 114 else []), *(["b"] if t % 17 < 4 else []))
                g.step()
                if not g.r("boss_phase"):
                    break
            g.hold()
            g.step(15)
            show(g)
            g.shot()
            assert not g.r("boss_phase") and g.r("masks") == g.r("masks_max")
            g.hold("right")
            for t in range(180):
                g.step()
                if g.r("run_flare") == 1:
                    break
            g.shot()
            assert g.r("run_flare") == 1
            g.step(126)
            show(g)
            g.shot()
            assert g.r("room") == target
            g.sheet(str(output / "hall.png"))
        g.p.stop(False)
