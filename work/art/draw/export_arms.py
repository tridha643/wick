"""Writes ../knight_weapons.blood from the weapon drawings. After that the Blood text is the source; edit it by hand."""
from arm_pack import *
from export_hero_art import art, nl
IDB = ['PIN', 'NEEDLES', 'MATCH', 'SCISSORS', 'HOOK', 'WHIP', 'HAMMER', 'CAP']; IDG = ['SPARK', 'SCATTER', 'GOB', 'NEEDLE', 'MINES', 'HALO', 'JET', 'MOTHS']
FLOOR = {'gob_splash': 0, 'mine': 0, 'mine_boom': 8}
fx = []                                                                   # (name, step, picture, x, y, sprites)
for name, v in {**SHOTS, **EFFECTS}.items():
    for i, p in enumerate(v):
        h, w = p.a.shape; a, cx, cy = E.crop(p.a)
        ox, oy = (0, -h // 2) if name == 'scatter' else (-w // 2, -h) if name == 'scatter_up' else (-w // 2, -h + FLOOR[name]) if name in FLOOR else (-w // 2, -h // 2)
        x, y = ox + cx, oy + cy; ws = E.ways(a, x, y); fx.append((name, i, a, x, y, min(ws, key=lambda q: (len(q), int(E.line_of(q).max())))))
def box(n, m):
    q = [arcs[n, m, i] for i in (0, 1)]; l = min(x for _, x, _, _ in q); t = min(y for _, _, y, _ in q)
    return l, t, max(x + a.shape[1] for a, x, _, _ in q) - l, max(y + a.shape[0] for a, _, y, _ in q) - t
PALA = lambda n: 'FIRE' if n in HOT else 'STEEL'
if __name__ == '__main__':
    out = [open('arm_head.blood.txt').read()]; seen = {}
    def const(name, a):
        k = (a.shape, a.tobytes())
        if k not in seen: seen[k] = name; out.append(art(name, a))
        return seen[k]
    spots = lambda w: '[' + ', '.join(f'({x}, {y})' for x, y in w) + ']'
    line = lambda pal, name, q: f'        part({pal}, {const(name, q[0])}, {q[1]}, {q[2]}, {spots(q[3])}),'
    out.append('// ---- icons ----\n'); ic = [const('ICON_' + (IDB + [g + '_EMBER' for g in IDG])[n], icon(n)) for n in range(16)]
    out.append('// ---- in the hand ----\n'); hb = [line('STEEL', f'HELD_{IDB[n]}_{r}', held_[n, r]) for n in range(8) for r in range(NR)]
    gb = [line('STEEL', f'GUN_{IDG[n]}_{E.GUNN[r].upper()}', guns_[n, r]) for n in range(8) for r in range(3)]
    out.append('// ---- slashes ----\n'); ab = [line(PALA(n), f'{IDB[n]}_{MOVE[m].upper()}_{i + 1}', arcs[n, m, i]) for n in range(8) for m in range(5) for i in range(3)]
    out.append('// ---- shots and hits ----\n'); fb = [line('FIRE', f'{name.upper()}_{i + 1}', (a, x, y, w)) for name, i, a, x, y, w in fx]
    first = {}
    for k, f in enumerate(fx): first.setdefault(f[0], k)
    ids = nl.join(f'pub const {n.upper()}: u8 = {k}' for n, k in first.items())
    tint = nl.join(f'        {n} => [0u16, ' + ', '.join(f'rgb({r}, {g}, {b})' for r, g, b in TINTS[n]) + '],' for n in range(7)) + f'{nl}        _ => [0u16, ' + ', '.join(f'rgb({r}, {g}, {b})' for r, g, b in TINTS[7]) + '],'
    mv = nl.join(f'        cut("{MOVES[n][m]}", {STARTS[MOVES[n][m]]}, {", ".join(map(str, box(n, m)))}),' for n in range(8) for m in range(5))
    counts = nl.join(f'///   {n.upper()}: {sum(f[0] == n for f in fx)}' for n in first)
    out.append(f'''// ---- the tables ----

/// Rows of `hero_blades`, and so of each blade in `weapon_held`.
pub const BLADE_ROWS: u64 = {NR}

// First rows of `weapon_effects`. Each has this many pictures:
{counts.replace("///", "//")}
{ids}

/// The STEEL palette for a blade, 8 bytes in the order the palette port takes them.
pub fn tint(blade: u8) -> Vec<u8> {{
    let out: Vec<u8> = []
    for c in match blade {{
{tint}
    }} {{
        out.push((c & 255).to_u8())
        out.push((c >> 8).to_u8())
    }}
    out
}}

fn icons() -> Vec<Part> {{
    let out: Vec<Part> = []
    for text in [{", ".join(ic)}] {{ out.push(part(STEEL, text, 0, 0, [(0, 0), (8, 0)])) }}
    out
}}

fn held() -> Vec<Part> {{
    [
{nl.join(hb)}
    ]
}}

fn guns() -> Vec<Part> {{
    [
{nl.join(gb)}
    ]
}}

fn arcs() -> Vec<Part> {{
    [
{nl.join(ab)}
    ]
}}

fn effects() -> Vec<Part> {{
    [
{nl.join(fb)}
    ]
}}

fn cuts() -> Vec<Move> {{
    [
{mv}
    ]
}}
''')
    out.append(open('arm_tail.blood.txt').read()); open('../knight_weapons.blood', 'w').write('\n'.join(out))
    print(len(seen), 'pictures', len(fx), 'effects; held over 6:', {k: v for k, v in over.items() if k[1] == 'held' and v > 7}, 'arcs over 7:', {k: v for k, v in over.items() if k[1] != 'held' and v[0] > 7})
