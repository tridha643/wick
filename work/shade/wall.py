"""Check every rendered tile and attribute of the moving wall at both ledges."""

from hall import enter, SYM, BANK, Path, sys, output
from klib import ROOT

area = int(sys.argv[1]) if len(sys.argv) > 1 else 2
g, _ = enter(area)
m = g.p.memory
rom = Path(ROOT + ".gbc").read_bytes()


def data(label, n):
    at = SYM[label] + (BANK[label] - 1) * 16384
    return rom[at : at + n]


def read():
    return bytes(
        v for page in (0, 1) for y in range(10, 20) for v in m[page, 0x9802 + 32 * y : 0x981C + 32 * y]
    )


original = read()
g.hold("right")
g.step(43)
g.hold()
g.step(10)
g.shots = []
request = [g.r("sh_shown"), g.r("rig_x_2")]


def hold(_):
    m[SYM["sh_pose"]], m[SYM["sh_x"]] = request
    m[SYM["sh_age"]] = 0
    m[SYM["sh_turning"]] = 0


g.p.hook_register(BANK["sh_wall"], SYM["sh_wall"], hold, None)


def expected(pose, x, half):
    out = bytearray(original)
    src = data(f"bg_map_5_{pose}_{half}", 300)
    for page in range(2):
        for row in range(10):
            for i in range(15):
                col = x // 8 - 7 + i
                if col in (6, 7, 8, 9, 20, 21, 22, 23) and (row in (4, 5) and src[row * 15 + i] == 128):
                    continue
                out[(page * 10 + row) * 26 + col - 2] = src[(page * 10 + row) * 15 + i]
    return bytes(out)


def snap():
    return expected(g.r("sh_shown"), g.r("rig_x_2"), g.r("sh_half"))


frames = 0


def one(pose, x):
    global frames
    request[:] = pose, x
    before = read()
    for t in range(15):
        g.step()
        frames += 1
        current = read()
        if current != before:
            target = snap()
            assert current == target, (
                pose,
                x,
                [(j, a, b) for j, (a, b) in enumerate(zip(current, target)) if a != b][:12],
            )
            before = current
        if g.r("sh_shown") == pose and not g.r("send_rows"):
            assert current == snap(), (pose, x)
            return
    raise AssertionError((pose, x))


for face in [0, 37]:
    for start, end in [(148, 76), (76, 164), (164, 148)]:
        d = 8 if end > start else -8
        for x in range(start, end, d):
            for pose in [3, 4, 5, 6, 12, 13]:
                one(pose + face, x)
    for x in (76, 164):
        for pose in range(37):
            if pose == 0:
                for xx in range(g.r("rig_x_2"), x, 8 if x > g.r("rig_x_2") else -8):
                    one(12 + face + (xx // 8) % 2, xx)
            one(pose + face, x)
            if pose in (0, 12, 17, 9, 27):
                g.w("px", 37 if x == 76 else 190)
                g.w("py", 144)
                g.step(18)
                g.shot()
                g.w("px", 56 if x == 76 else 168)
                g.w("py", 86)
                g.w("vy", 0)
                g.step(16)
                assert g.r("ground") and g.r("py") == 96 and g.r("masks") == 6, g.info()
    for x in range(164, 148, -8):
        one(12 + face, x)
        one(13 + face, x)
print("all poses, both ledges and both facings:", frames, "LCD frames")
g.sheet(str(output / f"ledges{area}.png"), 5, 4)
g.shots = [g.shots[i] for i in (0, 12, 18, 6)]
g.sheet(str(output / f"whole{area}.png"), 2, 4)
g.p.stop(False)
