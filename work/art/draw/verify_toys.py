"""Rebuilds every toy from the compiled bytes and compares it with its drawing."""
from toys import *
rom = open('../build/toys.rom', 'rb').read(); T = {l.split()[0]: tuple(map(int, l.split()[1:])) for l in open('../build/toys.txt')}; bk = T['toy_moves'][1]; rd = lambda a, n, k=bk: rom[k * 0x4000 + a - 0x4000:][:n]; most = 0
for i, (name, (a, pal, front)) in enumerate(PICS.items()):
    q = rd(T['toy_pictures'][0] + i * 8, 8); r = np.unpackbits(np.frombuffer(rd(q[1] | q[2] << 8, q[3] * 16, q[0]), np.uint8).reshape(-1, 8, 2), axis=2).reshape(-1, 8, 2, 8); px = r[:, :, 0] | r[:, :, 1] << 1; mp = rd(q[4] | q[5] << 8, q[6] * q[7] * 2, q[0]); o = np.zeros_like(a); most = max(most, q[3])
    for y in range(q[7]):
        for x in range(q[6]):
            n, f = mp[(y * q[6] + x) * 2:][:2]
            if n == 255: continue
            assert f & 7 == pal and f >> 7 == front; v = px[n]; v = v[:, ::-1] if f & 32 else v; o[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = v[::-1] if f & 64 else v
    assert (o == a).all(), name
for i, (k, (v, l)) in enumerate(TOYS.items()):
    a = rd(T['toy_moves'][0] + i * 2, 2); a = a[0] | a[1] << 8; c = rd(a, 1)[0]; q = rd(a + 1, (c & 127) * 3); assert c >> 7 == l and [tuple(q[j * 3:j * 3 + 3]) for j in range(c & 127)] == [(names.index(p), h, f) for p, h, f in v], k
word = lambda s: b''.join((c[0] | c[1] << 5 | c[2] << 10).to_bytes(2, 'little') for q in s for c in q)
assert rd(T['toy_colours'][0], 48) == word(COLOURS) and rd(T['toy_warmth'][0], 320) == b''.join(word(s) for s in WARMTH) and T['toy_colours'][1] == T['toy_warmth'][1] == bk
print('toy pictures compared', len(PICS), 'moves', len(TOYS), 'most tiles', most, 'banks', T['banks'][0])
