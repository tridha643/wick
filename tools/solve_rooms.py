#!/usr/bin/env python3
"""Proves that every room in knight_pool.blood can be crossed, both ways round, and never traps anybody.

  python3 tools/solve_rooms.py [part of a name ...] [-v]

Movement is played out pixel by pixel in reach.c, which is compiled on first use. For each room and its mirror image:
  * enter to leave and leave to enter, with only the abilities `needs` lists, and to and from the side door with
    `side_needs` as well; every pick-up, cache, lamp and lever from every place anyone can be;
  * every place the best imaginable player can get into, with no abilities, the dash, or all of them, has a way out;
  * all of that before and after each breakable, lever and web has been used, in every combination that can happen;
  * locks on doors, prizes and shrine caches: dash against the starting kit, other locks against every
    other ability. Report where two air jumps can substitute for CLING;
  * the rules in the file's header: sizes, doorways, creatures' footing and distance, spawns, waves.
"""
import copy, ctypes, hashlib, itertools, os, re, subprocess, sys, tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
POOL = os.environ.get('POOL', os.path.join(ROOT, 'knight_pool.blood'))
LEFT, RIGHT, UP, DOWN, NO_SIDE = 0, 1, 2, 3, 0xFF
SIDES = ['LEFT', 'RIGHT', 'UP', 'DOWN']
DASH, CLING, WINGS, FLARE = 1, 2, 4, 8
KINDS = 'FIGHT AMBUSH FORK TREASURE TRIAL LAMP ENTRANCE SHRINE BOSS REST CHANDLER CHASE CROSSING OPENING'.split()
AREAS = 'HUB ROOTWELL BELFRY CISTERN MOTHWOOD HALL'.split()
WALKERS, FLIERS, HANGERS = set('chxskaqrCHXSKAQR'), set('fwFW'), set('dpDP')
CREATURES = WALKERS | FLIERS | HANGERS | set('eE')
TOUGH = {c for c in CREATURES if c.isupper()}
SPAWNS = CREATURES | set('LG$*obB!N')
THINGS = set('L$*!NG')
KNOWN = set('#.-^v=~%|:ui') | SPAWNS
AIR, LEDGE, HAZARD, WATER, STICKY, ROCK, SLICK = range(7)
LOW, HANG, EXIT = 4096, 8192, 8192 + 131072
NODES = EXIT + 4
# Pick-ups, forms (area, room) -> abilities, that are meant to be out of reach without them. Read from the file.


class Room:
    def __init__(s, name, area, kind, enter, leave, grid):
        s.name, s.area, s.kind, s.enter, s.leave, s.g = name, area, kind, enter, leave, grid
        s.alternate = NO_SIDE
        s.side, s.needs, s.side_needs, s.mirror, s.waves, s.extra, s.flipped = NO_SIDE, 0, 0, True, '', 0, False
        s.about = ''

    @property
    def w(s): return len(s.g[0])
    @property
    def h(s): return len(s.g)

    def flip(s):
        r = Room(s.name, s.area, s.kind, *[{LEFT: RIGHT, RIGHT: LEFT}.get(d, d) for d in (s.enter, s.leave)], [q[::-1] for q in s.g])
        r.alternate = {LEFT: RIGHT, RIGHT: LEFT}.get(s.alternate, s.alternate)
        r.side = {LEFT: RIGHT, RIGHT: LEFT}.get(s.side, s.side)
        r.needs, r.side_needs, r.mirror, r.extra, r.flipped, r.about = s.needs, s.side_needs, s.mirror, s.extra, True, s.about
        r.waves = '/'.join(' '.join(f'{o[0]}{s.w - 1 - int(o[1], 16):x}{o[2]}' for o in w.split()) for w in s.waves.split('/') if w)
        return r

    def door(s, side):
        """Open cells of one edge."""
        if side in (LEFT, RIGHT):
            x = 0 if side == LEFT else s.w - 1
            return [(x, y) for y in range(s.h) if s.g[y][x] not in '#~|:%=']
        y = 0 if side == UP else s.h - 1
        return [(x, y) for x in range(s.w) if s.g[y][x] not in '#~|:%=']


