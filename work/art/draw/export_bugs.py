"""Writes ../knight_creatures.blood from the creature poses. After that the Blood text is the source; edit it by hand."""
from bug_moves import *
from export_hero_art import art, nl
out = [open('bug_head.blood.txt').read()]; seen = {}
def const(name, a):
    k = (a.shape, a.tobytes())
    if k not in seen: seen[k] = name; out.append(art(name, a))
    return seen[k]
IDENT = {k: (NAMES[k.lower() if k != 'R' else 'R'].upper().replace(' ', '_') if k.islower() or k == 'R' else 'TOUGH_' + NAMES[k.lower()].upper().replace(' ', '_')) for k in KINDS}
pics = {}
fns = []
for k in KINDS:
    doc = CAST['R' if k == 'R' else k.lower()][0]
    out.append(f'// ---- {k}: {IDENT[k].replace("_", " ").lower()} ----\n'); rows = []
    for p in ALL:
        q = frame(k, real(k, p)); a = q.a
        if a.shape[0] == 32 and (p == 'body' or not (a[:16] > 1).any()):              # one row will do; a thrown body keeps its fullest 16 lines
            top = max(range(17), key=lambda t: ((a[t:t + 16] > 0).sum(), t)); lost = (a > 1).sum() - (a[top:top + 16] > 1).sum(); a = a[top:top + 16] if p == 'body' else a[16:]
            if lost: print('cut', k, p, lost)
        pics[k, p] = (a, q.dx); rows.append(f'pose({q.dx}, {const(IDENT[k] + "_" + real(k, p).upper(), a)})')
    fns.append(f'        {KINDS.index(k)} => [\n            ' + ',\n            '.join(', '.join(rows[i:i + 3]) for i in range(0, 13, 3)) + ',\n        ],')
out.append('// ---- shots ----\n')
shots = [const(f'{n.upper()}_{i + 1}', a) for n, v in SHOTS.items() for i, a in enumerate(v)]
mv = []
for k in KINDS:
    q = moves(k)
    mv.append(f'        // {IDENT[k].replace("_", " ").lower()}\n        {KINDS.index(k)} => [' + ', '.join(('round' if q[s][0] else 'once') + '([' + ', '.join(f'({ALL.index(n)}, {h})' for n, h in q[s][1]) + '])' for s in STATES) + '],')
pal = lambda ps: ', '.join('0, ' + ', '.join(f'rgb({r}, {g}, {b})' for r, g, b in p) for p in ps)
tints = ', '.join(f'rgb({r}, {g}, {b})' for r, g, b in TINT)
q = palettes(0)
out.append(f'''// ---- the tables ----

/// The creatures in order, by the letters rooms use.
const LETTERS: str = "{''.join(KINDS)}"
pub const AREAS: u64 = 6

/// In the order: walking 1 and 2, winding up 1 and 2, attacking 1 and 2, tired, knocked open, flying dead, bursting 1 and 2,
/// and two only some have.
fn poses(kind: u64) -> Vec<Pose> {{
    match kind {{
{nl.join(fns)}
        _ => [],
    }}
}}

/// Pose numbers and how many frames to hold each, in the order of the states.
fn moves(kind: u64) -> Vec<Moves> {{
    match kind {{
{nl.join(mv)}
        _ => [],
    }}
}}

fn shots() -> Vec<Vec<u8>> {{ [{', '.join(f'pixels({s})' for s in shots)}] }}

/// PLAIN, TOUGH, DANGER and COLD for an area, 32 bytes in the order the palette port takes them.
pub fn palettes(area: u64) -> Vec<u8> {{
    let tint: [u16; 6] = [{tints}]
    let out: Vec<u8> = []
    for c in [
        0u16, rgb(2, 1, 3), tint[area], rgb(31, 31, 31),
        {pal(q[1:2])},
        {pal(q[2:3])},
        {pal(q[3:4])},
    ] {{
        out.push((c & 255).to_u8())
        out.push((c >> 8).to_u8())
    }}
    out
}}
''')
out.append(open('bug_tail.blood.txt').read())
if __name__ == '__main__': open('../knight_creatures.blood', 'w').write('\n'.join(out)); print(len(seen), 'pictures', sum(np.frombuffer(k[1], np.uint8).size // 4 for k in seen), 'bytes of tiles')
