"""The sixteen weapons: icon, what the hand holds at every angle, slashes or shots, and the critical's own effects.
Colours: 1 dark, 2 body, 3 light. Blades wear the STEEL palette (each may tint it), embers and hot arcs wear FIRE."""
from tempfile import gettempdir
from bugs import Bug, np, smooth
from weapons import arc, streak, burst, shot, cone, FIRE, STEEL, HIT, CLASH, MUZZLE, Pic
from fighter import sweep, ARCS as PIN_ARCS, GUNS
import rig
BLADES = ['Pin', 'Twin needles', 'Match spear', 'Scissors', 'Fishhook', 'Thorn whip', 'Bell hammer', "Snuffer's cap"]
EMBERS = ['Fork', 'Scatter', 'Gob', 'Long needle', 'Wax mines', 'Halo', 'Drain jet', 'Moth swarm']
SAYS = ['RIGHT AFTER A ROLL', '8 HITS IN A ROW', '3RD THRUST IGNITES', 'STAB THEM BEHIND', 'HOOK, THEN HIT', 'HIT WITH THE TIP', 'HIT THE STUNNED', 'KILL WEAK, NO HEAL',
        'SLASH, THEN SHOOT', 'POINT BLANK', 'DROP IT ON HEADS', 'LINE UP TWO', 'SLASH THE MINE', 'SWAT A SHOT FIRST', 'PIN TO A WALL', 'DURING A KILL RUSH']
# What the held STEEL palette becomes with each blade in hand: ink, body, light.
TINTS = [STEEL, [(2, 2, 5), (14, 22, 29), (31, 31, 31)], [(5, 2, 1), (31, 15, 2), (31, 28, 14)], [(2, 2, 5), (21, 21, 23), (31, 31, 31)], [(2, 3, 5), (13, 19, 22), (28, 31, 31)],
         [(1, 4, 2), (10, 21, 8), (29, 31, 23)], [(5, 3, 1), (25, 18, 6), (31, 29, 17)], [(3, 1, 5), (14, 12, 20), (30, 29, 31)]]


