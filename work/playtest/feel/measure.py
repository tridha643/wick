"""Run after blood run. One PyBoy instance, synthetic fixtures as in the engine proofs.

measure.py [part...] runs only those parts: movement combat enemies death, and one for each of the five fixes.
ROM=path/without/extension measures another build, for a before and after."""

import io
import itertools
import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[3]
os.environ["WORK"] = str(root)
sys.path.insert(0, str(root / "work/engine/tools"))

from klib import BANK, CRAWLER, FLY, SYM, G, K
from ledge import LAST

g = G(boot=150)
opening = io.BytesIO()
g.p.save_state(opening)
g.goto(LAST, 96, 176, exits=(255, 255, 0, 0))
g.clear()
for y in range(1, 14):
    for x in range(16):
        g.w("cells", 128 if y >= 12 else 0, y * 16 + x)
for k, v in {"waves": 0, "ambush": 0, "px": 96, "py": 176, "vy": 0, "inv": 0, "masks": 4, "run_novice": 0}.items():
    g.w(k, v)
g.step(10)
base = io.BytesIO()
g.p.save_state(base)
r = g.r


def reset(weapon=0, **values):
    base.seek(0)
    g.p.load_state(base)
    g.q.clear()
    g.held.clear()
    if weapon:
        # Take the actual item so equip refreshes its combat row too.
        g.put(0, K["weapon"], 96, 176, weapon)
        g.q.append((0xDD02, 1))
        g.step(4)
        g.press("up", n=2)
        g.step(12)
        g.clear()
        g.step(4)
        assert r("blade" if weapon < 8 else "ember") == weapon
    for key, value in values.items():
        g.w(key, value)


def play(keys, fields=""):
    """Each element is one input sample. klib snapshots just BEFORE reading keys."""
    rows = []
    for i, buttons in enumerate([*keys, ""]):
        # Use physical names here. klib swaps the two face buttons internally.
        g.hold(*({"A": "b", "B": "a"}.get(b, b) for b in buttons.split()))
        g.step()
        if i:
            rows.append(tuple(r(k) for k in fields.split()))
    return rows


def ink(test):
    """Bounds of nontransparent OBJ pixels in the current frame, relative to hero."""
    points = []
    mem = g.p.memory
    for at in range(0xFE00, 0xFEA0, 4):
        y, x, tile, attr = mem[at : at + 4]
        if not y or not test(tile, attr):
            continue
        for row in range(16):
            addr = 0x8000 + (tile & 254) * 16 + row * 2
            bits = mem[attr >> 3 & 1, addr] | mem[attr >> 3 & 1, addr + 1]
            for col in range(8):
                if bits & (128 >> col):
                    points.append(
                        (
                            x - 8 + (7 - col if attr & 32 else col) + r("cam_x") - r("px"),
                            y - 16 + (15 - row if attr & 64 else row) + r("cam_y") - r("py"),
                        )
                    )
    return [(min(axis), max(axis)) for axis in zip(*points)]


