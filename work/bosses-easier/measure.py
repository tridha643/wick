"""From the repo root, run ~/.wick-py/bin/python work/bosses-easier/measure.py [worm ...].
ROM=/path/to/build/wick-knight selects an older build. TRIES=10, JOBS=2, GEAR=pin,needles,match,spark,solo.
Pin uses Spark for distant targets. Solo waits another 15–20 frames after the Pin’s
12-frame interval and only slashes. Spark holds fire and slashes when out of glow.
Each trial walks into the real arena, then plays on buttons alone. 60 frames per second.
Ground reach is geometric, from somewhere on the main floor with a first stroke (also up)
or a straight Spark, ignoring ammo. Drawing contact uses each pose's ink bounds, independent
of the engine's active boxes. A parry is a response. Times include deaths unless marked win.
"""

import os, re, sys, random, statistics
from collections import deque
from multiprocessing import Pool
from pathlib import Path

root = Path(__file__).resolve().parents[2]
os.environ.setdefault("WORK", str(root))
sys.path.insert(0, str(root / "work/bosses-early/tests"))
from bossroom import G, BANK, SYM, ROOM, enter
from klib import ROOT

rom = Path(ROOT + ".gbc").read_bytes()
world = re.search(r"IDS[^=]*= \[(.*?)\n\]", (root / "knight_sfx_world.blood").read_text(), re.S)[1]
sounds = re.findall(r'"(.*?)"', re.sub("//.*", "", world))
warnings = set(
    "worm_burst worm_sweep thorn_rain bell_swing bell_slam call_flies arm_sweep arm_slam inhale moth_dive dust wings_push cap_slam clap mimic".split()
)
gear = dict(pin=0, needles=1, match=2, spark=0, solo=0)
# Exclude chains and particle effects. The Snuffer's cloak is a background.
# LEVELS=1,3,4,5,6 fights each boss, in order, with weapons of that level. Level 1 without it.
levels = dict(zip(ROOM, map(int, os.getenv("LEVELS", "1,1,1,1,1").split(","))))
counts = dict(worm=8, bell=4, drain=10, moth=5, snuffer=5)


def table(name):
    return (BANK[name] - 1) * 16384 + SYM[name]


def signed(v):
    return v - 256 if v >= 128 else v


def pictures(boss):
    base = table(boss + "_looks")
    out = {}
    for n in range(0, table(boss + "_poses") - base, 2):
        at = int.from_bytes(rom[base + n : base + n + 2], "little") + (BANK[boss + "_looks"] - 1) * 16384
        x, y, w, h = rom[at - 4 : at]
        out[n] = signed(x), signed(y), w, h
    return out


def start(boss, weapon, seed):
    g = G(boot=0, ram=bytes(8192))
    m = g.p.memory

    def plain(_):
        # Later gates normally add an oil and raise the blade one level.
        m[SYM["blade"]] = gear[weapon]
        m[SYM["run_blade_level"]] = m[SYM["run_ember_level"]] = levels[boss]
        m[SYM["run_oils"] : SYM["run_oils"] + 3] = [255] * 3
        # The gate has already cached oil effects by the time equip runs.
        m[SYM["run_oil_mask"] : SYM["run_oil_mask"] + 2] = [0, 0]

    g.p.hook_register(BANK["equip"], SYM["equip"], plain, None)
    g.p.tick(90, False)
    g.p.button("start")
    g.p.tick(60, False)
    flip = seed % 2
    enter(g, boss, flip)
    x = (64 if boss != "moth" else 92) + seed * 7 % 29
    g.w("seed", 17 + 23 * seed)
    g.w("px", 240 - x if flip else x)
    g.w("py", 128 if boss == "worm" else 144)
    g.w("vy", 0)
    g.step(3)
    assert m[SYM["boss_phase"]] == 2
    assert g.r("blade") == gear[weapon] and g.r("w_damage") == [2, 1, 2][gear[weapon]] * (3 + levels[boss])
    assert g.r("ember") == 8 and g.r("e_damage") == 3 * (3 + levels[boss])
    assert all(g.r("run_oils", i) == 255 for i in range(3))
    g.p.hook_deregister(BANK["equip"], SYM["equip"])
    g.p.hook_deregister(0, SYM["after_vblank"])
    return g