def load(path=None):
    """All playable rooms in ROM order, including the opening before the later additions."""
    text = open(path or POOL).read()
    names = {**{k: i for i, k in enumerate(SIDES)}, 'NO_SIDE': NO_SIDE, 'DASH': 1, 'CLING': 2, 'WINGS': 4, 'FLARE': 8, '0': 0}
    bits = lambda t: sum(names[p.strip()] for p in t.split('+'))
    rooms = []
    found = re.finditer(r'((?:[ \t]*//[^\n]*\n)*)[ \t]*room\((\w+), (\w+), "([^"]+)", (\w+), (\w+), """(.*?)"""\)((?:\s*\.\w+\([^)]*\))*)', text, re.S)
    split = text.index('pepper.knight_rooms.slice()')
    before = 0
    for m in found:
        if m.start() < split: before += 1
        about, area, kind, name, enter, leave, grid, calls = m.groups()
        r = Room(name, AREAS.index(area), KINDS.index(kind), names[enter], names[leave], grid.split())
        r.about = ' '.join(l.strip().lstrip('/').strip() for l in about.splitlines()).strip()
        for call, given in re.findall(r'\.(\w+)\(([^)]*)\)', calls):
            if call == 'door': side, need = given.split(','); r.side, r.side_needs = names[side.strip()], bits(need)
            elif call == 'also_enter': r.alternate = names[given]
            elif call == 'takes': r.needs = bits(given)
            elif call == 'waves': r.waves = given.strip('"')
            elif call == 'one_way_round': r.mirror = False
            else: raise SystemExit(f'{name}: unknown call .{call}')
        rooms.append(r)
    beyond = {}
    for name, need in re.findall(r'\("([^"]+)", ([A-Z_ +]+)\),?[^\n]*// beyond', text): beyond[name] = bits(need)
    for r in rooms: r.extra = beyond.get(r.name, 0)
    # A fourth doorway, only in the Crossing and rest rooms.
    r4 = dict(re.findall(r'\("([^"]+)", (LEFT|RIGHT|UP|DOWN)\),?[^\n]*// fourth', text))
    for r in rooms: r.fourth = names[r4[r.name]] if r.name in r4 else None
    rooms[before:before] = opening()
    return rooms


def opening():
    """The first run's five rooms, from knight_rooms.blood."""
    text, out = open(os.path.join(ROOT, 'knight_rooms.blood')).read().split('pub fn yard()')[0], []
    for name, left, right, grid, waves in re.findall(r'Room \{ name: "([^"]+)", area: 0,[^\n]*?left: "([^"]*)", right: "([^"]*)"[^\n]*?grid: "([^"]+)"(?:, waves: "([^"]+)")? \}', text):
        r = Room(name, 0, KINDS.index('OPENING'), LEFT if left else RIGHT, RIGHT if right and left else NO_SIDE, grid.split())
        r.waves, r.mirror, r.fourth = waves, False, None
        out.append(r)
    return out


_lib = None
def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, 'reach.c')
        out = os.path.join(tempfile.gettempdir(), f'wick-reach-{os.getuid()}-{hashlib.sha1(open(src, "rb").read()).hexdigest()}.so')
        if not os.path.exists(out):
            subprocess.check_call(['cc', '-O2', '-shared', '-fPIC', '-o', out + f'.{os.getpid()}', src]); os.rename(out + f'.{os.getpid()}', out)
        _lib = ctypes.CDLL(out)
    return _lib