def movement():
    for buttons in (["right", "right left"], ["left", "right left"]):
        reset()
        print("opposites", buttons, play(buttons, "dir"))
    for after in ("", "left"):
        reset()
        print("run then", after or "release", play(["right"] * 8 + [after] * 6, "speed px dir"))
    reset()
    g.step(3)
    print(
        "body xywh",
        r("body_x") - r("px"),
        r("body_y") - r("py"),
        r("body_w"),
        r("body_h"),
        "idle ink",
        ink(lambda t, a: t >= 240),
    )
    reset()
    print("air turn", play(["right B"] * 9 + ["left"] * 5, "px speed dir")[-6:])
    for hold in (1, 6, 60):
        reset()
        arc = play(["B"] * hold + [""] * (60 - hold), "py ground")
        print(
            "jump hold, rise, first apex, airborne",
            hold,
            176 - min(arc)[0],
            arc.index(min(arc)) + 1,
            sum(not floor for _, floor in arc),
            "frames at peak",
            arc.count(min(arc)),
        )
    reset()
    arc = play(["B"] * 19 + [""] + ["B"] * 50, "py winged")
    print("double jump rise", 176 - min(arc)[0])
    for gap in (8, 9):
        reset(py=176 - gap, vy=20, ground=0, coyote=0)
        print("B above floor", gap, play(["B"] + [""] * 8, "py winged jump_wait"))
    for early in range(11, 15):
        reset(py=176 - early * 2, vy=32, ground=0, coyote=0, winged=1)
        print("spent jump, height", 2 * early, play(["B"] + [""] * 11, "py jump_wait"))
    for late in range(6, 9):
        reset(px=75, speed=21)
        for x in range(5, 16):
            g.w("cells", 0, 12 * 16 + x)
        print("edge sample", late, play(["right"] * (late - 1) + ["right B"], "px ground coyote winged vy"))
    for overlap in (0, 1, 2, 3):
        reset(px=115 + overlap)
        g.w("cells", 128, 9 * 16 + 8)
        print("head overlap, peak", overlap, min(play(["B"] * 25, "py px")))
    for gap in (3, 4):
        reset(px=115 - gap, py=90, ground=0, coyote=0)
        for y in range(1, 12):
            g.w("cells", 128, y * 16 + 8)
        print("wall gap, kick", gap, play(["right B"], "kick_time winged"))
    for delay in (6, 7):
        reset(px=115, py=90, ground=0, coyote=0)
        for y in range(1, 12):
            g.w("cells", 128, y * 16 + 8)
        print("wall release", delay, play(["right"] * 5 + [""] * delay + ["B"], "kick_time winged")[-1])
    for lip in (1, 8, 9):
        for dash in (0, 6):
            reset(px=115, py=144 + lip, speed=21, ground=0, coyote=0, dashed=1, dash_time=dash)
            for row in (10, 11):
                g.w("cells", 128, row * 16 + 8)
            print("lip, dash left", lip, dash, play(["right"], "px py pulled dash_time"))
    reset()
    print("dash", play(["right", ""] + ["right"] * 12, "px dash_time dash_rest inv"))
    reset(py=96, abilities=1, ground=0, coyote=0)
    print("air dash", play(["right", "", "right"] + ["right"] * 11, "px py dash_time dashed"))
    for interval in (13, 14):
        reset()
        print("tap interval", interval, play(["right"] + [""] * (interval - 1) + ["right"], "dash_time")[-1])
    reset()
    print("roll", play(["down B"] + [""] * 24, "px roll_time roll_wait"))
    for seq in [
        ["A", "down B"],
        ["A", "B"],
        ["down B", "A"],
        ["down B", "", "B"],
        ["right", "", "right", "B"],
        ["right", "", "right", "A"],
    ]:
        reset()
        print("cancel", seq, play(seq, "cut roll_time dash_time vy"))
    for blade, every in [(0, 12), (1, 5), (6, 22)]:
        accepted = []
        for t in range(2, every + 2):
            reset(weapon=blade)
            rows = play(["A"] + [""] * (t - 1) + ["A"] + [""] * every, "cut")
            starts = [i for i, row in enumerate(rows) if row == (1,)]
            if len(starts) > 1:
                accepted.append((t, starts[1]))
        print("blade, second press offset -> start", blade, accepted)
    reset(px=84)
    rows = play(["right"] * 27 + ["left"] * 40, "px cam_x")
    print("camera x, scroll", rows[:7], rows[25:29], rows[-1])
    for y in (43, 44, 45, 93, 94, 95):
        reset(cam_y=32, py=32 + y, ground=0)
        print("air y", y, play([""], "py cam_y"))


