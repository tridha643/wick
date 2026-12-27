"""Count every shot in a ten-second upward hold. WORK=$PWD PYTHONPATH=work/engine/tools.
Repeat with ROM set to an earlier build (omit .gbc) to compare the exact shot frames.
"""
from bow import SYM, armed, wall_is_whole


def fire(fast):
    g = armed(x=104)
    g.w("inv", 252)
    g.hold("up")
    g.step(3)
    shots, suns, rains, stops = [], [], [], []
    wait = sun = age = 0
    for frame in range(1, 661):
        if frame <= 600:
            g.w("ground", 0)
            g.w("py", 130)
            g.w("vy", 0)
            if fast:
                g.w("power_fast", 1)
                g.w("power_ember", 16)
            g.hold("up", "b")
        else:
            g.hold()
        g.step()
        if g.r("gun_wait") > wait:
            shots.append(frame)
        wait = g.r("gun_wait")
        if g.r("bow_sun") == 1 and sun != 1:
            suns.append(frame)
        sun = g.r("bow_sun")
        if "sky_age" in SYM:
            if g.r("sky_age") == 1 and not age:
                rains.append(frame)
            age = g.r("sky_age")
        if g.r("stop") == 3:
            stops.append(frame)
    assert len(stops) == len(suns)
    if "sky_age" in SYM:
        assert rains == suns[::2] and all(b - a >= 60 for a, b in zip(rains, rains[1:]))
    wall_is_whole(g, "holding fire")
    g.p.stop(False)
    print("fast" if fast else "plain", len(shots), "shots", shots)
    print("sun", suns, "stops", stops)
    print("rain", rains)


if __name__ == "__main__":
    fire(False)
    fire(True)
