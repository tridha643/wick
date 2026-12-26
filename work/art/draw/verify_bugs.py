"""Reads knight_creatures' compiled tables the way the engine will and compares every picture, timing and colour with the drawings."""
from bug_moves import *
import export_bugs as E
rom = open('../build/bugs.rom', 'rb').read(); T = {l.split()[0]: tuple(map(int, l.split()[1:])) for l in open('../build/bugs.txt') if l.startswith('creature')}
tb = T['creature_frames'][1]; rd = lambda at, n, bank=tb: rom[bank * 0x4000 + at - 0x4000:][:n]; sg = lambda b: b - 256 if b > 127 else b
def pic(bank, at, wide, rows):
    assert at % 16 == 0; t = rd(at, wide * rows * 32, bank); a = np.zeros((rows * 16, wide * 8), np.uint8)
    for r in range(rows):
        for c in range(wide):
            for y in range(16):
                lo, hi = t[(r * wide + c) * 32 + y * 2], t[(r * wide + c) * 32 + y * 2 + 1]
                for x in range(8): a[r * 16 + y, c * 8 + x] = (lo >> 7 - x & 1) | (hi >> 7 - x & 1) << 1
    return a
n = 0
for i, k in enumerate(KINDS):
    for j, p in enumerate(ALL):
        b, lo, hi, rows, dx, ahead, behind, up = rd(T['creature_frames'][0] + (i * 13 + j) * 8, 8); a, d = E.pics[k, p]
        assert (pic(b, lo | hi << 8, 2, rows) == a).all() and sg(dx) == d, (k, p)
        ys, xs = np.nonzero(a > 1); assert (ahead, behind, up) == (max(0, xs.max() - 7 + d), max(0, 8 - xs.min() - d), a.shape[0] - ys.min()), (k, p); n += 1
    for j, s in enumerate(STATES):
        lo, hi = rd(T['creature_moves'][0] + (i * 8 + j) * 2, 2); c = rd(lo | hi << 8, 1)[0]; st = rd((lo | hi << 8) + 1, (c & 127) * 2); loop, q = moves(k)[s]
        assert bool(c & 128) == bool(loop) and [(ALL[st[z * 2]], st[z * 2 + 1]) for z in range(c & 127)] == [(m, h) for m, h in q], (k, s)
for i, a in enumerate(a for v in SHOTS.values() for a in v):
    b, lo, hi, w = rd(T['creature_shots'][0] + i * 4, 4); assert (pic(b, lo | hi << 8, w, 1) == a).all(); n += 1
for area in range(6):
    c = open(f'../build/bugs{area}.pal', 'rb').read(); c = [c[z] | c[z + 1] << 8 for z in range(0, 32, 2)]
    assert [(v & 31, v >> 5 & 31, v >> 10) for z, v in enumerate(c) if z % 4] == sum(map(list, palettes(area)), [])
print('pictures compared', n, '| lists', len(KINDS) * 8, '| tall pictures', sum(a.shape[0] == 32 for a, _ in E.pics.values()))