class Space:
    """One room in one state, with one set of abilities."""
    def __init__(s, r, can, broken=frozenset(), lever=False, shut=False, careful=True, quick=False, onfoot=False):
        s.r, s.can = r, can
        burnt = can & FLARE
        doors = {c for d in range(4) for c in r.door(d)}
        cells, marks = bytearray(), bytearray()
        for y in range(r.h):
            for x in range(r.w):
                c = r.g[y][x]
                # The bake gives the rock above a doorway no grip.
                if c == '#' and x in (0, r.w - 1) and any(row[x] == '.' for row in r.g[y + 1:y + 7]):
                    c = '~'
                cells.append(SLICK if shut and (x, y) in doors else ROCK if c == '#' else SLICK if c == '~' else LEDGE if c == '-' else HAZARD if c in '^v'
                             else (AIR if (x, y) in broken else ROCK) if c == '=' else SLICK if c == '|' else (AIR if lever else SLICK) if c == ':'
                             else (AIR if burnt else SLICK) if c == '%' else (AIR if lever else WATER) if c in 'ue' else (AIR if burnt else STICKY) if c == 'i' else AIR)
                marks.append((c in '^obdpDP') + 2 * (c == 'o'))
        s.cells = bytes(cells)
        s.L = lib()
        short = 8 * ((r.needs | r.side_needs | r.extra) & ~can & DASH)      # knight.blood's `short_leap`
        s.L.setup(s.cells, bytes(marks), r.w, r.h, can & 7 | short, int(careful), int(quick), int(onfoot))

    def footing(s):
        buf = (ctypes.c_int * HANG)()
        n = s.L.footing(buf)
        return buf[:n]

    def arrivals(s, side):
        """Where someone coming in through a doorway first stands, and complaints about it."""
        r, door, bad = s.r, s.r.door(side), []
        buf = (ctypes.c_int * NODES)()
        if side in (LEFT, RIGHT):
            row = max(y for _, y in door)
            px = 1 if side == LEFT else (r.w - 1) * 16 - 1
            if not s.L.can_stand(px, row * 16): return [], ['no footing just inside the ' + SIDES[side].lower() + ' doorway']
            return [row << 8 | px], bad
        out = set()
        lo, hi = min(x for x, _ in door) * 16 - 3, max(x for x, _ in door) * 16 + 3
        for px in range(max(0, lo), hi + 1, 3):
            n = s.L.arrive(px, 7, 0, buf) if side == UP else s.L.arrive(px, (r.h - 1) * 16 - 1, -59, buf)
            here = {buf[i] for i in range(n)} - {EXIT + side}
            here = {n for n in here if n < HANG}
            if not here: bad.append(f'arriving by the {SIDES[side].lower()} doorway at x {px} lands nowhere')
            out |= here
        return sorted(out), bad

    def explore(s, starts):
        seen = (ctypes.c_ubyte * NODES)()
        s.L.explore((ctypes.c_int * len(starts))(*starts), len(starts), seen)
        return bytes(seen)

    def back(s, goals):
        seen = (ctypes.c_ubyte * NODES)()
        s.L.backward((ctypes.c_int * len(goals))(*goals), len(goals), seen)
        return bytes(seen)

    def flood(s, starts, fine=0):
        seen = (ctypes.c_ubyte * NODES)()
        s.L.flood((ctypes.c_int * len(starts))(*starts), len(starts), -1, 0, 0, seen, fine)
        return bytes(seen)


def spot(n):
    if n >= EXIT: return SIDES[n - EXIT]
    if n >= HANG: n -= HANG; return f'wall ({(n & 255) / 16:.1f},{(n >> 8 & 255) / 16:.1f})'
    return f'({(n & 255) / 16:.1f},{n >> 8 & 15}{" low" if n >= LOW else ""})'


def near(n, x, y, reach=12):
    """Standing at n, the hero's body is on cell (x, y), or within `reach` pixels of it."""
    px, row = n & 255, n >> 8 & 15
    return abs(px - x * 16) <= reach and row in (y, y + 1)


def hits(n, r, cells):
    """Standing or crouched at n, a side slash, a jump and a down slash, or a roll breaks one of these cells."""
    px, py = n & 255, (n >> 8 & 15) * 16
    probes = [(px + 13, py + 5), (px + 2, py + 5)]
    if n < LOW:
        # A jump and an up slash: the ceiling may be two or three cells above the feet.
        x, y = (px + 8) >> 4, py >> 4
        if y >= 2: probes.append((px + 8, py - 32))
        if y >= 3 and r.g[y - 2][x] not in '#~=': probes.append((px + 8, py - 48))
    if n < LOW: probes += [(px + 24, py + 8), (px - 9, py + 8), (px + 24, py - 4), (px - 9, py - 4), (px + 4, py + 16), (px + 11, py + 16)]
    return any((a >> 4, b >> 4) in cells for a, b in probes)


def groups(r):
    """Touching breakables count as one."""
    left = {(x, y) for y in range(r.h) for x in range(r.w) if r.g[y][x] == '='}
    out = []
    while left:
        todo, one = [left.pop()], set()
        while todo:
            x, y = todo.pop(); one.add((x, y))
            for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if c in left: left.discard(c); todo.append(c)
        out.append(frozenset(one))
    return sorted(out, key=sorted)


