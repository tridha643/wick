"""WORK=$PWD PYTHONPATH=work/engine/tools:tools ~/.wick-py/bin/python work/health/enemies.py
Set ROM to the other build's wick-knight path without extension. Optional area numbers.
Single targets stay in reach, shields lowered, with unlimited glow and split buttons.
Rooms use only movement and attack inputs after entry, with invulnerability for timing.
"""
import csv
import io
import sys

from klib import BANK, BLADES, G, K, SMOKE, SYM
from proofs import ARENA
from solve_rooms import AREAS, KINDS, load

# Ordinary and tough forms where they appear, plus both wisps and the opening.
kinds = [
    "crawler fly brute needle_fly",
    "crawler hopper charger tough_hopper tough_charger",
    "fly diver shield_bearer needle_fly ringer",
    "spitter hopper lunger shield_bearer tough_shield_bearer",
    "wisp lit_wisp dropper spitter hopper tough_dropper",
    "acolyte gunner shield_bearer tough_acolyte",
]
weapons = {0: "Pin", 6: "Hammer", 14: "Gatling", 11: "Long needle", 5: "Whip", 2: "Match"}
pairs = [(), (1, 10), (20, 26), (37, 42), (53, 60), (75, 79)]
rooms = load()
out = csv.writer(sys.stdout, lineterminator="\n")


def equip(area, weapon):
    g = G(boot=0, ram=bytes(8192))
    m = g.p.memory
    table = SYM["run_hardships"] + 16 * area
    hits, _, level, _ = g.p.memory[BANK["run_hardships"], table:table+4]
    assert level == (1, 1, 3, 3, 5, 6)[area]
    hand = "blade" if weapon in BLADES else "ember"

    def take(_):
        m[SYM[hand]] = weapon
        m[SYM["run_"+hand+"_level"]] = level

    g.p.hook_register(BANK["equip"], SYM["equip"], take, None)
    g.p.tick(90, False)
    g.p.button("start")
    g.p.tick(60, False)
    g.goto(ARENA, 72, 80)
    g.p.hook_deregister(BANK["equip"], SYM["equip"])
    g.w("run_hits", hits)
    g.w("run_novice", 0)
    g.w("layout", 1)
    assert (g.r(hand), g.r("run_"+hand+"_level")) == (weapon, level)
    g.clear()
    g.step(3)
    return g, level


def duel(g, name, weapon):
    kind = K[name]
    base = g.p.memory[BANK["creature_table"], SYM["creature_table"] + 32*kind]
    hp = min(255, base * g.r("run_hits"))
    x = 96 if weapon in BLADES else 110
    g.put(0, kind, x, 80, hp, 1)
    g.step(2)
    blows = []

    def hit(_):
        if g.p.memory[SYM["blow"]] <= 3:
            blows.append(t)

    g.p.hook_register(BANK["wound"], SYM["wound"], hit, None)
    for t in range(900):
        g.w("inv", 100)
        g.w("quiet", 0)
        g.w("glow", 9)
        g.w("px", 72)
        g.w("push", 0)
        for field, value in (("x", x), ("y", 80), ("dir", 1), ("knock", 0), ("rest", 200)):
            g.a(0, field, value)
        # Measure grounded droppers and acolytes between rolls. Thread cuts and counters belong in the room test.
        if "dropper" in name and t == 0:
            g.a(0, "state", 0)
            g.q.append((0xDD01, 0))
        if "acolyte" in name:
            g.q.append((0xDD00, 100))
        if "shield" in name:
            g.a(0, "open", 60)
        if weapon in BLADES:
            g.hold("a") if t % 2 == 0 else g.hold()
        else:
            g.hold("b")
        g.p.tick(1, False)
        if g.a(0, "kind") != kind or not g.a(0, "hits") or g.a(0, "state") in (5, 6):
            break
    else:
        raise AssertionError((name, weapon, g.info(), g.a(0, "hits"), blows))
    g.p.hook_deregister(BANK["wound"], SYM["wound"])
    assert blows, (name, weapon)
    return hp, len(blows), t+1


def clear(g, number):
    room = rooms[number]
    g.w("run_node", 1 if number == 1 else 4)
    g.w("inv", 150)
    scale = g.r("run_hits")
    g.goto(number, kind=room.kind, area=room.area, side=room.enter, exits=(255,)*4)
    assert g.r("run_hits") == scale and g.r("layout") == 1
    won = []
    g.p.hook_register(BANK["fight_won"], SYM["fight_won"], won.append, True)
    for t in range(3600):
        g.w("inv", 150)
        x, y = g.r("px"), g.r("py")
        targets = [(g.a(i, "x")-x, g.a(i, "y")-y) for i in range(12)
                   if 0 < g.a(i, "kind") < SMOKE and g.a(i, "hits") and g.a(i, "state") not in (5, 6)]
        dx, dy = min(targets, key=lambda d: abs(d[0])+abs(d[1]), default=(112-x, 0))
        keys = []
        if abs(dx) > 15 or abs(dx) > 3 and (dx < 0) != g.r("face"):
            keys.append("left" if dx < 0 else "right")
        if dy < -14 and abs(dx) < 30 and t % 24 < 19:
            keys.append("up")
        if targets and (dy < -24 or t % 120 < 24) and t % 24 < 17:
            keys.append("b")
        if targets and t % 4 == 0:
            keys.append("a")
        if dy >= 24 and g.r("ground") and g.r("on_ledge"):
            keys = ["down", "b"] if t % 2 == 0 else []
        g.hold(*keys)
        g.p.tick(1, False)
        if won:
            return t+1
    raise AssertionError((number, g.info(), targets, g.r("waves")))


if __name__ == "__main__":
    out.writerow(["area", "level", "weapon", "kind", "hp", "blows", "frames", "seconds"])
    for area in map(int, sys.argv[1:] or range(6)):
        for weapon, label in weapons.items():
            g, level = equip(area, weapon)
            saved, snap = io.BytesIO(), g.snap
            g.p.save_state(saved)
            for name in kinds[area].split() + (["smoke"] if area else []):
                saved.seek(0)
                g.p.load_state(saved)
                g.snap, g.held = snap, set()
                hp, blows, frames = duel(g, name, weapon)
                out.writerow([AREAS[area] if area else "OPENING", level, label, name, hp, blows, frames, round(frames/60, 2)])
            g.p.stop(False)
        for number in pairs[area]:
            g, level = equip(area, 0)
            frames = clear(g, number)
            out.writerow([AREAS[area], level, KINDS[rooms[number].kind], rooms[number].name, "", "", frames, round(frames/60, 2)])
            g.p.stop(False)
