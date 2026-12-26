"""Writes ../knight_hero.blood from the poses. After that the Blood text is the source; edit it by hand."""
import json, os, sys
from fighter import *
from hero_round import MOODS
from wardrobe import OUTFITS, DRESS, dressed
import fit
import flames as FLM
SIZES = (1, 2, 3, 4)                                                  # nearly out, half, tall, and doubled: not in the game, but every pose keeps room for it
BODY, HEADP, FIREP, STEELP = 0, 1, 2, 3
PALN = {'body': 'BODY', 'head': 'HEAD', 'fire': 'FIRE', 'flame': 'FIRE', 'blade': 'STEEL', 'gun': 'STEEL', 'iron': 'STEEL', 'arc': 'FIRE'}
def pin(an, cut=0):
    a = np.zeros((40, 40), np.uint8)
    for (x, y), c in blade(an).items(): a[y + 20, x + 20] = c
    a, x, y = crop(a); a = a[:a.shape[0] - cut]; a, dx, dy = (np.zeros((1, 1)), 0, 0) if not a.any() else crop0(a); return a, x + dx - 20, y + dy - 20
def crop0(a):
    ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())
crop = crop0
def grip(n, aim, y):
    """The pin's picture for a hand at height y: its angle, and how many rows go so the tip never sinks into the floor."""
    a, _, oy = pin(aim); return aim, 0 if n.startswith(AIRBORNE) else max(0, y + oy + a.shape[0])
def grips(n):
    g = F[n]
    return [] if gun_of(n) else [(grip(n, aim, at[1]), at) for aim, at in ((g.aim, g.hand), (g.aim2, g.palm)) if aim is not None]
ANGLES = sorted({k for n in F for k, _ in grips(n)}, key=lambda k: (k[0] % 360, k[1]))
GUNN = ['right', 'up', 'down']


def crop(a):
    ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())


def line_of(spots, dy=0):
    l = np.zeros(160, int)
    for _, y in spots: l[y + dy + 80:y + dy + 96] += 1
    return l


def ways(a, x, y):
    """Packings in feet coordinates, best first by sprites per line, then by count."""
    out = {}
    for w in packs(a):
        w = tuple((q[0] + x, q[1] + y) for q in w); out[w] = (int(line_of(w).max()), len(w))
    return sorted(out, key=out.get)


def small(mood, i, size):
    """Flames at three sizes, one sprite wide wherever the shape allows."""
    if mood == 'out': return FL[f'out_{i + 1}', min(size, 3)].a
    return FLM.one(mood, i, size)


def high(ws):
    """The packing whose sprites reach least far down, off the body's lines."""
    return min(ws, key=lambda w: (int(line_of(w).max()), len(w), max(y for _, y in w)))
flames = {}
for m in MOODS:
    for i in range(len(MOODS[m][0])):
        for s in SIZES:
            if m in LAG: a, x, y = LAG[m](i, s); ox = oy = 0
            else: q, ox, oy = roll_flame(i, s) if m == 'roll' else (small(m, i, s), -8, -15); oy -= max(0, q.shape[0] - 16); a, x, y = crop(q)
            ws = ways(a, x + ox, y + oy); two = [w for w in ws if len(w) <= 2] or [w for w in ws if len(w) <= 3]; flames[m, i, s] = (a, x + ox, y + oy, min(ws, key=lambda w: (len(w) > 3, sum(y for _, y in w) / len(w), len(w))) if m == 'streak' else high(two or ws))
            assert len(flames[m, i, s][3]) <= 3, (m, i, s, a.shape)
blades = {}
for an in ANGLES:
    a, x, y = pin(*an); blades[an] = (a, x, y, ways(a, x, y))
guns = {}
for k in GUNN:
    q, (gx, gy) = GUNS[k]; a, x, y = crop(q); guns[k] = (a, x - gx, y - gy, ways(a, x - gx, y - gy))
arcs = {}
for k, v in ARCS.items():
    for i, (p, x, y) in enumerate(v):
        a, cx, cy = crop(p.a); arcs[k, i] = (a, x + cx, y + cy, ways(a, x + cx, y + cy))