def combat():
    for weapon in [0, 1, 3, 4, 5, 6, 7]:
        reset(weapon)
        rows = play(["A"] + [""] * 30, "hit_on cut")
        print(
            "blade, active frames, clear",
            weapon,
            [i + 1 for i, (active, _) in enumerate(rows) if active],
            next(i + 1 for i, (_, cut) in enumerate(rows) if not cut),
        )
        reset(weapon, inv=200)
        g.put(0, CRAWLER, 120, 176, 200, 1)
        g.put(1, CRAWLER, 200, 176, 200, 1)
        g.step(3)
        x = g.a(0, "x")
        g.hold("b")
        g.step()
        g.hold()
        hits = []
        for t in range(21):
            g.step()
            if g.a(0, "hits") < 200:
                hits.append((t + 1, r("stop"), g.a(0, "flash"), g.a(0, "knock"), g.a(0, "x") - x, g.a(0, "open")))
        assert hits
        print(
            "contact, stop, flash, knock, dx, stun",
            hits[0],
            "push px from impact",
            max(h[4] for h in hits) - hits[0][4],
        )
    counts = []
    g.p.hook_register(BANK["player"], SYM["player"], lambda _: counts.append(g.t), None)
    for name, kind, hp, n in [
        ("hit", 1, 200, 1),
        ("crit", 1, 200, 1),
        ("kill", 1, 1, 1),
        ("tough", 3, 1, 1),
        ("finish", 1, 50, 1),
        ("last", 1, 1, 1),
        ("six", 1, 1, 6),
        ("fast", 1, 200, 1),
        ("line", 1, 1, 5),
    ]:
        reset(1 if name in ("fast", "line") else 6 if name == "six" else 0, inv=200)
        for i in range(n):
            g.put(i, kind, 120 + i * (18 if name == "line" else 3), 176, hp, 1, rest=250)
        if name not in ("last", "six", "line"):
            g.put(7, CRAWLER, 220, 176, 200, 1)
        if name == "crit":
            g.w("after_roll", 30)
        if name == "finish":
            g.a(0, "state", 4)
            g.a(0, "open", 40)
        g.step(3)
        counts.clear()
        bright = 0
        logic = g.logic
        rows = []
        for t in range(61):
            g.hold(*(["b"] if t == 0 or name == "fast" and t % 4 == 0 else []))
            g.step()
            if t:
                if name == "fast":
                    # Actor 0 uses OBJ tiles 0..7 in bank 0. Palette 2 is hit white.
                    mem = g.p.memory
                    bright += any(
                        0 < mem[a] < 160 and mem[a + 2] < 8 and mem[a + 3] & 15 == 2 for a in range(0xFE00, 0xFEA0, 4)
                    )
                rows.append(
                    (
                        r("stop"),
                        r("shake"),
                        r("slow"),
                        g.a(0, "flash"),
                        (g.p.memory[0xFF43] - r("cam_x") + 128) % 256 - 128,
                        r("white"),
                        r("owing"),
                    )
                )
        if name == "fast":
            print("crawler frames in hit palette", bright)
        if name == "line":
            print("line stop counters", [row[0] for row in rows[:30]], "paid", r("run_kills"))
        print(
            name,
            "player steps in 60",
            sum(x < g.t - 1 for x in counts),
            "ticks lost",
            61 - (g.logic - logic),
            "peak stop/shake/slow/flash/SCX/white/owed",
            [max(map(abs, col)) for col in zip(*rows)],
            "frames with stop, flash >=3",
            sum(a > 0 for a, *_ in rows),
            sum(row[3] >= 3 for row in rows),
            "stop starts",
            [(i + 1, row[0]) for i, row in enumerate(rows) if row[0] and (not i or not rows[i - 1][0])],
        )
    g.p.hook_deregister(BANK["player"], SYM["player"])
    reset()
    g.put(0, CRAWLER, 100, 176, 200, 1)
    hurt = play([""] * 98, "masks stop inv stagger px")
    print(
        "hurt, stagger left, last protected, next",
        hurt[0],
        hurt[19],
        hurt[84:86],
        min(x[-1] for x in hurt[:60]),
    )
    reset()
    print("empty", play(["A"] * 16, "sputter gun_wait shots_n"))
    reset()
    print("heal refused", play(["down A"] * 20, "sputter kindle"))
    reset(roll_wait=22)
    print("roll refused", play(["down B"] + [""] * 8, "roll_want roll_time shake sputter"))
    reset()
    g.put(0, CRAWLER, 120, 176, 200, 1)
    print("tap B in hit stop", play(["A", "B", "", "", ""], "stop press py"))
    reset()
    g.put(0, CRAWLER, 120, 176, 200, 1)
    print("tap Down+B in stop", play(["A", "down B", "", "", ""], "stop press py roll_time"))
    for weapon in range(8, 16):
        reset(weapon, glow=9)
        g.hold("b")
        g.step()
        samples = []
        for t in range(20):
            g.step()
            if r("shots_n"):
                samples.append((t + 1, r("shots", 1), r("shots", 2), r("shots_n")))
        print("gun", weapon, "first samples", samples[:3])
        if weapon == 8:
            print("spark ink", ink(lambda t, a: t == 82 and a & 8))
        reset(weapon, glow=9, inv=200)
        g.put(0, CRAWLER, 154 if weapon != 12 else 84, 176, 200, 1)
        g.hold("b")
        for i in range(50):
            g.step()
            if g.a(0, "hits") < 200:
                print("projectile contact, stop, flash", weapon, i, r("stop"), g.a(0, "flash"))
                break
    # Sweep a stationary Spark against a 14x10 crawler. Number of integer
    # positions with contact equals shot size + target size - 1.
    for axis, size in [(1, 14), (2, 10)]:
        touched = []
        for d in range(-24, 25):
            reset(inv=200)
            g.put(0, CRAWLER, 140, 130, 200, 1)
            for i, v in enumerate([20, 140, 130, 0, 0]):
                g.w("shots", v + (d if i == axis else 0), i)
            g.step(2)
            if g.a(0, "hits") < 200:
                touched.append(d)
        print(
            "shot axis, contact interval, inferred size",
            axis,
            min(touched),
            max(touched),
            len(touched) - size + 1,
        )