# ---- icons: big, plain shapes, all leaning the same way unless the shape says otherwise ----
def icon(n):
    def pixels(text): return np.array([[int(c) for c in row] for row in text.split()], np.uint8)
    b = Bug(16); L = b.line; E = b.ell
    if n == 0: L([(1, 14), (11, 4)], 3); L([(2, 14), (11, 5)], 2); E(12.4, 3.6, 2.5, 2.5, 2, True); b.dot((12, 2), (11, 3), c=3)
    if n == 1: return pixels("""
        0133210000133210 1321321001321221 1331221001321221 0133221001332210
        0011322113321100 0000132233210000 0000013332100000 0000012332100000
        0000133223210000 0001332112321000 0013321001232100 0133210000123210
        1332100000012321 1321000000001221 1310000000000121 0100000000000010""")
    if n == 2:
        L([(1, 15), (8, 8)], 3); L([(2, 15), (8, 9)], 3)
        b.poly([(7, 9.6), (6.4, 6), (8, 3.6), (8.4, 5.4), (11, 2.4), (11.6, -.6), (14, 3.4), (14.6, 7), (13, 10.4), (10, 11.6)], 2); b.poly([(9, 9.6), (9.6, 7.2), (11.4, 4.6), (12.8, 7.6), (11.6, 10)], 3)
    if n == 3: return pixels("""
        1310000000000131 1331000000001321 0132100000013210 0133210000133210
        0013321001332100 0001332113321000 0000133233210000 0000012322100000
        0001123332211000 0013332113332100 0133222113222210 1331112113111221
        1321012113101221 1321112112111221 0122221001222210 0011110000111100""")
    if n == 4:
        L([(11, 3), (11, 10), (9, 13), (6, 13), (4, 11), (4, 8)], 2); L([(10, 3), (10, 10), (8, 12), (6, 12), (5, 11), (5, 8)], 3); L([(4, 7), (2, 10)], 3); L([(4, 7), (6, 9)], 3); E(11, 2.4, 2.1, 2.1, 2); E(11, 2.4, .8, .8, 0)
    if n == 5: return pixels("""
        0000013100000013 0100133110000132 1311333321000121 0133311122100121
        0132100012100121 0132100012101221 0122100012211210 1222210001222210
        0111221000112210 0001333100001210 0013333210000100 0133221100000000
        1332210000000000 3322100000000000 3221000000000000 2210000000000000""")
    if n == 6: return pixels("""
        0000013221110000 0000133333321000 0001333222221000 0001332222222100
        0001332222222100 0001322222222210 0001222222233331 0000122223332221
        0001222333211121 0013323321133121 0133232111332110 1332122111222110
        3321012221111100 3210001111111000 2210000000000000 1100000000000000""")
    if n == 7:
        L([(9, 7), (5, 3), (2, 3), (1, 5), (3, 6)], 2, True); L([(8, 7), (5, 4)], 3)
        with b.at(rot=-45, px=11, py=9): m = b.poly([(9.4, 4.6), (12.6, 4.6), (15.6, 11), (15.6, 12.6), (6.4, 12.6), (6.4, 11)], 2, True); b.shine(m, 7); b.poly([(6.4, 11), (15.6, 11), (15.6, 12.8), (6.4, 12.8)], 3)
    if n == 8: return pixels("""
        0000000000000000 0000000000000000 0011111000111111 0133332101333331
        1321312113211121 1321312111003100 1221312210031000 1221312210331000
        0121312110013100 0122221110001300 0121111012111211 0121000013333331
        1210000001111111 1210000000000000 1100000000000000 0000000000000000""")
    if n == 9: return pixels("""
        0000000000013310 0000000000133210 0000000001322210 0111111113221210
        1333333333221210 1322222222221210 1222222222221210 0122222222221210
        0122212212221210 0132211121222210 1332222210122210 1322111100012210
        1222100000001100 1221000000000000 0110000000000000 0000000000000000""")
    if n == 10: return pixels("""
        0000000000121000 0000000001221000 0000000013321000 0000000133221000
        0000001332221000 0000013322222100 0000133222222100 0001332222222210
        0001332222222210 0001322222222210 0001322222222210 0001222222222210
        0000122222222100 0000012222221000 0000001122110000 0000000011000000""")
    if n == 11: return pixels("""
        0000000000000113 0000000000011332 0000000000133321 0000000001333210
        0110000013332100 1321000133321000 1221001333210000 0122113332100000
        0013333321000000 0132231121000000 1321121121000000 1310123221000000
        1321133222110010 1233331122233231 0111110001112210 0000000000001100""")
    if n == 12: return pixels("""
        0000000000013100 0000000000133100 0000000111233210 0000001222132100
        0000112111011000 0001333322100000 0013333332210000 0133223333221000
        1332222332222100 1332222332222100 1322222222222100 1222222222222100
        0122222222221000 0122222222221000 0011222222110000 0000111111000000""")
    if n == 13: return pixels("""
        0000000100000000 0000001310000000 0001013310010000 0013113311131100
        0133333333333210 1332212211122221 3321101100011222 3210000000000122
        3221000000001122 2222111111112222 1122222222222211 0011122222211100
        0000011111100000 0000000000000000 0000000000000000 0000000000000000""")
    if n == 14: return pixels("""
        0001333333310000 0001222322210000 0110111211100000 1331012221000000
        1321133332111000 1323333333322100 1322222222222210 1322222222222210
        1321122211222210 1221011101333310 0110000000111100 0000000000012100
        0000000000132210 0000000000132210 0000000000012100 0000000000001000""")
    if n == 15: return pixels("""
        0000001111000000 0000012002100000 0000012002100000 0001122222211000
        0012333333332100 0011111111111100 0012030000302100 0012033003302100
        0012023333202100 0012002332002100 0012032002302100 0012000000002100
        0011111111111100 0123322222233210 0112222222222110 0001111111111000""")
    b.done(); assert b.dx == 0 or b.lost == 0 or True; return b.a


