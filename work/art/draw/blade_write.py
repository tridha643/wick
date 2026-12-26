"""Puts what blade_moves.py draws into the game: poses and animations into knight_hero.blood, the same poses in the other
outfits into knight_outfits.blood, pictures and their timing into knight_weapons.blood. Writes over what it wrote before.

Where each pose's sprites go, and how a scarf or a hood bends to fit them, is found once and kept in blade_fit.json."""
import hashlib, json, os, re, subprocess
from multiprocessing import Pool
import numpy as np
import fighter, wardrobe, fit
from fighter import F, HEAD, CX, GY, flame_root, head_of
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..'); FITS = os.path.join(HERE, 'blade_fit.json')
SLOTS = [i for i in range(120) if not 30 <= i < 45] + list(range(138, 256))       # rows of `weapon_arcs` that aren't the Match's
DASH = {'dash': [134, 135], 'skid': [136, 137]}                                 # nor a strike out of a dash
MOVE = dict(first=('a', 'air_a'), second=('b', 'air_b'), heavy=('c', 'air_c'), up=('up',), down=('down',), third=('d', 'air_d'), fourth=('e', 'air_e'), pull=('pull',), burst=('burst',), dash=('dash',), skid=('skid',))
OLD = '92028fa'
MARK = '// ---- the seven blades, drawn by work/art/draw/blade_moves.py ----\n'; END = '// ---- the seven blades end ----\n'
spots = lambda w: '[' + ', '.join('(%d, %d)' % tuple(q) for q in w) + ']'
text = lambda n, a: 'const %s: str = """\n%s    """\n' % (n, ''.join('    ' + ''.join('.123'[c] for c in r) + '\n' for r in a))
def crop(a): ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())
def ways(a, x, y): return sorted({tuple((q[0] + x, q[1] + y) for q in w) for w in fighter.packs(a)}, key=lambda w: (int(fit.lines(w).max()), len(w)))