def distance(r, starts):
    """Cells walked or flown from any of `starts`, counting diagonals as one."""
    seen, todo = {c: 0 for c in starts}, list(starts)
    for c in todo:
        for dx, dy in itertools.product((-1, 0, 1), repeat=2):
            n = c[0] + dx, c[1] + dy
            if 0 <= n[0] < r.w and 0 <= n[1] < r.h and n not in seen and r.g[n[1]][n[0]] not in '#~=%': seen[n] = seen[c] + 1; todo.append(n)
    return seen


def clear_arrivals(r):
    """The first five steps of level ground, and the whole fall through a ceiling door."""
    bad = []
    for d, step in ((LEFT, 1), (RIGHT, -1)):
        door = r.door(d)
        if not door: continue
        x, y = door[-1]
        if y == r.h - 1: continue  # corner, reported by the doorway checks
        for n in range(1, 6):
            x += step
            if r.g[y][x] in '#~=%' or r.g[y+1][x] not in '#~=-': break
            if r.g[y][x] in CREATURES:
                bad.append(f'{r.g[y][x]} is {n} steps from {SIDES[d]}')
    falling = set()
    for x, _ in r.door(UP):
        for y in range(r.h):
            if r.g[y][x] in '#~=-': break
            falling.update((u, y) for u in range(max(0, x-2), min(r.w, x+3)))
    for x, y in sorted(falling):
        if r.g[y][x] in CREATURES:
            bad.append(f'{r.g[y][x]} at {x},{y} beside a drop')
    return bad


def pockets(r):
    """Every standing place must lead out without a roll or a special drop through a shelf."""
    can = r.needs | (DASH if r.area > 1 else 0)
    doors = [EXIT + d for d in (r.enter, r.leave) if d != NO_SIDE]
    # A slash can open a brittle wall. Test both sides of it, including the hidden cache.
    broken = frozenset(c for group in groups(r) for c in group)
    for quick in (True, False):
        s = Space(r, can, broken=broken, quick=quick, onfoot=True)
        here = s.footing()
        s.explore(here)
        fine = s.back(doors)
        stuck = [n for n in here if not fine[n]]
        if not stuck: return []
    return [f'needs a roll or drop from {spot(stuck[0])} and {len(stuck)-1} more places']


