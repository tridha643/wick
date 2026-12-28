"""Verify the warning actually restores every map and palette byte it borrows."""

from hall import G, SYM, output
from proofs import colours_worn

for area in (2, 3, 4):
    g = G(boot=150, ram=bytes(8192))
    g.crossing(area)
    g.w("run_area_time", 0)
    g.walk(1, g.r("run_leave"), 20)
    g.w("inv", 200)
    m = g.p.memory
    seen = False

    def tiles():
        return bytes(b for p in range(2) for y in range(5) for b in m[p, at + 32 * y : at + 32 * y + 6])

    for t in range(160):
        g.step()
        if g.r("sh_watch") > 68:
            before = colours_worn(g, 0xFF68, 5)
        if not seen and g.r("sh_visible") and not g.r("send_rows"):
            x, y = g.r("sh_col"), g.r("sh_row_at")
            at = 0x9800 + 32 * y + x
            prior = bytes(m[SYM["sh_saved"] : SYM["sh_saved"] + 60])
            saved = prior[::2] + prior[1::2]
            print(area, g.r("room"), t, x, y, g.r("sh_best"), flush=True)
            seen = True
        if seen and g.r("sh_watch") in (61, 39, 20, 4, 0):
            g.shot()
        if seen and g.r("sh_watch") == 0:
            g.step(3)
            g.shot()
            assert tiles() == saved, (area, tiles(), saved)
            assert colours_worn(g, 0xFF68, 5) == before
            break
    assert seen and not g.r("sh_visible"), (area, g.r("sh_watch"))
    g.sheet(str(output / f"watch{area}.png"), 3, 2)
    g.p.stop(False)
