"""The seven blades beside the Match: how he moves with each, and every picture of every stroke.

    python3 blade_moves.py pin hammer ...     draws a sheet of each named blade, over his own poses, into /tmp or $OUT
    python3 blade_moves.py --write [pin ...]  puts poses, art and timing into the game's files at the root, of the named blades or all

Only looks are decided here. What a stroke hits and when is in `knight_arms.blood`, in numbers of its own (`BOXES`): the solid
part of the pictures of a stroke's active frames has to fill that box to within two pixels, and `--write` won't go ahead if
it doesn't. Faint ink, which gives way first on a crowded line, may go past it."""
import os, sys
from strokes import *
from fighter import F, HOW, WICK, CX, GY, head_of

POSES = {}
def pose(name, **k): F[name] = WICK.pose(**k); HOW[name] = POSES[name] = k
def airborne(name, of, **k):
    """The same shoulders and arms with his legs trailing, his hand where it was: strokes are drawn from it."""
    w = {**POSES[of], 'near': (-34, -66), 'far': (62, -26), 'foot': (45, 20), 'y': -float(F[of].bones['hip'][1]), **k}; pose(name, **w)

MOVES = {}                                              # blade: {'first': Stroke, ...}
class Stroke:
    """pictures: (picture, frames) from the press on. `wind` of those frames come before the blow. steps: his poses likewise.
    A stroke with a wind-up leaves it out in the air, as it always has."""
    def __init__(s, wind, pictures, steps, mood, air=None, rest=None):
        s.wind, s.pictures, s.steps, s.mood, s.air = wind, list(pictures), steps, mood, air
        if rest: s.pictures.append((rest, LONGEST - sum(n for _, n in pictures)))        # how he holds it until the next one
LONGEST = 23

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blade_art.py')).read())

# ---- what each stroke hits, from the game: (x0, x1, y0, y1) for its first three frames, then for the rest ----
def boxes():
    import re
    s = open(os.path.join(ROOT, 'knight_arms.blood')).read(); m = re.search(r'const BOXES[^=]*= \[(.*?)\n\]', s, re.S)
    return [tuple(map(int, q)) for q in re.findall(r'\((-?\d+), ?(-?\d+), ?(-?\d+), ?(-?\d+)\)', m.group(1))]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')
BLADES = ['pin', 'needles', 'match', 'scissors', 'hook', 'whip', 'hammer', 'cap']; NAMES = ['first', 'second', 'heavy', 'up', 'down']
MORE = {('needles', 'third'): 40, ('needles', 'fourth'): 41, ('needles', 'burst'): 42, ('needles', 'pull'): 43}     # strokes past every blade's five
def index(blade, name): return MORE[blade, name] if (blade, name) in MORE else BLADES.index(blade) * 5 + NAMES.index(name) if name in NAMES else None
ACTIVE = [5, 3, 6, 4, 6, 6, 6, 5]
TINTS = [[(2, 2, 5), (18, 22, 27), (31, 31, 31)], [(2, 2, 5), (14, 22, 29), (31, 31, 31)], None, [(2, 2, 5), (21, 21, 23), (31, 31, 31)], [(2, 3, 5), (13, 19, 22), (28, 31, 31)],
         [(1, 4, 2), (10, 21, 8), (29, 31, 23)], [(5, 3, 1), (25, 18, 6), (31, 29, 17)], [(4, 2, 4), (26, 16, 6), (31, 30, 25)]]
FIRE = [(19, 7, 1), (31, 19, 3), (31, 31, 24)]; SUIT = [(11, 14, 20), (30, 31, 31), (2, 2, 4)]; FACE = [(2, 2, 4), (31, 30, 24), (31, 21, 9)]

def floor(p, name):
    """Nothing of a stroke on the ground goes below it, but for `p.sinks` rows into the grass."""
    if name != 'down':
        for a in (p.steel, p.fire, p.steel_faint, p.fire_faint): a[OY + getattr(p, 'sinks', 0):] = 0
    return p

FITTED = {}                                             # where the poses' sprites are, once blade_write.py has found it
def poses_of(st):
    """The pose each picture of a stroke starts with."""
    out = []; t = 0
    for _, n in st.pictures:
        left = t; steps = list(st.steps); t += n
        while len(steps) > 1 and left >= steps[0][1]: left -= steps.pop(0)[1]
        out.append(steps[0][0])
    return out