def rules(r):
    bad = []
    if KINDS[r.kind] == 'OPENING': return clear_arrivals(r)  # structural checks in knight_rooms.blood
    if any(len(q) != r.w for q in r.g): return [f'rows are not all {r.w} wide: ' + ' '.join(f'{i}:{len(q)}' for i, q in enumerate(r.g) if len(q) != r.w)]
    if not (10 <= r.w <= 16 and 8 <= r.h <= 16): bad.append(f'size {r.w}x{r.h}')
    unknown = set(''.join(r.g)) - KNOWN
    if unknown: return bad + [f'unknown letters {unknown}']
    want = {d for d in (r.enter, r.alternate, r.leave, r.side, r.fourth) if d is not None and d != NO_SIDE}
    for d in range(4):
        door = r.door(d)
        if bool(door) != (d in want): bad.append(f'{SIDES[d]} edge ' + ('is open but not declared' if door else 'should be open')); continue
        if not door: continue
        at = [y if d < 2 else x for x, y in door]
        if at != list(range(at[0], at[0] + len(at))): bad.append(f'{SIDES[d]} doorway is broken up'); continue
        if len(at) not in ((2,) if d < 2 else (2, 3)): bad.append(f'{SIDES[d]} doorway is {len(at)} cells')
        if 0 in at or (r.h if d < 2 else r.w) - 1 in at: bad.append(f'{SIDES[d]} doorway is in a corner')
        if any(r.g[y][x] != '.' for x, y in door): bad.append(f'{SIDES[d]} doorway has something in it')
        if d < 2:
            step = 1 if d == LEFT else -1
            for i in range(2):
                if r.g[at[-1] + 1][door[0][0] + step * i] not in '#~': bad.append(f'{SIDES[d]} doorway needs two cells of rock underfoot')
    at = {}
    for y in range(r.h):
        for x in range(r.w):
            if r.g[y][x] in SPAWNS: at.setdefault(r.g[y][x], []).append((x, y))
    total = sum(map(len, at.values()))
    if total > 7: bad.append(f'{total} spawns, a baked room holds 7')
    alive = [(c, x, y) for c, v in at.items() if c in CREATURES for x, y in v]
    if len(alive) > 6: bad.append(f'{len(alive)} creatures at once')
    waves = [[(o[0], int(o[1], 16), int(o[2], 16)) for o in w.split()] for w in r.waves.split('/')] if r.waves else []
    if len(waves) > 3 or any(len(w) > 6 for w in waves): bad.append('too many waves, or more than 6 in one')
    far = distance(r, [c for d in want for c in r.door(d)])
    for c, x, y in alive:
        if far.get((x, y), 99) <= 3: bad.append(f'{c} at {x},{y} is {far[(x, y)]} cells from a doorway')
    if sum(c in TOUGH or c == 'x' for c, _, _ in alive) > 1 + (r.kind == KINDS.index('BOSS')): bad.append('more than one dangerous creature')
    for where, group in [('', alive)] + [(f'wave {i + 1} ', w) for i, w in enumerate(waves)]:
        if where and sum(c in TOUGH for c, _, _ in group) > 1: bad.append(where + 'has more than one tough creature')
        if len({(x, y) for _, x, y in group}) != len(group): bad.append(where + 'puts two creatures in one cell')
        for c, x, y in group:
            if c not in CREATURES: bad.append(where + f'unknown creature {c}'); continue
            if not (0 <= x < r.w and 0 < y < r.h - 1): bad.append(where + f'{c} at {x},{y} is outside'); continue
            if where and r.g[y][x] in '#~=-^v': bad.append(where + f'{c} at {x},{y} is inside {r.g[y][x]}'); continue
            under, over = r.g[y + 1][x], r.g[y - 1][x]
            if c in WALKERS and under not in '#~=-': bad.append(where + f'{c} at {x},{y} has no floor')
            if c in HANGERS and over not in '#~-': bad.append(where + f'{c} at {x},{y} has nothing to hang from')
            if c in HANGERS and any(r.g[y + k][x] in '#~=-^v' for k in (1, 2) if y + k < r.h): bad.append(where + f'{c} at {x},{y} hangs too low')
            if c in 'eE' and not where and 'u' not in r.g[y][max(0, x - 1):x + 2]: bad.append(f'{c} at {x},{y} is not in water')
            if c in 'eE' and under not in '#~=': bad.append(where + f'{c} at {x},{y} has no floor')
    kind = KINDS[r.kind]
    count = len(alive) + sum(map(len, waves))
    if kind == 'FIGHT' and not 4 <= count <= 8: bad.append(f'{count} creatures in a fight')
    if kind == 'AMBUSH' and (len(waves) < 2 or alive): bad.append('an ambush needs two or three waves and nothing before them')
    if kind != 'AMBUSH' and waves: bad.append('waves outside an ambush')
    for k, letter in (('LAMP', 'L'), ('BOSS', 'G'), ('BOSS', 'B'), ('SHRINE', '*'), ('REST', 'L'), ('CHANDLER', '*'), ('TREASURE', '*'), ('TRIAL', '*')):
        if kind == k and letter not in at: bad.append(f'no {letter} in a {k.lower()} room')
    if r.leave == NO_SIDE and kind not in ('CROSSING', 'BOSS', 'OPENING') and not set('*$') & set(at): bad.append('a dead end that pays nothing')
    for c in 'L$*!NG':
        for x, y in at.get(c, []):
            if r.g[y + 1][x] not in '#~-=': bad.append(f'{c} at {x},{y} floats')
    # Coming in must not hurt: nothing sharp straight below a ceiling doorway or beside any doorway.
    for x, y in r.door(UP):
        for yy in range(y, r.h):
            c = r.g[yy][x]
            if c in '^v': bad.append(f'you fall from the UP doorway onto {c}')
            if c in '#~=-^v': break
    for d in want:
        for x, y in r.door(d):
            for dx, dy in itertools.product((-1, 0, 1), repeat=2):
                if 0 <= x + dx < r.w and 0 <= y + dy < r.h and r.g[y + dy][x + dx] in '^v': bad.append(f'something sharp right beside the {SIDES[d]} doorway')
    return bad + clear_arrivals(r)