def kick_way(pal, a, x, y): return high(ways(a, x, y)) if pal == 'FIRE' else min(ways(a, x, y), key=lambda w: (int(line_of(w).max()), len(w), -min(q[1] for q in w)))   # dust keeps to the lines at his feet
kicks = {(k, i): [(pal, a, x, y, kick_way(pal, a, x, y)) for pal, a, x, y in pic] for k, v in KICKS.items() for i, pic in enumerate(v[2])}
shows = {}                                                            # frame -> the (mood, arc, kick) it is seen with
for k, (mood, _, st) in A.items():
    i = 0
    for n, h in st:
        for _ in range(h):
            q = (i - STRIKE[k]) // 3 if k in ARCS else -1
            j = i // KICKS[KICK_OF[k]][0] if k in KICK_OF else 99
            shows.setdefault(n, set()).add((mood, (k, q) if 0 <= q < 3 else None, (KICK_OF[k], j, int(risen(KICK_OF[k], i))) if (KICK_OF.get(k), j) in kicks else None)); i += 1

pick_blade = {k: 0 for k in blades}; pick_arc = {k: 0 for k in arcs}; frames = {}
def held_of(n):
    """What the near hand and the far one hold: sprites, where, the table's row."""
    if gun_of(n): return [(guns[gun_of(n)][3][0], F[n].hand, 32 + GUNN.index(gun_of(n)))]
    return [(blades[k][3][pick_blade[k]], at, ANGLES.index(k)) for k, at in grips(n)]
def flame_at(n):
    g = F[n]
    if n.startswith('roll'): return 0, 0
    return flame_root(n)
def others(n, dust=True):
    """Line counts of everything drawn over or under this frame, for each way it is seen."""
    out = []
    for mood, arc_, kick in shows[n]:
        l = np.zeros(160, int)
        if mood and flame_at(n):
            l = np.max([line_of(flames[mood, i, z][3], flame_at(n)[1]) for i in range(len(MOODS[mood][0])) if mood not in ('roll', 'flip') or i == int(n[-1]) - 1 for z in SIZES], 0)
        if arc_: l = l + line_of(arcs[arc_][3][pick_arc[arc_]])
        else:
            for w, (hx, hy), _ in held_of(n): l = l + line_of(w, hy)
        for q in kicks[kick[:2]] if kick and dust else (): l = l + line_of(q[4], kick[2])
        out.append(l)
    return out
def best(n, tries=10):
    ls = [(k, *crop(a)[:1], *[c + o for c, o in zip(crop(a)[1:], (x, y))]) for k, a, x, y, _ in parts(n, None) if k in ('body', 'head', 'iron')]
    opts = [ways(a, x, y) for _, a, x, y in ls]; rest = others(n); b = None
    rng = np.random.default_rng(2)
    for t in range(tries):
        pick = [0] * len(ls) if t == 0 else [int(rng.integers(len(o))) for o in opts]
        for _ in range(3):
            for i, o in enumerate(opts):
                base = sum((line_of(opts[j][p]) for j, p in enumerate(pick) if j != i), np.zeros(160, int))
                pick[i] = min(range(len(o)), key=lambda q: (max(int((base + line_of(o[q]) + r).max()) for r in rest), len(o[q])))
        tot = sum(line_of(opts[j][p]) for j, p in enumerate(pick))
        k = (max(int((tot + r).max()) for r in rest), sum(len(opts[j][p]) for j, p in enumerate(pick)))
        if b is None or k < b[0]: b = (k, [(*l, opts[j][p]) for j, (l, p) in enumerate(zip(ls, pick))])
    return b
order = [n for v in A.values() for n, _ in v[2]]; order = list(dict.fromkeys(order))
assert set(order) == set(F), set(F) - set(order)
for n in order: frames[n] = best(n)
def total(): return sum(max(0, b[0][0] - 6) for b in frames.values())
for m, i, s in list(flames):                                          # a flame too: slide its sprites up, off the body's lines
    hit = [n for n in order if frames[n][0][0] > 6 and any(q[0] == m for q in shows[n])]
    if not hit: continue
    a, x, y, w0 = flames[m, i, s]; had = (sum(max(0, frames[n][0][0] - 6) for n in hit), w0, {n: frames[n] for n in hit})
    for w in ways(a, x, y):
        if len(w) > 2 or w == w0: continue
        flames[m, i, s] = (a, x, y, w); r = {n: best(n) for n in hit}; t = sum(max(0, b[0][0] - 6) for b in r.values())
        if t < had[0]: had = (t, w, r)
    flames[m, i, s] = (a, x, y, had[1]); frames.update(had[2])
