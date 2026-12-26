"""The full-screen pictures: title, death, dawn, credits, mirror."""
from paint import *
rng = np.random.default_rng(4)
def candle(p, x, w, top, base, light, warm=5, power=1.0, drips=((-.8, .2), (-.3, .1), (.25, .34), (.85, .16))):
    """A dead candle as tall as a tower: a lip of old wax round its top, runs down it, a bent black wick, and one side bright where the light finds it."""
    lx, ly, reach = light; side = np.sign(lx - x) or 1; r = w / 2; h = base - top; d = np.hypot(p.X - lx, (p.Y - ly) * .6); fall = np.clip(1.25 / (1 + (d / reach) ** 2), 0, 1) * power
    trunk = (np.abs(p.X - x) < r) & (p.Y > top + r * .25) & (p.Y < base + np.sqrt(np.clip(1 - ((p.X - x) / r) ** 2, 0, 1)) * w * .1); ry = max(1.6, r * .3)
    lip = p.ell(x, top + ry, r + max(1, w * .08), ry); runs = np.zeros_like(trunk)
    for k, ln in drips: q = max(1.1, w * .1); cx = x + k * r; e = top + ry + ln * min(h, w * 2.4); runs |= (np.abs(p.X - cx) < q) & (p.Y > top + ry) & (p.Y < e) | p.ell(cx, e, q * 1.25, q * 1.6)
    wax = lip | runs; body = trunk | wax; ink = body.copy()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): ink |= np.roll(np.roll(body, a, 0), b, 1)
    p.soft(ink & ~body, 0, warm); f = (p.X - x) * side / r; p.soft(trunk, np.clip((f + .5) / 1.35, 0, 1) ** 1.25 * 2.5 * fall, warm)
    shade = trunk & ~wax & (np.roll(wax, 1, 0) | np.roll(wax, -int(side), 1)); p.soft(shade, np.clip(p.v - 1.1, 0, 3), warm); p.soft(wax, np.maximum(np.clip((f + .8) / 1.4, 0, 1) * 3, .9) * np.maximum(fall, .5), warm)
    e = wax & ~np.roll(wax, -int(side), 1) & (f > -.6); p.soft(e, 3 * fall, warm); up = lip & ~np.roll(lip, 1, 0) & (f > -.7); p.soft(up, 3 * fall, warm); e = trunk & ~np.roll(trunk, -int(side), 1); p.soft(e, 3 * fall, warm)
    n = max(4, w * .34); m = p.v < 0
    for k in np.linspace(0, 1, 24): m |= p.ell(x + side * n * .3 * k * k, top + ry * .8 - n * k, max(.8, w * .045))
    p.flat(m, 1, warm); return body | m
def floor(p, y0, light, warm=5, cx=80, rows_=9):
    """Flagstones running to a point behind him, seen only where his light falls."""
    lx, ly, rx, ry = light; m = p.Y > y0; z = np.maximum(p.Y - y0, .5); d = np.sqrt(((p.X - lx) / rx) ** 2 + ((p.Y - ly) / ry) ** 2); v = 2.7 * np.clip(1 - d, 0, 1) ** .9
    u = (p.X - cx) / z; w = 60 / z; line = (np.abs(u * 2.2 - np.round(u * 2.2)) < .06 + .02 * w / 4) | (np.abs(w - np.round(w)) < .035 * w); p.soft(m, np.where(line, v * .35, v), warm)
def paste_hero(p, c, q, x, y, pal_of, dark=()):
    """The hero drawn into a picture. pal_of: his sprite palette to (palette here, his colour to colour here)."""
    for j, i in np.argwhere(c):
        X, Y = x + i - 48, y + j - 56
        if 0 <= X < p.w and 0 <= Y < p.h: m, t = pal_of[int(q[j, i])]; k = np.zeros(p.v.shape, bool); k[Y, X] = 1; p.flat(k, t[int(c[j, i])], m)