def escape(r, s, here, on, toggles, levers, need, mine, out, things, can, tag):
    """What goes wrong for somebody at any place in `here`, and which states they can bring about."""
    bad, possible, full = [], set(), len(on) == len(toggles)
    careful = s.explore(here)
    fine = s.back([EXIT + out])
    rest = [t for t in toggles if t not in on]
    can_do = set()
    for t in rest:
        spots = [n for n in range(HANG) if careful[n] and (hits(n, r, t) if t else any(near(n, *c) for c in levers))]
        if spots: possible.add(on | {t}); can_do |= set(spots)
    ways = s.back(sorted(can_do)) if can_do else None
    stuck = [n for n in here if not fine[n] and not (ways and ways[n])]
    if stuck and need[out] & ~can == 0:
        bad.append(f'stuck at {spot(stuck[0])} and {len(stuck) - 1} more' + (f' with {len(on)} of {len(toggles)} opened' if toggles else '') + tag)
    if full:
        backs = {d: s.back([EXIT + d]) for d in mine}
        for a in mine:
            first, _ = s.arrivals(a)
            for b in mine:
                if a != b and first and not all(backs[b][n] for n in first): bad.append(f'no way {SIDES[a]} to {SIDES[b]}' + tag)
        for d in mine:
            lost = [n for n in here if not backs[d][n]]
            if lost: bad.append(f'{SIDES[d]} cannot be reached from {spot(lost[0])} and {len(lost) - 1} more' + tag)
        for c, x, y in things:
            by = [n for n in range(HANG) if careful[n] and near(n, x, y, 22 if c == '$' else 12)]
            if c == '$' and KINDS[r.kind] == 'OPENING':
                # Also try an up slash from below, even if some starting
                # points can reach the shelf directly (Needle Pit).
                for xx in range(max(0, x - 1), min(r.w, x + 2)):
                    n = ((y + 5) << 8) | (xx * 16)
                    if y + 5 < r.h and careful[n] and all(r.g[yy][xx] in '.-$' for yy in range(y, y + 6)):
                        by.append(n)
            ok = s.back(by) if by else None
            if c == '$' and r.extra & ~can and not by: continue
            if not by: bad.append(f'{c} at {x},{y} is out of reach' + tag)
            elif not all(ok[n] for n in here): bad.append(f'{c} at {x},{y} cannot be reached from everywhere' + tag)
    return bad, possible


