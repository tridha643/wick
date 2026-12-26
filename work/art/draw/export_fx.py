"""Writes ../knight_fx.blood from fx.py and fx_floor.py."""
import export_hero as E
from export_hero_art import art, nl
from fx import *
from fx_floor import FLOORS, AREAS, KINDS, ORDER
WHERE = ['middle', 'feet', 'floor', 'head']; ROWS_ = []; MV = []
# What stands on each line behind `through`: the hero in that pose and a creature two sprites wide. The arc is cut into sprites round them.
BUSY = np.zeros(160, int)
for y, n in ((-40, 1), (-37, 2), (-32, 3), (-30, 5), (-23, 6), (-22, 7), (-21, 6), (-19, 7), (-16, 8), (-14, 6), (-13, 7), (-8, 6), (-6, 5), (-3, 4), (0, 2), (3, 1), (9, 0)): BUSY[80 + y:] = n
def cover(a, x, y, busy=0): ws = E.ways(a, x, y); return min(ws, key=lambda q: (int((E.line_of(q) + busy).max()), int(E.line_of(q).max()), len(q)))
for n, (hold, pal, pics, where) in NAMES.items():
    MV.append((n, len(ROWS_), len(pics), hold, WHERE.index(where), pal))
    for i, (a, x, y) in enumerate(pics): w = cover(a, x, y, BUSY if n == 'through' else 0); ROWS_.append((n, i, a, x, y, w, pal, int(E.line_of(w).max())))
for r in ROWS_:
    if r[0] == 'through': assert (E.line_of(r[5]) + BUSY).max() <= 10, r[:2]
stat = {n: (max(r[7] for r in ROWS_ if r[0] == n), max(len(r[5]) for r in ROWS_ if r[0] == n)) for n in NAMES}
if __name__ == '__main__':
    gnd = max(len({min(t.tobytes(), t[::-1].tobytes(), t[:, ::-1].tobytes(), t[::-1, ::-1].tobytes()) for j, i in np.argwhere(c >= 0) for t in [a[j * 8:j * 8 + 8, i * 8:i * 8 + 8]]}) for _, a, c in FLOORS.values())
    cnt = [f'{n} {l}/{t}' for n, (l, t) in stat.items()]; cnt = nl.join('///   ' + ', '.join(cnt[i:i + 7]) for i in range(0, len(cnt), 7))
    out = [open('fx_head.blood.txt').read().replace('///{COUNTS}', cnt).replace('{GROUND}', str(gnd)).replace('{BOSS}', str(list(NAMES).index('through_big')))]; seen = {}; PALN = {1: 'HEAD', 2: 'FIRE', 3: 'STEEL'}
    def const(name, a):
        k = (a.shape, a.tobytes())
        if k not in seen: seen[k] = name; out.append(art(name, a))
        return seen[k]
    parts_ = [f'        part({PALN[p]}, {const(f"{n.upper()}_{i + 1}", a)}, {x}, {y}, [{", ".join(f"({u}, {v})" for u, v in w)}]),' for n, i, a, x, y, w, p, _ in ROWS_]
    fl = []
    for area in AREAS:
        for n in ORDER: _, a, c = FLOORS[f'{n}_{area}']; fl.append(f'        ground({int(c.max())}, {const(f"{n.upper()}_{area.upper()}", np.where((c < 0).repeat(8, 0).repeat(8, 1), 0, a).astype(np.uint8))}, "{"".join(".x"[int(v >= 0)] for v in c.flat)}"),')
    out.append('const NAMES: str = "' + ' '.join(NAMES) + '"\nconst FLOORS: str = "' + ' '.join(ORDER) + '"\n')
    out.append('/// Every sprite picture, move after move.\nfn pictures() -> Vec<Part> {\n    [\n' + nl.join(parts_) + '\n    ]\n}\n')
    out.append('/// First picture, how many, frames to hold each, where it stands, palette.\nfn moves() -> Vec<(u8, u8, u8, u8, u8)> {\n    [\n' + nl.join(f'        ({f}, {c}, {h}, {w}, {p}),   // {n}: at most {stat[n][0]} a line, {stat[n][1]} sprites' for n, f, c, h, w, p in MV) + '\n    ]\n}\n')
    out.append('/// Fifteen for each area, in the order of FLOORS.\nfn grounds() -> Vec<Ground> {\n    [\n' + nl.join(fl) + '\n    ]\n}\n')
    out.append(open('fx_tail.blood.txt').read()); open('../knight_fx.blood', 'w').write('\n'.join(out))
    print(len(ROWS_), 'pictures', sum(len(r[5]) for r in ROWS_), 'sprites |', stat)
