"""Reads knight_boss_art's compiled tables the way the engine will and compares every number and pixel with the drawings and rigs."""
from boss_pack import *
n = w_ = st_ = 0
for i, name in enumerate(NAMES):
    b = build(name); t, parts, poses, moves, total = rows(b); c = Compiled(b, i)
    for k, (p, q) in enumerate(zip(c.parts, t.parts)):
        assert all(p[f] == q[f] for f in ('parent', 'x', 'y', 'how', 'lag', 'mx', 'my', 'turn', 'to', 'lag2', 'slot')), (name, p, q)
        assert [p['first'], p['spare'], p['need'], p['wide']] == parts[k][10:14]
    assert [[tuple(map(int, q)) for q in r] for r in t.poses] == c.poses and c.moves == {k: [tuple(map(int, s)) for s in m] for k, m in t.moves.items()}, name
    assert all(c.moves_walls[k][j] == tuple(s[9:]) for k, m in moves.items() for j, s in enumerate(m)); st_ += sum(map(len, moves.values()))
    assert (c.order, c.look, c.fixed, c.walks, c.whole, c.tiles) == (t.order, t.look, t.fixed, t.walks, t.whole, total) and len(c.pics) == len(b.pics)
    for p, q in zip(c.pics, b.pics):
        assert p['spots'] == [tuple(map(int, s)) for s in q['spots']] and p['pal'] == q['pal'] and p['box'] == q['box'] and all((x == y).all() for x, y in zip(p['tiles'], q['tiles'])), (name, q['name']); n += 1
    for (a, sec, k), (wn, p, _) in zip(c.walls, b.walls): assert (a == p.a).all() and ((sec == 1).any() == (wn[-2:] == '_2' and name == 'snuffer')), wn; w_ += 1
    assert c.colours == [[tuple(v) for v in q] for q in b.pals + b.back_pals]
    # Where slots lie side by side without overlapping, a boss never shows another's tiles.
    use = sorted({(p['first'], p['need']) for p in c.parts} | {(p['spare'], p['need']) for p in c.parts if p['spare'] != 255}); assert all(x + k <= y for (x, k), (y, _) in zip(use, use[1:])) and use[-1][0] + use[-1][1] == total
    print(f'{name:8} parts {len(c.parts):2} pictures {len(c.pics)} poses {len(poses)} moves {len(moves)} tiles {total:3} (spares in) backgrounds {[k for _, _, k in c.walls]} on a line', {b.parts[k]['name']: p['wide'] for k, p in enumerate(c.parts)})
print('pictures compared', n, '| backgrounds', w_, '| steps', st_)
