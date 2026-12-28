"""Packed fights in actual pool rooms. Frames are LCD frames, including hit stop.

Whether a frame is too long depends on what falls on it together, so besides the long fights every fullest room is
fought from twelve moments, with other seeds, weapons, flares and oils, plain and with the most a frame can hold:
- Shots: as many as the gun can have in the air (`most_shots` fires it to see), all inside the pack at once.
  Each is a copy of one it really fired, as every gun keeps its own things in there.
- Weapons on the floor: only creatures with a `drops` leave one, at their death. So each takes a creature's place.
- Burns: everybody burns. Blows: a cut and the shots together. Deaths: from none to all of them on that frame.
Weapons are picked up off the floor. Writing their numbers leaves the damage, the pictures and the shots of the old ones.
--wide adds the other fights and each ambush wave separately, in both directions. Test the fall onto spikes as well
as a fight on the walkway. The opening normally faces only one way and has just the starting gear.
JOBS says how many processes, 3 unless set."""

import io
import itertools
import os
import random
import sys
from collections import Counter
from multiprocessing import Pool
from unittest.mock import patch

from klib import BANK, FISTS, SHRINE, SMOKE, SYM, G, K, PyBoy
from proofs import ARENA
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


def floor(room, spikes=False):
    # Pack the fight onto the longest stretch of footing in this orientation.
    choices = []
    for y in range(1, room.h - 1):
        row = [c not in ("#~" if spikes else "#~^v") and room.g[y + 1][x] in "#~-" for x, c in enumerate(room.g[y])]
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


def scan(m, group=None):
    # DMG/CGB select the first ten Y matches, even at X=0. Only count
    # loss if *all* on-screen nontransparent rows of this creature lost.
    oam = bytes(m[0xFE00:0xFEA0])
    lines = [0] * 144
    requested, visible = set(), set()
    for y, x, t, f in zip(*[oam[i::4] for i in range(4)]):
        if not 0 < y < 160:
            continue
        lo, hi = max(0, y - 16), min(144, y)
        # One or two columns at the edge of the screen are too few to miss.
        if 2 < x < 166 and not f & 8 and (group or t < 56):
            slot = group(t, f) if group else t // 8
            if slot is not None and slot not in visible:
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


SCATTER, MINES, BOW = 9, 12, 16
SPOT = (60, 80)
game = start = None


def fresh(blade, ember):
    # One cartridge a process, put back into an empty room for every fight, where he takes these two in hand.
    global game, start
    if game is None:
        with patch("klib.PyBoy", audio):
            game = G(boot=150, ram=bytes(8192))
        game.goto(ARENA, *SPOT)
        game.clear()
        game.step(2)
        state = io.BytesIO()
        game.p.save_state(state)
        start = state, game.snap
    game.hold()
    state, game.snap = start
    state.seek(0)
    game.p.load_state(state)
    game.q.clear()
    for hand, weapon in (("blade", blade), ("ember", ember)):
        if game.p.memory[SYM[hand]] == weapon:
            continue  # He begins with these.
        game.put(0, K["weapon"], *SPOT, weapon)
        game.q.append((0xDD02, 1))
        game.step(3)
        game.press("up", n=2)
        game.step(4)
        assert game.p.memory[SYM[hand]] == weapon, (hand, weapon, game.info())
    return game


def most_shots(ember, fast, flip):
    "how many it can have in the air, and one of them as it's fired"
    g = fresh(0, ember)
    room = rooms[78]
    g.w("layout", 1)
    g.goto(78, kind=room.kind, area=room.area, side=room.enter, exits=[255] * 4)
    g.clear()
    _, x, y = floor(room)
    most = 0
    fired = None
    for f in range(240):
        for key, value in dict(
            inv=129, glow=9, px=x, py=y, vy=0, face=flip, dir=flip, power_free=fast, power_fast=fast
        ).items():
            g.w(key, value)
        g.hold(*(["b"] if f % 4 < 2 else []))
        g.step()
        shots = [bytes(g.p.memory[at : at + 8]) for at in range(SYM["shots"], SYM["shots"] + 48, 8)]
        flying = [q for q in shots[: 5 if ember == BOW else 6] if q[0]]
        most = max(most, len(flying))
        fired = fired or next(iter(flying), None)
    return most, fired


