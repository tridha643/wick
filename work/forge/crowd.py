"""Three crawlers on one floor. Put work/final and work/engine/tools on PYTHONPATH."""

import poolview
from blades import CRAWLER, hall
from speed import scan

# The two bright inks of each weapon, and its narrowest strike.
# Match counts the wood alone. Its flame used to float by itself.
INK = {
    0: ((144, 176, 216), (248, 248, 248), 90),
    1: ((112, 176, 232), (248, 248, 248), 24),
    2: ((184, 112, 48), (248, 208, 128), 38),
    3: ((168, 168, 184), (248, 248, 248), 60),
    4: ((224, 248, 248), (104, 152, 176), 140),
    5: ((232, 248, 184), (80, 168, 64), 50),
    6: ((200, 144, 48), (248, 232, 136), 140),
    7: ((208, 128, 48), (248, 240, 200), 115),
    17: ((248, 216, 120), (248, 88, 24), 120),
}


def pack(w, face, offsets):
    g = hall(w, face)
    x = 148 if face else 86
    y = (len(poolview.rooms()[13].g) - 2) * 16
    g.goto(13, x, y, area=1)
    g.clear()
    for k, v in {
        "dir": face,
        "face": face,
        "inv": 0,
        "waves": 0,
        "glow": 9,
        "layout": 1,
    }.items():
        g.w(k, v)
    for j, dx in enumerate(offsets):
        g.put(j, CRAWLER, x + dx * (1 - 2 * face), y, 48, int(dx > 0) ^ face, rest=32)
    g.step(3)
    return g


def dash(w, face):
    g = pack(w, face, (42, 62, -37))
    frames = 0
    lost = {}
    for t in range(32):
        keys = (
            ["left" if face else "right"]
            if t in (0, 1, 4, 5)
            else ["a"]
            if t == 7
            else []
        )
        g.hold(*keys)
        cut = g.r("cut")
        floor = g.r("feet_y") - 16
        oam = g.p.memory[0xFE00:0xFEA0]
        lost = {i: lost.get(i, 0) + 1 for i in scan(g.p.memory)[1]}
        assert max(lost.values(), default=0) <= 2, (w, face, t, lost)
        g.step()
        if not 1 <= cut <= (5 if w in (5, 6, 7) else 8 if w == 2 else 9):
            continue
        frames += 1
        art = g.p.screen.image.convert("RGB").crop((0, floor - 55, 160, floor))
        a, b, minimum = INK[w]
        drawn = sum(n for n, c in art.getcolors() if c in (a, b))
        assert drawn >= minimum, (w, face, t, cut, drawn)
        # Require every piece of the three wide strips and the Match,
        # even when other white effects could make up the pixel count.
        if w in (0, 2, 3, 4):
            count = {
                0: 4 if 4 <= cut <= 6 else 3,
                2: 4,
                3: 2 if cut in (2, 3) else 3,
                4: 2 if cut == 1 else 4 if cut <= 6 else 3,
            }[w]
            start = 200 if w == 2 else 218
            seen = set()
            for i, (y, k) in enumerate(zip(oam[::4], oam[2::4])):
                if not y or not start <= k < start + count * 2:
                    continue
                seen.add(k)
                for row in range(y, y + 16):
                    assert sum(z <= row < z + 16 for z in oam[: 4 * i : 4]) < 10, (
                        w,
                        face,
                        t,
                        k,
                        row,
                    )
            assert len(seen) == count, (w, face, t, cut, seen)
    g.p.stop(False)
    assert frames, (w, face)
    return frames


if __name__ == "__main__":
    for w in INK:
        print(w, sum(dash(w, d) for d in (0, 1)), "dash frames", flush=True)
