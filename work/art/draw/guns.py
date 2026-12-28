"""Six of the guns: each one in his hand, what leaves the muzzle, the shot on its way and what it does to whatever it meets.

    python3 guns.py [sheet.png]       draws a sheet of everything
    python3 guns.py --write           puts the art into knight_shots.blood at the root

Three kinds of picture for each gun:
  shots   up to 18 sprites of 8x16, all in video memory while the gun is in hand. A to R, lower case in the white palette
  flash   at the muzzle, streamed. From his hand, x forward and y down
  held    the gun itself, eight drawings for each way he can point it, from his hand
Colours: 1 burnt orange, 2 orange, 3 near white. In a held gun 1 to 3 are steel and a to c are the same three of fire; one
sprite has one of the two."""
import math, os, re, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')
GUNS = 'spark scatter gob needle halo jet'.split()

class Pic:
    "a canvas of w by h whose (0, 0) is at (ox, oy) of it"
    def __init__(s, w, h, ox=0, oy=0):
        s.w, s.h, s.ox, s.oy = w, h, ox, oy; s.a = np.zeros((h, w), np.uint8)
    def dot(s, x, y, c):
        x = math.floor(x + s.ox + .5); y = math.floor(y + s.oy + .5)
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = c
        return s
    def dots(s, *q):
        for x, y, c in q: s.dot(x, y, c)
        return s
    def line(s, x0, y0, x1, y1, c, over=True):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1):
            x = x0 + (x1 - x0) * i / n; y = y0 + (y1 - y0) * i / n
            X, Y = math.floor(x + s.ox + .5), math.floor(y + s.oy + .5)
            if 0 <= X < s.w and 0 <= Y < s.h and (over or s.a[Y, X] < c): s.a[Y, X] = c
        return s
    def path(s, pts, c, over=True):
        for a, b in zip(pts, pts[1:]): s.line(*a, *b, c, over)
        return s
    def blob(s, x, y, rx, ry, c, ang=0):
        a = math.radians(ang)
        for Y in range(s.h):
            for X in range(s.w):
                dx, dy = X - s.ox - x, Y - s.oy - y; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1: s.a[Y, X] = max(s.a[Y, X], c) if c else 0
        return s
    def glow(s, x, y, rx, ry, *cut, ang=0):
        "three colours inside each other"
        for c, k in ((1, 1), (2, cut[0]), (3, cut[1])):
            if k: s.blob(x, y, max(rx * k, .6), max(ry * k, .6), c, ang)
        return s
    def tongue(s, x0, y0, x1, y1, r, bend=0, core=1., top=3):
        "a lick of flame from a round foot to a point"
        L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for c, k, far in ((1, 1, 1), (2, .68, .82), (3, .36 * core, .6)):
            if c > top or k * r < .4: continue
            for t in np.linspace(0, far, 30):
                b = math.sin(t * math.pi) * bend; q = (1 - t / far) ** .75 * r * k + .3
                s.blob(x0 + (x1 - x0) * t + nx * b, y0 + (y1 - y0) * t + ny * b, q, q, c)
        return s
    def arc(s, x, y, rx, ry, a0, a1, c, w=1.):
        for a in np.linspace(math.radians(a0), math.radians(a1), 90):
            for k in np.arange(0, w, .5): s.dot(x + (rx - k) * math.cos(a), y + (ry - k) * math.sin(a), c)
        return s
    def turned(s):
        "the same going up instead of right: x forward becomes y up"
        t = Pic(s.h, s.w, s.oy, s.w - 1 - s.ox); t.a = np.rot90(s.a); return t
    def tex(s): return [''.join('.123abc'[v] for v in r) for r in s.a]

def cell(): return Pic(8, 16)

def quarter(f):
    "the top left quarter of something 16 by 32 that's the same both ways, drawn by f around (0, 0), its middle"
    p = Pic(8, 16, 7.5, 15.5); f(p); return p
def both(f):
    "the left half of something 16 by 16 that's the same left and right, up and down"
    p = Pic(8, 16, 7.5, 7.5); f(p); p.a[8:] = p.a[7::-1]; return p
def halves(f):
    "both upper quarters of something 16 by 32 that's the same turned round. The right one is kept turned over, like the left"
    p = Pic(16, 16, 7.5, 15.5); f(p); a, b = Pic(8, 16), Pic(8, 16); a.a = p.a[:, :8].copy(); b.a = p.a[:, 15:7:-1].copy(); return [a, b]

# ---- shots ----
# Every shot's box is x 0 to 7, y 4 to 17 of its sprite. Side shots are drawn along row 8 and raised after that. Those going up have their nose at the top.

def upright(p):
    "a side cell of 16 wide, turned to go up as a cell 8 wide and 16 tall"
    t = Pic(8, 16); r = np.rot90(p.a[4:12, :]); t.a = r.copy(); return t

def raised(n, cells):
    "side cells n rows further up, level with the barrel"
    for p in cells: p.a = np.roll(p.a, -n, 0)
    return cells