def watch(p, hooked, label, hook):
    p.hook_register(BANK[label], SYM[label], hook, label)
    hooked.append((BANK[label], SYM[label]))


def fight(number, flip, frames, blade, ember, offset=0, seed=None, flare=None, oils=0, shots=0, deaths=0, loose=0, fired=None, wave=0):
    """`shots` stages the fullest frame every 24: that many like `fired`, `deaths` on their last hit, `loose` weapons lying"""
    room = rooms[number].flip() if flip else rooms[number]
    g = fresh(blade, ember)
    p, m = g.p, g.p.memory
    hooked = []
    drops_of = {}
    try:
        g.w("run_novice", 0)
        g.w("run_met", 255)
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
            # When the bars lift, restore both openings and the light on the way out.
            exits=[1 if side in (room.enter, room.leave) else 255 for side in range(4)]
            if room.kind == SHRINE or room.waves else [255] * 4,
        )
        n, x, y = floor(room, wave < 0)
        if room.waves:
            # Let the engine close the doors, then bring in just this wave with its normal entrance delay.
            g.w("px", room.w * 8 - 8)
            g.w("py", 48)
            g.w("vy", 0)
            g.step(3)
            assert g.r("ambush"), (number, g.info())
            # Entering through the ceiling can already have started the first wave.
            for i in range(12):
                if 0 < g.a(i, "kind") < SMOKE:
                    g.a(i, "kind", 0)
            waves = room.waves.split("/")
            g.w("px", x)
            g.w("py", y)
            g.w("waves_at", SYM["lives"] + 32 + 18 * wave)
            g.w("waves", len(waves) + 1 - wave)
            g.w("wave_wait", 1)
            g.step(27)
            expected = len(waves[wave].split())
            assert g.r("waves") == len(waves) - wave, (number, wave, g.r("waves"), g.info())
        else:
            expected = sum(c in CREATURES for row in room.g for c in row)
        mix = [(i, g.a(i, "kind"), m[0xDC04 + i * 16]) for i in range(12) if 0 < g.a(i, "kind") < SMOKE]
        assert len(mix) == expected, (number, wave, mix, expected, g.info())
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
        fallen = {} if room.waves else {i: drops_of[k] for i, k, t in mix if drops_of.get(k, 255) != 255}
        fallen = dict(list(fallen.items())[:loose])
        for i, weapon in fallen.items():
            g.put(i, K["weapon"], x, y, weapon, 0)
            g.q.append((0xDC04 + i * 16, 255))  # A loose weapon has no creature tiles.
        waves_left = g.r("waves")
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
            "bow_add" if ember == BOW else "sc_fire" if ember == SCATTER else "arm_shot",
            "arm_start",
            "say_fizzle",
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
                    for o, b in enumerate((fired[0], coords[0] + 4 + n, y + 4, *fired[3:])):
                        g.q.append((at + o, b))
            # Never bring back the old pack after the next wave has arrived, or fill
            # the empty room again during the reward and its save.
            same_pack = not room.waves or (g.r("waves") == waves_left and g.r("wave_wait") == 36)
            for j, (i, k, t) in enumerate(mix if same_pack else ()):
                if i in fallen:
                    continue
                if g.a(i, "kind") != k:
                    if g.r("slow") or g.r("run_new_outfit"):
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
                # Sustain pressure but allow regular kills, body throws and wax. Out of step with the buttons below, or a blade
                # whose blows fall beside the window would never kill.
                if not shots:
                    g.a(i, "hits", 1 if j == 0 and 62 <= f % 127 < 88 else 120)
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
            "blade": blade,
            "ember": ember,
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
    for number, flip, *extra in places:
        wave = extra[0] if extra else 0
        for offset in range(12):
            for staged in (False, True):
                blade, ember = dice.randrange(8), dice.randrange(8, 17)
                flare = dice.choice((None, 0, 1, 2, 3, 4))
                job = number, flip, 144, blade, ember, offset, dice.randrange(1, 256), flare, dice.choice((0, 16, 255))
                if staged:
                    count, fired = most[ember, flare == 0, flip]
                    job += count, dice.randrange(7), dice.randrange(4), fired
                if wave:
                    if not staged:
                        job += 0, 0, 0, None
                    job += (wave,)
                yield job


