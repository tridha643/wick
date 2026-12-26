"""Reads knight_fx's compiled tables the way the engine will and compares every picture with the drawings."""
from export_fx import *
from gb import Rom, sg
r = Rom('fx', 'fx_'); rd = lambda n, i: r.rd(r.t[n][0] + i * 8, 8, r.t[n][1]); n = 0
for i, (name, _, a, x, y, w, pal, _) in enumerate(ROWS_):
    q = rd('fx_pictures', i); px = r.tiles(q[1] | q[2] << 8, q[3], q[0]); l = r.rd(q[4] | q[5] << 8, q[3] * 4, r.t['fx_pictures'][1]); got = {}
    for k in range(q[3]):
        Y, X, t, p = l[k * 4:k * 4 + 4]; assert p == pal
        for j, u in np.argwhere(px[t // 2]): got[sg(Y) + int(j), sg(X) + int(u)] = int(px[t // 2][j, u])
    assert got == {(int(j) + y, int(u) + x): int(a[j, u]) for j, u in np.argwhere(a)}, (name, i); n += 1
for i, (name, f, c, h, w, p) in enumerate(MV): assert tuple(rd('fx_moves', i)[:5]) == (f, c, h, w, p), name
k = 0
for area in AREAS:
    for o in ORDER:
        _, a, c = FLOORS[f'{o}_{area}']; q = rd('fx_floors', k); k += 1; H, W = c.shape; assert (q[6], q[7]) == (W, H); m = r.rd(q[4] | q[5] << 8, W * H * 2, q[0]); t = np.frombuffer(r.rd(q[1] | q[2] << 8, q[3] * 16, q[0]), np.uint8).reshape(-1, 8, 2); b = np.unpackbits(t, axis=2).reshape(-1, 8, 2, 8); t = b[:, :, 0] | b[:, :, 1] << 1
        for j in range(H):
            for i in range(W):
                v, f = m[(j * W + i) * 2:(j * W + i) * 2 + 2]
                if c[j, i] < 0: assert v == 255; continue
                g = t[v]; g = g[:, ::-1] if f & 32 else g; g = g[::-1] if f & 64 else g; assert f & 7 == c[j, i] and (g == a[j * 8:j * 8 + 8, i * 8:i * 8 + 8]).all(), o
        n += 1
print('pictures compared', n, '| banks', open('../build/fx.txt').read().split()[1])
