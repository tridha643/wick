"""Fits every weapon picture into sprites that share the screen with the hero's own, at most six on a line."""
from arms import *
import export_hero as E
from fighter import A, F, AIRBORNE
MOVE = ['first', 'second', 'heavy', 'up', 'down']
ROWS = E.ANGLES; NR = len(ROWS)

def seen(anim, tick):
    """The hero's frame at a moment of an animation; it holds its last."""
    for n, h in A[anim][2]:
        if tick < h: return n
        tick -= h
    return n
def under_it(n, mood, others=True):
    """Sprites on each line from the hero's frame and the tallest of its flames."""
    l = sum((E.line_of(q[-1]) for q in E.frames[n][1]), np.zeros(160, int))
    if mood and E.flame_at(n):
        l = l + np.max([E.line_of(E.flames[mood, i, z][3], E.flame_at(n)[1]) for i in range(len(E.MOODS[mood][0])) if mood != 'roll' or i == int(n[-1]) - 1 for z in E.SIZES], 0)
    return l
def cover(a):
    """More packings than the hero uses: each column may slide on its own."""
    return E.ways(a, 0, 0)
def choose(a, x, y, bases):
    ws = E.ways(a, x, y); return min(ws, key=lambda w: (max(int((b + E.line_of(w)).max()) for b in bases), len(w), int(E.line_of(w).max())))

# ---- arcs ----
arcs = {}; over = {}
for n in range(8):
    for m, q in enumerate(SETS[n]()):
        an = MOVES[n][m]
        for i, (p, x, y) in enumerate(q):
            a, cx, cy = E.crop(p.a); t0 = STARTS[an] + i * 3
            bases = [under_it(f, A[an][0]) for f in {seen(an, t) for t in range(t0, t0 + 3)}]
            if m < 2: bases += [under_it(f, 'swing') for f in {seen(('air_a', 'air_b')[m], t) for t in range(i * 3, i * 3 + 3)}]
            for dx, dy in ((0, 0), (0, -1), (0, 1), (0, -2), (0, 2), (1, 0), (0, -3), (0, 3), (0, -4), (0, 4)):             # a pixel or two up or down, if that saves a sprite on the line
                w = choose(a, x + cx + dx, y + cy + dy, bases); k = max(int((b + E.line_of(w)).max()) for b in bases)
                if (dx, dy) == (0, 0): first = (k, w)
                if k <= 7: break
            else: dx = dy = 0; k, w = first
            arcs[n, m, i] = (a, x + cx + dx, y + cy + dy, w)
            if k > 6: over[BLADES[n], MOVE[m], i + 1] = (k, int(E.line_of(w).max()), a.shape)
# ---- held ----
MINE = {n: {'slash_a', 'slash_b', 'slash_c', 'quick_a', 'quick_b', 'thrust', 'up', 'down'} - set(MOVES[n]) for n in range(8)}
def when(n):
    """Every (frame, mood) in which this blade is seen in the hand: not while its arc shows, nor in a move it never makes."""
    out = set()
    for an, (mood, _, st) in A.items():
        if an in MINE[n]: continue
        t0 = STARTS.get(an, 99); t0 = 0 if an in ('air_a', 'air_b') else t0; t = 0
        for f, h in st:
            if any(not t0 <= k < t0 + 9 for k in range(t, t + h)): out.add((f, mood))
            t += h
    return out
lowest = {}                                                               # how far below the hand each row may reach before the floor
for f in F:
    for key, at in E.grips(f):
        if not f.startswith(AIRBORNE): lowest[key] = min(lowest.get(key, 99), -1 - at[1])
held_ = {}
for n in range(8):
    opts = []; on = when(n)
    for r, key in enumerate(ROWS):
        a = np.zeros((48, 48), np.uint8)
        room = lowest.get(key, 99); slip = 0
        while n and slip < 7 and max(y for (_, y) in held(n, key[0], slip)) > room: slip += 1
        for (x, y), c in held(n, key[0], slip).items(): a[y + 24, x + 24] = c
        if lowest.get(key, 99) < 23: a[24 + lowest[key] + 1:] = 0
        a, x, y = E.crop(a); opts.append((a, x - 24, y - 24, sorted(E.ways(a, x - 24, y - 24), key=len)))
    pick = [0] * NR; base = {q: under_it(*q) for q in on}
    def load(q): return int((base[q] + sum((E.line_of(opts[ROWS.index(k)][3][pick[ROWS.index(k)]], at[1]) for k, at in E.grips(q[0])), np.zeros(160, int))).max())
    for _ in range(3):
        for r, key in enumerate(ROWS):
            qs = [q for q in on if key in [k for k, _ in E.grips(q[0])]]
            if not qs: continue
            def cost(c): pick[r] = c; return (sum(max(0, load(q) - 6) for q in qs), len(opts[r][3][c]), c)
            pick[r] = min(range(len(opts[r][3])), key=cost)
    for r in range(NR): held_[n, r] = (*opts[r][:3], opts[r][3][pick[r]])
    for q in on:
        if load(q) > 6: over[BLADES[n], 'held', q] = load(q)
guns_ = {}
for n in range(8):
    for r, k in enumerate(E.GUNN):
        q, (gx, gy) = gun(n, k); a, x, y = E.crop(q); x -= gx; y -= gy; b = None
        fs = [(f, F[f].hand, mood) for an, (mood, _, st) in A.items() for f, _ in st if E.gun_of(f) == k]
        for w in E.ways(a, x, y):
            c = max(int((under_it(f, md) + E.line_of(w, at[1])).max()) for f, at, md in fs)
            if b is None or (c, len(w)) < b[:2]: b = (c, len(w), w)
        guns_[n, r] = (a, x, y, b[2])
        if b[0] > 6: over[EMBERS[n], 'gun', k] = b[0]
if __name__ == '__main__':
    for k, v in over.items(): print(k, v)
    print('sprites: arc', max(len(v[3]) for v in arcs.values()), 'held', max(len(v[3]) for v in held_.values()), 'gun', max(len(v[3]) for v in guns_.values()))