# ---- the poses ----
def in_twos(spots):
    l = np.zeros(fit.SIDE, int)
    for _, y in spots: l[(y + 80) // 2 * 2:(y + 97) // 2 * 2] += 1
    return l
def even(way, a, x, y):
    """The same sprites, each column of them moved a line where that puts it at an even height and still covers his ink."""
    must = fit.field(a > 0, x, y); way = list(way)
    for c in sorted({q[0] for q in way}):
        if all(q[1] % 2 == 0 for q in way if q[0] == c): continue
        for d in (1, -1):
            w = [(q[0], q[1] + d) if q[0] == c else q for q in way]
            if not (must & (fit.cover(w) == 0)).any(): way = w; break
    return tuple(way)
def slide(starts, must, want, rest, limit):
    """fit.slide, but only to even heights and with lines counted in twos."""
    best = None; spare = np.min([limit - r for r in rest], 0)
    for w in starts:
        w = [tuple(int(v) for v in q) for q in w]; had = -1.
        if (in_twos(w) > spare).any(): continue
        while True:
            for j, (x, y) in enumerate(w):
                other = w[:j] + w[j + 1:]; c = fit.cover(other) > 0; need = must & ~c; gain = fit.boxes(want * ~c); left = spare - in_twos(other)
                gain[fit.boxes(need.astype(int)) < need.sum()] = -1; gain[1::2] = -1; gain[[left[v:v + 16].min() < 1 for v in range(gain.shape[0])]] = -1
                if gain.max() > gain[y + 80, x + 80] + 1e-6: ys, xs = np.nonzero(gain == gain.max()); k = np.argmin((ys - y - 80) ** 2 + (xs - x - 80) ** 2); w[j] = (int(xs[k]) - 80, int(ys[k]) - 80)
            got = float((want * (fit.cover(w) > 0)).sum())
            if got <= had + 1e-6: break
            had = got
        if best is None or got > best[0]: best = (got, w)
    return best[1]
fit.slide = slide
def lay_out(job):
    """His body and head on their sprites, so that they, the blade in his hands and two creatures before him ask for as little as can be
    past the ten sprites a line shows; then slid so the other outfits fit too. `busy`: what the others take of each line. Lines are
    counted in twos, as the game counts them, so sprites at an even height take the least."""
    n, busy = job; busy = np.array(busy); a, x, y = crop(F[n].a); h, hx, hy = head_of(F[n]); h, dx, dy = crop(h); best = None
    for body in [even(w, a, x - CX, y - GY) for w in ways(a, x - CX, y - GY)[:60]]:
        for head in [even(w, h, hx + dx, hy + dy) for w in ways(h, hx + dx, hy + dy)[:12]]:
            if len(body) + len(head) > 8: continue
            m = in_twos(body) + in_twos(head); key = (int(np.maximum(m + busy - 10, 0).sum()), int(m.max()), len(body) + len(head), int((m + busy).max()))
            if best is None or key < best[0]: best = (key, body, head)
    _, body, head = best; now = in_twos(body); room = np.maximum(10 - in_twos(head) - busy, now); rest = [10 - room]; most = 10; few = [w for w in ways(a, x - CX, y - GY) if len(w) <= len(body)][:4]; bends = {o: (0, 1.) for o in fit.TRAILS}
    for o in fit.TRAILS: bends[o] = min(wardrobe.BENDS, key=lambda b: fit.trial((n, bends | {o: b}, ([body] + few[:2], rest, most)))[0])
    _, w = fit.trial((n, bends, ([body] + few, rest, most)))
    return dict(spots=[[int(v) for v in q] for q in w], head=[[int(v) for v in q] for q in head], **bends)
def their_lines(): l = np.zeros(fit.SIDE, int); l[48:64] = 2; l[64:80] = 4; return l
def flame_line(n): l = np.zeros(fit.SIDE, int); y = flame_root(n)[1] + 80; l[y - 15:y + 1] = 1; return l
def busy_lines(M):
    """For each pose the sprites of the others on every line: the most of any picture shown with it, two creatures and his flame."""
    out = {n: [their_lines() + flame_line(n), np.zeros(fit.SIDE, int)] for n in M.POSES}
    for rows in M.MOVES.values():
        for name, st in rows.items():
            for q, n in zip(M.packs(st, name), M.poses_of(st)):
                if n in out: out[n][1] = np.maximum(out[n][1], in_twos([t[:2] for t in q['spots'][:q['firm']]]))
    return {n: [int(v) for v in a + b] for n, (a, b) in out.items()}
def coat_that_waits(fit_, others):
    """His body's sprites, the outer end of his coat last, and how many of those wait: as in export_hero.py, in a crowd six sprites of his a line
    go before the creatures. `others`: his flame and the firm part of any stroke shown with the pose, by line."""
    own = [tuple(q) for q in fit_['spots']]; late = []; rest = in_twos(own) + in_twos(fit_['head']) + others
    while rest.max() > 6:
        far = [w for w in own if w[0] + 8 <= -4 and in_twos([w])[rest == rest.max()].any()]
        if not far: break
        w = min(far); own.remove(w); late.insert(0, w); rest = rest - in_twos([w])
    return own + late, len(late)
def fits(names, how, busy):
    old = json.load(open(FITS)) if os.path.exists(FITS) else {}; key = {n: hashlib.sha1(repr((sorted(how[n].items()), busy[n])).encode()).hexdigest()[:10] for n in names}
    todo = [n for n in names if old.get(n, {}).get('key') != key[n]]
    with Pool(4) as pool: new = dict(zip(todo, pool.imap(lay_out, [(n, busy[n]) for n in todo], 1))) if todo else {}
    out = {n: old[n] if n not in new else dict(key=key[n], **new[n]) for n in names}; keep = {**old, **out}
    open(FITS, 'w').write('{\n' + ',\n'.join('%s: %s' % (json.dumps(n), json.dumps(q)) for n, q in keep.items()) + '\n}\n'); return out

HELD = [(0, 0), (27, 0), (27, 1), (27, 2), (63, 1), (63, 2), (63, 3), (90, 0), (90, 3), (117, 2), (180, 0), (225, 0), (243, 0), (297, 0), (315, 0)]    # knight_hero's `blades`
def held_row(ang, hand, aloft):
    """The row for a blade held at an angle, cut short where it would reach into the floor."""
    far = lambda a: abs((a - ang + 180) % 360 - 180); near = min(far(a) for a, _ in HELD); rows = [i for i, (a, _) in enumerate(HELD) if far(a) == near]
    low = lambda i: hand[1] + 13 * np.sin(np.radians(HELD[i][0])) - HELD[i][1]
    return rows[0] if aloft else min(rows, key=lambda i: (low(i) > 0, HELD[i][1]))

def three_abreast(p):
    """Among three creatures or more the needles keep the first four sprites of a stroke in front of them (`arm_yields`): never more than three on a line."""
    firm = p['spots'][:p['firm']]; first = []
    for q in firm:
        if len(first) < 4 and in_twos([t[:2] for t in first + [q]]).max() <= 3: first.append(q)
    p['spots'][:p['firm']] = first + [q for q in firm if q not in first]

def write(M, done):
    """`done`: the blades that are finished. The others keep three pictures of three frames, as they were in OLD."""
    B, packed = M.BLADES, {}; bad = []; M.MOVES = {b: q for b, q in M.MOVES.items() if b in done}; M.POSES = {n: q for n, q in M.POSES.items() if any(n in (p for p, _ in st.steps + (st.air or [])) for r in M.MOVES.values() for st in r.values())}
    aloft = tuple(n for n in M.POSES if '_air_' in n or n.endswith('_down')); wardrobe.AIRBORNE += aloft; fit.AIRBORNE = wardrobe.AIRBORNE
    busy = busy_lines(M); fitted = fits(list(M.POSES), M.POSES, busy); M.FITTED = fitted
    for blade, rows in M.MOVES.items():
        for name, st in rows.items():
            q = M.packs(st, name); packed[blade, name] = (q, q[-1]['ang'])
            if blade == 'needles': [three_abreast(p) for p in q]
            bad += ['%s %s %s' % (blade, name, w) for w in M.check(blade, name, st, q)] + ['%s %s %d: %d sprites, %d on a line' % (blade, name, i, len(p['spots']), p['line']) for i, p in enumerate(q) if len(p['spots']) > M.MOST or p['line'] > M.A_LINE]
    if bad: print('\n'.join(bad)); assert 'DRAFT' in os.environ

    # animations: a name for each, its mood and steps, and what his hand holds once the picture is gone
    anims = []; holds = {}
    for blade in M.MOVES:
        for name, st in M.MOVES[blade].items():
            wind = []; left = st.wind
            for n, h in st.steps:
                if left > 0: wind.append((n, min(h, left))); left -= h
            for tag in MOVE[name]:
                steps = wind + st.air if tag.startswith('air') and st.air else st.steps; anims.append(('%s_%s' % (blade, tag), st.mood, steps))
                for n, _ in steps:
                    if n in M.POSES: holds[n] = held_row(packed[blade, name][1], F[n].hand, tag.startswith('air') or name == 'down')
    names = list(dict.fromkeys(n for _, _, steps in anims for n, _ in steps if n in M.POSES)); lost = set(M.POSES) - set(names)
    if lost: print('poses nobody uses:', *sorted(lost))
    # knight_hero.blood
    path = os.path.join(ROOT, 'knight_hero.blood'); s = strip(open(path).read()); art = {}; rows = []
    heads = {k: crop(v)[0] for k, v in HEAD.items()}
    for n in names:
        g = F[n]; a, x, y = crop(g.a); h, hx, hy = head_of(g); h, dx, dy = crop(h); w = fitted[n]; hk = next(k for k, v in heads.items() if v.shape == h.shape and (v == h).all()); art[n.upper()] = a; fx, fy = flame_root(n); body, waits = coat_that_waits(w, np.array(busy[n]) - their_lines())
        rows.append('        frame("%s", [part(HEAD, HEAD_%s, %d, %d, %s), part(BODY, %s, %d, %d, %s)],\n            (%d, %d), (%d, %d), %d, (%d, %d), NONE, (%d, %d), %d),\n' % (
            n, hk.upper(), hx + dx, hy + dy, spots(w['head']), n.upper(), x - CX, y - GY, spots(body), fx, fy, *g.hand, holds[n], *g.palm, *g.neck, waits))
    s = s.replace('// ---- the tables ----\n', MARK + '\n' + '\n'.join(text(k, v) for k, v in art.items()) + '\n' + END + '\n// ---- the tables ----\n', 1)
    s = into(s, 'fn frames() -> Vec<Frame> {', ''.join(rows))
    s = into(s, 'fn animations() -> Vec<Animation> {', ''.join('        Animation { name: "%s", mood: "%s", loops: false, arc: NONE, strike: 0, kick: NONE, steps: [%s] },\n' % (n, m, ', '.join('("%s", %d)' % q for q in st)) for n, m, st in anims))
    open(path, 'w').write(s)

    # knight_outfits.blood
    path = os.path.join(ROOT, 'knight_outfits.blood'); s = strip(open(path).read()); art = []; known = {}
    for m in re.finditer(r'const (HEAD_\w+|\w+_HEAD): str = """\n(.*?)\n?    """', s, re.S): known.setdefault(''.join(l.strip() + '/' for l in m[2].split('\n') if l.strip()), m[1])
    for o in wardrobe.DRESS:
        rows = []; tag = o.replace(' ', '_')
        for n in names:
            room = fit.room_of([tuple(q) for q in fitted[n]['spots']]); body, (h, hx, hy) = wardrobe.dressed(n, o, tuple(fitted[n].get(o, (0, 1.))), room); b, x, y = crop(np.where(room, body, 0)); h, dx, dy = crop(h)
            me = '%s_%s' % (tag.upper(), n.upper()); art.append(text(me, b)); k = ''.join(''.join('.123'[c] for c in r) + '/' for r in h)
            if k not in known: known[k] = me + '_HEAD'; art.append(text(me + '_HEAD', h))
            rows.append('        look(%s, %d, %d, %s, %d, %d),\n' % (me, x - CX, y - GY, known[k], hx + dx, hy + dy))
        s = into(s, 'fn %s() -> Vec<Look> {' % tag, ''.join(rows))
    s = s.replace('/// By the number of the outfit; the black suit', MARK + '\n' + '\n'.join(art) + '\n' + END + '\n/// By the number of the outfit; the black suit', 1); open(path, 'w').write(s)

    # knight_weapons.blood
    path = os.path.join(ROOT, 'knight_weapons.blood'); s = open(path).read(); i = s.index('fn arcs() -> Vec<Part> {'); j = s.index('\n}\n', i); old = s[i:j]
    his = re.findall(r'(?m)^ +lit\(\d+, MATCH_\w+,.*\n', old); assert len(his) == 29
    for n in set(re.findall(r'(?:part\(\w+|stroke\(\d+, \d+), (\w+),', old)): s = re.sub(r'const ' + n + r': str = """\n.*?"""\n\n?', '', s, flags=re.S)
    s = strip(s); art = {}; seen = {}; pictures = []; times = {}; dashes = {}
    for (blade, name), (q, _) in packed.items():
        line = []
        for k, (p, (_, hold)) in enumerate(zip(q, M.MOVES[blade][name].pictures)):
            row = '%d, %d, %%s, %d, %d, %s' % (p['firm'], p['warm'], p['x'], p['y'], spots(t[:2] for t in p['spots'])); key = (row, p['a'].shape, p['a'].tobytes())
            n = '%s_%s_%d' % (blade.upper(), name.upper(), k + 1); drawn = '        stroke(%s),\n' % (row % n)
            if name in DASH: dashes[DASH[name][k]] = drawn; art[n] = p['a']; continue
            if key not in seen: seen[key] = SLOTS[len(pictures)]; art[n] = p['a']; pictures.append(drawn)
            line.append((seen[key], hold))
        assert sum(h for _, h in line) < 24; times[blade, name] = line
    before = subprocess.run(['git', '-C', ROOT, 'show', OLD + ':knight_weapons.blood'], capture_output=True, text=True, check=True).stdout if len(done) < 7 else ''
    was = re.findall(r'(?m)^ +(?:part|lit)\(.*\n', before[before.index('fn arcs() ->'):]) if before else []; winds = [int(q) for q in re.findall(r'(?m)^ +cut\("\w+", (\d+),', before)]
    for b, blade in enumerate(B):
        for m, name in enumerate(M.NAMES):
            if blade in M.MOVES or blade == 'match': continue
            i = b * 5 + m; line = [(255, 0 if blade == 'pin' else winds[i])] * (winds[i] > 0 and blade != 'pin')
            for k in range(3):
                n = re.search(r'\w+, (\w+),', was[i * 3 + k])[1]; line.append((SLOTS[len(pictures)], 3)); pictures.append(lower(was[i * 3 + k], 4) if blade == 'needles' and m < 2 else was[i * 3 + k])
                if n not in art: art[n] = np.array([[' .123'.index(c) - 1 for c in l.strip()] for l in re.search(r'const ' + n + r': str = """\n(.*?)\n +"""', before, re.S)[1].split('\n')])
            times[blade, name] = line
    wind = lambda blade, name: M.MOVES[blade][name].wind if blade in M.MOVES else winds[B.index(blade) * 5 + M.NAMES.index(name)] if blade not in ('match', 'pin') else 0
    print(len(pictures), 'pictures,', len(names), 'poses,', len(anims), 'animations')
    pictures += pictures[-1:] * (105 - len(pictures))
    dashes = [dashes.get(q, pictures[-1]) for q in range(134, 138)]; rows = pictures[:30] + his[:15] + pictures[30:105] + his[15:] + dashes + pictures[105:]; i = s.index('fn arcs() -> Vec<Part> {'); j = s.index('\n}\n', i)
    s = s[:i] + 'fn arcs() -> Vec<Part> {\n    [\n' + ''.join(rows) + '    ]' + s[j:]
    marked = [b for b in B if b in done and b in M.MARKS]; art.update(('MARK_' + b.upper(), M.marks_of(b)) for b in marked)
    i = s.index('fn marks() ->'); s = s[:i] + re.sub(r'for text in \[.*?\] \{', 'for text in [%s] {' % ', '.join('MARK_' + b.upper() if b in marked else '""' for b in B), s[i:], count=1)
    s = s.replace('// ---- the tables ----\n', MARK + '\n' + '\n'.join(text(k, v) for k, v in art.items()) + '\n' + END + '\n// ---- the tables ----\n', 1)
    if 'hammer' in done: s = hang(s, M, 'HAMMER', M.bell(10, 5.5))
    i = s.index('pub fn strokes() -> Vec<Stroke> {'); j = s.index('\n}\n', i); rows = []
    for blade in B:
        for name in M.NAMES:
            rows.append('        Stroke { wind: %d, pictures: [%s] },   // %s %s\n' % (wind(blade, name), ', '.join('(%d, %d)' % q for q in times.get((blade, name), [])), blade, name))
    for (blade, name), _ in sorted(M.MORE.items(), key=lambda q: q[1]): rows.append('        Stroke { wind: 0, pictures: [%s] },   // %s %s\n' % (', '.join('(%d, %d)' % q for q in times.get((blade, name), [])), blade, name))
    s = s[:i] + 'pub fn strokes() -> Vec<Stroke> {\n    [\n' + ''.join(rows) + '    ]' + s[j:]
    open(path, 'w').write(s)

def lower(row, n):
    """An old picture's line, moved down: the needles' two low stabs reach a crouching crawler."""
    return re.sub(r'(, -?\d+, )(-?\d+)(, \[.*)', lambda m: m[1] + str(int(m[2]) + n) + re.sub(r', (-?\d+)\)', lambda q: ', %d)' % (int(q[1]) + n), m[3]), row)
def hang(s, M, name, shape):
    """The same shape as in its strokes, smaller, for what his hand holds between them. It hangs no lower than the old picture did."""
    for i, (ang, _) in enumerate(HELD):
        n = 'HELD_%s_%d' % (name, i); row = re.search(r'part\(STEEL, ' + n + r', (-?\d+), (-?\d+), .*\)', s); ink = re.search('const ' + n + r': str = """\n(.*?)\n    """\n', s, re.S); low = int(row[2]) + len(ink[1].split('\n'))
        p = M.Pic(); p.thing(shape, (0, 0), ang, 90 < ang < 270); p.steel[M.OY + low:] = 0; q = M.pack(p); assert len(q['spots']) <= 5
        s = s.replace(row[0], 'part(STEEL, %s, %d, %d, %s)' % (n, q['x'], q['y'], spots(t[:2] for t in q['spots']))).replace(ink[0], text(n, q['a']))
    return s
def strip(s):
    """The file without what was written into it before: the pictures between the marks, and the lines marked as ours in its lists."""
    s = re.sub(re.escape(MARK) + '.*?' + re.escape(END) + '\n', '', s, flags=re.S); return re.sub(re.escape(OURS) + '.*?(?=    \\]\n\\})', '', s, flags=re.S)
OURS = '        // The seven blades\', drawn by work/art/draw/blade_moves.py, to the end.\n'
def into(s, head, rows):
    """Rows added at the end of the list a function returns."""
    i = s.index(head); j = s.index('    ]\n}\n', i); return s[:j] + OURS + rows + s[j:]
