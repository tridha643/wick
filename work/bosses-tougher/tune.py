"""Time real fights. From the repo root after blood run:
~/.wick-py/bin/python work/bosses-tougher/tune.py --weapon 2 --level 7 --tries 4
--weapon accepts rack numbers (comma-separated). Guns switch to Pin to earn glow.
Defaults use normal drops and the fastest weapons from the original regional trials.
ROM=/path/to/build/wick-knight selects another build.
--hits tries a new unscaled table value in PyBoy, without changing the cartridge file.
--average uses the old trials' delayed Pin + Spark player. No oils or mask refills.
--prove plans dodges with PyBoy snapshots, then replays just the buttons on a fresh boot.
Run --prove alone for all five level VII no-hit fights. Other seeds may defeat the planner.
Times include freezes and the ending blackout. Gaps count gameplay updates, including
breaks but excluding the blackout. Quiet means no harmful part, throw, gust or live fly.
Immune means no soft part, or that a lethal hit is waiting for the phase attack.
"""
import argparse
import io
import sys
from collections import deque
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "work/bosses-easier"))
from measure import BANK, G, Player, SYM, enter, sounds, warnings
from klib import BLADES, FLY

# Rack number, drop level. Scatter, Spark, and Thorn whip on the Drain.
regional = dict(worm=(9, 1), bell=(8, 3), moth=(8, 5), drain=(5, 3), snuffer=(8, 6))