def packs(st, name):
    """Every picture of a stroke cut into sprites, with room on the lines for the pose it goes with."""
    out = []
    for (f, _), n in zip(st.pictures, poses_of(st)):
        body = np.zeros((H, W), bool); g = F[n].a > 0; y, x = OY - GY, OX - CX; body[y:y + g.shape[0], x:x + g.shape[1]] = g; _, x, y = head_of(F[n]); body[OY + y:OY + y + 8, OX + x:OX + x + 8] = True
        busy = crowd(None if n in FITTED else body)
        for _, y in FITTED[n]['spots'] + FITTED[n]['head'] if n in FITTED else []: busy[(OY + y) // 2 * 2:(OY + y + 17) // 2 * 2] += 1
        p = f(); out.append(pack(floor(p, name), busy)); out[-1]['ang'] = p.ang
    return out

def check(blade, name, st, packed):
    """What of the box isn't drawn solid, or is drawn past it: (window, box, ink)."""
    b = BLADES.index(blade); i = index(blade, name); bad = []
    if i is None or i * 2 >= len(BOX): return bad
    i *= 2
    for win, (f0, f1) in enumerate(((0, 3), (3, ACTIVE[b]))):
        if f1 <= f0: continue
        t = -st.wind; seen = []
        for q, (_, n) in zip(packed, st.pictures):
            if t < f1 and t + n > f0 and q['solid']: seen.append(q['solid'])
            t += n
        u = (min(s[0] for s in seen), max(s[1] for s in seen), min(s[2] for s in seen), max(s[3] for s in seen)) if seen else (99, -99, 99, -99)
        # his own arm is what's between him and the blade
        if u[0] <= max(F[n].hand[0] for n, _ in st.steps if n in POSES) + 2: u = (min(u[0], BOX[i + win][0]) if u[0] > BOX[i + win][0] else u[0], *u[1:])
        # and what of the box lies in the ground can't be drawn
        want = BOX[i + win] if name == 'down' else (*BOX[i + win][:3], min(BOX[i + win][3], -1))
        if max(abs(x - y) for x, y in zip(u, want)) > 2: bad.append((win, BOX[i + win], u))
    return bad

def sheet(blade, path, z=3):
    from PIL import Image, ImageDraw
    from fighter import parts
    b = BLADES.index(blade); c8 = lambda c: tuple(v * 8 for v in c); w, h, ox, oy = 104, 84, 34, 62; rows = MOVES[blade]
    n = max(len(s.pictures) for s in rows.values()); o = Image.new('RGB', (n * (w * z + 4), len(rows) * (h * z + 14)), (40, 40, 40)); d = ImageDraw.Draw(o)
    for j, (name, st) in enumerate(rows.items()):
        packed = packs(st, name); bad = check(blade, name, st, packed); t = 0; bad += ['%d: %d sprites, %d a line' % (i, len(q['spots']), q['line']) for i, q in enumerate(packed) if len(q['spots']) > MOST or q['line'] > A_LINE]; print(blade, name, 'NO' if bad else 'ok', *bad)
        for i, (q, (_, hold)) in enumerate(zip(packed, st.pictures)):
            im = Image.new('RGB', (w, h), (12, 32, 32)); [im.putpixel((x, oy), (60, 140, 70)) for x in range(w)]
            left = t; steps = list(st.steps)
            while len(steps) > 1 and left >= steps[0][1]: left -= steps[0][1]; steps.pop(0)
            for what, a, x, y, pal in reversed(parts(steps[0][0], None)):
                if what not in ('body', 'head'): continue
                for (v, u), c in np.ndenumerate(a):
                    if c and 0 <= ox + x + u < w and 0 <= oy + y + v < h: im.putpixel((ox + x + u, oy + y + v), c8((FACE if what == 'head' else SUIT)[c - 1]))
            seen = set()
            for sx, sy, f in q['spots']:
                for v in range(16):
                    for u in range(8):
                        k = (sx + u, sy + v); a, b_ = k[0] - q['x'], k[1] - q['y']
                        if k in seen: continue
                        seen.add(k)
                        if 0 <= a < q['a'].shape[1] and 0 <= b_ < q['a'].shape[0] and q['a'][b_, a]:
                            e = (ox + k[0], oy + k[1])
                            if 0 <= e[0] < w and 0 <= e[1] < h: im.putpixel(e, c8((FIRE if f else TINTS[b])[q['a'][b_, a] - 1]))
            im = im.resize((w * z, h * z), 0); g = ImageDraw.Draw(im); r = t - st.wind
            n_ = index(blade, name)
            if 0 <= r < ACTIVE[b] and n_ is not None and n_ * 2 < len(BOX):
                x0, x1, y0, y1 = BOX[n_ * 2 + (r >= 3)]; g.rectangle(((ox + x0) * z - 1, (oy + y0) * z - 1, (ox + x1 + 1) * z, (oy + y1 + 1) * z), outline=(200, 60, 60))
            at_ = (i * (w * z + 4), j * (h * z + 14)); o.paste(im, at_)
            d.text((at_[0] + 2, at_[1] + h * z), '%s %d-%d  %s  %d sprites, %d firm, %d a line%s' % (name, r, r + hold - 1, steps[0][0], len(q['spots']), q['firm'], q['line'], '  ink %d light %d' % ((q['a'] > 0).sum(), (q['a'] == 3).sum()) + '  TOO MANY' if len(q['spots']) > 11 or q['line'] > 5 else '  ink %d light %d' % ((q['a'] > 0).sum(), (q['a'] == 3).sum()) + ('  -%d' % q['spare'] if q['spare'] else '')), fill='white'); t += hold
    o.save(path)

if __name__ == '__main__':
    BOX = boxes()
    if '--write' in sys.argv: import blade_write; blade_write.write(sys.modules['__main__'], [b for b in sys.argv[1:] if b in MOVES] or list(MOVES))
    else:
        for b in sys.argv[1:] or MOVES: sheet(b, os.path.join(os.environ.get('OUT', '/tmp'), 'moves_%s.png' % b))