def main(quick, wide=False):
    failed = False

    def check(title, test):
        nonlocal failed
        if test["drops"] or test["peak"][0] > 153 or test["hidden"][0] > 2:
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

        # Benchmark all of them, in the same six-creature fight for both hands.
        pairs = [(i, 8 + i) for i in range(8)] + [(0, BOW), (FISTS, 8)]
        samples = list(run("fight", [(78, 0, 120 if quick else 1500, *pair) for pair in pairs]))
        costs = dict(zip(pairs, map(score, samples)))
        hands = max(pairs, key=costs.get)
        print("blade and gun, (drops, peak lines)", costs, "selected", hands, flush=True)
        for pair, test in zip(pairs, samples):
            check(f"weapons {pair}", test)
        guns = [(ember, fast, flip) for ember in range(8, 17) for fast in (0, 1) for flip in (0, 1)]
        most = dict(zip(guns, run("most_shots", guns)))
        print("most shots in the air, plain and with the fast flare", most, flush=True)
        # Keep the first 768 rolls the same, even in the wide sweep.
        places = [(i, flip, 0) for area in fullest for i in fullest[area] for flip in (0, 1)]
        if wide:
            for i, room in enumerate(rooms):
                if not room.waves and not any(c in CREATURES for row in room.g for c in row):
                    continue
                for wave in range(len(room.waves.split("/"))):
                    places.extend((i, flip, wave) for flip in (0, 1) if (i, flip, wave) not in places)
                if floor(room) != floor(room, True):
                    places.extend((i, flip, -1) for flip in (0, 1))
        jobs = list(moments(places, most))[:: 19 if quick else 1]
        if wide:
            # Four bodies in flight, a mine and the Fists as the hollow tree opens.
            count, fired = most[MINES, False, 1]
            jobs.append((62, 1, 144, FISTS, MINES, 10, 55, 2, 16, count, 4, 0, fired))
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
        if wide:
            peaks = {}
            for t in tried:
                room = t["room"]
                peaks[room] = max(peaks.get(room, 0), t["peak"][0])
            print(len(peaks), "rooms, ten busiest (line, room)", sorted(((v, k) for k, v in peaks.items()), reverse=True)[:10])
        # Long fights need a full pack that can keep fighting for the whole run.
        cost = {
            area: max((score(t), job[0]) for job, t in zip(jobs, tried) if job[0] in fullest[area])[1]
            for area in fullest
        }
        long = [(cost[area], flip, 360 if quick else 3000, *hands) for area in fullest for flip in (0, 1)]
        results = list(run("fight", long))
    for test in results:
        print("area", rooms[test["room"]].area, test, flush=True)
        check("area", test)
        assert test["counts"]["wait_frame"] and test["peak"][0] > 0
        # In water a gun only fizzles.
        shot = "say_fizzle" if test["counts"].get("say_fizzle") else "bow_add" if hands[1] == BOW else "sc_fire" if hands[1] == SCATTER else "arm_shot"
        for key in (
            "music_tick",
            "playing",
            "sfx_tick",
            "sfx_attack",
            "pw_run_combo",
            "body_flies",
            shot,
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
        # One fight again, by the numbers a FAIL prints.
        job = [None if a == "None" else int(a) for a in sys.argv[1:]]
        if len(job) > 9:
            job.insert(12, most_shots(job[4], job[7] == 0, job[1])[1] if job[9] else None)
        print(fight(*job))
    else:
        sys.exit(main("--quick" in sys.argv, "--wide" in sys.argv))