def prove(r):
    if r.alternate != NO_SIDE:
        # The unused entrance is solid. Check each choice with that wall in place.
        bad, notes = [], []
        for enter, closed in ((r.enter, r.alternate), (r.alternate, r.enter)):
            t = copy.copy(r)
            t.enter, t.alternate, t.g = enter, NO_SIDE, r.g.copy()
            for x, y in r.door(closed):
                # The shut cells have no grip. The rock above was baked before the door closed.
                for row in range(max(0, y - 6) if closed < 2 else y, y + 1):
                    if row == y or r.g[row][x] == '#':
                        t.g[row] = t.g[row][:x] + '~' + t.g[row][x + 1:]
            errors, info = prove(t)
            bad.extend(f'from {SIDES[enter]}: {e}' for e in errors)
            notes.extend(info)
        return bad, notes
    if any(':' in q for q in r.g) and not any('!' in q for q in r.g):
        # Gates the run opens: the room must work with them shut and with them open.
        out = [], []
        for text in ('~', '.'):
            t = copy.copy(r); t.g = [q.replace(':', text) for q in r.g]
            if text == '~': t.g = [''.join('.' if c == '*' and '~' in q[max(0, x - 1):x + 2] else c for x, c in enumerate(q)) for q in t.g]
            for a, b in zip(out, prove(t)): a.extend(b)
        return out
    bad, notes = [], []
    parts = groups(r)
    lever = any('!' in q for q in r.g)
    webs = any('%' in q for q in r.g)
    doors = [d for d in (r.enter, r.leave, r.side, r.fourth) if d is not None and d != NO_SIDE]
    need = {r.enter: 0, r.leave: r.needs}
    if r.side != NO_SIDE: need[r.side] = r.side_needs | r.needs if KINDS[r.kind] != 'FORK' else r.side_needs
    if r.fourth is not None: need[r.fourth] = r.side_needs
    things = [(c, x, y) for y in range(r.h) for x in range(r.w) for c in r.g[y][x] if c in THINGS]
    levers = {(x, y) for c, x, y in things if c == '!'}
    toggles = parts + ([None] if lever else [])  # None is the lever
    out = r.leave if r.leave != NO_SIDE else r.enter

    def state(on): return dict(broken=frozenset(c for t in on if t for c in t), lever=None in on)
    full = frozenset(toggles)

    sets = {r.needs, r.needs | r.side_needs | r.extra, r.needs | DASH, 15}
    if r.kind in (KINDS.index('TREASURE'), KINDS.index('TRIAL')): sets = {s | r.needs for s in sets}
    for can in sorted(sets):
        tag = f' [abilities {can}]'
        mine = [d for d in doors if need[d] & ~can == 0]
        every = set()   # every place anyone can be, over all states that can happen
        order = sorted((frozenset(c) for n in range(len(toggles) + 1) for c in itertools.combinations(toggles, n)), key=len)
        possible = {frozenset()}
        for on in order:
            if on not in possible: continue
            s = Space(r, can, **state(on))
            starts = []
            for d in mine:
                got, wrong = s.arrivals(d)
                if on == full or not toggles: bad += [w + tag for w in wrong]
                starts += got
            # A state can be entered while standing anywhere the state before allowed.
            starts += [n for n in every if n < LOW and s.L.can_stand(n & 255, (n >> 8) * 16)]
            if not starts: bad.append('nowhere to start' + tag); continue
            # First try fewer launch points from a superset of all the landings.
            # Check every toggle combination, even ones a player may never see.
            all_here = s.footing()
            for use in dict.fromkeys((r.needs, can)):
                wrong, more = escape(r, Space(r, use, quick=True, **state(on)), all_here, on, toggles, levers, need, mine, out, things, can, tag)
                if not wrong and len(more) == len(toggles) - len(on):
                    break
            else:
                s = Space(r, can, **state(on))
                places = s.flood(starts)
                here = [n for n in range(HANG) if places[n]]
                for use in dict.fromkeys((r.needs, can)):
                    wrong, more = escape(r, Space(r, use, **state(on)), here, on, toggles, levers, need, mine, out, things, can, tag)
                    if not wrong: break
                bad += wrong; possible |= more; every.update(here)
                continue
            possible |= more
            every.update(all_here)
        if full not in possible: bad.append('not everything can be opened' + tag)

    if r.waves:
        for can in {r.needs, 15}:
            for on in ([frozenset(), full] if toggles else [full]):
                inside = [n for d in doors if d < 2 for n in [((max(y for _, y in r.door(d))) << 8) | (24 if d == LEFT else (r.w - 2) * 16 - 8)]]
                for quick in (True, False):
                    s = Space(r, can, shut=True, quick=quick, **state(on))
                    here = s.footing() if quick else [n for n, v in enumerate(s.flood(inside)[:HANG]) if v]
                    home = s.explore(inside if quick else here)
                    goal = s.back([inside[0]])
                    lost = [n for n in here if not goal[n]]
                    unreachable = [o for w in r.waves.split('/') for o in w.split() if o[0] in WALKERS
                                   and not any(home[n] and near(n, int(o[1], 16), int(o[2], 16)) for n in range(LOW))]
                    if not lost and not unreachable: break
                if lost and on == full: bad.append(f'doors shut: stuck at {spot(lost[0])} and {len(lost) - 1} more [abilities {can}]')
                for o in unreachable: bad.append(f'doors shut: nobody can get to {o}')

    if KINDS[r.kind] in ('FIGHT', 'AMBUSH'):
        # FEEL.md: something to hit within three seconds of coming in at a run.
        when = (ctypes.c_int * NODES)()
        first = [tuple([o[0], int(o[1], 16), int(o[2], 16)]) for o in r.waves.split('/')[0].split()] if r.waves else [(r.g[y][x], x, y) for y in range(r.h) for x in range(r.w) if r.g[y][x] in CREATURES]
        best = 9999
        for quick in (True, False):
            s = Space(r, 0, quick=quick)
            for start in s.arrivals(r.enter)[0][:1]:
                s.L.fastest(start, 300 * 16, when)
                for c, x, y in first:
                    for n in range(LOW):
                        # A cut reaches a cell and a half to the side; a jump and an up slash, or a hanger coming down, three cells up.
                        if when[n] >= 0 and abs((n & 255) - x * 16) <= 28 and 0 <= (n >> 8) - y <= (3 if c in FLIERS | HANGERS else 1): best = min(best, when[n] // 16 + 12)
            if best <= 180: break
        notes.append(f'first creature after {best / 60:.1f} s')
        if best > 180: bad.append(f'the first creature takes {best / 60:.1f} seconds to reach')

    # The dash is the first gift. Test that lock with the starter air jump,
    # all later locks with every other gift. A second flap may substitute for CLING.
    def opened(can, goal):
        s = Space(r, can, **state(full), careful=False)
        starts = [n for d in doors if d != goal and need[d] & ~can == 0 for n in s.arrivals(d)[0]]
        # The coarse pass has an extra pixel of tolerance around edges.
        # Before the dash also try the fine grid for narrow takeoff windows.
        for fine in ((0, 1) if can == 0 else (0,)):
            seen = s.flood(starts, fine)
            if isinstance(goal, int):
                if seen[EXIT + goal]: return True
            elif any(seen[n] and near(n, *goal) for n in range(HANG)):
                return True
        return False

    locks = [(d, need[d], f'{SIDES[d]} doorway') for d in doors if need[d]]
    for c, x, y in things:
        if c == '*' and r.needs and r.leave == NO_SIDE:
            locks.append(((x, y), r.needs, f'prize at {x},{y}'))
        if c == '$' and r.extra:
            locks.append(((x, y), r.extra, f'cache at {x},{y}'))
    for goal, bits, what in locks:
        for bit in (DASH, CLING, WINGS, FLARE):
            if not (bits & bit) or not opened(0 if bit == DASH else 15 & ~bit, goal): continue
            if bit == CLING and not opened(15 & ~(CLING | WINGS), goal):
                notes.append(f'{what} also opens with both air jumps instead of CLING')
            else:
                bad.append(f'the {what} opens without ability {bit}')
    there = set(''.join(r.g))
    high = r.needs | r.side_needs
    if high & (CLING | WINGS) and there & FLIERS: bad.append('a flier in a room with a wall only an ability climbs')
    if high & WINGS and there & set('hH'): bad.append('a hopper in a room with a wall only wings climb')
    return bad, notes


def prove_opening(r):
    """Check the opening rooms with the Great Lamp gate open."""
    t = copy.copy(r); t.g = [q.replace('|', '.') for q in r.g]
    return prove(t)


def work(r):
    bad = rules(r)
    if not any('rows are' in b or 'unknown letters' in b or 'edge' in b or 'broken up' in b for b in bad):
        more, notes = prove_opening(r) if KINDS[r.kind] == 'OPENING' else prove(r)
        return r.name, r.flipped, bad + more + pockets(r), notes
    return r.name, r.flipped, bad, []


def cached(r):
    """A room that was proven before, by this same solver, needn't be proven again. `--fresh` proves it anyway."""
    key = hashlib.sha1(repr(sorted((k, v) for k, v in vars(r).items() if k != 'about')).encode() + SELF).hexdigest()
    path = os.path.join(tempfile.gettempdir(), f'wick-rooms-{os.getuid()}', key)
    if os.path.exists(path) and '--fresh' not in sys.argv: return r.name, r.flipped, [], [q for q in open(path).read().split('\n') if q]
    done = work(r)
    if not done[2]:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w').write('\n'.join(done[3]))
    return done


SELF = b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('solve_rooms.py', 'reach.c'))


