"""The Game Boy's picture chip, near enough: a background of tiles, 8x16 sprites in priority order, ten to a line. Also the hero, from his compiled tables."""
from kit import np, Image, to8, room
from fighter import A
def rgb(p): return np.array([(0, 0, 0)] + [to8(c) for c in p], np.uint8)
class Rom:
    def __init__(s, name, prefix):
        s.b = open(f'../build/{name}.rom', 'rb').read(); s.t = {w[0]: (int(w[1]), int(w[2])) for w in (l.split() for l in open(f'../build/{name}.txt')) if w[0].startswith(prefix)}
    def rd(s, at, n, bank): return s.b[bank * 0x4000 + at - 0x4000:][:n]
    def tiles(s, at, n, bank):
        """n sprites of 8x16 pixels."""
        r = np.frombuffer(s.rd(at, n * 32, bank), np.uint8).reshape(n, 16, 2); bit = np.unpackbits(r, axis=2).reshape(n, 16, 2, 8); return bit[:, :, 0] | bit[:, :, 1] << 1
sg = lambda b: b - 256 if b > 127 else b
class Hero:
    """Gives his sprites, front to back: (x, y, pixels, palette, flip)."""
    def __init__(s):
        s.r = Rom('hero', 'hero_'); s.w = Rom('arms', 'weapon_'); s.bank = s.r.t['hero_frames'][1]; s.names = list(A); s.memo = {}
        q = open('../build/hero.pal', 'rb').read(); c = [q[i] | q[i + 1] << 8 for i in range(0, 32, 2)]; s.pal = [[(v & 31, v >> 5 & 31, v >> 10) for v in c[i * 4 + 1:i * 4 + 4]] for i in range(4)]
    def row(s, table, i, size=8, rom=None):
        k = (table, i)
        if k not in s.memo:
            r = rom or s.r; at, bank = r.t[table]; w = r.rd(at + i * size, size, bank); n = w[3]; px = r.tiles(w[1] | w[2] << 8, n, w[0]); l = r.rd(w[4] | w[5] << 8, n * 4, bank); s.memo[k] = (w, [(sg(l[j * 4 + 1]), sg(l[j * 4]), px[l[j * 4 + 2] // 2], l[j * 4 + 3]) for j in range(n)])
        return s.memo[k]
    def length(s, anim): at, b = s.r.t['hero_animations']; return s.r.rd(at + s.names.index(anim) * 8, 8, b)[7]
    def sprites(s, anim, t, x, y, left=False, size=2, bare=False):
        at, b = s.r.t['hero_animations']; a = s.r.rd(at + s.names.index(anim) * 8, 8, b); st = s.r.rd(a[0] | a[1] << 8, a[2] * 2, b); T = a[7]; u = t % T if a[3] else min(t, T - 1); k = 0
        while u >= st[k * 2 + 1] and k < a[2] - 1: u -= st[k * 2 + 1]; k += 1
        w, fr = s.row('hero_frames', st[k * 2], 16); out = []; t2 = t % T if a[3] else t
        q = (t2 - a[6]) // 3 if a[5] != 255 and t2 >= a[6] else 9
        def put(sp, ox, oy):
            for sx, sy, px, pal in sp: xx = ox + sx; out.append((x + (-8 - xx if left else xx), y + oy + sy, px, pal, left))
        if q < 3: put(s.row('hero_arcs', a[5] + q)[1], 0, 0)
        elif not bare:
            for hx, hy, h in ((w[8], w[9], w[10]), (w[11], w[12], w[13])):
                if h != 255: put(s.row('hero_guns' if h >= 32 else 'hero_blades', h & 31)[1], sg(hx), sg(hy))
        put(fr, 0, 0)
        if a[4] != 255 and w[7] != 128: at, _ = s.r.t['hero_moods']; m = s.r.rd(at + a[4] * 4, 4, b); i = t // m[2] % m[1]; put((s.row('hero_flames_high', m[3] + i) if size == 3 else s.row('hero_flames', m[0] + i * 3 + size))[1], sg(w[6]), sg(w[7]))
        return out
    def fx(s, i, x, y): return [(x + sx, y + sy, px, pal, False) for sx, sy, px, pal in s.row('weapon_effects', i, 8, s.w)[1]]
class Screen:
    """`back` is an RGB picture, `solid` the pixels where the background covers sprites. Lost sprites are counted."""
    def __init__(s, w=160, h=128): s.w, s.h = w, h; s.lost = 0; s.most = 0; s.oam = 0; s.late = 0
    def show(s, back, solid, sprites, pals):
        """Sprites front first; pals[i] is three colours."""
        im = back.copy(); n = np.zeros(s.h, int); draw = []; s.over = []
        on = [q for q in sprites if -8 < q[0] < s.w and -16 < q[1] < s.h]; s.oam = max(s.oam, len(on))
        for i, (x, y, px, pal, flip) in enumerate(on):
            if i >= 40: s.lost += 16; continue
            y0, y1 = max(0, y), min(s.h, y + 16); ok = np.zeros(16, bool); ok[y0 - y:y1 - y] = n[y0:y1] < 10; s.lost += int((~ok[y0 - y:max(y0, min(y1, 112)) - y]).sum()); n[y0:y1] += 1; draw.append((x, y, px, pal, flip, ok))
        s.most = max(s.most, int(n[:112].max())); s.line = int(n[:112].max())
        for x, y, px, pal, flip, ok in reversed(draw):
            q = px[:, ::-1] if flip else px; x0, x1, y0, y1 = max(0, x), min(s.w, x + 8), max(0, y), min(s.h, y + 16); q = q[y0 - y:y1 - y, x0 - x:x1 - x]; m = (q > 0) & ok[y0 - y:y1 - y, None] & ~solid[y0:y1, x0:x1]; t = im[y0:y1, x0:x1]; t[m] = rgb(pals[pal])[q[m]]
        return im