for k in list(arcs):                                                  # and the packings of an arc
    on = [n for n in order if any(a == k for _, a, _ in shows[n])]
    if all(frames[n][0][0] <= 6 for n in on): continue
    bestq = (99,)
    for q in range(len(arcs[k][3])):
        pick_arc[k] = q; r = {n: best(n, 40) for n in on}; t = (sum(max(0, b[0][0] - 6) for b in r.values()), len(arcs[k][3][q]))
        if t < bestq[:2]: bestq = (*t, q, r)
        if t[0] == 0: break
    pick_arc[k] = bestq[2]; frames.update(bestq[3]); print(k, bestq[:3])
for n in order: frames[n] = best(n, 30)
plain = dict(frames)                                                  # as the black suit alone would have it, which is what fit.py starts from
FIT = json.load(open('hero_fit.json')) if os.path.exists('hero_fit.json') else {}
for n in FIT:                                                         # then slid to make room for the other outfits: no more sprites, no more on a line
    (most, count), ls = frames[n]; at = next(i for i, l in enumerate(ls) if l[0] == 'body'); spots_ = [tuple(q) for q in FIT[n]['spots']]
    assert len(spots_) == len(ls[at][4]), n
    ls = ls[:at] + [(*ls[at][:4], spots_)] + ls[at + 1:]; most_ = max(int((sum(line_of(l[4]) for l in ls) + r).max()) for r in others(n)); assert most_ <= most, (n, most_, most)
    frames[n] = ((most_, count), ls)
# In a crowd six of him a line go before the creatures. More than that is the outer end of his coat, which waits: the last so many of a body's sprites.
loose = {}
for n in order:
    ls = frames[n][1]; at = next(i for i, l in enumerate(ls) if l[0] == 'body'); own = list(ls[at][4]); late = []; rest = sum((line_of(l[4]) for l in ls), np.zeros(160, int))
    rest = max((rest + r for r in others(n, False)), key=lambda l: (l.max(), l.sum()))
    while rest.max() > 6:
        far = [w for w in own if w[0] + 8 <= -4 and line_of([w])[rest == rest.max()].any()]
        if not far: break
        w = min(far); own.remove(w); late.insert(0, w); rest = rest - line_of([w])
    loose[n] = len(late); ls[at] = (*ls[at][:4], own + late)
print('coat that waits:', {n: k for n, k in loose.items() if k})
worst = {n: b[0] for n, b in frames.items() if b[0][0] > 5}
print('over 5 a line:', worst)
print('most sprites in a frame:', max(b[0][1] for b in frames.values()), 'sprites in all:', sum(b[0][1] for b in frames.values()))
print('flames', max(len(v[3]) for v in flames.values()), 'blades', max(len(v[3][0]) for v in blades.values()), 'arcs', max(len(v[3][0]) for v in arcs.values()), 'kicks', max(sum(len(q[4]) for q in v) for v in kicks.values()))
def art(name, a, note=''):
    return (f'/// {note}\n' if note else '') + f'const {name}: str = """\n' + '\n'.join('    ' + ''.join('.123'[v] for v in r) for r in a) + '\n    """\n'
def spots(w): return '[' + ', '.join(f'({x}, {y})' for x, y in w) + ']'
def part(name, pal, x, y, w): return f'part({pal}, {name}, {x}, {y}, {spots(w)})'
out = [open('hero_head.blood.txt').read()]
names = {}
def const(name, a, note=''):
    k = (a.shape, a.tobytes())
    if k not in names: names[k] = name; out.append(art(name, a, note))
    return names[k]
