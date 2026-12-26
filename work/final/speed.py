"""Packed fights in actual pool rooms. Frames are LCD frames, including hit stop.

Whether a frame is too long depends on what falls on it together, so besides the long fights every fullest room is
fought from twelve moments, with other seeds, weapons, flares and oils, plain and with the most a frame can hold:
- Shots: as many as the gun can have in the air (`most_shots` fires it to see), all inside the pack at once.
- Weapons on the floor: only creatures with a `drops` leave one, at their death. So each takes a creature's place.
- Burns: everybody burns. Blows: a cut and the shots together. Deaths: from none to all of them on that frame.
JOBS says how many processes, 3 unless set."""

import io
import itertools
import os
import random
import sys
from collections import Counter
from multiprocessing import Pool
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


game = start = None


def fresh():
    # One cartridge a process, put back to its first frame for every fight.
    global game, start
    if game is None:
        with patch("klib.PyBoy", audio):
            game = G(boot=150, ram=bytes(8192))
        start = io.BytesIO()
        game.p.save_state(start)
    game.hold()
    start.seek(0)
    game.p.load_state(start)
    game.q.clear()
    return game


def most_shots(ember, fast):
    g = fresh()
    room = rooms[78]
    g.w("ember", ember)
    g.w("layout", 1)
    g.goto(78, kind=room.kind, area=room.area, side=room.enter, exits=[255] * 4)
    g.clear()
    _, x, y = floor(room)
    most = 0
    for f in range(240):
        for key, value in dict(inv=129, glow=9, px=x, py=y, vy=0, face=0, power_free=fast, power_fast=fast).items():
            g.w(key, value)
        g.hold(*(["b"] if f % 4 < 2 else []))
        g.step()
        most = max(most, sum(g.p.memory[SYM["shots"] + 8 * i] > 0 for i in range(6)))
    return most


def watch(p, hooked, label, hook):
    p.hook_register(BANK[label], SYM[label], hook, label)
    hooked.append((BANK[label], SYM[label]))


