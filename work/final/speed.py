"""Packed fights in actual pool rooms. Frames are LCD frames, including hit stop."""

import itertools
import sys
from collections import Counter
from unittest.mock import patch

from klib import BANK, SMOKE, SYM, G, K, PyBoy
from solve_rooms import CREATURES, load

rooms = load()
names = {v: k for k, v in K.items()}
stages = (
    "player",
    "shots_update",
    "actors_update",
    "throws_update",
    "camera",
    "draw_sprites",
    "wait_frame",
)
combat = (
    "strike",
    "wound",
    "kill_as",
    "execute",
    "fire",
    "ladder",
    "pw_run_combo",
    "power_hit",
    "body_flies",
    "aim_body",
    "count_living",
)


def floor(room):
    # Pack the fight onto the longest stretch of footing in this orientation.
    choices = []
    for y in range(1, room.h - 1):
        row = [c not in "#~" and room.g[y + 1][x] in "#~-" for x, c in enumerate(room.g[y])]
        x = 0
        for solid, group in itertools.groupby(row):
            n = len(list(group))
            if solid:
                choices.append((n, 16 * x + 8 * (n - 1), 16 * y))
            x += n
    return max(choices)


def audio(*args, **kwargs):
    kwargs["sound_emulated"] = True
    return PyBoy(*args, **kwargs)


def scan(m):
    # DMG/CGB select the first ten Y matches, even at X=0. Only count
    # loss if *all* on-screen nontransparent rows of this creature lost.
    oam = bytes(m[0xFE00:0xFEA0])
    lines = [0] * 144
    requested, visible = set(), set()
    for y, x, t, f in zip(*[oam[i::4] for i in range(4)]):
        if not 0 < y < 160:
            continue
        lo, hi = max(0, y - 16), min(144, y)
        if 0 < x < 168 and t < 56 and not f & 8:
            slot = t // 8
            if slot not in visible:
                addr = 0x8000 + 16 * (t & 254)
                for j in range(lo, hi):
                    at = addr + 2 * (y - 1 - j if f & 64 else j - y + 16)
                    bits = m[0, at] | m[0, at + 1]
                    if x < 8 or x > 160:
                        bits &= sum(
                            1 << (k if f & 32 else 7 - k) for k in range(8) if 0 <= x - 8 + k < 160
                        )
                    if bits:
                        requested.add(slot)
                        if lines[j] < 10:
                            visible.add(slot)
                            break
        for j in range(lo, hi):
            lines[j] += 1
    return max(lines), requested - visible