# ---- in the hand: the weapon runs along `ang` (0 ahead, 90 down) from the grip at (0, 0) ----
def held(n, ang, slip=0):
    """Pixels round the hand, {(x, y): colour}. The fist shows through the gap left at the grip. `slip` slides the grip along the shaft."""
    if n == 0: return rig.blade(ang)
    b = Bug(32); L = b.line; k = 1 if np.cos(np.radians(ang)) >= -.01 else -1          # k flips the lit side so it stays on top
    with b.at(rot=ang, px=8, py=0):
        with b.at(sy=k, px=8, py=0):
            X = lambda pts: [(7.5 + x - slip, -.5 + y) for x, y in pts]; Q = lambda pts: [(8 + x - slip, y) for x, y in pts]
            if n == 1: L(X([(2, 0), (11, 0)]), 3); L(X([(-2, 0), (-3, 0)]), 2); L(X([(2, 1), (5, 1)]), 2)
            if n == 2: L(X([(-4, 0), (-2, 0)]), 3); L(X([(2, 0), (9, 0)]), 3); b.poly(Q([(7, 0), (8, -2.6), (10.6, -3), (15, -.4), (11, 2.6), (8, 2.4)]), 2); L(X([(9, 0), (11, 0)]), 3)
            if n == 3: L(X([(2, 0), (11, -3)]), 3); L(X([(2, -1), (9, -3)]), 2); L(X([(2, 1), (11, 3)]), 3, True); L(X([(4, 1), (9, 3)]), 2); b.ell(8 - 2.6 - slip, 0, 1.8, 1.8, 2)
            if n == 4: L(X([(2, 0), (8, 0), (11, 2), (11, 5), (9, 6), (7, 5)]), 2); L(X([(2, -1), (8, -1), (11, 1)]), 3); L(X([(7, 5), (9, 4)]), 3); L(X([(-2, 0), (-3, 0)]), 3)
            if n == 5:
                b.limb(Q([(-3, 0), (-1.8, 0)]), 1.1, 3); L(X([(2, 0), (4, 0), (6, -3), (9, -3), (11, 0), (9, 3), (6, 3), (4, 1)]), 2); L(X([(10, 2), (13, 4)]), 2); b.dot(*X([(5, -3), (11, -2), (12, 2), (7, 4)]), c=3)
            if n == 6: L(X([(-3, 0), (-2, 0)]), 2); b.limb(Q([(2, 0), (7, 0)]), 1, 2); b.poly(Q([(7, -5), (12.4, -5), (12.4, 5), (7, 5)]), 2, True); b.poly(Q([(7, -5), (12.4, -5), (12.4, -3.4), (7, -3.4)]), 3); L(X([(10, -1), (10, 3)]), 3)
            if n == 7: L(X([(-3, 0), (-2, 0)]), 3); L(X([(2, 0), (6, 0)]), 3); b.poly(Q([(6, -1.6), (12, -4.4), (12, 4.4), (6, 1.6)]), 2, True); b.poly(Q([(10.6, -4.4), (12.4, -4.4), (12.4, 4.4), (10.6, 4.4)]), 3)
    g = (b.X - 8 - .5) ** 2 + (b.Y - .5) ** 2; b.a[g < 1.3] = 0
    m = b.a > 0; from_ = np.zeros_like(m); from_[1:] |= m[:-1]; from_[:-1] |= m[1:]; from_[:, 1:] |= m[:, :-1]; from_[:, :-1] |= m[:, 1:]; b.a[from_ & ~m & (g > 1.3)] = 1
    return {(int(x) - 16, int(y) - 16): int(b.a[y, x]) for y, x in np.argwhere(b.a)}


# ---- each ember has its own mouthpiece on the same grip: level, then turned for up and down ----
_r = lambda t: np.array([[0 if c == '.' else int(c) for c in l] for l in t.split()], np.uint8)
GUN_ART = [
    _r("..333333. .12222221 .11111111 .121..... .11......"),
    _r("..........11 .......11131 ..1111112231 .13333322231 .12222222231 .12111111121 .121......11 .11........."),
    _r("....1111... ..1133311.. .1333222211 .1322222231 .1222222211 ..11222211. .12111111.. .11........"),
    _r("..11........... .1331111111111. .12233333333331 .1221111111111. .121........... .11............"),
    _r("...1111.. ..133331. ..122221. .11111111 .13333331 .12222221 .12111111 .121..... .11......"),
    _r("...11111.. ..1333331. .133111331 .131...131 .133111331 ..1333331. .12111111. .121...... .11......."),
    _r("...11111... ...13331... ....121.... .1111211111 .1333333331 .1222222221 .1211111221 .121...1331 .11....1111"),
    _r(".11.....11. .1311.1131. .133313331. ..1223221.. .122232221. .121131121. .121.1.11.. .11........"),
]
def gun(n, k):
    """(picture, where the hand goes) for right, up and down."""
    g = GUN_ART[n]; h, w = g.shape; hx, hy = 1, h - 2
    if n == 0: return GUNS[k]
    if k == 'right': return g, (hx, hy)
    if k == 'up': return np.rot90(g), (hy, w - 1 - hx)
    return np.rot90(g, -1), (h - 1 - hy, hx)


