"""Bow damage per second over ten seconds. WORK=$PWD PYTHONPATH=work/engine/tools.
Set ROM to an earlier build's path without .gbc to repeat the same inputs there.
"""
from arms import BANK, BRUTE, F, Q, SYM, YARD, equip
from bow import BOW


def damage(case, up):
    g = equip(BOW)
    boss = case == "husk"
    offsets = (24, 42, 60) if case == "three" else (24,)
    if boss:
        g.goto(YARD, 100, 144)
    else:
        for i, dx in enumerate(offsets):
            g.put(i, BRUTE, 72 + dx, 80, 240, 1)
    # The upward trial includes the opening slash on the shared attack button.
    g.w("layout", 0 if up else 1)
    g.step(4)
    lost = 0

    def count(_):
        nonlocal lost
        memory = g.p.memory
        for i in range(len(offsets)):
            hp = SYM["boss_hp"] if boss else 0xC400 + 16 * i + F["hits"]
            lost += 240 - memory[hp]
            memory[hp] = 240

    g.p.hook_register(BANK["camera"], SYM["camera"], count, None)
    if up:
        g.hold("b", "up")
    else:
        g.hold("b")
    for _ in range(600):
        g.w("px", 100 if boss else 72)
        g.w("push", 0)
        g.w("inv", 129)
        g.w("glow", 9)
        if boss:
            g.w("boss_x", 124)
            g.w("boss_y", 176)
            g.w("boss_dir", 1)
        else:
            for i, dx in enumerate(offsets):
                for key, value in dict(x=72+dx, y=80, state=0, dir=1, rest=200, knock=0, open=120).items():
                    g.a(i, key, value)
        g.step()
    g.p.stop(False)
    return lost / Q / 10


if __name__ == "__main__":
    print("aim    one three husk")
    for up in (False, True):
        print("up" if up else "direct", *(damage(case, up) for case in ("one", "three", "husk")))