fr = []
for n in order:
    g = F[n]; ps = []
    for k, a, x, y, w in frames[n][1]:
        c = f'HEAD_{(g.look or "up").upper()}' if False else None
        name = {'body': n.upper(), 'iron': 'GUN_BEHIND', 'fire': n.upper() + '_FIRE', 'flame': n.upper() + '_FIRE'}.get(k)
        if k == 'head':
            hk = next(h for h, v in HEAD.items() if (crop(v)[0].shape == a.shape and (crop(v)[0] == a).all())); name = 'HEAD_' + hk.upper()
        ps.append(part(const(name, a), PALN[k], x, y, w))
    h = held_of(n); fl = flame_at(n)
    if h and g.aim is None and not gun_of(n): h = [(0, 0, 'NONE')] + h          # only the far hand holds something
    hold = f'({g.hand[0]}, {g.hand[1]}), {h[0][2] if h else "NONE"}, ({g.palm[0]}, {g.palm[1]}), {h[1][2] if len(h) > 1 else "NONE"}'
    fr.append(f'        frame("{n}", [{", ".join(ps)}],\n            {f"({fl[0]}, {fl[1]})" if fl else "NO_FLAME"}, {hold}, ({g.neck[0]}, {g.neck[1]}), {loose[n]}),')
fb = []
for m in MOODS:
    for i in range(len(MOODS[m][0])):
        for s in SIZES[:3]:
            a, x, y, w = flames[m, i, s]; fb.append(f'        part(FIRE, {const(f"FLAME_{m.upper()}_{i + 1}_{s}", a)}, {x}, {y}, {spots(w)}),')
bb = [f'        part(STEEL, {const(f"PIN_{k}", blades[an][0])}, {blades[an][1]}, {blades[an][2]}, {spots(blades[an][3][pick_blade[an]])}),' for k, an in enumerate(ANGLES)]
gb = [f'        part(STEEL, {const(f"GUN_{k.upper()}", guns[k][0])}, {guns[k][1]}, {guns[k][2]}, {spots(guns[k][3][0])}),' for k in GUNN]
ab = [f'        part(FIRE, {const(f"ARC_{k[0][-1].upper()}_{k[1] + 1}", v[0])}, {v[1]}, {v[2]}, {spots(v[3][pick_arc[k]])}),' for k, v in arcs.items()]
kb = [f'        [{", ".join(part(const(f"KICK_{k.upper()}_{i + 1}" + ("_DUST" if len(v) > 1 and pal == "STEEL" else ""), a), pal, x, y, w) for pal, a, x, y, w in v)}],' for (k, i), v in kicks.items()]
nl = '\n'
out.append(f'''// ---- the tables ----

/// Every pose, in the order of the animations that use it.
fn frames() -> Vec<Frame> {{
    [
{nl.join(fr)}
    ]
}}

/// Flame pictures: mood by mood, each step nearly out, half and tall. Offsets are from a frame's `flame` point.
fn flames() -> Vec<Part> {{
    [
{nl.join(fb)}
    ]
}}

/// The pin, one picture per angle, some cut short where the tip would sink into the floor. Offsets are from the hand. In degrees, 0 level ahead and 90 straight down: {', '.join(str(a % 360) + (f' less {c}' if c else '') for a, c in ANGLES)}.
fn blades() -> Vec<Part> {{
    [
{nl.join(bb)}
    ]
}}

/// The ember gun level, pointing up and pointing down. Offsets are from the hand.
fn guns() -> Vec<Part> {{
    [
{nl.join(gb)}
    ]
}}

/// The slashes: three pictures each for the first, second and third cut. Offsets are from the feet.
fn arcs() -> Vec<Part> {{
    [
{nl.join(ab)}
    ]
}}

/// What his feet, his second jump and his wings leave behind, a few pictures each: {', '.join(KICKS)}. Offsets are from the feet.
fn kicks() -> Vec<Vec<Part>> {{
    [
{nl.join(kb)}
    ]
}}

/// Each kick: its first row in `kicks`, its pictures, the frames each of them shows, whether it rides with him, and whether it starts over.
const KICKS: Vec<Kick> = [
{nl.join(f'    Kick {{ name: "{k}", first: {kick_row(k)}, pictures: {len(v[2])}, hold: {v[0]}, rides: {str(v[1]).lower()}, again: {str(k in AGAIN).lower()} }},' for k, v in KICKS.items())}
]

fn moods() -> Vec<Mood> {{
    [
{nl.join(f'        Mood {{ name: "{m}", steps: {len(v[0])}, hold: {v[1]} }},' for m, v in MOODS.items())}
    ]
}}

fn animations() -> Vec<Animation> {{
    [
{nl.join(f'        Animation {{ name: "{k}", mood: "{m or ""}", loops: {"true" if l else "false"}, arc: {list(ARCS).index(k) * 3 if k in ARCS else "NONE"}, strike: {STRIKE.get(k, 0)}, kick: {kick_row(KICK_OF[k]) if k in KICK_OF else "NONE"}, steps: [{", ".join(f"({chr(34)}{n}{chr(34)}, {h})" for n, h in st)}] }},' for k, (m, l, st) in A.items())}
    ]
}}
''')
rgb = lambda p: ', '.join(f'rgb({r}, {g_}, {b})' for r, g_, b in p)
clothes = nl.join(f'    [{rgb(body)}, {rgb(fire)}],   // {k} {name}' for k, (name, (body, fire)) in enumerate(OUTFITS.items()))
out.append(f'''/// What each outfit changes: the three colours of BODY, then the three of FIRE.
const CLOTHES: [[u16; 6]; {len(OUTFITS)}] = [
{clothes}
]

/// Palettes BODY, HEAD, FIRE and STEEL for an outfit, 32 bytes in the order the palette port takes them.
pub fn palettes(outfit: u64) -> Vec<u8> {{
    let own = CLOTHES[outfit]
    let out: Vec<u8> = []
    for c in [
        0u16, own[0], own[1], own[2],
        0, {rgb(LOOKS['suit'][1])},
        0, own[3], own[4], own[5],
        0, {rgb(STEEL)},
    ] {{
        out.push((c & 255).to_u8())
        out.push((c >> 8).to_u8())
    }}
    out
}}
''')
out.append(open('hero_tail.blood.txt').read())
open('../knight_hero.blood', 'w').write('\n'.join(out))