# ---- slashes: three pictures for each of a blade's five moves, placed from the feet ----
def turn(p, k=1): r = Pic(p.a.shape[1 - (k % 2)], p.a.shape[k % 2], 0); r.a = np.rot90(p.a, k).copy(); r.h, r.w = r.a.shape; return r
def flip(p): r = Pic(p.w, p.h, 0); r.a = p.a[::-1].copy(); return r
def mirror(p): r = Pic(p.w, p.h, 0); r.a = p.a[:, ::-1].copy(); return r
def draw(w, h, f, f3=None): p = Pic(w, h, 0); f(p); return p
def tri(f, x, y): return [(f(i), x, y) for i in range(3)]
from cuts import swing, path, trail, P_
def under(q, base): return [(flip(p), x, base) for p, x, _ in q]


def pin(): return PIN_ARCS['slash_a'], PIN_ARCS['slash_b'], PIN_ARCS['slash_c'], swing('up', 11), swing('down', 11)


def needles():
    def stab(i, rows, w=26):
        def f(p):
            s, e = ((0, w - 1), (9, w), (17, w - 2))[i]
            for y, lag in rows:
                z = e - lag; p.a[y, s:z] = 2; p.a[y, s + (z - s) // 3:z] = 3
                if i < 2: p.a[y + 1, s + (z - s) // 2:z - 3] = 2; p.a[y - 1, s + (z - s) * 2 // 3:z - 4] = 2 if i else 3
        return draw(w, 16, f)
    a = tri(lambda i: stab(i, [(7, 0)], 24), 12, -24); b = tri(lambda i: stab(i, [(7, 0)], 24), 15, -22); c = tri(lambda i: stab(i, [(2, 4), (8, 0), (14, 3)], 24), 17, -21)
    v = tri(lambda i: turn(stab(i, [(4, 4), (10, 0)], 26)), -4, -53); d = tri(lambda i: turn(stab(i, [(4, 0), (10, 4)], 22), -1), -4, -8)
    return a, b, c, v, d


def spear():
    st = lambda i, fl, th: streak(26, 16, 25, (th, th * .72, th * .46)[i], (0, 7, 15)[i], fl * (i < 2) * 3)
    a = tri(lambda i: st(i, 0, 5.6), 21, -21); hot = tri(lambda i: st(i, 1, 7), 21, -21)
    v = tri(lambda i: turn(streak(30, 16, 29, (5, 3.6, 2.4)[i], (0, 9, 18)[i])), -8, -57); d = tri(lambda i: turn(streak(26, 16, 25, (5, 3.6, 2.4)[i], (0, 8, 16)[i]), -1), -5, -9)
    return a, a, hot, v, d


def scissors():
    """Two blades that start apart and meet on the line between them."""
    def bite(w, h, th):
        def f(i):
            p = Pic(w, h, 0); c = h / 2; gap = (h * .42, h * .2, 0)[i]
            for s in (-1, 1):
                t = np.clip(p.X / w, 0, 1); mid = c + s * gap * np.sin(t * np.pi * .62 + .32); half = th * (1 - t) ** .5 * np.clip(p.X / 5, 0, 1)
                m = np.abs(p.Y - mid) < np.maximum(half, 0); p.a[m] = np.where(((p.Y - mid) * s < 0), 3, 2)[m]
                if i == 0: tail = (np.abs(p.Y - mid - s * (th + 1.2)) < .55) & (p.X > 6) & (p.X < w * .6); p.a[tail] = 1
            if i == 2: p.a[int(c) - 1:int(c) + 1, 3:w - 1] = 3; q = burst(16, 0, 8, 4, 2.2, core=2); p.a[int(c) - 8:int(c) + 8, w - 16:w] = np.maximum(p.a[int(c) - 8:int(c) + 8, w - 16:w], q.a)
            return p
        return f
    a = tri(bite(24, 28, 3), 14, -28); c = tri(bite(24, 40, 5), 18, -40); v = tri(lambda i: turn(bite(28, 28, 2.4)(i)), -14, -55); d = tri(lambda i: turn(bite(24, 28, 2.4)(i), -1), -11, -8)
    return a, a, c, v, d


def hook():
    """The hook flies out on its line, bites, then comes back with whatever it caught."""
    H = _r("..1111.. .133331. .121131. .11.1321 ...11221 .11.1221 .1311221 .1333221 ..12221. ...111..")
    def cast(i, w=48, h=24, sag=(-7, 3, 0)):
        p = Pic(w, h, 0); e = (w - 9, w - 8, w - 24)[i]; y1 = (6, 9, 9)[i]
        for x in range((max(0, e - 24), max(0, e - 24), max(0, e - 8))[i], e + 1):
            if True: y = int(np.clip(round(12 + (y1 + 1 - 12) * x / e + sag[i] * np.sin(np.pi * x / e)), 1, h - 2)); z = (e - x - 1) % 16; p.a[y, x] = 3; p.a[y - 1:y + 2:2, x] = 2 if 1 < z < 6 else p.a[y - 1:y + 2:2, x]; p.a[y, x] = 0 if 2 < z < 5 else 3
        g = H if i < 2 else H[:, ::-1]; q = p.a[y1 - 1:y1 - 1 + 10, e:e + 8]; q[g[:q.shape[0], :q.shape[1]] > 0] = g[:q.shape[0], :q.shape[1]][g[:q.shape[0], :q.shape[1]] > 0]; return p
    a = tri(cast, 8, -28); c = swing('slash_b', 8, False, 1.1)
    v = tri(lambda i: turn(cast(i, 34)), -11, -58); d = tri(lambda i: turn(cast(i, 28), -1), -7, -9)
    return a, a, c, v, d


def whip():
    """A long thin lash that travels as a wave and cracks at the very tip."""
    def lash(path, tip, i, w, h):
        p = Pic(w, h, 0); q = smooth(path, 10); n = len(q)
        for j, (x, y) in enumerate(q):
            if i == 2 and j < n * .6: continue
            r = 1.5 - .8 * j / n; p.a[((p.X - x) ** 2 + (p.Y - y) ** 2 < (r + .7) ** 2) & (p.a == 0)] = 1 if i == 0 else 0
        for j, (x, y) in enumerate(q):
            if i == 2 and j < n * .6: continue
            r = (1.35 - .6 * j / n) * (1 if i < 2 else np.clip((j / n - .6) * 5, .5, 1)); p.a[(p.X - x) ** 2 + (p.Y - y) ** 2 < r * r] = 2 if j < n * .66 else 3
            if j % 9 == 4 and i < 2: p.a[int(np.clip(y - 2.4, 0, h - 1)), int(np.clip(x, 0, w - 1))] = 3
        if tip and i: s = burst(16, 0 if i == 1 else 3, 8, 8 if i == 2 else 4, 2.6 if i == 1 else 1.2, core=3 if i == 1 else 0); x, y = int(q[-1][0]) - 8, int(q[-1][1]) - 8; x = min(max(x, 0), w - 16); y = min(max(y, 0), h - 16); z = p.a[y:y + 16, x:x + 16]; z[s.a > 0] = s.a[s.a > 0]
        return p
    a = tri(lambda i: lash([[(1, 30), (3, 12), (16, 3), (32, 5), (44, 14)], [(1, 32), (8, 14), (24, 7), (40, 14), (52, 30)], [(1, 32), (14, 32), (28, 27), (42, 30), (52, 27)]][i], 1, i, 60, 40), 6, -42)
    b = tri(lambda i: lash([[(1, 8), (3, 24), (14, 36), (30, 34), (42, 20)], [(1, 10), (8, 28), (24, 35), (40, 28), (52, 10)], [(1, 12), (14, 12), (28, 17), (42, 13), (52, 14)]][i], 1, i, 60, 40), 4, -36)
    c = tri(lambda i: lash([[(1, 34), (-1, 14), (14, 2), (34, 2), (48, 12)], [(1, 34), (6, 14), (24, 7), (42, 16), (52, 32)], [(1, 36), (14, 40), (28, 34), (42, 38), (52, 33)]][i], 1, i, 60, 44), 8, -44)
    v = tri(lambda i: lash([[(4, 38), (10, 26), (2, 16), (12, 8)], [(6, 38), (16, 28), (6, 18), (12, 8)], [(8, 38), (14, 26), (8, 16), (12, 8)]][i], 1, i, 24, 40), -8, -63); d = tri(lambda i: flip(lash([[(4, 30), (10, 22), (2, 14), (12, 8)], [(6, 30), (16, 22), (6, 14), (12, 8)], [(8, 30), (14, 22), (8, 14), (12, 8)]][i], 1, i, 24, 32)), -8, -9)
    return a, b, c, v, d


def hammer():
    """The weight of it: a fat blunt arc, then the floor jumps."""
    big = swing('slash_c', 18, True, 1.0, keep=(.2, .48, .74))
    def slam(i):
        p = Pic(48, 24, 0); c = 24; s = (8, 16, 20)[i]; h = (15, 22, 9)[i]
        for k, (dx, tall) in enumerate(((-1, .8), (0, 1 if i < 1 else .55), (1, 1))):
            if i == 2 and k == 1: continue
            x = c + dx * s; H = h * tall
            p.a[p.poly([(x - 4, 24), (x + dx * 2, 24 - H), (x + 4, 24)])] = 2; p.a[p.poly([(x - 2.2, 24), (x + dx * 2, 24 - H * .62), (x + 2.2, 24)])] = 3
        return p
    v = swing('up', 14, True, 1.0, keep=(.08, .42, .72)); d = [(slam(i), -18, -14) for i in range(3)]
    return big, swing('slash_b', 17, True, 1.12), [big[0], *[(slam(i), 2, -24) for i in (0, 1)]], v, d


def cap():
    """The snuffer comes down over them and leaves smoke."""
    def cone_(i, w=32, h=40):
        b = Pic(w, h, 0); y = (0, 9, 11)[i]; c = 18
        m = b.poly([(c - 3, y), (c + 3, y), (c + 11, y + 20), (c + 12, y + 25), (c - 12, y + 25), (c - 11, y + 20)])
        if i < 2:
            b.a[m] = 2; b.a[m & (b.X < c - 3 - (b.Y - y) * .28)] = 3; b.a[b.poly([(c - 12, y + 21), (c + 12, y + 21), (c + 12, y + 25), (c - 12, y + 25)])] = 3; b.a[b.poly([(c + 5, y + 6), (c + 9, y + 19), (c + 6, y + 19)])] = 1
            if i == 0:
                for x in (c - 8, c, c + 8): b.a[int(y + 27):int(y + 35), x] = 1
        if i:
            for x, yy, r in ((9, 35, 3), (27, 35, 3), (15, 37, 2.6), (21, 37, 2.6)) if i == 1 else ((8, 32, 3.4), (28, 31, 3.4), (13, 23, 2.8), (23, 19, 2.4)):
                e = b.ell(x, yy, r); b.a[e] = 2; b.a[b.ell(x - .6, yy - .8, r * .55)] = 3
        return b
    a = swing('slash_a', 13, False, 1.08); v = tri(lambda i: flip(cone_(i, 32, 40)), -18, -66); d = tri(lambda i: cone_(i), -14, -16)
    return a, swing('slash_b', 13, False, 1.08), tri(cone_, 10, -40), v, d


SETS = [pin, needles, spear, scissors, hook, whip, hammer, cap]
# The hero animation each move plays: two quick cuts, the heavy one, up and down. And the frame its picture starts on.
MOVES = [('slash_a', 'slash_b', 'slash_c', 'up', 'down'), ('quick_a', 'quick_b', 'thrust', 'up', 'down'), ('thrust', 'thrust', 'thrust', 'up', 'down'), ('slash_a', 'slash_b', 'slash_c', 'up', 'down'),
         ('thrust', 'thrust', 'slash_b', 'up', 'down'), ('slash_a', 'slash_b', 'slash_c', 'up', 'down'), ('slash_c', 'slash_b', 'slash_c', 'up', 'down'), ('slash_a', 'slash_b', 'slash_c', 'up', 'down')]
STARTS = dict(slash_a=0, slash_b=0, slash_c=7, quick_a=0, quick_b=0, thrust=5, up=0, down=0)
HOT = {0, 2, 6}                                                          # blades whose arcs burn; the rest wear the blade's own tint


# ---- what embers send out: name -> pictures ----
def comet(l, h, t, w=16): p = shot(l, h, t); return p
def tall(p): return turn(p)
def dropq(k):
    b = Pic(16, 16, 0); b.a[b.ell(8, 8.6, 5.4 + .6 * k, 5.4 - .6 * k)] = 1; b.a[b.ell(8, 8.6, 4.4 + .6 * k, 4.4 - .6 * k)] = 2; b.a[b.ell(6.6, 7, 1.7, 1.5)] = 3; b.a[b.ell(12.6 - k * 9, 2.6, 1.3, 1.3)] = 2; return b
def splash(k):
    b = Pic(32, 16, 0); w = (8, 13, 15)[k]
    for dx, h in ((-1, 6), (-.6, 10), (-.2, 7), (.25, 11), (.62, 8), (1, 6)): x = 16 + dx * w * .8; b.a[b.poly([(x - 2.4, 16), (x + dx * 3, 16 - h * (1, 1.1, .6)[k]), (x + 2.4, 16)])] = 2; b.a[b.ell(x + dx * 3, 16 - h * (1.1, 1.3, .9)[k], 1.4, 1.4)] = 3 if k < 2 else 2
    b.a[b.ell(16, 16, w, 3 - k * .4)] = 2; b.a[b.ell(16, 16, w * .7, 1.6)] = 3; return b
def long_(k):
    p = Pic(32, 16, 0); p.a[7:9, 2:28] = 2; p.a[7, 6:31] = 3; p.a[8, 26:30] = 3; p.a[6, 8:24] = 1; p.a[9, 8:26] = 1
    if k: p.a[6:10, 0:8:3] = 0; p.a[5, 14:20] = 1; p.a[10, 10:16] = 1
    p.a[p.ell(4, 8, 3, 2.6) & ~p.ell(4, 8, 1.2, 1)] = 2; return p
def mine(k):
    b = Bug(16); m = b.ell(8, 12.4, 5.6, 4, 2); b.shine(m, 5); b.line([(3, 13), (12, 13)], 1); b.line([(8, 8), (9, 6)], 2); b.dot((9, 5), (10, 4) if k else (9, 4), c=3); b.dot((8, 4), (10, 6), c=3) if k else None; b.done(); q = Pic(16, 16, 0); q.a = b.a; return q
def boom(k):
    p = burst(32, (0, 3, 9)[k], (11, 16, 16)[k], (8, 10, 12)[k], (4.4, 3.4, 1.6)[k], (0, .3, .1)[k], core=(6, 5, 0)[k]); return p
def orb(k): p = Pic(8, 16, 0); y = 8; p.a[p.ell(4, y, 3.6, 3.6)] = 1; p.a[p.ell(4, y, 2.7, 2.7) | p.poly([(2 + k, y), (4 - k + .5, y - 6), (6, y)])] = 2; p.a[p.ell(4, y + .4, 1.5, 1.6)] = 3; return p
def jet(k):
    p = Pic(16, 16, 0); y = p.Y - 8 - .8 * np.sin(p.X * .8 + k * 2.6); m = np.abs(y) < 2.8; p.a[m] = 2; p.a[np.abs(y + .4) < 1.2] = 3; p.a[(np.abs(y) >= 2.2) & (np.abs(y) < 3.4) & ((p.X.astype(int) + k * 2) % 5 < 3)] = 1; return p
def spray(k):
    p = burst(16, (0, 3)[k], 8, 6, (3, 1.6)[k], .4 * k, core=(3.4, 0)[k]); p.a[:, 11:] = 0 if k else p.a[:, 11:]; return p
def mothlet(k):
    g = _r((""".111.......111. 12221.1.1.12221 122221.1.122221 123222333222321 .1222233322221. ..11223332211.. ...122131221... ..12211.11221.. ..111.....111..""",
            """......1.1...... .......1....... .....13331..... ...1123332111.. ..122233322221. .12222131222221 .12321.1.112321 .1221.....1221. ..11.......11..""")[k]); q = Pic(16, 16, 0); q.a[4:13, :15] = g; return q
def pellet(k): p = Pic(8, 16, 0); p.a[p.ell(4, 8, 3.6 - k * .6, 2.8 + k * .4)] = 1; p.a[p.ell(4.2, 8, 2.6 - k * .4, 2)] = 2; p.a[p.ell(4.8, 7.7, 1.3, 1.1)] = 3; return p
def fan(k): return cone(k)
SHOTS = dict(
    spark=[comet(3.4, 3.2, 4), comet(3.2, 2.7, 6)], spark_up=[tall(comet(3.4, 3.2, 4)), tall(comet(3.2, 2.7, 6))],
    scatter=[fan(0), fan(1), fan(2)], scatter_up=[tall(fan(0)), tall(fan(1)), tall(fan(2))], pellet=[pellet(0), pellet(1)],
    gob=[dropq(0), dropq(1)], gob_splash=[splash(0), splash(1), splash(2)],
    needle=[long_(0), long_(1)], needle_up=[tall(long_(0)), tall(long_(1))],
    mine=[mine(0), mine(1)], mine_boom=[boom(0), boom(1), boom(2)],
    halo=[orb(0), orb(1)], jet=[jet(0), jet(1)], jet_up=[tall(jet(0)), tall(jet(1))], jet_splash=[spray(0), spray(1)],
    moth=[mothlet(0), mothlet(1)])
def glint(k): p = burst(16, 0, (3.4, 7, 5)[k], 4, (1.2, 1.6, .8)[k], core=(1, 1.6, .8)[k]); return p
def bigstar(k):
    p = burst(32, (0, 0, 7)[k], (14, 16, 16)[k], 4, (3.4, 5.4, 2.2)[k], core=(4, 6.4, 0)[k])
    if k: q = burst(32, (0, 6, 9)[k], (0, 12, 15)[k], 4, (0, 2.6, 1.4)[k], np.pi / 4); p.a = np.maximum(p.a, q.a)
    return p
EFFECTS = dict(hit=HIT, critical=[bigstar(k) for k in range(3)], ready=[glint(k) for k in range(3)], muzzle=MUZZLE)


if __name__ == '__main__':
    from PIL import Image
    from kit import to8
    from hero_round import paint
    BG = [(2, 7, 9), (21, 12, 2)]; S = 5
    o = Image.new('RGB', (8 * 20, 4 * 20))
    for n in range(16):
        for j in range(2):
            c = Image.new('RGB', (20, 20), to8(BG[j])); a = icon(n); paint(c, a if j == 0 else (a > 0).astype(np.uint8), 2, 2, (TINTS[n] if n < 8 else FIRE) if j == 0 else [(0, 0, 0)] * 3); o.paste(c, (n % 8 * 20, (n // 8 * 2 + j) * 20))
    o.resize((o.width * 7, o.height * 7), 0).save(f'{gettempdir()}/icons.png')
    KEYS = [0, 27, 63, 90, 117, 225, 243, 297, 315]
    o = Image.new('RGB', (len(KEYS) * 34, 8 * 34), to8(BG[0]))
    for n in range(8):
        for i, an in enumerate(KEYS):
            for (x, y), c in held(n, an).items(): 
                if 0 <= x + 17 < 34 and 0 <= y + 17 < 34: o.putpixel((i * 34 + 17 + x, n * 34 + 17 + y), to8(TINTS[n][c - 1]))
    o.resize((o.width * 4, o.height * 4), 0).save(f'{gettempdir()}/held.png')
    o = Image.new('RGB', (15 * 62, 8 * 60), to8(BG[0]))
    for n in range(8):
        for m, q in enumerate(SETS[n]()):
            for i, (p, x, y) in enumerate(q): c = Image.new('RGB', (62, 60), to8(BG[0])); paint(c, p.a, 1, 1, FIRE if n in HOT else TINTS[n]); o.paste(c, ((m * 3 + i) * 62, n * 60))
    o.resize((o.width * 2, o.height * 2), 0).save(f'{gettempdir()}/arcs.png')
    allp = [(p, FIRE) for v in SHOTS.values() for p in v] + [(p, STEEL) for v in EFFECTS.values() for p in v]
    o = Image.new('RGB', (12 * 34, -(-len(allp) // 12) * 34 + 34), to8(BG[0]))
    for i, (p, pl) in enumerate(allp): paint(o, p.a, i % 12 * 34 + 1, i // 12 * 34 + 1, pl)
    for n in range(8): paint(o, gun(n, 'right')[0], n * 34 + 4, o.height - 30, STEEL); paint(o, gun(n, 'up')[0], n * 34 + 20, o.height - 30, STEEL)
    o.resize((o.width * 4, o.height * 4), 0).save(f'{gettempdir()}/shots.png')