def enemies():
    for kind in (
        "crawler",
        "brute",
        "fly",
        "hopper",
        "tough_hopper",
        "charger",
        "tough_charger",
        "spitter",
        "gunner",
        "shield_bearer",
        "lunger",
        "ringer",
        "acolyte",
        "tough_acolyte",
    ):
        reset(inv=250)
        g.put(0, K[kind], 128, 176, 200, 1, rest=0)
        start = None
        for i in range(130):
            g.step()
            state = g.a(0, "state")
            if start is None and state == 1:
                start = i
            if start is not None and state != 1:
                print(kind, "warning", i - start, "next state", state)
                break
        else:
            print(kind, "no transition")
    for novice in (0, 1):
        reset(run_novice=novice)
        for i in range(6):
            g.put(i, CRAWLER if i % 2 else FLY, 54 + i * 18, 176 if i % 2 else 140, 200, 1, rest=0)
        was = [0] * 6
        starts = []
        rush = 0
        for t in range(600):
            g.w("inv", 99)
            g.step()
            now = [g.a(i, "state") for i in range(6)]
            starts.extend(t for i in range(6) if now[i] == 1 and was[i] != 1)
            rush = max(rush, now.count(2))
            was = now
        print(
            "novice",
            novice,
            "starts",
            len(starts),
            "max in 30",
            max(sum(a <= b < a + 30 for b in starts) for a in starts),
            "min spacing",
            min(b - a for a, b in itertools.pairwise(starts)),
            "peak rushing",
            rush,
        )
    throws = []

    def firing(_):
        mem = g.p.memory
        throws.append((g.t - t0, mem[SYM["m_x"]] - mem[SYM["cam_x"]]))

    g.p.hook_register(BANK["throw"], SYM["throw"], firing, None)
    for kind, x, walk in [("gunner", 16, False), ("gunner", 62, False), ("gunner", 62, True), ("spitter", 50, True)]:
        reset(inv=250)
        g.put(0, K[kind], x, 176, 200, 0, rest=0)
        t0 = g.t
        throws.clear()
        rear = []
        for t in range(60):
            if t == 4 and walk:
                g.hold("right")
            g.step()
            if g.a(0, "state") == 1:
                rear.append((t, g.a(0, "x") - r("cam_x")))
        print(kind, x, "walk", walk, "first/last rear", rear[:1], rear[-1:], "shots (tick,screen x)", throws)
    g.p.hook_deregister(BANK["throw"], SYM["throw"])


