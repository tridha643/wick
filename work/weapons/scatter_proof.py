"""Comprehensive ROM proof for the rebuilt Scatter (weapon 9).

Run from work/engine/tools:
    WORK="$(git rev-parse --show-toplevel)" PY=~/.wick-py/bin/python ./py ../../weapons/scatter_proof.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "../engine/tools"))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

from arms_proofs import *
import speeds


def equip_lv(lv, forge=False, d=0):
    g = arena(x=72)
    g.put(0, WEAPON, 72, 80, 9)
    g.q.append((0xDD02, lv | (128 if forge else 0)))
    g.step(3)
    g.press("up", n=2)
    g.step(4)
    assert g.r("ember") == 9
    assert (g.r("run_ember_level") & 127) == lv
    assert bool(g.r("run_ember_level") & 128) == forge
    g.clear()
    g.w("layout", 1)
    g.w("glow", 9)
    g.w("dir", d)
    g.w("face", d)
    g.step(3)
    return g


def test_seven_held_levels():
    """All 7 levels load distinct steel-barrel tile art into tiles 200..205 (<= 3 sprites)."""
    sigs = {}
    for lv in range(1, 8):
        g = equip_lv(lv)
        g.press("b", n=2)
        g.step(6)
        m = g.p.memory
        # Capture VRAM bank 0 tiles 200..205 (6 tiles = 96 bytes)
        tiles = bytes(m[0, 0x8000 + 200 * 16 : 0x8000 + 206 * 16])
        # Count held gun sprites in OAM (tiles 200..207, bank 0)
        oam = m[0xFE00:0xFEA0]
        gun_sp = [oam[k : k + 4] for k in range(0, 160, 4) if 0 < oam[k] < 160 and 200 <= oam[k + 2] < 208 and not (oam[k + 3] & 8)]
        assert 2 <= len(gun_sp) <= 3, (lv, len(gun_sp), gun_sp)
        # Verify BOTH brass (pal 3) and steel (pal 4) appear in held gun!
        pals = {sp[3] & 7 for sp in gun_sp}
        assert 3 in pals and 4 in pals, (lv, pals)
        sigs[lv] = tiles
        g.p.stop(save=False)
    assert len(set(sigs.values())) == 7, "All 7 levels must have distinct held-gun art!"
    print("PASS seven_held_levels (7/7 distinct, 2-3 sprites, brass+steel)", flush=True)


def test_levels_dirs_air_wall_boss():
    """Works at I, III, V, VII in every direction, ground, air, wall, and boss, with clean BG restore and zero thin rings."""
    RING_TILE = 0x84  # knight_art.blood RING (star + 4)
    for lv in (1, 3, 5, 7):
        g = equip_lv(lv)
        m = g.p.memory
        # Snapshot room BG map before firing
        bg_before = bytes(m[0, 0x9800:0x9C00])
        # 1. Ground right & left
        for d in (0, 1):
            g.w("dir", d); g.w("face", d); g.w("glow", 9); g.step(2)
            x = 72 + 24 * (1 - 2 * d)
            g.put(0, BRUTE, x, 80, 240, 1 - d); g.a(0, "open", 100); g.step(2)
            g.press("b", n=2)
            seen_tier = -1; seen_bg = False; seen_floor = False
            for _ in range(26):
                g.step()
                if g.r("sc_mode"):
                    seen_tier = g.r("sc_tier")
                    if g.r("sc_bg_on") & 1:
                        seen_bg = True
                if g.r("sc_floor_t"):
                    seen_floor = True
                # Verify ZERO thin orange rings in OAM!
                oam = m[0xFE00:0xFEA0]
                for k in range(0, 160, 4):
                    if 0 < oam[k] < 160 and oam[k + 2] == RING_TILE and not (oam[k + 3] & 8):
                        raise AssertionError(f"Thin orange ring appeared at lv={lv} d={d}!")
            assert g.a(0, "hits") < 240, (lv, d, "missed ground enemy")
            assert seen_tier == (lv - 1) // 2, (lv, seen_tier)
            assert seen_bg, (lv, d, "no BG fire")
            if lv == 7:
                assert seen_floor, "Level VII must leave burning floor flames!"
            g.clear(); g.step(3)
        # Verify BG map fully restored byte-for-byte!
        assert bytes(m[0, 0x9800:0x9C00]) == bg_before, (lv, "BG not cleanly restored!")

        # 2. Up & Down (air)
        g.w("px", 72); g.w("py", 64); g.w("ground", 0); g.w("vy", 0); g.w("glow", 9); g.w("gun_wait", 0)
        g.put(0, FLY, 72, 32, 240, 1); g.a(0, "open", 100); g.step(1)
        g.hold("up", "b"); g.step(3); g.hold(); g.step(18)
        assert g.a(0, "hits") < 240, (lv, "missed upward target")
        g.clear(); g.w("px", 72); g.w("py", 48); g.w("ground", 0); g.w("vy", 0); g.w("glow", 9); g.w("gun_wait", 0)
        g.put(0, CRAWLER, 72, 80, 240, 1); g.a(0, "open", 100); g.step(1)
        g.hold("down", "b"); g.step(3); g.hold(); g.step(18)
        assert g.a(0, "hits") < 240, (lv, "missed downward air target")

        # 3. Wall slide shot (against solid wall at x=16, shooting away)
        g.clear(); g.w("px", 16); g.w("py", 48); g.w("ground", 0); g.w("grip", 10); g.w("wall_dir", 1)
        g.w("dir", 0); g.w("face", 0); g.w("glow", 9); g.w("gun_wait", 0)
        g.put(0, FLY, 44, 48, 240, 1); g.a(0, "open", 100); g.step(1)
        g.press("b", n=2); g.step(16)
        assert g.a(0, "hits") < 240, (lv, "missed from wall")

        # 4. Boss
        g.goto(YARD, 100, 144); g.w("inv", 100); g.w("dir", 0); g.w("face", 0); g.w("layout", 1); g.w("glow", 9)
        g.w("boss_x", 124); g.w("boss_y", 176); g.w("boss_dir", 1); g.step(2)
        hp0 = g.r("boss_hp") + 256 * g.r("boss_hp", 1)
        g.press("b", n=2); g.step(20)
        hp1 = g.r("boss_hp") + 256 * g.r("boss_hp", 1)
        assert hp1 < hp0, (lv, "missed boss", hp0, hp1)

        # 5. Wide 16-tile room (HALL, room_w=16) right-facing hit + full reach + BG fire!
        g.goto(HALL, 52, 144); g.clear(); g.w("layout", 1); g.w("dir", 0); g.w("face", 0); g.w("glow", 9); g.step(2)
        g.put(0, BRUTE, 96, 144, 240, 1); g.a(0, "open", 100); g.step(2)
        g.press("b", n=2)
        hall_len = 0
        for _ in range(22):
            g.step()
            hall_len = max(hall_len, g.r("sc_len"))
        assert hall_len >= 48, (lv, "HALL room_w=16 wall-trace bug!", hall_len)
        assert g.a(0, "hits") < 240, (lv, "missed enemy in 16-wide HALL!")
        g.p.stop(save=False)
    print("PASS levels_dirs_air_wall_boss (I, III, V, VII; all dirs, air, wall, boss, BG restore, 0 rings)", flush=True)


def test_crowd_and_swap():
    """Crowd of 6 never hides a creature >2 frames, and swapping away from Scatter cleans up."""
    for lv in (1, 7):
        g = equip_lv(lv, forge=(lv == 7))
        g.goto(HALL, 100, 144); g.clear(); g.step()
        actors = list(zip(range(6), (40, 58, 76, 126, 144, 162)))
        for n, (j, x) in enumerate(actors):
            g.put(j, CRAWLER, x, 144, 240, 1, rest=250)
            g.a(j, "open", 250)
            g.q.append((0xDC00 + j * 16 + 4, n * 8))
        g.w("layout", 1); g.step(15)
        missing = [0] * 6; peak = 0
        for _ in range(72):
            g.hold("b")
            g.w("px", 100); g.w("inv", 129); g.w("glow", 9)
            for j, x in actors:
                g.a(j, "x", x); g.a(j, "knock", 0); g.a(j, "open", 200); g.a(j, "hits", 240)
            g.step()
            o = g.p.memory[0xFE00:0xFEA0]
            line = [o[k : k + 4] for k in range(0, 160, 4) if o[k] - 16 <= 108 < o[k]]
            for n in range(6):
                seen = any(0 < x < 168 and tile // 8 == n and not attr & 8 for _, x, tile, attr in line[:10])
                missing[n] = 0 if seen else missing[n] + 1
                assert missing[n] <= 2, (lv, n, missing)
                peak = max(peak, missing[n])
        g.p.stop(save=False)
        # Swap to Spark mid-blast in arena and verify BG clears cleanly!
        g = equip_lv(lv, forge=(lv == 7))
        g.put(0, WEAPON, 72, 80, 8); g.q.append((0xDD02, 1)); g.step(4)
        g.press("b", n=2); g.step(2)
        assert g.r("sc_bg_on") & 1, (lv, "expected active BG before swap")
        g.w("gun_wait", 0); g.w("layout", 0); g.press("up", n=2); g.step(8)
        assert g.r("ember") == 8 and not (g.r("sc_bg_on") & 1) and not g.r("sc_mode"), (
            lv, g.r("ember"), g.r("sc_bg_on"), g.r("sc_mode")
        )
        g.p.stop(save=False)
    print("PASS crowd_and_swap (6 crawlers lv1 & lv7+BANK, swap cleanup OK)", flush=True)


def test_dps_and_bank():
    """Verify exact DPS targets (19.2 on 1, ~56 on 3 at lv I) and BANK ~1.5x near & far."""
    def dps_one(lv, forge=False, dist=24, wall=False):
        g = equip_lv(lv, forge)
        x = 72 + dist
        g.put(0, BRUTE, x, 80, 240, 1); g.step(2)
        if wall:
            col = min(14, (x + 20) // 16)
            for row in range(1, 8):
                g.w("cells", 0x80, row * 16 + col)
        lost = [0]
        def count(_):
            at = 0xC400 + F["hits"]; lost[0] += 240 - g.p.memory[at]; g.p.memory[at] = 240
        register(g, BANK["camera"], SYM["camera"], count, None)
        for _ in range(600):
            for n, v in [("px", 72), ("push", 0), ("inv", 100), ("glow", 9)]: g.w(n, v)
            for n, v in [("x", x), ("state", 0), ("dir", 1), ("rest", 200), ("knock", 0)]: g.a(0, n, v)
            g.hold("b"); g.step()
        g.p.stop(save=False)
        return round(lost[0] / Q / 10, 2)

    def dps_three(lv):
        g = equip_lv(lv)
        xs = (72 + 20, 72 + 32, 72 + 44)
        for j, x in enumerate(xs): g.put(j, BRUTE, x, 80, 240, 1)
        g.step(2)
        lost = [0]
        def count(_):
            for j in range(3):
                at = 0xC400 + j * 16 + F["hits"]; lost[0] += 240 - g.p.memory[at]; g.p.memory[at] = 240
        register(g, BANK["camera"], SYM["camera"], count, None)
        for _ in range(600):
            for n, v in [("px", 72), ("push", 0), ("inv", 100), ("glow", 9)]: g.w(n, v)
            for j, x in enumerate(xs):
                for n, v in [("x", x), ("state", 0), ("dir", 1), ("rest", 200), ("knock", 0)]: g.a(j, n, v)
            g.hold("b"); g.step()
        g.p.stop(save=False)
        return round(lost[0] / Q / 10, 2)

    d1 = dps_one(1)
    d3 = dps_three(1)
    assert 18.0 <= d1 <= 20.5, f"Lv1 1-enemy DPS {d1} out of target 19.2"
    assert 52.0 <= d3 <= 60.0, f"Lv1 3-enemy DPS {d3} out of target 56"
    for dist in (18, 24, 36, 44):
        p = dps_one(1, False, dist, False)
        b_open = dps_one(1, True, dist, False)
        b_wall = dps_one(1, True, dist, True)
        r_open = b_open / p
        r_wall = b_wall / p
        print(f"  BANK dist={dist}: plain={p} open={b_open} ({r_open:.2f}x) wall={b_wall} ({r_wall:.2f}x)", flush=True)
        assert 1.25 <= r_open <= 1.85, (dist, r_open)
        assert 1.25 <= r_wall <= 1.85, (dist, r_wall)
    print(f"PASS dps_and_bank (1-enemy={d1}, 3-enemies={d3}, BANK ~1.5x near & far)", flush=True)


if __name__ == "__main__":
    test_seven_held_levels()
    test_levels_dirs_air_wall_boss()
    test_crowd_and_swap()
    test_dps_and_bank()
    icons(9)
    print("PASS icons(9)", flush=True)
    speeds.measure(9)
    speeds.measure(None)
    print("ALL SCATTER PROOFS PASSED!", flush=True)
