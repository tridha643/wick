"""Real level VII loadouts. Guns use the Pin between magazines to get glow back."""

from fight import start, SYM, BANK, BLADES, sys


def trial(weapon):
    g = start(2, weapon, 7)
    m = g.p.memory
    hits = {"blade": 0, "gun": 0}
    times = []

    def hit(_):
        if m[SYM["part_hit"]] != 3 and g.p.register_file.B > 0:
            hits["gun" if g.p.register_file.E else "blade"] += 1

    def wait(_):
        times.append((g.p.frame_count, (m[0xFF44] - 144) % 154))

    for label, fn in [("sh_hit", hit), ("wait_frame", wait)]:
        g.p.hook_register(BANK[label], SYM[label], fn, None)
    # Layout 2 allows independent slash and fire buttons.
    g.w("layout", 1)
    g.step(2)
    gun = weapon not in BLADES
    for t in range(4500):
        d = g.r("rig_x_2") - g.r("px") - 8
        fire = gun and g.r("glow") and t % 45 < 35
        keys = []
        if abs(d) > (48 if fire else 22) or (d < 0) != bool(g.r("face")):
            keys.append("left" if d < 0 else "right")
        if fire:
            keys.append("b")
        elif t % 3 == 0:
            keys.append("a")
        if g.r("boss_state") in (1, 7) and 32 <= g.r("sh_age") < 49:
            keys.append("up")
        g.hold(*keys)
        g.p.tick(1, False)
        if g.r("boss_phase") != 2 or not g.r("masks"):
            break
    drops = sum(b[0] - a[0] - 1 for a, b in zip(times, times[1:]))
    print(
        weapon,
        t,
        "frames",
        hits,
        "masks",
        g.r("masks"),
        "hp",
        g.r("boss_hp") + 256 * g.r("boss_hp", 1),
        "peak",
        max(x[1] for x in times),
        "drops",
        drops,
        flush=True,
    )
    ok = g.r("boss_phase") == 3 and hits["gun" if gun else "blade"] > 0 and not drops
    g.p.stop(False)
    return ok


fail = [w for w in (map(int, sys.argv[1:]) if len(sys.argv) > 1 else range(18)) if not trial(w)]
assert not fail, fail
