"""Input-only replays for the five-room opening. Run from the repo root."""
import os
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ["WORK"] = str(ROOT)
sys.path.insert(0, str(ROOT / "work/engine/tools"))
from klib import G, CACHE, WEAPON

HERE = Path(__file__).resolve().parent
BUTTONS = dict(zip("rludabst", "right left up down a b start select".split()))
# Each token names all held buttons followed by its duration in video frames.
PIT = "r565 ra10 r16 rdb8 r8 rb8 r58 ra15 r19 rdb9 r75"
CLEAR = PIT + " db68 10 r40 " + "b7 7 " * 16 + "b6 7 " * 31 + "8"
LAMP = "a15 23 l8 4 la15 l5 14 ra15 r10 12 rb8"
EXIT = "r64 38 da6 24 r32 rb10 r10 rb7 r10 rb9"


@contextmanager
def boot(ram=None):
    g = G(ram=ram)
    try:
        yield g
    finally:
        g.p.stop(False)


def play(g, seq):
    for part in seq.split():
        keys = part.rstrip("0123456789")
        g.hold(*(BUTTONS[k] for k in keys))
        g.step(int(part[len(keys):]))


def report(g, label):
    print(label, g.t, "room", g.r("room"), "xy", g.r("px"), g.r("py"),
          "health", g.r("masks"), "glow", g.r("glow"), "wax", g.wax(),
          "weapons", len(g.find(WEAPON)), "cache", len(g.find(CACHE)), "lit", g.r("lit"))


def pictures(g, name, *phases):
    g.shots.clear()
    for seq in phases:
        play(g, seq)
        report(g, name)
        g.shot()
    g.sheet(str(HERE / (name + ".png")), cols=len(phases), z=1)


def battery(g):
    # Enable cartridge RAM for readout only, after the last input.
    g.p.memory[0] = 10
    return bytes(g.p.memory[0xA000:0xC000])


def replay():
    with boot() as g:
        pictures(g, "idle", "30", "320", "75", "65")
    with boot() as g:
        pictures(g, "layout", "s6 8 r6 10", "b6 12", "s6 10 a5")
        print("layout", g.r("layout"), "attack", g.r("cut"))
        pictures(g, "hint", "r272", "u7 10", "24 t6 16")
        ram = battery(g)
    with boot(ram=ram) as g:
        print("layout after reboot", g.r("layout"))
    with boot() as g:
        play(g, "r251 u6 22")
        ram = battery(g)
    with boot(ram=ram) as g:
        report(g, "lamp reboot")
        print("resting", g.r("resting"))
    with boot() as g:
        pictures(g, "delayed", "r600 s5 20", "47", "35", "s5 12")
    for delay in range(-4, 5):
        with boot() as g:
            play(g, f"r{600+delay} a5 {61-delay}")
            report(g, f"death tap {delay:+}")
    with boot() as g:
        play(g, "r600 66")
        report(g, "death control")
        play(g, "r48")
        resets = 0
        for _ in range(450):
            was = g.r("px")
            g.step()
            resets += g.r("px") < was - 20
        report(g, f"held right, {resets} resets")
        play(g, "100")
        report(g, "released")
    for delay in range(-4, 5):
        with boot() as g:
            play(g, f"r565 ra10 r{16+delay} rdb8 r{8-delay} rb8 r58")
            report(g, f"first pogo {delay:+}")
    for duration in (3, 6, 7, 9, 12, 15):
        with boot() as g:
            play(g, PIT + f" rdb{duration} db{68-duration}")
            report(g, f"heal overlap {duration}")
    with boot() as g:
        start = g.logic
        play(g, CLEAR)
        assert g.r("room") == 4 and g.r("waves") == 0
        report(g, "cleared")
        print("elapsed frames", g.t, "vblank calls since input", g.logic - start)
        pictures(g, "loot", "12", "l75 12", "r96")
    for side, seq in [("pickup", ("r14 8", "s5 10", "s5 10 u5 14", "s6 8")),
                      ("wrap", ("l12 lb19", "lb14 b65", "45 r165")),
                      ("gate", ("r110", "b8 9 b8 7 b9 25"))]:
        with boot() as g:
            play(g, CLEAR)
            pictures(g, side, *seq)
    with boot() as g:
        play(g, CLEAR)
        pictures(g, "exit", LAMP + " 157", EXIT, "r28", "r30")
        assert g.r("lit") == 1 and g.r("room") == 1
        ram = battery(g)
        play(g, "r55 l6 lr7 l70 r20")
        report(g, "reverse and overlap")
    with boot(ram=ram) as g:
        report(g, "great lamp reboot")
        play(g, "580")
        report(g, "after death")
        print("smoke", g.r("smoke_room"), g.wax("smoke_wax"))


if __name__ == "__main__":
    replay()