def fight(number, flip, frames, blade, ember):
    room = rooms[number].flip() if flip else rooms[number]
    with patch("klib.PyBoy", audio):
        g = G(boot=150, ram=bytes(8192))
    p, m = g.p, g.p.memory
    try:
        g.w("run_novice", 0)
        g.w("run_met", 255)
        g.w("blade", blade)
        g.w("ember", ember)
        g.w("layout", 1)  # independent slash and shot buttons
        g.w("inv", 129)
        g.w("run_hits", m[BANK["run_hardships"], SYM["run_hardships"] + room.area * 16])
        g.goto(
            number,
            flip=flip,
            kind=room.kind,
            area=room.area,
            side=room.enter,
            exits=[255] * 4,
        )
        mix = [(i, g.a(i, "kind"), m[0xDC04 + i * 16]) for i in range(12) if 0 < g.a(i, "kind") < SMOKE]
        assert len(mix) == sum(c in CREATURES for row in room.g for c in row), (
            number,
            mix,
        )
        n, x, y = floor(room)
        # Spread bodies across a common scanline, without placing one inside a wall.
        d = 1 - 2 * flip
        x -= d * min(16, 8 * (n - 1))
        coords = [x + d * max(-8 * (n - 3), min(8 * (n + 1), v)) for v in (18, 24, 32, -18, 42, -26)]
        g.w("px", x)
        g.w("py", y)
        g.w("vy", 0)
        g.w("face", flip)
        g.step(4)
        counts = Counter()
        trace = []
        peak = (0, 0, [])
        misses = {}
        violations = {}
        worst = (0, 0, None)
        over = drops = 0
        first = None
        events = Counter()

        def hook(label):
            nonlocal peak
            counts[label] += 1
            if label in stages:
                line = (m[0xFF44] - 144) % 154
                if trace:
                    line += ((trace[-1][1] - line + 153) // 154) * 154
                trace.append((label, line))
                if label == "wait_frame":
                    if line > peak[0]:
                        peak = line, f, list(trace), dict(events)
                    events.clear()
                    trace.clear()
            elif label in combat:
                events[label] += 1

        for label in (
            *stages,
            "music_tick",
            "sfx_tick",
            "sfx_attack",
            *combat,
            "throw",
            "arm_shot",
            "arm_start",
        ):
            p.hook_register(BANK[label], SYM[label], hook, label)
        for f in range(1, frames + 1):
            for key, value in (
                ("inv", 129),
                ("glow", 9),
                ("px", x),
                ("py", y),
                ("vy", 0),
                ("face", flip),
                ("dir", flip),
            ):
                g.w(key, value)
            for j, (i, k, t) in enumerate(mix):
                if g.a(i, "kind") != k:
                    g.put(i, k, coords[j], y, 100, flip ^ 1, rest=1)
                    g.q.append((0xDC04 + i * 16, t))
                elif g.a(i, "state") in (5, 6):
                    continue
                g.a(i, "x", coords[j])
                g.a(i, "y", y)
                # Sustain pressure but allow regular kills, body throws and wax.
                g.a(i, "hits", 1 if j == 0 and 62 <= f % 120 < 88 else 120)
            phase = f % 120
            g.hold(*(["b"] if phase >= 78 else ["a"] if phase % 6 < 3 else []))
            logic = g.logic
            g.step()
            if g.logic == logic:
                drops += 1
                if first is None:
                    first = f
            pressure, hidden = scan(m)
            over = max(over, pressure)
            misses = {slot: misses.get(slot, 0) + 1 for slot in hidden}
            for slot, length in misses.items():
                who = next((names[k] for i, k, t in mix if t // 8 == slot), None)
                if who is None:
                    continue  # A stand can also reserve eight tiles.
                if length > worst[0]:
                    worst = (length, f, who)
                if length > 2 and length > violations.get(slot, (0,))[0]:
                    violations[slot] = (length, f, who)
            counts["playing"] += bool(m[SYM["mu_wait"]])
            assert g.r("room") == number and not g.r("asleep") and not g.r("leave"), (
                number,
                f,
                g.info(),
            )
        return {
            "room": number,
            "flip": flip,
            "mix": [names[k] for i, k, t in mix],
            "frames": frames,
            "drops": drops,
            "first": first,
            "peak": peak,
            "pressure": over,
            "hidden": worst,
            "violations": violations,
            "counts": dict(counts),
        }
    finally:
        p.stop(False)


def score(test):
    return test["drops"], test["peak"][0]


def main(quick):
    # Benchmark all sixteen, in the same six-creature fight for both hands.
    samples = [fight(78, 0, 120 if quick else 3000, i, 8 + i) for i in range(8)]
    costs = list(map(score, samples))
    hand = max(range(8), key=costs.__getitem__)
    print(
        "weapon pairs i and 8+i, (drops, peak lines)",
        costs,
        "selected",
        hand,
        8 + hand,
        flush=True,
    )
    failed = False
    for i, test in enumerate(samples):
        if test["drops"] or test["hidden"][0] > 2:
            print("FAIL weapons", i, 8 + i, test, flush=True)
            failed = True
    results = []
    for area in range(1, 6):
        pool = {
            i: max(
                sum(c in CREATURES for row in r.g for c in row),
                max(len(w.split()) for w in r.waves.split("/")),
            )
            for i, r in enumerate(rooms)
            if r.area == area
        }
        trials = []
        for i, size in pool.items():
            if size == max(pool.values()):
                assert not rooms[i].waves, ("need to stage an ambush wave", i)
                for flip in (0, 1):
                    trial = fight(i, flip, 120 if quick else 360, hand, 8 + hand)
                    trials.append(trial)
                    if trial["drops"] or trial["hidden"][0] > 2:
                        print("FAIL survey", trial, flush=True)
                        failed = True
        number = max(trials, key=score)["room"]
        for flip in (0, 1):
            test = fight(number, flip, 360 if quick else 3000, hand, 8 + hand)
            results.append(test)
            print("area", area, test, flush=True)
            failed |= bool(test["drops"] or test["hidden"][0] > 2)
            assert test["counts"]["wait_frame"] and test["peak"][0] > 0
            for key in (
                "music_tick",
                "playing",
                "sfx_tick",
                "sfx_attack",
                "pw_run_combo",
                "body_flies",
                "arm_shot",
                "arm_start",
            ):
                if not test["counts"].get(key):
                    print("FAIL workload", key, number, flip)
                    failed = True
    print("most drops", max(results, key=score))
    print("longest frame", max(results, key=lambda r: r["peak"][0]))
    print(
        "total",
        sum(r["frames"] for r in results),
        "drops",
        sum(r["drops"] for r in results),
        "longest sprite loss",
        max(r["hidden"][0] for r in results),
    )
    return failed


if __name__ == "__main__":
    if len(sys.argv) == 6:
        print(fight(*map(int, sys.argv[1:])))
    else:
        sys.exit(main("--quick" in sys.argv))