class Player:
    def __init__(self, boss, weapon, seed, style):
        self.boss, self.weapon, self.style = boss, weapon, style
        self.rng = random.Random(seed)
        self.roll = -1
        self.next = self.avoid = self.jump = -100
        self.fire = 0
        self.direction = ()
        self.events = deque()
        self.history = deque(maxlen=21)

    def keys(self, t, x, y, targets, warning, glow, facing):
        if warning:
            self.events.append((t + self.rng.randint(15, 20), warning))
        self.history.append(targets)
        if t < 20:
            return ()
        targets = self.history[-1 - self.rng.randint(15, 20)]
        if self.events and t >= self.events[0][0]:
            _, cue = self.events.popleft()
            if self.style != "mash":
                # A first look means moving on dust and jumping at big swings.
                known = self.style == "seen"
                inward = ("right",) if x < 128 else ("left",)
                self.fire = 0
                if cue in ("worm_burst", "thorn_rain", "inhale", "wings_push", "cap_slam"):
                    self.direction = inward
                    if cue == "inhale":
                        self.direction = ("left",) if x < 128 else ("right",)
                    self.avoid = t + dict(worm_burst=39, thorn_rain=52, inhale=66, wings_push=40, cap_slam=52)[cue]
                if not known and cue in ("worm_sweep", "arm_sweep", "bell_slam", "clap"):
                    self.jump = t
                if known and cue in ("arm_slam", "bell_slam", "bell_swing", "worm_sweep", "arm_sweep", "clap"):
                    self.jump = -100
                    self.roll = (
                        t
                        + dict(arm_slam=24, bell_slam=24, bell_swing=32, worm_sweep=23, arm_sweep=26, clap=10)[cue]
                    )
                    self.direction = inward
                if known and cue in ("moth_dive", "mimic"):
                    self.direction = inward
                    self.avoid = t + 7
                    return ("down", "a", *inward)
        if t == self.roll:
            return ("down", "a", *self.direction)
        if t < self.avoid:
            return self.direction
        if self.jump <= t < self.jump + 14:
            return ("a",)
        if not targets:
            return ()
        dx, dy = min(((a - x, b - y) for a, b in targets), key=lambda d: d[0] ** 2 + d[1] ** 2)
        face = ("right",) if dx > 0 else ("left",)
        up = dy < -20 and abs(dx) < 19
        aim = ("up",) if up else ()
        reach = dict(needles=21, pin=26, match=38, spark=26, solo=26)[self.weapon]
        if (
            self.weapon in ("spark", "pin")
            and glow
            and (self.weapon == "spark" or abs(dx) > reach + 16)
            and (up or abs(dy) < 21)
        ):
            if t >= self.next and t >= self.fire:
                self.fire = t + 31
                self.next = self.fire + 10
        if t < self.fire:
            return ("b", *(aim or (face if (dx < 0) != bool(facing) else ())))
        if self.boss == "moth" and (x < 92 and dx < 0 or x > 164 and dx > 0):
            face = ()
        if abs(dx) > (10 if dy < -20 else reach):
            return face
        if t >= self.next:
            self.next = t + (12 + self.rng.randint(15, 20) if self.weapon == "solo" else self.rng.randint(19, 32))
            if dy < -49:
                self.jump = t + 1
                self.next = t + 15
                return ("a",)
            return ("b", *(aim or (face if (dx < 0) != bool(facing) else ())))
        return ()


