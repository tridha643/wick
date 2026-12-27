"""Record four bow scenes, or just one. WORK=$PWD PYTHONPATH=work/engine/tools.
Run film.py out.gif [1|3|5|0]. Zero is the yard husk. Set ROM to compare builds.
"""
import sys
from PIL import Image
from bow import BRUTE, CRAWLER, YARD, armed

OFFSETS = {1: (45,), 3: (-46, 23, 55), 5: (-58, -28, 12, 34, 60)}


def run(n):
    g = armed(x=104) if n else armed(YARD, 100, 144)
    g.w("inv", 195)
    g.w("bow_count", 4)
    for i, dx in enumerate(OFFSETS.get(n, ())):
        g.put(i, CRAWLER if i % 2 else BRUTE, 104 + dx, 160, 210, int(dx > 0), rest=220)
        g.a(i, "open", 5)
    g.step(2)
    g.hold("up")
    g.step(3)
    frames = []
    for t in range(93):
        if not n:
            g.w("boss_x", 146)
            g.w("boss_y", 176)
            g.w("boss_dir", 1)
            g.w("boss_hp", 210)
        if t == 0:
            g.hold("up", "b")
        if t == 4:
            g.hold()
        g.w("inv", 150)
        g.step()
        frames.append(g.p.screen.image.convert("RGB"))
    g.p.stop(False)
    return frames


def grid():
    frames = []
    for scenes in zip(*(run(n) for n in (1, 3, 5, 0))):
        frame = Image.new("RGB", (320, 288))
        for i, scene in enumerate(scenes):
            frame.paste(scene, (160 * (i % 2), 144 * (i // 2)))
        frames.append(frame)
    return frames


if __name__ == "__main__":
    frames = run(int(sys.argv[2])) if len(sys.argv) > 2 else grid()
    frames[0].save(sys.argv[1], save_all=True, append_images=frames[1:],
                   duration=[20, 20, 10] * (len(frames) // 3), loop=0, optimize=True)