def fight(number, flip, frames, blade, ember, offset=0, seed=None, flare=None, oils=0, shots=0, deaths=0, loose=0):
    """`shots` stages the fullest frame every 24: that many shots, `deaths` on their last hit, `loose` weapons lying"""
    room = rooms[number].flip() if flip else rooms[number]
    g = fresh()
    p, m = g.p, g.p.memory
    hooked = []
    drops_of = {}
    try:
        g.w("run_novice", 0)
        g.w("run_met", 255)
        g.w("blade", blade)
        g.w("ember", ember)
        g.w("layout", 1)  # independent slash and shot buttons
        g.w("inv", 129)
        g.w("run_hits", m[BANK["run_hardships"], SYM["run_hardships"] + room.area * 16])
        watch(p, hooked, "actor", lambda _: drops_of.setdefault(m[SYM["m_kind"]], m[SYM["k_drops"]]))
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
        spread = (18, 20, 22, 24, 26, 28) if shots else (18, 24, 32, -18, 42, -26)
        coords = [x + d * max(-8 * (n - 3), min(8 * (n + 1), v)) for v in spread]
        g.w("px", x)
        g.w("py", y)
        g.w("vy", 0)
        g.w("face", flip)
        if seed is not None:
            g.w("seed", seed)
        if flare is not None:
            g.w("run_flare", flare)
        if oils:
            g.w("run_oil_mask", oils)
        g.step(4 + offset)
        # The ones that left a weapon are gone, and it lies at his feet.
        fallen = {i: drops_of[k] for i, k, t in mix if drops_of.get(k, 255) != 255}
        fallen = dict(list(fallen.items())[:loose])
        for i, weapon in fallen.items():
            g.put(i, K["weapon"], x, y, weapon, 0)
        counts = Counter()
        trace = []
        peak = (0, 0, [])
        misses = {}
        shown = None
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
            watch(p, hooked, label, hook)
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
            if flare is not None:
                g.w("run_flare_time", 200)
            staged = shots and f % 24 == 8
            if staged:
                for n in range(shots):
                    at = SYM["shots"] + 8 * n
                    for o, b in enumerate((20, coords[0] + 4 + n, y + 4, -32 if flip else 32, 0, 0, 0, 0)):
                        g.q.append((at + o, b & 255))
            for j, (i, k, t) in enumerate(mix):
                if i in fallen:
                    continue
                if g.a(i, "kind") != k:
                    if g.r("slow"):
                        continue  # The room is empty until the last kill's half speed is over.
                    if shots:
                        # What the dead one dropped goes, as this one takes its place.
                        for other in g.find(K["weapon"]):
                            if other not in fallen:
                                g.a(other, "kind", 0)
                    g.put(i, k, coords[j], y, 100, flip ^ 1, rest=1)
                    g.q.append((0xDC04 + i * 16, t))
                elif g.a(i, "state") in (5, 6):
                    continue
                g.a(i, "x", coords[j])
                g.a(i, "y", y)
                # Sustain pressure but allow regular kills, body throws and wax.
                if not shots:
                    g.a(i, "hits", 1 if j == 0 and 62 <= f % 120 < 88 else 120)
                elif staged:
                    g.a(i, "hits", 1 if j < deaths else 120)
                    g.q.append((0xDC0E + i * 16, 2))
            phase = f % 120
            if shots:
                g.hold(*(["b"] if 6 <= f % 24 < 12 else []), *(["a"] if f % 6 < 3 else []))
            else:
                g.hold(*(["b"] if phase >= 78 else ["a"] if phase % 6 < 3 else []))
            logic = g.logic
            g.step()
            if g.logic == logic:
                drops += 1
                if first is None:
                    first = f
            pressure, hidden = scan(m)
            over = max(over, pressure)
            # Half speed after the last kill shows every picture twice. A body in the air counts once for both.
            picture = bytes(m[0xFE00:0xFEA0])
            twice = {t // 8 for i, k, t in mix if g.a(i, "state") in (5, 6)} if g.r("slow") and picture == shown else ()
            shown = picture
            misses = {slot: misses.get(slot, 0) + (slot not in twice) for slot in hidden}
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
        for at in hooked:
            p.hook_deregister(*at)


def score(test):
    return test["drops"], test["peak"][0]


def call(args):
    name, params = args
    return globals()[name](*params)


def moments(places, most):
    dice = random.Random(1)
    for number, flip in places:
        for offset in range(12):
            for staged in (False, True):
                blade, ember = dice.randrange(8), dice.randrange(8, 16)
                flare = dice.choice((None, 0, 1, 2, 3, 4))
                job = number, flip, 144, blade, ember, offset, dice.randrange(1, 256), flare, dice.choice((0, 16, 255))
                if staged:
                    job += most[ember, flare == 0], dice.randrange(7), dice.randrange(4)
                yield job


def main(quick):
    failed = False

    def check(title, test):
        nonlocal failed
        if test["drops"] or test["hidden"][0] > 2:
            print("FAIL", title, test, flush=True)
            failed = True

    fullest = {}
    for area in range(1, 6):
        pool = {
            i: max(
                sum(c in CREATURES for row in r.g for c in row),
                max(len(w.split()) for w in r.waves.split("/")),
            )
            for i, r in enumerate(rooms)
            if r.area == area
        }
        fullest[area] = [i for i, size in pool.items() if size == max(pool.values())]
        for i in fullest[area]:
            assert not rooms[i].waves, ("need to stage an ambush wave", i)
    with Pool(int(os.environ.get("JOBS", 3))) as pool:

        def run(name, jobs):
            return pool.imap(call, [(name, job) for job in jobs], chunksize=1)

        # Benchmark all sixteen, in the same six-creature fight for both hands.
        samples = list(run("fight", [(78, 0, 120 if quick else 1500, i, 8 + i) for i in range(8)]))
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
        for i, test in enumerate(samples):
            check(f"weapons {i} {8 + i}", test)
        guns = [(ember, fast) for ember in range(8, 16) for fast in (0, 1)]
        most = dict(zip(guns, run("most_shots", guns)))
        print("most shots in the air, plain and with the fast flare", most, flush=True)
        places = [(i, flip) for area in fullest for i in fullest[area] for flip in (0, 1)]
        jobs = list(moments(places, most))[:: 19 if quick else 1]
        tried = list(run("fight", jobs))
        for job, test in zip(jobs, tried):
            check(f"moment {job}", test)
        print(
            "moments",
            len(tried),
            "frames",
            sum(t["frames"] for t in tried),
            "drops",
            sum(t["drops"] for t in tried),
            "longest",
            max((t["peak"][0], job) for job, t in zip(jobs, tried)),
            flush=True,
        )
        cost = {
            area: max((score(t), job[0]) for job, t in zip(jobs, tried) if rooms[job[0]].area == area)[1]
            for area in fullest
        }
        long = [(cost[area], flip, 360 if quick else 3000, hand, 8 + hand) for area in fullest for flip in (0, 1)]
        results = list(run("fight", long))
    for test in results:
        print("area", rooms[test["room"]].area, test, flush=True)
        check("area", test)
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
                print("FAIL workload", key, test["room"], test["flip"])
                failed = True
    print("most drops", max(results, key=score))
    print("longest frame", max(results, key=lambda r: r["peak"][0]))
    results += samples + tried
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
    if len(sys.argv) > 5:
        print(fight(*(None if a == "None" else int(a) for a in sys.argv[1:])))
    else:
        sys.exit(main("--quick" in sys.argv))