def trial(args, film=None, player=None):
    boss, weapon, style, seed = args
    g = start(boss, weapon, seed)
    if player is None:
        player = Player(boss, weapon, seed, style)
    else:
        player.setup(g)
    m = g.p.memory

    def v(key):
        return m[SYM[key]]

    floor = 144 if boss == "worm" else 160
    art = pictures(boss)
    bounds = table("arm_bounds") + gear[weapon] * 60

    def span(i):
        y = floor - 16 + signed(rom[bounds + 4 * i + 2])
        return y, y + rom[bounds + 4 * i + 3]

    # First and up strokes. The Pin now uses its third box on the fifth frame.
    rows = (0, 1, 2, 9, 10, 11) if gear[weapon] == 0 else (0, 1, 9, 10)
    ranges = [(floor - 20, floor - 6)] if weapon == "spark" else [span(i) for i in rows]
    # Old ROMs turn the cloak hard only while a blade is active.
    cloak = table("snuf_cloak")
    shot_only = rom[cloak + 3 : cloak + 6] == bytes([0xFA, SYM["hit_on"] % 256, SYM["hit_on"] // 256])
    warn = None

    def cue(_):
        nonlocal warn
        sound = sounds[g.p.register_file.A]
        if sound in warnings:
            warn = sound

    g.p.hook_register(0, SYM["sfx_world"], cue, None)
    cut = -1
    touches, answers = set(), set()
    chances = gap = worst = frames = swings = drops = 0
    damage = 0
    health = v("masks")
    targets = []
    last = -1

    def blank(_):
        nonlocal drops, last
        frame = g.p.frame_count
        if last >= 0 and frame - last > 1 and not (boss == "snuffer" and v("snuf_end") in (1, 2)):
            drops += frame - last - 1
        last = frame

    g.p.hook_register(0, SYM["after_vblank"], blank, None)

    def count_cut():
        # Taking damage can cancel the stroke after contact, before the camera runs.
        nonlocal cut, swings
        if cut != v("cut_id"):
            cut = v("cut_id")
            swings += 1

    def strike(_):
        count_cut()
        if v("part_does") & 6:
            assert swings not in answers, (boss, "duplicate strike", swings, cut)
            answers.add(swings)

    g.p.hook_register(BANK["strike_part"], SYM["strike_part"], strike, None)

    def observe(_):
        nonlocal chances, gap, worst, frames, targets
        if v("boss_phase") != 2 or boss == "snuffer" and v("snuf_end") in (1, 2):
            return
        frames += 1
        cx = v("cam_x")
        boxes = []
        for i in range(counts[boss]):
            look = m[0xCE60 + i]
            if look == 255:
                continue
            dx, dy, w, h = art[look]
            x, y = m[0xCE01 + i * 8] + dx, m[0xCE03 + i * 8] + dy
            if x < cx + 160 and x + w > cx and y < floor and y + h > v("cam_y"):
                boxes.append((x, y, w, min(floor - y, h)))
        if boss == "snuffer" and m[0xC4F0]:
            boxes.append(tuple(m[0xC4F1:0xC4F5]))
        targets = [(a + w // 2, b + h // 2) for a, b, w, h in boxes]
        reachable = False
        if boss == "bell":
            fly = m[SYM["boss_ram"] + 8]
            targets += [(m[i + 1] + 8, m[i + 2] + 8) for i in range(0xC400, 0xC4C0, 16) if fly and m[i] == fly]
        for i in range(0xC4C0, 0xC500, 8):
            if (
                m[i] & 2
                and (weapon == "spark" or not m[i] & 4)  # A parry stops the blade. Shots still land.
                and not (
                    boss == "snuffer" and i == 0xC4F0 and weapon != "spark" and shot_only and v("snuf_end") != 3
                )
            ):
                x, y, w, h = m[i + 1 : i + 5]
                if x < cx + 160 and x + w > cx and y < floor and any(y < hi and y + h > lo for lo, hi in ranges):
                    reachable = True
                    break
        chances += reachable
        gap = 0 if reachable else gap + 1
        worst = max(worst, gap)
        if v("hit_on"):
            count_cut()
            x, y, w, h = map(v, ("hit_x", "hit_y", "hit_w", "hit_h"))
            if any(x < a + c and x + w > a and y < b + d and y + h > b for a, b, c, d in boxes):
                touches.add(swings)

    g.p.hook_register(BANK["camera"], SYM["camera"], observe, None)
    for t in range(9000):
        g.hold(*player.keys(t, v("px") + 8, v("py") + 8, targets, warn, v("glow"), v("face")))
        warn = None
        capture = film is not None and t % 3 == 2
        g.p.tick(1, capture)
        if capture:
            film.append(g.p.screen.image.convert("RGB"))
            if len(film) == int(os.getenv("FRAMES", "240")):
                break
        if v("masks") != health:
            damage += max(0, health - v("masks"))
            if os.getenv("TRACE"):
                print(t, v("boss_state"), v("rig_cued"), v("px"), v("py"), v("masks"), flush=True)
            health = v("masks")
        if v("boss_phase") != 2 or not v("masks"):
            break
    win = int(v("boss_phase") == 3 and v("masks") > 0)
    left = v("boss_hp") + 256 * m[SYM["boss_hp"] + 1]
    row = [frames, chances, worst, len(touches), len(touches - answers), swings, t + 1, damage, win, drops, left]
    g.p.stop(False)
    return row


def main():
    if os.getenv("FILM"):
        from PIL import Image

        frames = []
        boss = os.getenv("BOSS", "worm")
        trial((boss, "pin", "first" if boss == "worm" else "seen", int(os.getenv("SEED", "0"))), frames)
        strip = Image.new("RGB", (160, 144 * len(frames)))
        for i, image in enumerate(frames):
            strip.paste(image, (0, i * 144))
        strip.save(os.environ["FILM"])
        return
    tries = int(os.getenv("TRIES", "10"))
    weapons = os.getenv("GEAR", "pin,needles,match,spark,solo").split(",")
    with Pool(min(2, int(os.getenv("JOBS", "2")))) as pool:
        print("boss gear style n reach% gapF dead/touch swings seconds(win) damage wins drops hpLeftQ", flush=True)
        for boss in sys.argv[1:] or ROOM:
            for weapon in weapons:
                styles = os.getenv(
                    "STYLE", "first,seen" if boss == "worm" and weapon in ("pin", "solo") else "seen"
                )
                for style in styles.split(","):
                    n = tries if weapon in ("pin", "solo") else min(tries, int(os.getenv("EXTRA", "2")))
                    rows = pool.map(trial, [(boss, weapon, style, i) for i in range(n)], chunksize=1)
                    if os.getenv("DETAIL"):
                        print(rows)
                    f, r, _, contacts, misses, swings, total, lost, wins, drops, left = map(sum, zip(*rows))
                    seconds = round(statistics.median(row[6] for row in rows if row[8]) / 60, 1) if wins else "-"
                    print(
                        boss,
                        weapon,
                        style,
                        n,
                        round(100 * r / max(f, 1), 1),
                        max(a[2] for a in rows),
                        f"{misses}/{contacts}",
                        swings,
                        round(total / n / 60, 1),
                        seconds,
                        lost / n,
                        wins,
                        drops,
                        round(left / n),
                        flush=True,
                    )


if __name__ == "__main__":
    main()