def death():
    # Count hardware frames, including room loads, rather than game updates.
    events = []
    for name in ("die", "camera", "pg_again"):
        g.p.hook_register(
            BANK[name], SYM[name], lambda label: events.append((label, g.t, g.p.memory[SYM["px"]])), name
        )
    # A held direction and a fresh edge on return are separate trials.
    for run, release in [(False, None), (True, None), (True, 20)]:
        opening.seek(0)
        g.p.load_state(opening)
        g.held.clear()
        g.step(4)
        if run:
            g.crossing(1)
            g.walk(0)
            assert r("run_area") == 1
        g.clear()
        g.w("inv", 0)
        g.w("arrival", 0)
        g.w("masks", 1)
        g.step(3)
        events.clear()
        g.put(0, CRAWLER, r("px"), r("py"), 30, 1)
        confirm = None
        for _ in range(220):
            if events and events[-1][0] == "pg_again" and confirm is None:
                confirm = g.t
            if release is not None and confirm is not None and g.t - confirm == release:
                g.hold()
            else:
                g.hold("right", *(["b"] if confirm == g.t else []))
            g.step()
        died = next(t for e, t, x in events if e == "die")
        frames = [(t, x) for e, t, x in events if e == "camera" and t > died]
        active = frames[0][0]
        moved = next((t - died for t, x in frames if x != frames[0][1]), "still sitting")
        print(
            "death run",
            run,
            "confirm",
            confirm - died if confirm else "-",
            "control",
            active - died,
            "release",
            release,
            "moved",
            moved,
        )
    for name in ("die", "camera", "pg_again"):
        g.p.hook_deregister(BANK[name], SYM[name])


def freeze_presses():
    """Fix 1. What a tap inside a freeze or slow frames turns into."""
    for two in (0, 1):
        jump, slash, down = ("up", "A", "B") if two else ("B", "A", "B")
        for how in ("stop", "slow"):
            out = {}
            for keys in (f"down {down}", f"down left {down}", f"down {slash}", f"up {slash}", jump):
                if two and keys == f"up {slash}":
                    continue
                air = slash in keys.split()
                reset(layout=two, inv=250, abilities=1, slow_by=3, **{how: 12}, **({"py": 96, "coyote": 0} if air else {}))
                g.step()
                g.hold(*((k.lower() if two else {"A": "b", "B": "a"}.get(k, k)) for k in keys.split()))
                g.step()
                g.hold()
                while r(how):
                    g.step()
                g.step(2)
                if r("roll_time"):
                    out[keys] = "roll " + ("left" if r("dir") else "right")
                elif r("cut"):
                    out[keys] = ("side", "up", "down")[r("cut_aim")] + " slash"
                else:
                    out[keys] = "jump" if r("vy") > 127 else "nothing"
            print("layout", two + 1, how, out)


def stutter():
    """Fix 2. Frames the world stands still, a letter a frame: digits are `stop`, o is owed work, s a slow frame."""
    ran = []
    g.p.hook_register(BANK["player"], SYM["player"], lambda _: ran.append(1), None)
    for name, blade, victims, gap, hp, every, frames in [
        ("needles, one that lasts", 1, 1, 0, 200, 4, 120),
        ("needles, six that last", 1, 6, 3, 200, 4, 120),
        ("needles, six weak", 1, 6, 3, 1, 4, 60),
        ("needles, five weak in a line", 1, 5, 18, 1, 0, 60),
        ("Pin, five weak in a line", 0, 5, 18, 1, 0, 60),
        ("hammer, six weak", 6, 6, 3, 1, 0, 60),
    ]:
        reset(blade, inv=250, glow=0)
        for i in range(victims):
            g.put(i, CRAWLER, 116 + i * gap, 176, hp, 1, rest=250)
        g.step(3)
        g.w("run_kills", 0)
        logic, t0, line, moved = g.logic, g.t, "", 0
        for t in range(frames):
            g.hold(*(["b"] if t == 0 or every and t % every == 0 else []))
            ran.clear()
            g.step()
            moved += bool(ran)
            g.w("inv", 250)
            if hp == 200:
                for i in range(victims):
                    g.a(i, "x", 116 + i * gap)
            line += str(r("stop")) if r("stop") else "o" if r("owing") else "." if ran else "s"
        print(f"{name}: {moved} of {frames} frames he can act, late {g.t - t0 - (g.logic - logic)}, kills {r('run_kills')}")
        print("   ", line)
    g.p.hook_deregister(BANK["player"], SYM["player"])


