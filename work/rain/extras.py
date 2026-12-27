"""Interrupt an active volley. Run from the root with WORK=$PWD PYTHONPATH=work/engine/tools."""
from bow import CRAWLER, SYM, WEAPON, armed, colours, wall_is_whole


def interrupt(mode):
    g = armed(x=104)
    for i, x in enumerate((51, 73, 145, 165)):
        g.put(i, CRAWLER, x, 160, 200, 1, rest=240)
    g.w("bow_count", 4)
    g.hold("up")
    g.step(3)
    g.press("up", "b", n=4)
    g.step(19)
    assert g.r("sky_age") >= 19

    if mode == "pause":
        g.press("start", n=2)
        g.step(20)
        # The page runs its own loop without refreshing the gameplay snapshot.
        assert g.p.memory[SYM["page_up"]]
        g.press("start", n=2)
        g.step(30)
        assert not g.p.memory[SYM["page_up"]]
    elif mode == "door":
        g.goto(13, 104, 160, exits=(255,) * 4)
        g.clear()
        g.step(5)
        assert not g.r("sky_age")
    elif mode == "throw":
        g.a(2, "state", 8)
        g.w("carry", 5)
        g.w("carry_at", 32)
        g.step(2)
        g.press("a", n=2)
        g.step(4)
        assert g.r("throw_time") and g.r("hurled")
    elif mode == "swap":
        # Land beside a Long needle and take it while the pillars are falling.
        g.w("py", 160)
        g.w("vy", 0)
        g.w("ground", 1)
        g.put(9, WEAPON, g.r("px"), 160, 11)
        g.q.append((SYM["own"] + 9 * 16 + 2, 1))
        g.step(3)
        g.press("select", n=2)
        g.step(20)
        assert g.r("ember") == 11 and not g.r("sky_age")
    elif mode == "freeze":
        g.w("stop", 16)
        g.step(5)
        assert g.r("stop")
    elif mode == "dash":
        g.w("abilities", 255)
        g.press("right", n=3)
        g.step(3)
        g.press("right", n=3)
        assert g.r("dash_time")
    elif mode == "die":
        g.w("lost", 1)
        g.step(7)
        assert not g.r("sky_age")
        g.air = colours(g)  # The death scene dims the room.
    elif mode == "run":
        x = g.r("px")
        g.press("right", "b", n=12)
        assert g.r("px") > x and g.r("gun_wait")
    if mode != "die":
        g.step(80)
    assert not g.r("sky_age") and not g.r("sky_due")
    wall_is_whole(g, mode)
    g.p.stop(False)
    print("PASS", mode)


if __name__ == "__main__":
    for case in ("freeze", "pause", "door", "throw", "swap", "dash", "die", "run"):
        interrupt(case)
