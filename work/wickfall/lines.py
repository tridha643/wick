"""python lines.py   plays the tapes and counts sprites: ten fit on a line of the screen, forty in all. The console leaves out the last ones."""
from collections import Counter
from tapes import *


def crowd(path):
    keys, pokes = load(path)
    g = Game(NEW)
    seen, full, worst = 0, Counter(), (0, 0)
    for i, k in enumerate(keys):
        g.step(k, pokes.get(i, ()))
        if i % 2: continue
        oam = g.m[0xFE00:0xFEA0]
        rows = [y for y in oam[::4] if 0 < y < 152]
        most = 0
        if len(rows) > 10:
            at = Counter(r for y in rows for r in range(y, y + 16) if r < 152)
            most = max(at.values())
        seen += 1
        full[most > 10] += 1
        full['40'] += len(rows) == 40
        worst = max(worst, (most, i))
    g.p.stop(save=False)
    return path.name, seen, full[True], full['40'], worst


if __name__ == '__main__':
    with Pool(2) as pool:
        for name, seen, over, all_, worst in pool.imap_unordered(crowd, sorted(TAPES.glob('*.tape'))):
            print(f'{name}: {seen} pictures, {over} with more than ten on a line ({100 * over / seen:.2f}%), {all_} with all forty used, worst {worst[0]} at frame {worst[1]}', flush=True)