def camera():
    """Fix 3. Where he stands on the screen, 0 to 144, and how the view moves. The room is 256 wide, so it stops at 0 and 96."""

    def watch(keys, **start):
        reset(inv=250, **start)
        g.step(4)
        rows = [(r("px"), r("cam_x"))]
        for buttons in keys:
            g.hold(*({"A": "b", "B": "a"}.get(b, b) for b in buttons.split()))
            g.step()
            rows.append((r("px"), r("cam_x")))
        steps = [b[1] - a[1] for a, b in itertools.pairwise(rows)]
        pan = [(b[1] - a[1]) - (b[0] - a[0]) for a, b in itertools.pairwise(rows) if 0 < a[1] < 96 and 0 < b[1] < 96]
        return [x - c for x, c in rows], steps, pan

    reset()
    print("standing still, hero at", r("px") - r("cam_x"), "of 144")
    for way, x in (("right", 80), ("left", 170)):
        at, steps, pan = watch([way] * 50, px=x, py=176)
        print("run", way, "hero on screen every 5 frames", at[::5], "fastest view", max(map(abs, steps)), "beyond his own steps", max(map(abs, pan), default=0))
    for n in (4, 8, 12, 15, 20, 30):
        at, steps, pan = watch(["right"] * 40 + (["left"] * n + ["right"] * n) * 4, px=60, py=176)
        print("side to side every", n, "frames, view sways", sum(map(abs, pan[-8 * n :])) , "px on its own")
    at, steps, pan = watch((["A"] + [""] * 11 + ["left"] * 3 + ["A"] + [""] * 11 + ["right"] * 3) * 4, px=110, py=176)
    print("fight on the spot, sways", sum(map(abs, pan)), "px on its own")
    at, steps, pan = watch(["right", "", "right"] + ["right"] * 30, px=60, py=176)
    print("dash right, fastest view", max(map(abs, steps)), "beyond his own steps", max(map(abs, pan), default=0))


def early_presses():
    """Fix 4. When a second A counts, in frames after the first, and what a held A or a move does with it."""

    def starts(blade, keys):
        reset(blade, glow=9, inv=250)
        g.step(2)
        ids = [row[0] for row in play([*keys, *[keys[-1] if keys[-1] == "A" else ""] * 60], "cut_id")]
        return [i for i, (a, b) in enumerate(itertools.pairwise([ids[0] - 1, *ids])) if a != b]

    for name, blade, every in (("Pin", 0, 12), ("needles", 1, 5), ("hammer", 6, 22)):
        taken = {}
        for t in range(2, every + 1):
            begun = starts(blade, ["A", *[""] * (t - 1), "A", ""])
            if len(begun) > 1:
                taken[t] = begun[1] - begun[0]
        first = min(taken)
        held = starts(blade, ["A", *[""] * (first - 1), "A"])
        jump = starts(blade, ["A", *[""] * (first - 1), "A", "", "B", ""])
        print(name, "earliest second press", first, "swing starts", taken[first], "| held on:", len(held), "swings | then a jump:", len(jump), "swings")


def unseen_shots():
    """Fix 5. Where each shot leaves from while he runs off to the right. In view is x 0 to 152."""
    shots = []
    mem = g.p.memory
    g.p.hook_register(
        BANK["throw"], SYM["throw"], lambda _: shots.append(mem[SYM["m_x"]] - mem[SYM["cam_x"]]), None
    )
    for kind in ("gunner", "spitter", "ringer"):
        for start in (0, 10, 20, 40):
            reset(px=96 + 24, inv=250)
            g.step(3)
            g.put(0, K[kind], r("cam_x") + start, 176, 200, 0, rest=0)
            shots.clear()
            for t in range(150):
                g.w("inv", 250)
                if t == 6:
                    g.hold("right")
                g.step()
            unseen = [x for x in shots if not 0 <= x <= 152]
            print(kind, "from x", start, "shots at", shots, "unseen", len(unseen))
    g.p.hook_deregister(BANK["throw"], SYM["throw"])


PARTS = [movement, combat, enemies, death, freeze_presses, stutter, camera, early_presses, unseen_shots]

if __name__ == "__main__":
    try:
        for part in PARTS:
            if not sys.argv[1:] or part.__name__ in sys.argv[1:]:
                part()
    finally:
        g.p.stop(save=False)
