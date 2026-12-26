"""Writes ../knight_boss_art.blood from the boss drawings and rigs. After that the Blood text is the source; edit it by hand."""
from boss_pack import *
from export_hero_art import art, nl
out = [open('boss_head.blood.txt').read()]; seen = {}
def const(name, a):
    k = (a.shape, a.tobytes())
    if k not in seen: seen[k] = name.upper(); out.append(art(name.upper(), a))
    return seen[k]
nums = lambda v: '[' + ', '.join(map(str, v)) + ']'
G = {k: [] for k in ('parts', 'poses', 'moves', 'pictures', 'walls', 'heads', 'orders', 'colours', 'names')}
def arm(key, i, lines, ind=12): G[key].append(f'        {i} => [' + ''.join('\n' + ' ' * ind + l for l in lines) + '\n        ],')
for i, n in enumerate(NAMES):
    b = build(n); t, parts, poses, moves, total = rows(b); out.append(f'// ---- {TITLES[i]} ----\n')
    arm('parts', i, [nums(p) + f',   // {q["name"]}' for p, q in zip(parts, b.parts)]); arm('poses', i, [nums(p) + f',   // {q["name"]}' for p, q in zip(poses, b.poses)])
    arm('moves', i, [f'[   // {k}\n' + ''.join('                ' + nums(s) + f',   // {b.poses[s[0]]["name"]}{", cue " + b.cues[s[8]] if s[8] else ""}\n' for s in m) + '            ],' for k, m in moves.items()])
    arm('pictures', i, [f'pic({p["pal"]}, {const(n + "_" + p["name"], p["a"])}, {p["x"]}, {p["y"]}, [{", ".join(f"({x}, {y})" for x, y in p["spots"])}]),' for p in b.pics])
    arm('walls', i, [f'wall({const(n + "_wall_" + k, p.a)}, {6 if second(b, k)(9) else 99}),   // {k}' for k, p, _ in b.walls]); arm('orders', i, [nums(t.order) + ',']) if 0 else G['orders'].append(f'        {i} => {nums(t.order)},')
    G['heads'].append(f'        {i} => {nums([t.fixed, t.look, t.walks, sum(1 << k for k in t.whole), total, len(b.back_pals)])},')
    arm('colours', i, ['0, ' + ', '.join(f'rgb({r}, {g}, {c})' for r, g, c in p) + ',' for p in b.pals + b.back_pals])
    G['names'].append(f'        {i} => [{", ".join(chr(34) + " ".join(v) + chr(34) for v in (b.moves, b.cues[1:], [p["name"] for p in b.pics], [p["name"] for p in b.parts], [w[0] for w in b.walls]))}],')
fn = lambda doc, name, ty, key: f'/// {doc}\nfn {name}(boss: u64) -> {ty} {{\n    match boss {{\n{nl.join(G[key])}\n        _ => [],\n    }}\n}}\n'
out.append('// ---- the rigs ----\n'); out += [fn('parent, x, y, how, lag, most x, most y, turn, to, back, first tile, spare tile, tiles, sprites on a line, slot, 0.', 'parts', 'Vec<Vec<i64>>', 'parts'), fn('For each part: x, y, picture, flip.', 'poses', 'Vec<Vec<i64>>', 'poses'),
    fn('Steps: pose, frames, speed x, speed y, pull, flags, parts that hurt, parts that are open, cue, background, background below half.', 'moves', 'Vec<Vec<Vec<i64>>>', 'moves'), fn('Every picture, the below-half ones `look` rows after the others.', 'pictures', 'Vec<Pic>', 'pictures'),
    fn('Bodies too big for sprites.', 'walls', 'Vec<Wall>', 'walls'), fn('Front to back.', 'order', 'Vec<i64>', 'orders'), fn('Parts that keep their place in front, look, walks, whole parts, tiles in all, background palettes.', 'facts', 'Vec<i64>', 'heads'),
    fn('Main, danger, second, then what the background wears.', 'colours', 'Vec<u16>', 'colours'), fn('Moves, cues, pictures, parts and backgrounds by name.', 'names', 'Vec<str>', 'names')]
out.append(open('boss_tail.blood.txt').read())
if __name__ == '__main__': open('../knight_boss_art.blood', 'w').write('\n'.join(out)); print(len(seen), 'pictures', len('\n'.join(out)) // 1024, 'KB of text')
