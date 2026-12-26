"""All five bosses, ready to write out or to read back from the compiled bytes."""
import importlib, os
from boss_rig import *
from kit import Pic
NAMES = ['worm', 'bell', 'drain', 'moth', 'snuffer']
TITLES = ['the Thorn worm', 'the great bell', 'the drain', 'the great moth', 'the Snuffer']
HOT = [(6, 1, 2), (28, 4, 5), (31, 27, 20)]
WHITE = [(20, 20, 22), (31, 31, 31), (31, 31, 31)]
def module(n): return importlib.import_module('boss_' + n)
def build(n):
    m = module(n); b = m.build(); b.pals = [m.PAL[0], HOT, m.PAL[1]]; b.back_pals = {'drain': lambda: [m.MOUTH], 'snuffer': lambda: [m.CLOAK, m.EMBER] + [c for _, c in m.LIGHTS]}.get(n, lambda: [])()
    if n == 'snuffer': b.pals.append(m.PAL[3]); b.walls = b.walls + [('answer', m.answer(), None)]
    return b
def wall_ids(b, pose):
    """The background a pose wants: above half health, below it. 255 leaves things alone, 254 clears it away."""
    n = [w[0] for w in b.walls]; q = b.poses[pose]['wall']
    if not q: return 255, 255
    if q == 'none': return 254, 254
    return n.index(q), n.index(q + '_2') if q + '_2' in n else n.index(q)
def second(b, name): return (lambda y: b.name == 'snuffer' and name.endswith('_2') and y >= 6)   # rows that wear the second background palette
def rows(b):
    """Every number of the tables, as lists."""
    t = Table(b); first = {}; at = 0
    for s in t.need: first[s] = at; at += t.need[s]
    spare = {}
    for i in t.whole: spare[i] = at; at += t.need[t.parts[i]['slot']]
    wide = {}
    for row in t.poses:
        for i, (_, _, p, _) in enumerate(row):
            if p != NONE:
                for k in range({0: 1, ALONG: 4, HEADING: 5}[t.parts[i]['turn']]):
                    for h in ((0, t.look) if t.look else (0,)):
                        if p + k + h < len(t.pics): wide[i] = max(wide.get(i, 0), int(line_of(t.pics[p + k + h]['spots']).max()))
    parts = [[p['parent'], p['x'], p['y'], p['how'], p['lag'], p['mx'], p['my'], p['turn'], p['to'], p['lag2'], first[p['slot']], spare.get(i, 255), t.need[p['slot']], wide[i], p['slot'], 0] for i, p in enumerate(t.parts)]
    poses = [[int(v) for q in row for v in q] for row in t.poses]
    moves = {n: [[*map(int, s), *wall_ids(b, s[0])] for s in m] for n, m in t.moves.items()}
    return t, parts, poses, moves, at
class Compiled(Table):
    """The same numbers a Player needs, read from build/boss.rom the way the engine will."""
    def __init__(s, b, i):
        s.rom = open('../build/boss.rom', 'rb').read(); T = {l.split()[0]: tuple(map(int, l.split()[1:])) for l in open('../build/boss.txt')}; at, bk = T[f'boss_{i}']; rd = lambda a, n, k=bk: s.rom[k * 0x4000 + a - 0x4000:][:n]; w = lambda q, k: q[k] | q[k + 1] << 8; sg = lambda v: v - 256 if v > 127 else v; s16 = lambda v: v - 65536 if v > 32767 else v
        h = rd(at, 32); np_, no_ = h[0], h[1]; s.fixed, s.look, s.walks = h[2], h[3], h[4]; s.whole = [k for k in range(16) if w(h, 5) >> k & 1]; s.order = list(rd(w(h, 16), no_)); s.tiles = h[22]
        s.parts = [dict(parent=q[0], x=sg(q[1]), y=sg(q[2]), how=q[3], lag=q[4], mx=q[5], my=q[6], turn=q[7], to=q[8], lag2=q[9], first=q[10], spare=q[11], need=q[12], wide=q[13], slot=q[14], name=b.parts[k]['name']) for k, q in ((k, rd(w(h, 8) + k * 16, 16)) for k in range(np_))]
        s.poses = [[(sg(q[k * 4]), sg(q[k * 4 + 1]), q[k * 4 + 2], q[k * 4 + 3]) for k in range(np_)] for q in (rd(w(h, 10) + j * np_ * 4, np_ * 4) for j in range(len(b.poses)))]
        s.names = [p['name'] for p in b.poses]; s.wall = [p['wall'] for p in b.poses]; s.cues = b.cues; s.moves = {}; s.moves_walls = {}
        for k, n in enumerate(b.moves):
            a = w(rd(w(h, 12) + k * 2, 2), 0); q = [rd(a + 1 + j * 16, 16) for j in range(rd(a, 1)[0])]; s.moves[n] = [(r[0], r[1], s16(w(r, 2)), s16(w(r, 4)), s16(w(r, 6)), r[8], w(r, 9), w(r, 11), r[13]) for r in q]; s.moves_walls[n] = [(r[14], r[15]) for r in q]
        s.pics = []
        for k in range(h[7]):
            q = rd(w(h, 14) + k * 12, 12); l = rd(w(q, 5), q[3] * 2); r = np.frombuffer(rd(w(q, 1), q[3] * 32, q[0]), np.uint8).reshape(q[3], 16, 2); bit = np.unpackbits(r, axis=2).reshape(q[3], 16, 2, 8); assert w(q, 1) % 16 == 0
            sp = [(sg(l[j * 2 + 1]), sg(l[j * 2])) for j in range(q[3])]; s.pics.append(dict(tiles=list(bit[:, :, 0] | bit[:, :, 1] << 1), spots=sp, y=min(y for _, y in sp), pal=q[4], box=(sg(q[7]), sg(q[8]), q[9], q[10]), name=b.pics[k]['name']))
        s.slots(); s.walls = []
        for k in range(h[25]):
            q = rd(w(h, 18) + k * 8, 8); r = np.unpackbits(np.frombuffer(rd(w(q, 1), q[3] * 16, q[0]), np.uint8).reshape(q[3], 8, 2), axis=2).reshape(q[3], 8, 2, 8); px = r[:, :, 0] | r[:, :, 1] << 1; mp = rd(w(q, 4), q[6] * q[7] * 2, q[0]); a = np.zeros((q[7] * 8, q[6] * 8), np.uint8); sec = np.zeros((q[7], q[6]), int)
            for y in range(q[7]):
                for x in range(q[6]):
                    n, f = mp[(y * q[6] + x) * 2:][:2]
                    if n == 255: sec[y, x] = -1; continue
                    v = px[n]; v = v[:, ::-1] if f & 32 else v; v = v[::-1] if f & 64 else v; a[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = v; sec[y, x] = f & 7
            s.walls.append((a, sec, q[3]))
        n = 3 + (b.name == 'snuffer') + h[23]; c = rd(w(h, 20), n * 8); c = [c[j] | c[j + 1] << 8 for j in range(0, n * 8, 2)]; s.colours = [[(v & 31, v >> 5 & 31, v >> 10) for v in c[j * 4 + 1:j * 4 + 4]] for j in range(n)]
def table(b):
    """For the scenes: the compiled rig if ROM=1, else the drawings. Pictures added after `build` (called flies) follow the boss's own."""
    if not os.environ.get('ROM'): return Table(b)
    i = NAMES.index(b.name); t = Compiled(b, i); t.pics += [p for p in b.pics[len(t.pics):]]; return t
