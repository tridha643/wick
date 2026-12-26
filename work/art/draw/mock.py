"""Draws the contact sheets from the bytes the compiled Blood code wrote to ../build."""
import importlib
from kit import *

AREAS = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']
pairs, kits, shapes = [], [], []
for n, key in enumerate(AREAS):
    a = importlib.import_module(key).area()
    raw = np.frombuffer(open(f'../build/area{n}.tiles', 'rb').read(), np.uint8).reshape(-1, 8, 2)
    bits = np.unpackbits(raw, axis=1 + 1).reshape(-1, 8, 2, 8)
    tiles = bits[:, :, 0] | bits[:, :, 1] << 1
    pal = np.frombuffer(open(f'../build/area{n}.pal', 'rb').read(), '<u2').reshape(2, 8, 4)
    for side, p in zip(('dark', 'lit'), pal): a[side] = [[(int(c) & 31, int(c) >> 5 & 31, int(c) >> 10) for c in q] for q in p]
    ids = set()
    for l in open(f'../build/area{n}.txt'):
        name, w, *cells = l.split()
        cells = [tuple(map(int, c.split(':'))) for c in cells]
        w = int(w); h = len(cells) // w
        drawn = a['pics'][name]
        p = Pic(w * 8, h * 8, drawn.pal)
        for i, (t, at) in enumerate(cells):
            px = tiles[t]
            if at & 32: px = px[:, ::-1]
            if at & 64: px = px[::-1]
            y, x = i // w * 8, i % w * 8
            p.a[y:y + 8, x:x + 8] = px
            assert t == 0 or at & 7 == drawn.pal
            ids.add(t)
        assert (p.a == drawn.a).all(), (key, name)
        a['pics'][name] = p
    print(f"{a['name']}: {len(ids)} tiles, {len({t for t in ids if t < 116})} passable, {len({t for t in ids if t > 127})} solid")
    r = a['rooms']
    for g, pr, c in r[:2]: pairs += [room(a, g, pr, 0, c), room(a, g, pr, 1, c)]
    kits += [room(a, *r[2][:2], 0, r[2][2]), room(a, *r[2][:2], 1, r[2][2])]
    shapes += [room(a, g, pr, 0, None, sil=True) for g, pr, c in r[:2]]
parts = open('../build/rock_parts', 'rb').read()
for e in range(16):
    for q in range(4):
        p, i = a['pics']['rock'], parts[e * 4 + q]
        assert (rock_quarter(p, e, q) == p.a[i // 8 * 8:i // 8 * 8 + 8, i % 8 * 8:i % 8 * 8 + 8]).all()
sheet(pairs, 4).save('../contact.png')
sheet(kits, 4).save('../kit.png')
sheet(shapes, 4, 2).save('../silhouettes.png')
