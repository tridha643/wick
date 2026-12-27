"""Rain timing and sprite limits. WORK=$PWD PYTHONPATH=work/engine/tools:work/final:tools:work/rooms."""
from bow import BANK, BRUTE, CRAWLER, SYM, armed, wall_is_whole
from speed import scan


def measure(n, fast=False, hold=False, low=False, flash=False):
    g = armed(x=104)
    positions = [(46, 160), (78, 160), (116, 160), (140, 160), (167, 160),
                 (52, 120), (80, 96), (150, 115)]
    for i, (x, y) in enumerate(positions[:n]):
        g.put(i, CRAWLER if i % 2 else BRUTE, x, y, 240, 1, rest=220)
    if low:
        for x in range(1, 15):
            g.w("cells", 128, 7 * 16 + x)
    g.w("inv", 195)
    g.w("bow_count", 0 if flash else 4)
    g.hold("up")
    g.step(3)

    lines, transfers, hits = [], [], []
    memory = g.p.memory
    blocks = 0

    def read(key):
        return memory[SYM[key]]

    def start(_):
        # Add the cost of DMA to PyBoy’s scanline reading. Each 16 bytes
        # takes 32 dots. The first rain transfer includes eleven tiles.
        nonlocal blocks
        blocks = 0
        if read("sky_due"):
            blocks = sum(memory[SYM["sends"] + j * 5 + 4] + 1 for j in range(read("send_n")))
            blocks += sum(memory[SYM["pictures"] + j * 6 + 2] for j in range(5))
            blocks += read("bgq_n") + 2 * bool(read("split"))
            blocks += 2 * read("pw_wide") * bool(read("pw_dirty"))
            if read("sky_age") == 19:
                blocks += 11

    def end(_):
        if blocks and not read("sky_due"):
            transfers.append(memory[0xFF44] + 1 + blocks * 32 / 456)
        g.flush()

    g.p.hook_register(0, SYM["wait_frame"], lambda _: lines.append((memory[0xFF44] - 144) % 154), None)
    g.p.hook_register(0, SYM["vblank"], start, None)
    g.p.hook_deregister(0, SYM["after_vblank"])
    g.p.hook_register(0, SYM["after_vblank"], end, None)
    g.p.hook_register(BANK["sky_landed"], SYM["sky_landed"],
                      lambda _: hits.append((frame, read("m_i"))), None)

    hidden, missing = 0, {}
    rain, durations = [], []
    frames = 400 if hold else 125
    last_age = 0
    for frame in range(frames):
        if hold and frame < frames - 85:
            g.w("ground", 0)
            g.w("py", 147)
            g.w("vy", 0)
            if fast:
                g.w("power_fast", 1)
                g.w("power_ember", 16)
            g.hold("up", "b")
        elif not hold and frame < (10 if flash else 4):
            g.hold("up", "b")
        else:
            g.hold()
        g.w("inv", 129)
        g.step()
        age = g.r("sky_age")
        if age and not last_age:
            rain.append(frame)
        if last_age and not age:
            durations.append(frame - rain[-1])
        last_age = age
        missing = {s: missing.get(s, 0) + 1 for s in scan(memory)[1]}
        hidden = max([hidden, *missing.values()])

    print(n, "fast", fast, "hold", hold, "low", low, "flash", flash,
          "peak", max(lines), "VBlank", round(max(transfers), 3), "hidden", hidden,
          "drops", frames - len(lines), "rain", rain, "durations", durations, "hits", hits[:n])
    assert len(lines) == frames and max(lines) <= 153 and max(transfers) < 154 and hidden <= 2
    assert rain and len(rain) == len(durations) and all(b - a >= 60 for a, b in zip(rain, rain[1:]))
    if not hold:
        assert sorted(i for _, i in hits) == list(range(0, 16 * n, 16))
    wall_is_whole(g, "after rain")
    g.p.stop(False)


if __name__ == "__main__":
    measure(5)
    measure(1, low=True)
    measure(3, flash=True)
    measure(6, hold=True)
    measure(6, fast=True, hold=True)
    measure(8)
