"""Read doorway clocks on the released ROM, using the physical winning inputs."""

import gzip, io, sys, os
from pathlib import Path
from pyboy import PyBoy

root = Path(__file__).resolve().parents[2]
rom = os.environ["ROM"]
sym = {n: int(a[3:], 16) for a, n in map(str.split, open(rom + ".sym"))}
buttons = dict(zip("rludabst", "right left up down a b start select".split()))
for name in sys.argv[1:]:
    p = PyBoy(rom + ".gbc", window="null", cgb=True, sound_emulated=True, ram_file=io.BytesIO(bytes(8192)))
    p.set_emulation_speed(0)
    last = set()
    prev = None
    for token in gzip.open(root / f"work/final/replays/{name}.keys.gz", "rt").read().split():
        keys = token.rstrip("0123456789")
        for k in last - set(keys):
            p.button_release(buttons[k])
        for k in set(keys) - last:
            p.button_press(buttons[k])
        p.tick(int(token[len(keys) :]), False, True)
        last = set(keys)
        m = p.memory
        here = tuple(m[sym[k]] for k in ("run_area", "run_node"))
        if here != prev:
            if 2 <= here[0] <= 4:
                print(name, *here, m[sym["run_area_time"]] + 256 * m[sym["run_area_time"] + 1], flush=True)
            prev = here
    print(name, "wins", m[sym["run_wins"]])
    p.stop(False)
