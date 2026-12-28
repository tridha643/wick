"""Capture short motion studies from the ROM in a named output directory."""

from hall import G, enter, sys, Path
from PIL import Image

out = Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=True, parents=True)
frames = []


def capture(g, n=1):
    for _ in range(n):
        g.p.tick()
        g.t += 1
        frames.append(g.p.screen.image.convert("RGB"))


def clip(label, at, n):
    seq = [img.resize((480, 432), 0) for img in frames[max(at, 0) : at + n : 2]]
    seq[0].save(out / (label + ".gif"), save_all=True, append_images=seq[1:], duration=34, loop=0)
    with Image.open(out / (label + ".gif")) as decoded:
        strip = []
        for i in range(4):
            decoded.seek(i * decoded.n_frames // 4)
            strip.append(decoded.convert("RGB"))
        return strip


G.step = capture
g = G(boot=150, ram=bytes(8192))
g.crossing(2)
g.w("run_area_time", 0)
g.walk(1, g.r("run_leave"), 20)
g.w("inv", 120)
cuts = {"warning": (len(frames), 90)}
g.step(90)
assert not g.r("sh_watch") and g.r("run_sold") & 32
g.p.stop(False)
g, _ = enter(2)
cuts["arrival"] = (len(frames) - 24, 112)
g.hold("right")
g.step(43)
g.hold()
for t in range(3500):
    state = g.r("boss_state")
    phase = g.r("boss_phase")
    if phase == 0:
        break
    if phase == 3:
        cuts.setdefault("death", (len(frames) - 8, 242))
    if state in (1, 2, 3, 4, 5, 7) and phase == 2:
        name = {
            1: "slam",
            2: "charge",
            3: "double" if g.r("sh_bare") else "reach",
            4: "throw",
            5: "break",
            7: "fists",
        }[state]
        cuts.setdefault(name, (len(frames) - 12, {"double": 159, "break": 155}.get(name, 105)))
    d = g.r("rig_x_2") - g.r("px") - 8
    keys = []
    if t > 360 and ("break" not in cuts or "double" in cuts and len(frames) > cuts["double"][0] + 144):
        if t % 17 == 0:
            keys.append("b")
    if abs(d) > 22 or keys:
        keys.append("left" if d < 0 else "right")
    # Keep the demonstration alive through both halves. The beginner proof has no refills.
    if t % 60 == 0 and g.r("masks") < 3:
        g.w("masks", 6)
    g.hold(*keys)
    g.step()
g.step(22)
assert "death" in cuts and "double" in cuts and "throw" in cuts
print(t, cuts)
g.shots = []
for name, (start, n) in cuts.items():
    g.shots.extend(clip(name, start, n))
g.sheet(str(out / "fight.png"), 4, 2)
g.p.stop(False)