def targets(m):
    return [(m[k+1] + m[k+3]//2, m[k+2] + m[k+4]//2)
            for k in range(0xC4C0, 0xC500, 8) if m[k] & 2]


def start(boss, weapon, level, seed, night, hits):
    g = G(boot=0, ram=bytes(8192))
    m = g.p.memory
    blade, gun = (weapon, 8) if weapon in BLADES else (0, weapon)

    def equip(_):
        m[SYM["blade"]], m[SYM["ember"]] = blade, gun
        m[SYM["run_blade_level"]] = m[SYM["run_ember_level"]] = level
        m[SYM["run_oils"]:SYM["run_oils"] + 3] = [255] * 3
        m[SYM["run_oil_mask"]:SYM["run_oil_mask"] + 2] = [0, 0]

    g.p.hook_register(BANK["equip"], SYM["equip"], equip, None)
    g.p.tick(90, False)
    g.p.button("start")
    g.p.tick(60, False)
    g.w("run_night", night)
    g.w("run_nights", 3)
    enter(g, boss, seed % 2)
    if hits:
        row = SYM["boss_table"] + 32 * (g.r("boss") - 1)
        for offset, byte in zip((0, 3), hits.to_bytes(2, "little")):
            m[BANK["boss_table"], row + offset] = byte
    x = (92 if boss == "moth" else 64) + seed * 7 % 29
    g.w("seed", 17 + seed * 23)
    g.w("px", 240 - x if seed % 2 else x)
    g.w("py", 128 if boss == "worm" else 144)
    g.w("vy", 0)
    g.step(3)
    assert g.r("boss_phase") == 2 and g.r("run_night") == night
    assert (g.r("blade"), g.r("ember")) == (blade, gun)
    assert g.r("run_blade_level") == g.r("run_ember_level") == level
    g.p.hook_deregister(BANK["equip"], SYM["equip"])
    g.p.hook_deregister(0, SYM["after_vblank"])
    return g


def attack(boss, weapon, t, x, y, targets, facing, glow):
    if not targets:
        return ()
    a, b = min(targets, key=lambda p: (p[0]-x)**2 + (p[1]-y)**2)
    dx, dy = a-x, b-y
    fire = weapon not in BLADES and glow
    reach = 22 if not fire or weapon in (9, 12, 14) else 60
    up = dy < -15 and abs(dx) <= 17
    go = abs(dx) > (12 if dy < -15 else reach) or abs(dx) > 3 and (dx < 0) != bool(facing)
    move = ("right" if dx > 0 else "left",) if go else ()
    if boss == "moth" and (x < 95 and dx < 0 or x > 161 and dx > 0):
        move = ()
    jump = ("a",) if dy < -39 and abs(dx) < 30 and t % 22 < 14 else ()
    swing = ("b",) if (fire and t % 48 < 46 or t % 5 == 0) else ()
    return move + jump + swing + (("up",) if up else ())


def plan(g, boss, weapon):
    """Try a short dodge if continuing to attack would lose a mask."""
    m = g.p.memory
    tape = []
    masks = m[SYM["masks"]]
    for t in range(0, 12000, 16):
        snapshot = io.BytesIO()
        g.p.save_state(snapshot)
        held = g.held.copy()
        best = []
        for dodge in ((), ("a",), ("down", "a", "left"), ("down", "a", "right"),
                      ("left",), ("right",), ("a", "left"), ("a", "right"), ("b", "up")):
            snapshot.seek(0)
            g.p.load_state(snapshot)
            g.held = held
            segment = []
            for i in range(40):
                keys = dodge if dodge and i < 16 else attack(
                    boss, weapon, t+i, m[SYM["px"]]+8, m[SYM["py"]]+8, targets(m), m[SYM["face"]], m[SYM["glow"]])
                segment.append(keys)
                g.hold(*keys)
                g.p.tick(1, False)
                if m[SYM["masks"]] < masks or m[SYM["boss_phase"]] == 3:
                    break
            if m[SYM["masks"]] == masks:
                break
            if len(segment) > len(best):
                best = segment
        else:
            assert len(best) > 16, (boss, "no safe move found at frame", t)
            segment = best
        snapshot.seek(0)
        g.p.load_state(snapshot)
        g.held = held
        for keys in segment[:16]:
            tape.append(keys)
            g.hold(*keys)
            g.p.tick(1, False)
            if m[SYM["boss_phase"]] == 3:
                return tape
    raise AssertionError((boss, "timed out"))


def trial(boss, weapon, level, seed, args):
    g = start(boss, weapon, level, seed, args.night, args.hits)
    if args.prove:
        try:
            tape = plan(g, boss, weapon)
        finally:
            g.p.stop(False)
        g = start(boss, weapon, level, seed, args.night, args.hits)
    m = g.p.memory

    def v(name):
        return m[SYM[name]]

    def word(name):
        return v(name) + 256 * m[SYM[name]+1]

    hp = word("boss_most")
    floor = 1 + (word("snuf_tenth") if boss == "snuffer" else 0)
    if args.hits:
        assert hp == args.hits * v("run_hits"), (hp, args.hits, v("run_hits"))
    player = Player(boss, "pin", seed, "first" if boss == "worm" else "seen")
    last = v("masks")
    hurt = quiet = gap = longest = immune = low_attacks = 0
    cue = None
    visible = []
    answered = False
    history = deque(maxlen=6)

    def heard(_):
        nonlocal cue
        sound = sounds[g.p.register_file.A]
        if sound in warnings:
            cue = sound

    def contact(_):
        # Count the attack even if a parry cancels it on the first frame.
        nonlocal quiet, gap, longest, immune, low_attacks, answered
        if v("part_i") or v("boss_phase") != 2 or boss == "snuffer" and v("snuf_end") in (1, 2):
            return
        flags = [m[i] for i in range(0xC4C0, 0xC500, 8)]
        danger = any(f & 1 for f in flags) or any(m[i] for i in range(0xDA80, 0xDB00, 16))
        if boss == "moth":
            danger |= bool(v("late_push_wait"))
        if boss == "bell":
            danger |= any(m[i] == FLY for i in range(0xC400, 0xC4C0, 16))
        reply = v("boss_reply") if "boss_reply" in SYM else 0
        answered |= reply >= 4
        if danger and v("boss_low"):
            low_attacks += 1
        quiet = 0 if danger else quiet + 1
        capped = reply and word("boss_hp") <= floor
        gap = 0 if any(f & 2 for f in flags) and not capped else gap + 1
        longest, immune = max(longest, quiet), max(immune, gap)

    def camera(_):
        nonlocal visible
        if v("boss_phase") == 2 and not (boss == "snuffer" and v("snuf_end") in (1, 2)):
            visible = targets(m)

    g.p.hook_register(0, SYM["sfx_world"], heard, None)
    g.p.hook_register(BANK["resume_parts"], SYM["resume_parts"], contact, None)
    g.p.hook_register(BANK["camera"], SYM["camera"], camera, None)
    for t in range(12000):
        x, y = v("px")+8, v("py")+8
        history.append(visible)
        if args.prove:
            keys = tape[t]
        elif args.average:
            keys = player.keys(t, x, y, visible, cue, v("glow"), v("face"))
        else:
            keys = attack(boss, weapon, t, x, y, history[0], v("face"), v("glow"))
        g.hold(*keys)
        cue = None
        g.p.tick(1, False)
        hurt += v("masks") < last
        last = v("masks")
        if v("boss_phase") != 2 or not last:
            break
    win = v("boss_phase") == 3 and last > 0
    seconds = round((t + 1) / 60, 2) if win else "loss"
    print(boss, weapon, level, seed, hp / 4, seconds, hurt, longest, immune, low_attacks, flush=True)
    g.p.stop(False)
    if args.prove:
        assert win and not hurt and answered and low_attacks, (boss, seed, win, hurt, answered, low_attacks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bosses", nargs="*")
    parser.add_argument("--weapon")
    parser.add_argument("--level", type=int, choices=range(1, 8))
    parser.add_argument("--night", type=int, choices=range(4), default=0)
    parser.add_argument("--hits", type=int)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--tries", type=int, default=1)
    style = parser.add_mutually_exclusive_group()
    style.add_argument("--average", action="store_true")
    style.add_argument("--prove", action="store_true")
    args = parser.parse_args()
    if args.tries < 1 or args.hits is not None and args.hits < 1:
        parser.error("tries and hits must be positive")
    if args.average and args.weapon:
        parser.error("--average always uses Pin and Spark")
    if args.weapon and any(not w.isdecimal() or int(w) > 17 for w in args.weapon.split(",")):
        parser.error("weapon numbers must be in 0..17")
    print("boss weapon level seed hp seconds hits quietF immuneF lowThreatF")
    for boss in args.bosses or regional:
        if boss not in regional:
            parser.error(f"unknown boss {boss}, choose from {', '.join(regional)}")
        default, level = regional[boss]
        if args.prove:
            default, level = (5 if boss == "drain" else 8), 7
        elif args.average:
            default = 0
        for w in (map(int, args.weapon.split(",")) if args.weapon else [default]):
            for seed in range(args.seed, args.seed + args.tries):
                trial(boss, w, args.level or level, seed, args)
