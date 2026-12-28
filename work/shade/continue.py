"""A power cycle inside the hall must leave the pending room alone."""

from hall import G, SYM, enter, show
from proofs import ram, music, playing


def cold(g):
    data = ram(g)
    g.p.stop(False)
    return G(ram=data, boot=200)


for area in [2, 3, 4]:
    g, target = enter(area)
    g.hold("right")
    g.step(52)
    assert g.r("boss_phase") == 2
    g = cold(g)
    log = music(g)
    assert g.r("room") == SYM["sh_room"] and g.r("boss_phase") == 1 and g.r("run_area") == area
    g.hold("right")
    g.step(48)
    assert playing(log) == 19, log
    g.w("boss_hp", 1)
    g.w("boss_hp", 0, 1)
    poses = set()
    for t in range(600):
        g.hold(*(["right"] if g.r("px") < 114 else []), *(["b"] if t % 17 == 0 else []))
        g.step()
        if g.r("boss_phase") == 3:
            if g.r("sh_shown") != 255:
                assert g.r("worn_bg") & 80 == 80
                poses.add(g.r("sh_shown") % 37)
        if g.r("boss_phase") == 0:
            break
    assert g.r("sh_shown") == 255 and set(range(31, 37)) <= poses and not g.r("worn_bg"), poses
    g.hold()
    g.step(30)
    assert playing(log) in (area, (area, "lit")), log
    g = cold(g)
    assert g.r("song_area") & 127 == area
    assert g.r("room") == SYM["sh_room"] and g.r("boss_phase") == 0
    g.hold("right")
    g.step(176)
    show(g)
    assert g.r("room") == target and g.r("run_flare") == 1 and g.r("palette_page") < 18
    g.p.stop(False)