# --- the other five outfits, pose by pose, in a file of their own ---
out = ["""/// The other five outfits: every pose of `knight_hero`'s `frames`, in the same order, drawn again in each.
///
/// An outfit has the black suit's sprites, in the same places, so only the pictures are here. `knight_hero.art` lays them out exactly as it
/// lays out the black suit's, a fixed number of banks further on. A pixel outside a pose's sprites would be lost: a test in `knight_hero` looks for them.
namespace pepper.knight_outfits

/// His body and his head in one pose, and where the top left corner of each goes from the point between his feet. No head: the pose hides it.
pub struct Look { pub body: str, pub x: i64, pub y: i64, pub head: str, pub head_x: i64, pub head_y: i64 }

fn look(body: str, x: i64, y: i64, head: str, head_x: i64, head_y: i64) -> Look {
    Look { body: body.clone(), x: x, y: y, head: head.clone(), head_x: head_x, head_y: head_y }
}
"""]
names = {}; call = {o: o.replace(' ', '_') for o in DRESS}
for k, v in HEAD.items(): const(f'HEAD_{k.upper()}', crop(v)[0])          # the heads nothing covers
FITTED = set(order) <= set(FIT)                                         # not until fit.py has seen every pose
for o in DRESS if FITTED else ():
    out.append(f'// ---- {o} ----\n'); looks = []
    for n in order:
        body, (h, hx, hy) = dressed(n, o, FIT[n].get(o, (0, 1.)), fit.room_of(FIT[n]['spots'])); b, x, y = crop(body)
        if n in SHELL: head = '"", 0, 0'
        else: h, dx, dy = crop(h); head = f'{const(f"{call[o].upper()}_{n.upper()}_HEAD", h)}, {hx + dx}, {hy + dy}'
        looks.append(f'        look({const(f"{call[o].upper()}_{n.upper()}", b)}, {x - CX}, {y - GY}, {head}),')
    out.append(f'fn {call[o]}() -> Vec<Look> {{\n    [\n' + nl.join(looks) + '\n    ]\n}\n')
out.append('/// By the number of the outfit; the black suit, 0, is in `knight_hero`.\npub fn looks(outfit: u64) -> Vec<Look> {\n    assert outfit > 0 && outfit <= 5\n    ' + ' else '.join(f'if outfit == {i + 1} {{ {call[o]}() }}' for i, o in enumerate(list(DRESS)[:-1])) + f' else {{ {call[list(DRESS)[-1]]}() }}\n}}\n')
if FITTED: open('../knight_outfits.blood', 'w').write('\n'.join(out))