COLD = [(2, 3, 9), K, (5, 8, 16), (9, 14, 23)]; WARM = [(8, 3, 2), K, (18, 8, 3), (30, 18, 6)]; WAX = (31, 29, 23)
TITLE_PALS = [COLD, PALS[1], PALS[2], PALS[3], PALS[4], WARM, [WARM[0], K, WAX, WARM[2]], [WARM[0], K, WARM[2], WARM[3]]]
FLAME = [(31, 15, 2), (31, 28, 9), (31, 31, 24)]
def title():
    p = Paint(TITLE_PALS); L = (80, 72, 58); d = np.hypot(p.X - 80, p.Y - 70)
    p.soft(p.Y < 92, .9 * np.clip(1 - p.Y / 27, 0, 1), 0)                                                               # night in the roof
    p.soft((p.Y < 92) & (d < 58), 2.9 * np.clip(1 - d / 58, 0, 1) ** 1.2, 5)                                             # what he lights of it
    floor(p, 91, (80, 96, 78, 9))
    for x, w, t, b in ((59, 8, 73, 92), (41, 13, 64, 95), (12, 23, 30, 101)):
        for s in (-1, 1): candle(p, 80 + s * (80 - x), w, t + (4 if s > 0 else 0) * w / 13, b, L)
    p.only = (0, 5, 6, 7); a = EMBLEMS['wick'][0]; a = np.where(np.isin(a, (0, 3)), 1, a); p.stamp(a, 16, 3, 6, skip=1, out=2)
    for y in range(7):
        for x in range(2, 18):
            if (p.m[y * 8:y * 8 + 8, x * 8:x * 8 + 8] == 6).any(): p.force[x, y] = 6
    return p
def big_flame(f):
    """The flame on the I of WICK, 16x26, in the hero's own fire: burnt orange, orange, white-hot. It leans, stretches and settles."""
    Y, X = np.mgrid[0:32, 0:16] + .5; a = np.zeros((32, 16), np.uint8); lean, h, w = ((0, 23, 7.2), (1.6, 25, 6.8), (.4, 21, 7.6), (-1.6, 24, 7))[f]
    for c, k, u in ((1, 1, 1), (2, .8, .8), (3, .5, .5)):
        t = np.clip((29 - Y) / (h * u), 0, 1.2); cx = 8 + lean * np.maximum((29 - Y) / h, 0) ** 2 * 1.6; a[(Y < 29) & (t < 1) & (np.abs(X - cx) < w * k * np.sqrt(np.clip(t * 5, 0, 1)) * np.clip(1 - t, 0, 1) ** .75 * 1.18)] = c
    return a
def cut_sprites(a, x, y, pal): return [(x + i, y + j, a[j:j + 16, i:i + 8], pal, False) for j in range(0, a.shape[0], 16) for i in range(0, a.shape[1], 8) if a[j:j + 16, i:i + 8].any()]
def title_sprites(f):
    from gb import Hero
    H = Hero(); return H.sprites('idle', f * 6, 80, 98) + cut_sprites(big_flame(f), 62, 1, 2), H.pal
# name: how to paint it, its moving sprites (frame -> sprites, palettes), frames, game frames each, where the engine writes: what, x, y, step across, step down, across, count
PICTURES = {
 'title': (title, title_sprites, 4, 6, [('menu', 6, 13, 0, 2, 1, 3), ('hold', 12, 17, 1, 0, 7, 7)]),
}
_made = {}
def made(n):
    if n not in _made: p = PICTURES[n][0](); _made[n] = (p, p.page(getattr(p, 'only', range(8))))
    return _made[n]
def words_on(n, pg):
    """Example words where the engine will write them."""
    if n == 'title': pg.text(6, 13, 'CONTINUE', FIRE); pg.text(4, 13, '>', FIRE); pg.text(6, 15, 'NEW CANDLE', STEEL); pg.text(6, 17, 'ERASE', GREY)
def shown(n, f=0, words=True):
    from gb import Screen
    pg = made(n)[1]; q = Page(); q.a, q.p, q.pals = pg.a.copy(), pg.p.copy(), pg.pals
    if words: words_on(n, q)
    im = np.array(q.image()); cast = PICTURES[n][1]; s = Screen(160, 144); s.line = 0
    if cast: im = s.show(im, np.zeros((144, 160), bool), *cast(f)); assert s.lost == 0, (n, s.lost)
    return Image.fromarray(im), s
if __name__ == '__main__':
    for n in sys.argv[1:] or PICTURES:
        p, pg = made(n); im, s = shown(n); print(n, 'tiles', tiles_of(pg), 'worst fit', int(p.err.max()), 'palettes', sorted(map(int, set(pg.p.ravel()))), 'sprites', s.oam, 'a line', s.most); im.save(f'../{n}_1x.png'); im.resize((800, 720), 0).save(f'../{n}.png')