def spark():
    "a bolt of lightning, which forks over whatever it meets"
    def bolt(p, x0, x1, s, amp, thick=True):
        q = [(x0, 8)]; x = x0
        while x > x1: x -= 3; s = -s; q.append((x, 8 + s * amp))
        for up, c in ((-1, 1), (1, 1), (0, 2)) if thick else (): p.path([(a, b + up) for a, b in q], c)
        return p.path(q, 3 if thick else 2)
    def head(k, w=8):
        p = bolt(Pic(w, 16, w - 8), 7, 7 - w, (1, -1)[k % 2], (3, 3, 2)[k]).dots((7, 8, 3), (6, 7, 3), (6, 9, 3), (5, 8, 3))
        return p.dots(*(((2, 3, 2), (5, 13, 1)), ((4, 13, 2), (1, 3, 1)), ((6, 3, 2), (0, 13, 2)))[k])
    def tail(k): return bolt(cell(), 8, -1, (1, -1)[k], (3, 2)[k]).dots(*(((2, 3, 1),), ((5, 13, 1),))[k])
    def arm(p, *pts):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): p.path([(x + dx, y + dy) for x, y in pts], 2, False)
        return p.path(pts, 3)
    def h0(p): p.blob(0, 0, 5.4, 5.4, 2).blob(0, 0, 4.4, 4.4, 3); arm(p, (1, -3), (4, -6), (0, -9), (4, -12), (2, -16)); arm(p, (-3, -1), (-5, -5), (-8, -6)); arm(p, (4, -1), (7, -3))
    def h1(p): arm(p, (0, 0), (-1, -4), (-5, -7), (-2, -10), (-5, -13), (-4, -16)); arm(p, (0, 0), (4, -2), (4, -6), (8, -8)); arm(p, (-1, -1), (-8, -2)); p.blob(0, 0, 3, 3, 3)
    def h2(p): p.path([(-4, -7), (-2, -10), (-5, -13)], 3).path([(4, -4), (4, -6), (7, -8)], 2).path([(-6, -1), (-8, -3)], 2).dots((2, -12, 1), (-1, -3, 1), (1, -2, 2), (3, -15, 2))
    def h3(p): p.path([(-3, -11), (-5, -13)], 2).path([(5, -6), (7, -8)], 1).dots((-7, -3, 2), (2, -14, 1), (-1, -6, 1))
    s = raised(3, [head(k) for k in range(3)]) + [upright(head(k, 16)) for k in range(3)] + raised(3, [tail(k) for k in range(2)]) + [upright(shift16(tail(k))) for k in range(2)]
    for f in (h0, h1, h2, h3): s += halves(f)
    return dict(art=s, side=age(26, lambda a: 'ABC'[a // 2 % 3] if a else 'a'), up=age(26, lambda a: 'DEF'[a // 2 % 3] if a else 'd'),
                tail=age(26, lambda a: '.' if a < 1 else 'GH'[a // 2 % 2]), tail_up=age(26, lambda a: '.' if a < 3 else 'IJ'[a // 2 % 2]), hit='KKMMMOOQQ', hit_right='LLNNNPPRR', hot=1, tall=1, sink=-4, on=8, front=2)

def shift16(p):
    q = Pic(16, 16); q.a[:, 8:] = p.a; return q

def age(life, f, end=''):
    """64 letters by what is left of a shot's life, from its age, which is 0 on the first frame it's seen. `end` is for its last frames."""
    out = []
    for left in range(64):
        a = max(0, life - 1 - left); out.append(end[left] if left < len(end) else f(a))
    return ''.join(out)

def scatter():
    "lumps of coal that cool from white to ash. What they hit bursts, and the burst comes apart"
    def ember(k, r):
        p = cell(); s = (-1, 1)[r]; rx, ry = ((4.2, 4.2), (4.2, 3.9), (4, 3.6), (3.5, 3.1), (2.4, 2))[k]
        p.blob(4, 8, rx, ry, 1 if k > 1 else 2, 30 * s).blob(4.3, 8, rx - 1, ry - 1, 3 if k < 2 else 2, 30 * s)
        if k == 2: p.blob(4.6, 8, 1.6, 1.4, 3)
        if k == 3: p.dots((4, 8, 3), (5, 8, 3))
        # cracks
        return p.dots((2, 8 - s * 2, 1), (3, 8 - s, 1), (6, 8 + s * 2, 1)) if 0 < k < 4 else p
    def tail(k): return cell().tongue(9, 8, (-1, 2)[k], 8, (3.4, 2.4)[k], 0, 0, 2).dots(*(((1, 5, 2), (0, 11, 1), (4, 11, 2)), ((2, 6, 1), (0, 9, 1)))[k])
    def h0(p):
        # eight points with deep notches between them
        for x in np.arange(-7.5, 0):
            for y in np.arange(-7.5, 0):
                a = math.degrees(math.atan2(y, x)) % 45; r = math.hypot(x, y) / np.interp(a, (0, 22.5, 45), (10.5, 4, 9.6))
                if r < 1: p.dot(x, y, 3 if r < .85 else 2)
    def h1(p): [ray(p, a, 2, 9.2, 2.6) for a in (188, 216, 246, 272)]; p.blob(0, 0, 4, 4, 3)
    # splinters, each along the way it flies
    def h2(p): p.line(-7, -5, -5, -4, 2).line(-6, -5, -5, -4, 3).line(-3, -7, -2, -5, 2).dots((-3, -6, 3), (-7, 0, 2), (-6, 0, 3), (-5, 0, 2), (-4, -2, 1), (-1, -3, 1), (-6, -7, 1))
    def h3(p): p.dots((-7, -5, 1), (-6, -4, 2), (-3, -7, 1), (-3, -6, 1), (-7, 0, 1))
    s = raised(2, [ember(k, r) for k in range(4) for r in range(2)] + [ember(4, 0)] + [tail(k) for k in range(2)]) + [upright(shift16(tail(k))) for k in range(2)] + [both(f) for f in (h0, h1, h2, h3)]
    # On its first frame it's still in the flash.
    look = age(9, lambda a: '.aBCDEFGH'[a], 'IIG')
    return dict(art=s, side=look, up=look, tail=age(9, lambda a: '.JJJKKKKK'[a], '..K'), tail_up=age(9, lambda a: '.LLLMMMMM'[a], '..M'), hit='NNOOPPPQQ', hot=1, on=8, sink=6)

# Each pair adds a fitting: the lip, the cap on the bulb, the side tank.
GOB_POTS = '''
...1111..111.... ...11111........ ...11111.....1.. .111...111111... .111...111111... .11....1...11...
.11333111331.... ..1333331....... ..1333331...131. 1333111322231... 1333111322231111 1331..131.1331..
133322221231.... ...12221..11.... ...12221...1331. .12333222231.... .123332222313331 .1231133313321..
132222221231.... .11333331131.... .1133333111321.. 1322221133311... 1322221133311221 1323332122223111
122222221221.... 133322222231.... 1333222222321... 13223133122231.. 1322313312221121 1322123333312331
.11222211221.... 132222222221.... 132222222221.... .122211122221... .122211122211221 .12312222221321.
12111111.111.... 122222222111.... 122222222111.... 122111222211.... 122111222211331. 12231133333111..
11.............. .11111111....... .11111111....... 11....1111...... 11....1111.111.. 11..11122211....
'''

def gob(level=1):
    "a fat glob with a hot belly, longer the faster it falls. It stands up in a crown, whose points come off as drops"
    def wax(k):
        rx, ry, y, tail, lean = ((4.2, 4, 9, 0, 0), (3.7, 4.8, 9, 0, 0), (4.1, 4.5, 9, 0, 0), (4, 4.6, 10, 2, -1), (3.8, 4.8, 11, 4, 0), (3.5, 5, 11, 6, 1))[k]; p = cell()
        if level >= 3:
            # The tear stretches as it falls. Higher ranks split the tail, then crown it.
            top = max(0, y - 8 - tail)
            if level < 5:
                p.tongue(3.5, y, 4, top, 3.5, core=1.4)
                if level == 4: p.glow(1.5, top+2, 1.9, 2.1, .8, .5)
            else:
                for x in (0,7):
                    p.tongue(3.5, y-1, x, top+2, 2.5, .35 if x else -.35)
                if level == 6: p.glow(3.5, top+1, 1.9, 1.9, .8, .6)
                if level == 7: p.tongue(3.5, y, 3.5, top, 2, core=1.6)
            p.glow(3.5, y, rx, ry, .82, .64 if level >= 5 else .4)
            if level == 7:
                p.line(2,y,5,y,1).line(3,y-1,4,y+1,1)
            return p
        if tail: p.tongue(3.5, y - ry * .3, 3.5 + lean, y - ry - tail, rx * .8, 0, 0, 2)
        if level == 2:
            p.glow(3.5,y-6,2,2.3,.8,.4)
        return p.blob(3.5, y, rx, ry, 1).blob(3.5, y, rx - .8, ry - .8, 2).blob(3.7, y + .8, rx - 1.7, ry - 2, 3).dot(2, y - 2, 3)
    def drip(k): return cell().dots(*(((3, 8, 3), (3, 9, 2), (4, 9, 2), (3, 7, 2), (4, 8, 2)), ((3, 10, 2), (4, 10, 1), (5, 5, 2), (5, 6, 1)))[k])
    def splash(k):
        "32 by 32, its left half. Most of it is in the middle 16, as a full line drops the outside"
        p = Pic(16, 32); x = 15.5
        def drop(X, Y, r): p.blob(X, Y, r, r + .6, 1).blob(X, Y, r - .7, r - .1, 2).dot(X, Y, 3)
        if k == 0:
            # flat on whatever it hit, with fingers flying up
            for c, r in ((1, 0), (2, 1), (3, 2)): p.blob(x, 26, 13 - r, 5.6 - r * .8, c)
            p.tongue(x, 25, x, 15, 3.6, 0, 2).tongue(10, 25, 6.4, 15.5, 3.4, 0, 2).tongue(5, 26, 1, 20, 2.4, 0, 2)
        if k == 1:
            # a spout with a drop just off it, and a wave falling over to either side
            for c, r in ((1, 2.6), (2, 1.7), (3, .7)): p.path([(12, 22), (9, 16), (7, 12.5), (4.5, 11.5), (2.5, 13), (1.5, 16)], c) if r < 1 else [p.blob(X, Y, r, r, c) for X, Y in ((12, 21), (11, 19), (10, 17), (9, 15), (8, 13.4), (6.6, 12.2), (5, 11.6), (3.4, 12.2), (2.4, 13.8))]
            p.tongue(x, 24, x, 5, 6, 0, 1.5); drop(x, 2, 1.9)
            p.blob(x, 24.4, 11, 6, 1).blob(x, 24.4, 9.6, 5, 2).blob(x, 23.8, 7.6, 4.2, 3)
        if k == 2: drop(2, 19, 1.9); drop(9, 10, 2); drop(14.5, 3, 1.8); drop(6, 14, 1.4); drop(12, 17, 1.6); drop(13, 27, 1.9); drop(8, 24, 1.7); drop(4, 28, 1.5); drop(10, 30, 1)
        if level >= 2:
            if k == 0:
                p.tongue(11,25,2,17,3.8,1,1.6)
                if level >= 5: p.tongue(14,24,10,16,4,0,1.4)
            if k == 1:
                if level >= 3:
                    p = Pic(16,32).glow(x,24,13,6,.86,.72)
                    p.tongue(12,23,1,6 if level < 5 else 12,5,-2,1.5)
                    if level >= 5: p.tongue(13,21,7,2,4.6,-2,1.6)
                    if level == 7:
                        p.tongue(x,21,x,0,5,0,1.8).tongue(8,22,0,18,3.6,0,1.6)
                    elif level < 5: drop(x,11,3.4)
                if level in (2,4,6): drop(x,4,3)
                if level == 2: drop(5,5,2)
                if level in (3,4,6): p.glow(x, 11 if level == 3 else 4, 3, 3, .85, .58)
                if level == 4: p.tongue(x,22,x,9,4,0,1.5)
                if level == 6: p.tongue(x,21,x,11,3.4,0,1.6)
            if k == 2:
                for j in range(level-1): drop(2+j*2, 4+(j*7)%20, 2.2)
        return p.a
    # Above, then below. The inner column first.
    splashes = [splash(k) for k in range(3)]
    pieces = [Pic(8, 16) for _ in range(10)]
    for q, (k, row, col) in zip(pieces, ((0, 16, 8), (0, 16, 0), (1, 0, 8), (1, 0, 0), (1, 16, 8), (1, 16, 0), (2, 0, 8), (2, 0, 0), (2, 16, 8), (2, 16, 0))): q.a = splashes[k][row:row + 16, col:col + 8].copy()
    # By how fast it falls, -8 to 7, and then again for its other wobble.
    side = 'AAAAAABABCDDEEFF' + 'BBBBBABACCDDEEFF'
    tail = '......GGH.GGGGGG' + '......HHG.HHHHHH'
    return dict(art=[wax(k) for k in range(6)] + [drip(k) for k in range(2)] + pieces, side=side * 2, up=side * 2, tail=tail * 2, tail_up=tail * 2, hit='IIOOPPQQQ', hot=0, mode='fall', blast=['..IJ', 'KLMN', 'OPQR', '..QR'], blast_at='333222221111111100', blast_dy='000321101100112300')

def needle():
    "a long needle with a glint running down it. It goes through with a tall thin gleam"
    def body(k):
        p = Pic(24, 16); g = (16, 11, 6)[k]
        p.line(2, 8, 23, 8, 3).line(6, 7, 22, 7, 2).line(6, 9, 22, 9, 2).line(11, 7, 20, 7, 3).line(11, 9, 20, 9, 3).line(9, 6, 18, 6, 2).line(9, 10, 18, 10, 2)
        return p.line(g, 5, g, 11, 2).line(g, 6, g, 10, 3).dots((g, 4, 1), (g, 12, 1), (0, 8, 2), (1, 8, 2), (3, 7, 1), (4, 9, 1))
    def third(k, n): p = cell(); p.a = body(k).a[:, 8 * n:8 * n + 8].copy(); return p
    def tall(k, n): p = Pic(8, 16); p.a = np.rot90(np.pad(body(k).a[4:12], ((0, 0), (8, 0))))[16 * n:16 * n + 16].copy(); return p
    def gleam(k):
        "the upper half of it, a sprite wide"
        p = Pic(8, 16, 3.5, 15.5)
        if k == 0: p.tongue(0, 1, 0, -18, 6, 0, 1.2).blob(0, 0, 4, 3, 2).blob(0, 0, 3, 2.4, 3)
        if k == 1: p.tongue(0, 1, 0, -18, 3.6, 0, 1.4).line(0, 0, 0, -15, 3).blob(0, 0, 3.6, 1.4, 2).blob(0, 0, 2.4, .8, 3).dots((-3, -6, 1), (3, -8, 1))
        if k == 2: p.line(-1, -15, -1, -4, 2).line(1, -13, 1, -6, 2).line(0, -14, 0, -7, 3).dots((-3, -3, 2), (3, -3, 2), (-3, -9, 1), (3, -10, 1))
        if k == 3: p.line(0, -15, 0, -10, 1).dots((0, -12, 2), (0, -13, 2), (-3, -7, 1), (3, -5, 1), (-2, -3, 1))
        return p
    s = raised(3, [third(k, n) for n in (2, 1) for k in range(3)]) + [tall(k, 0) for k in range(3)] + [tall(k, 1) for k in range(2)] + [gleam(k) for k in range(4)]
    return dict(art=s, side=age(30, lambda a: 'ABC'[a // 2 % 3] if a else 'a'), up=age(30, lambda a: 'GHI'[a // 2 % 3] if a else 'g'), tail=age(30, lambda a: 'DEF'[a // 2 % 3] if a else '.'),
                tail_up=age(30, lambda a: '.' if a < 2 else 'JK'[a // 2 % 2]), hit='LLMMMNNOO', hot=1, thin=1, on=9, sink=8, front=1)

def halo():
    "a ring that turns over as it goes, its near edge bright. It rings out like a bell"
    def ring(k):
        rx, bright = ((3.6, 0), (2.9, 0), (1.2, 0), (2.9, 180), (3.6, 180))[k]; p = cell()
        if k == 2: return p.line(2, 4, 2, 14, 2).line(3, 2, 3, 16, 3).line(4, 2, 4, 16, 3).line(5, 4, 5, 14, 2)
        return p.arc(3.5, 9, rx, 6.6, 0, 360, 2, 2).arc(3.5, 9, rx, 6.6, bright - 80, bright + 80, 3, 2).arc(3.5, 9, rx, 6.6, bright + 130, bright + 230, 1)
    def ghost(k): return cell().arc(5, 9, 3.6, (6.4, 5.4, 4)[k], *((115, 245), (135, 225), (155, 205))[k], (2, 1, 1)[k])
    def h0(p): p.arc(0, 0, 7.4, 10, 0, 360, 2, 4).arc(0, 0, 6.8, 9.2, 0, 360, 3, 2.6)
    def h1(p): p.arc(0, 0, 8, 14, 0, 360, 2, 2.4).arc(0, 0, 7.6, 13.4, 0, 360, 3, 1.2).arc(0, 0, 4, 7, 0, 360, 1)
    def h2(p): p.arc(0, 0, 8, 16, 196, 226, 2, 1.6).arc(0, 0, 8, 16, 240, 275, 2, 1.6).arc(0, 0, 5.6, 11, 200, 262, 1)
    def h3(p): p.arc(0, 0, 8, 16, 205, 222, 1).arc(0, 0, 8, 16, 250, 262, 1)
    look = age(38, lambda a: 'ABCDEDCB'[a // 2 % 8] if a else 'a'); tail = age(38, lambda a: '.' if a < 2 else 'FGH'[a % 3])
    return dict(art=[ring(k) for k in range(5)] + [ghost(k) for k in range(3)] + [quarter(f) for f in (h0, h1, h2, h3)], side=look, up=look, tail=tail, tail_up=tail, hit='IIJJJKKLL', hot=1, mode='turn', tall=1, on=8, sink=8, front=1)

def jet():
    "a wave of fire that swells from the nozzle on. It climbs whatever it meets"
    def wave(k, r, w=8):
        "one length of it. k: 0 out of the nozzle, 1 swelling, 2 the crest, 3 breaking up"
        p = Pic(w, 16, w - 8); s = (1, -1)[r]; h, up = ((2.6, .6), (3.8, 1.3), (4.6, 1.8), (4.2, 1.4))[k]
        for x in range(8 - w, 8):
            m = 8 + s * up * math.sin((x + 2) / 8 * math.pi * 2); t = h * (1 if w == 8 else min(1, (x + 9) / 9)) * (1 if x < 7 else .7)
            for y in range(16):
                d = abs(y - m)
                if d <= t: p.dot(x, y, 1 if d > t - 1 else 3 if d <= t * .5 else 2)
        # Spray off the crest, and holes where it breaks.
        if k == 2: p.dots((6, 8 - s * 6, 2), (3, 8 + s * 6, 2), (1, 8 - s * 6, 1))
        if k == 3: p.dots((0, 8, 0), (1, 8, 0), (0, 9, 0), (4, 5, 0), (3, 12, 0), (4, 12, 0), (2, 10, 1), (7, 11, 0), (6, 4, 2), (1, 3, 1))
        return p
    def link(k):
        p = cell(); h = (2, 3)[k]
        for x in range(8):
            for y in range(16):
                d = abs(y - 8 - (.6, 1.2)[k] * math.sin((x + 6) / 8 * math.pi * 2))
                if d <= h: p.dot(x, y, 1 if d > h - 1 else 3 if d < h * .4 else 2)
        return p
    # Around the middle of their foot, and leaning on what's in front.
    def h0(p): p.blob(0, -3, 8, 4, 1).blob(0, -3, 7, 3.2, 2).tongue(2, -3, 4, -16, 4.6, 1.5, 1.5).tongue(-3, -3, -4, -11, 3.4, -1, 1.3).tongue(-6, -2, -8, -6, 2, -1, 1).blob(1, -3, 5.6, 2.8, 3)
    def h1(p): p.tongue(3, -2, 5, -16, 3.4, 2, 1.2).tongue(-2, -1, -2, -13, 3, -2, 1.1).tongue(-6, 0, -8, -8, 1.8, -1, .8).blob(1, -1, 5, 1.6, 2).blob(2, -1, 3, 1, 3)
    def h2(p): p.tongue(-3, -8, -4, -15, 2, -1, .7).tongue(-7, -4, -7, -10, 1.4, -1, 0).dots((-3, -2, 1), (-6, -1, 2), (-1, -13, 1), (-1, -5, 1))
    s = raised(3, [wave(k, r) for k in range(4) for r in range(2)][:7]) + [upright(wave(k, 0, 16)) for k in range(4)] + raised(3, [link(k) for k in range(2)]) + halves(h0) + halves(h1) + [quarter(h2)]
    return dict(art=s, side=age(13, lambda a: 'AACCDDEEFFEEG'[min(a, 12)], 'GGG'), up=age(13, lambda a: 'HHIIJJIIJJJK'[min(a, 11)], 'KKK'),
                tail=age(13, lambda a: '.LLLMMMMMMMM'[min(a, 11)], '.'), tail_up='.' * 64, hit='NNPPPRRRR', hit_right='OOQQQRRRR', lift=5, sink=9, on=3, front=6, hot=1)

SHOTS = dict(spark=spark, scatter=scatter, gob=gob, needle=needle, halo=halo, jet=jet)

# ---- at the muzzle ----
# Drawn pointing right with the end of the barrel at (0, 0). `tips` are those ends from his hand: right, up, down.
TIPS = dict(spark=((8, -2), (-2, -7), (2, 8)), scatter=((11, -2), (-2, -10), (2, 10)), gob=((9, -3), (-3, -8), (3, 10)), needle=((14, -2), (-2, -13), (2, 14)),
            halo=((8, -4), (-4, -8), (4, 9)), jet=((10, -2), (0, -9), (2, 10)))
def canvas(): return Pic(48, 48, 16, 24)
def ray(p, a, r0, r1, w, top=3, core=1.):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return p.tongue(r0 * c, r0 * s, r1 * c, r1 * s, w, 0, core, top)

def flash_spark(k):
    p = canvas()
    if k == 0:
        for a, r in ((0, 13), (52, 9), (-52, 9), (105, 7), (-105, 7)): ray(p, a, 0, r, 2.2)
        p.blob(1, 0, 4, 4, 3).path([(4, -4), (7, -5), (8, -8), (11, -8)], 2).path([(4, 4), (6, 7), (9, 7), (10, 10)], 2)
    if k == 1: p.blob(0, 0, 2.4, 2.8, 2).blob(0, 0, 1.4, 1.8, 3).path([(3, -5), (5, -6), (5, -9), (8, -11)], 3).path([(3, 5), (5, 7), (5, 10), (8, 11)], 3).path([(-1, -4), (-2, -7)], 2).path([(-1, 4), (-2, 7)], 2)
    if k == 2: p.path([(6, -8), (9, -9), (10, -11)], 1).path([(7, 7), (9, 9)], 1).dots((12, -2, 2), (3, 0, 1), (11, 3, 1), (4, -6, 2), (5, 6, 2))
    return p
def flash_scatter(k):
    p = canvas()
    if k == 0:
        for a, r, w in ((0, 23, 5), (-20, 21, 4.4), (20, 21, 4.4), (-40, 14, 3.4), (40, 14, 3.4)): ray(p, a, 0, r, w)
        p.blob(5, 0, 7, 5.4, 3)
    if k == 1:
        for a, r, w in ((0, 22, 3), (-24, 22, 3), (24, 22, 3)): ray(p, a, 6, r, w)
        p.blob(3, 0, 5, 4, 2).blob(3, 0, 3.4, 2.6, 3).dots((14, -10, 2), (16, 10, 2), (20, -5, 2), (21, 4, 3))
    if k == 2:
        for a, r in ((0, 20), (-26, 21), (26, 21)): ray(p, a, 13, r, 1.8, 2)
        p.arc(3, 0, 4, 5, 0, 360, 1).dots((10, -9, 1), (11, 8, 2), (6, -3, 2))
    if k == 3: p.arc(5, -3, 4, 4, 100, 300, 1).dots((13, -8, 1), (19, 7, 1), (16, 1, 1), (9, 5, 1))
    return p
def flash_gob(k):
    p = canvas()
    if k == 0: p.tongue(-1, 0, 12, -3, 4, -2, .8).blob(0, 1, 4, 3, 2).blob(0, 0, 2.4, 1.6, 3).dots((4, 6, 2), (4, 7, 1), (9, 3, 2))
    if k == 1: p.path([(0, 1), (4, 2), (8, 0), (12, -3)], 2).path([(0, 2), (4, 3), (8, 1)], 1).blob(0, 1, 3, 2.2, 2).dots((3, 8, 2), (3, 9, 1), (9, 6, 2), (12, -4, 3))
    if k == 2: p.dots((1, 3, 2), (1, 4, 2), (1, 5, 1), (5, 9, 1), (8, 5, 2), (9, 6, 1), (11, 1, 1))
    if k == 3: p.dots((1, 5, 2), (1, 6, 2), (1, 7, 1), (7, 11, 1))
    return p
def flash_needle(k):
    p = canvas()
    if k == 0: p.line(-2, 0, 27, 0, 3).line(0, -1, 16, -1, 2).line(0, 1, 16, 1, 2).line(2, -11, 2, 11, 2).line(2, -7, 2, 7, 3).line(1, -5, 1, 5, 2).line(3, -5, 3, 5, 2).line(1, -2, 6, -2, 1).line(1, 2, 6, 2, 1)
    if k == 1: p.line(4, 0, 29, 0, 2).line(10, 0, 20, 0, 3).path([(2, -8), (5, 0), (2, 8)], 2).path([(1, -6), (4, 0), (1, 6)], 1)
    if k == 2: p.line(12, 0, 28, 0, 1).dots((18, 0, 2), (24, 0, 2)).path([(4, -9), (7, -4)], 1).path([(4, 9), (7, 4)], 1)
    if k == 3: p.dots((16, 0, 1), (21, 0, 1), (26, 0, 1), (6, -10, 1), (6, 10, 1))
    return p
def flash_halo(k):
    p = canvas()
    if k == 0: p.arc(-3, 0, 11, 9, -70, 70, 1, 3).arc(-3, 0, 11, 9, -58, 58, 2, 2).arc(-3, 0, 11, 9, -40, 40, 3, 1.5)
    if k == 1: p.arc(-2, 0, 14, 12, -52, 52, 2, 1).arc(-2, 0, 14, 12, -22, 22, 3).arc(-3, 0, 8, 7, -60, 60, 1)
    if k == 2: p.arc(-2, 0, 17, 14, -52, -26, 1).arc(-2, 0, 17, 14, 26, 52, 1).dots((8, -3, 1), (8, 4, 1))
    return p
def flash_jet(k):
    p = canvas(); s = (1, -1)[k % 2]
    p.blob(1, 0, 2.6, (4, 3.2)[k % 2], 1).blob(1, 0, 1.6, (3, 2.2)[k % 2], 2).line(0, 0, 4, 0, 3)
    if k == 0: p.path([(2, -4), (4, -6), (7, -6)], 2).path([(2, 4), (4, 7)], 2).dots((9, -5, 1), (6, 8, 1), (3, -8, 1))
    if k == 1: p.path([(2, -3), (4, -5)], 2).path([(2, 4), (5, 5), (7, 7)], 2).dots((6, -7, 2), (9, 8, 1), (3, 7, 1))
    if k == 2: p.a[:] = 0; p.dots((1, 0, 2), (1, 1, 2), (2, 3, 1), (4, 6, 1), (3, 2, 1))
    return p
# Which drawing at each age, 0 for none.
FLASH = dict(spark=(3, '11223300'), scatter=(4, '11223344'), gob=(4, '11223344'), needle=(4, '11223344'), halo=(3, '11223300'), jet=(3, '11223000'))

# ---- in his hand ----
def base():
    s = open(os.path.join(ROOT, 'knight_weapons.blood')).read(); out = {}
    arts = dict(re.findall(r'const (GUN_\w+): str = """\n(.*?)"""', s, re.S))
    for n, x, y, spots in re.findall(r'part\(STEEL, (GUN_\w+), (-?\d+), (-?\d+), \[(.*?)\]\)', s):
        rows = [[0 if c == '.' else int(c) for c in l.strip()] for l in arts[n].strip().split('\n')]
        out[n[4:].lower()] = (np.array(rows, np.uint8), int(x), int(y), [tuple(map(int, q)) for q in re.findall(r'\((-?\d+), (-?\d+)\)', spots)])
    return out
BASE = base()
BACK = (0, 2, 2, 1, 0, 0, 1, 0)         # how far each drawing of an ordinary gun sits behind its place
KICK = dict(scatter=(0, 4, 4, 3, 1, 0, 1, 0), needle=(0, 4, 3, 2, 1, 0, 1, 0), gob=(0, 2, 1, 1, 1, 1, 2, 0), halo=(0, 2, 1, 1, 0, 1, 2, 0), jet=(0, 1, 2, 1, 0, 0, 0, 0))
LIFT = dict(spark=(0, 1, 1, 0, 0, 0, 0, 0), scatter=(0, 2, 3, 2, 0, 0, 0, 0), gob=(0, 2, 1, 1, 0, -1, -2, 0), needle=(0, 1, 1, 0, 0, 0, 0, 0), halo=(0, 1, 0, 0, 0, 0, -1, 0))
SHIFT = (0, -2, -2)                     # up and down he holds it nearer, in line with where the shots come from
def swap(rows, *edits):
    a = rows.copy()
    for y, x, t in edits:
        for i, c in enumerate(t):
            if c != ' ': a[y, x + i] = 0 if c == '.' else int(c)
    return a
def held(gun, aim, k):
    "one drawing of a gun: its dots, and where they go from his hand"
    a, x, y, spots = BASE[gun + '_' + ('right', 'up', 'down')[aim]]; a = a.copy()
    if gun == 'spark' and aim == 0 and k in (5, 6): a = swap(a, (1, 0, '1322'))
    if gun == 'jet' and aim == 0:
        wheel = (None, ('..11111', '..13331'), ('..11111', '..12321'), ('...111.', '...131.'), ('....1..', '....1..'), None, None, ('...111.', '...131.'))[k]
        if wheel: a = swap(a, (0, 0, wheel[0]), (1, 0, wheel[1]))
    if gun == 'halo' and k in (1, 2, 3, 4):
        # The ring has gone: only its hook is left until it's back.
        h = {0: ['.........', '.........', '.1.......', '131......', '1331.....', '.1331....', '12111....', '121......', '11.......'],
             1: ['.........', '.........', '.........', '.........', '.11......', '1331.....', '.13311...', '..1331221', '..111.111'],
             2: ['111.111..', '12213331.', '.1133.11.', '..131....', '..11.....', '.........', '.........', '.........', '.........']}[aim]
        a = np.array([[0 if c == '.' else int(c) for c in r] for r in h], np.uint8)
    if gun == 'gob' and aim == 0 and k in (1, 2, 3): a = swap(a, (2, 1, '1111111'), (3, 1, '1111111')) if k == 1 else swap(a, (2, 2, '11111'))
    hot = {1: 2, 2: 1}.get(k, 0) if gun not in ('gob', 'halo') else 0
    if gun == 'needle': hot = {1: 2, 2: 2, 3: 1}.get(k, 0)
    if gun == 'scatter': hot = {1: 2, 2: 2, 3: 2}.get(k, 0)
    if gun == 'jet': hot = 0
    n = KICK.get(gun, BACK)[k]; up = LIFT.get(gun, (0,) * 8)[k]
    # Held up it's jolted back and not down, where it would share more lines with a crowd overhead.
    dx, dy = ((-n, -up), (-n, 0), (0, -n))[aim]
    h, w = a.shape; f = np.zeros_like(a)
    if hot:
        # The end of the barrel glows: the sprite it's in turns to fire. A gun of one sprite does it only as it fires.
        if w > 8 and aim == 0: f[:, 8:] = 1
        elif w <= 8 and (k == 1 or gun in ('needle', 'scatter') and k == 2): f[:] = 1
    if k in (5, 6, 7) and gun in ('spark', 'scatter', 'needle'):
        # A glint runs up the barrel before the next one.
        b = a if aim == 0 else a.T; r = max(range(b.shape[0]), key=lambda r: (b[r] == 3).sum() + (b[r] == 2).sum())
        c = {5: 3, 6: b.shape[1] - 4, 7: 5}[k]
        for q in range(c, min(c + 3, b.shape[1])):
            if b[r, q]: b[r, q] = 3
    out = np.where(a == 0, 0, a + 3 * f)
    # A sprite stays on its own lines if its dots allow it, so a kick doesn't cost the creatures on the next ones.
    X, Y = x + dx + SHIFT[aim], y + dy; at = []
    for sx, sy in spots:
        sx += dx + SHIFT[aim]; rows = [r + Y for r, c in np.argwhere(out) if sx <= c + X < sx + 8]
        at.append((sx, sy if rows and sy <= min(rows) and max(rows) < sy + 16 else sy + dy))
    return out, X, Y, at
# Which drawing at each age, and from 31 on in turn with 7: 1 and 2 kick, 3 and 4 come back, 5 and 6 get ready for the next.
HELD = dict(spark='11223456' + '4' * 8 + '0' * 16, scatter='111222333344444400005566' + '0' * 8, gob='11122333444400005566' + '0' * 12, needle='1112223333444440000055566' + '0' * 7,
            halo='11223334444444456600000000000000', jet='1234' + '4' * 4 + '0' * 24)

# ---- into the cartridge ----
def cover(a, x, y):
    "the fewest 8x16 sprites that hide every dot of a picture whose corner is (x, y)"
    best = None; pts = np.argwhere(a)
    if not len(pts): return [(x, y)]
    for ox in range(8):
        cols = {}
        for r, c in pts: cols.setdefault((c + ox) // 8, []).append(r)
        spots = []
        for c, rows in cols.items():
            rows = sorted(set(rows))
            while rows: top = rows[0]; spots.append((c * 8 - ox + x, int(top) + y)); rows = [r for r in rows if r >= top + 16]
        if best is None or len(spots) < len(best): best = spots
    return sorted(best)
def crop(p):
    pts = np.argwhere(p.a); (y0, x0), (y1, x1) = pts.min(0), pts.max(0); return p.a[y0:y1 + 1, x0:x1 + 1], int(x0) - p.ox, int(y0) - p.oy
def flashes(gun):
    "right, then up. Down is up over again, turned over"
    n = FLASH[gun][0]; f = globals()['flash_' + gun]; out = []
    for aim in (0, 1):
        for k in range(n):
            p = f(k); p = p.turned() if aim else p; a, x, y = crop(p); tx, ty = TIPS[gun][aim]; tx += SHIFT[aim]; out.append((a, x + tx, y + ty, cover(a, x + tx, y + ty)))
    return out
def text(pics):
    h = max(a.shape[0] for a in pics); rows = []
    for r in range(h): rows.append('    ' + ' '.join(''.join('.123abc'[v] for v in a[r]) if r < a.shape[0] else '.' * a.shape[1] for a in pics))
    return '"""\n' + '\n'.join(rows) + '\n    """'

def gob_levels():
    out = []
    pots = [np.array([[int(c) if c != '.' else 0 for c in row] for row in rows], np.uint8)
            for rows in zip(*(line.split() for line in GOB_POTS.strip().splitlines()))]
    for i,pot in enumerate(pots,2):
        assert pot.shape == (8,16)
        # The candle and his coat put their brightest colour in slot two.
        inks = np.array({4: [0,1,3,2], 6: [0,3,1,2]}.get(i, [0,1,2,3]))
        pots[i-2] = inks[pot]
        out.append('const GOB_%d: str = %s\n' % (i, text([inks[p.a] for p in gob(i)['art']])))
    out.append('const GOB_POTS: str = %s\n' % text([a for p in pots for a in (p[:,:8],p[:,8:],np.rot90(p),np.rot90(p,-1))]))
    return out

def emit():
    out = gob_levels(); look = {}
    for g in GUNS:
        s = SHOTS[g](); look[g] = s; assert len(s['art']) <= 18, (g, len(s['art'])); G = g.upper()
        for key in ('side', 'up', 'tail', 'tail_up'): assert len(s[key]) == 64, (g, key, len(s[key]))
        out.append('const %s_SHOTS: str = %s\n' % (G, text([p.a for p in s['art']])))
        out.append('const %s_FLASH: str = %s\n' % (G, text([a for a, *_ in flashes(g)])))
        for aim, n in enumerate(('RIGHT', 'UP', 'DOWN')): out.append('const %s_HELD_%s: str = %s\n' % (G, n, text([held(g, aim, k)[0] for k in range(8)])))
    pic = lambda a, x, y, spots: 'Spot { x: %d, y: %d, at: [%s] }' % (x, y, ', '.join('(%d, %d)' % q for q in spots))
    out.append('fn looks() -> Vec<Look> {\n    [\n')
    for g in GUNS:
        s = look[g]; G = g.upper()
        out.append('        Look {\n            shots: %s_SHOTS, mode: %s,\n' % (G, dict(fall='FALLS', turn='TURNS').get(s.get('mode'), 'FLIES')))
        for k in ('side', 'up', 'tail', 'tail_up'): out.append('            %s: "%s",\n' % (k, s[k]))
        out.append('            hit: "%s", hit_right: "%s", hot: %d, tall: %s, thin: %s, lift: %d, sink: %d, on: %d, front: %d, blast: "%s", blast_at: "%s", blast_dy: "%s",\n' % (s['hit'], s.get('hit_right', s['hit']), s.get('hot', 0), 'true' if s.get('tall') else 'false', 'true' if s.get('thin') else 'false', s.get('lift', 0), s.get('sink', 0) % 256, s.get('on', 1), s.get('front', 255), ''.join(s.get('blast', [])), s.get('blast_at', ''), s.get('blast_dy', '')))
        out.append('            flash: %s_FLASH, flash_at: "%s", flashes: [\n%s            ],\n' % (G, FLASH[g][1], ''.join('                %s,\n' % pic(*q) for q in flashes(g))))
        out.append('            held: [%s_HELD_RIGHT, %s_HELD_UP, %s_HELD_DOWN], held_at: "%s", holds: [\n%s            ],\n        },\n' % (G, G, G, HELD[g], ''.join('                %s,\n' % pic(*held(g, aim, k)) for aim in range(3) for k in range(8))))
    out.append('    ]\n}\n')
    return '\n'.join(out[:out.index('fn looks() -> Vec<Look> {\n    [\n')]) + '\n' + ''.join(out[out.index('fn looks() -> Vec<Look> {\n    [\n'):])

FIRE = [None, (156, 57, 8), (255, 156, 24), (255, 255, 198)]; HOT = [None, (255, 181, 66), (255, 255, 239), (255, 255, 255)]; STEEL = [None, (16, 16, 41), (148, 181, 222), (255, 255, 255)]
def draw(im, a, x, y, hot=False):
    for (r, c), v in np.ndenumerate(a):
        if v: im.putpixel((x + c, y + r), FIRE[v - 3] if v > 3 else (HOT if hot else FIRE if hot is not None else STEEL)[v])
def sheet(path):
    from PIL import Image
    im = Image.new('RGB', (420, 6 * 74), (24, 42, 52))
    for i, g in enumerate(GUNS):
        s = SHOTS[g](); y = i * 74
        for k, p in enumerate(s['art']): draw(im, p.a, 2 + k * 11, y + 2)
        # the shot as it's seen: its head and tail at every other age
        for n, left in enumerate(range(30, -1, -2) if g != 'gob' else range(0, 16)):
            for key, dx in (('tail', -8), ('side', 0)):
                c = s[key][left]
                if c != '.': draw(im, s['art'][ord(c.upper()) - 65].a, 212 + n * 19 + (dx if g in ('spark', 'scatter', 'needle', 'jet') else -4 if key == 'tail' else 0), y + 2, c.islower()) if 212 + n * 19 < 408 else 0
        x = 2
        for a, X, Y, spots in flashes(g)[:4]: draw(im, a, x, y + 22); x += a.shape[1] + 3
        x = 130
        for aim in range(3):
            for k in range(8): a, X, Y, spots = held(g, aim, k); draw(im, a, x, y + 22 + aim * 17, None) if x < 400 else 0; x += 15
            x = 130
        if 'blast' in s:
            for k, q in enumerate(s['blast']):
                for n, c in enumerate(q):
                    if c != '.':
                        a = s['art'][ord(c) - 65].a; r, o = divmod(n, 2); bx = 262 + k * 36
                        draw(im, a, bx + 8 - 8 * o, y + 22 + 16 * r); draw(im, a[:, ::-1], bx + 16 + 8 * o, y + 22 + 16 * r)
        else:
            for k in range(0, 9, 2):
                c = s['hit'][k]
                if c != '.': a = s['art'][ord(c) - 65].a; draw(im, a, 262 + k * 9, y + 30); draw(im, a[:, ::-1], 270 + k * 9, y + 30)
    im.resize((im.width * 4, im.height * 4), 0).save(path)

if __name__ == '__main__':
    if '--write' in sys.argv:
        path = os.path.join(ROOT, 'knight_shots.blood'); s = open(path).read(); mark = '// ---- drawn by work/art/draw/guns.py ----\n'
        assert mark in s; open(path, 'w').write(s[:s.index(mark)] + mark + '\n' + emit())
    else: sheet(sys.argv[1] if len(sys.argv) > 1 else 'guns.png')