def main():
    asked = [a for a in sys.argv[1:] if a[0] != '-']
    rooms = [r for r in load() if not asked or any(a == AREAS[r.area].lower() if a.upper() in AREAS else a in r.name for a in asked)]
    lib()
    jobs = []
    for r in rooms:
        f = r.flip(); f.fourth = {LEFT: RIGHT, RIGHT: LEFT}.get(r.fourth, r.fourth)
        jobs += [r] + ([f] if r.mirror else [])
    with Pool(2) as pool: results = pool.map(cached, jobs, 1)
    failed, notes = 0, []
    broken = set()
    for name, flipped, bad, note in results:
        if bad: failed += 1
        short = {}
        for b in bad: short.setdefault(b.split(' [ab')[0], b)
        if flipped and name in broken and '-v' not in sys.argv: continue
        if bad: broken.add(name)
        for b in list(short.values())[:99 if '-v' in sys.argv else 7]: print(f'  {name}{" (mirrored)" if flipped else ""}: {b}')
        notes += [f'  note, {name}{" (mirrored)" if flipped else ""}: {n}' for n in note if not flipped or 'CLING' in n]
    print('\n'.join(n for n in notes if '-v' in sys.argv or 'CLING' in n))
    print(f'{len(rooms)} rooms, {len(jobs)} with mirrors: ' + (f'{failed} FAILED' if failed else 'all proven'))
    return failed > 0


if __name__ == '__main__': sys.exit(main())
