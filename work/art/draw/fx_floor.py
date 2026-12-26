"""Cracks, scorch and the shock along the floor, as background tiles in each area's own ROCK and GLOW colours. FLOORS[name] = (area, pixels, palette of each 8x8 cell; -1 leaves the room's tile alone)."""
from tempfile import gettempdir
import importlib
from kit import *
AREAS = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']; CELLS = {n: importlib.import_module(n).area() for n in AREAS}
def ground(area, w):
    """A flat floor's top row, as the room draws it."""
    a = np.zeros((16, w), np.uint8)
    for x in range(0, w, 8):
        for y in (0, 8): a[y:y + 8, x:x + 8] = rock_quarter(CELLS[area]['pics']['rock2' if x % 40 == 16 else 'rock'], 1, y // 8 * 2 + x // 8 % 2)
    return a
# each crack is jagged lines from the blow at the top middle: (points, width at the start, at the end)
CRACKS = dict(
    crack_small=(16, [([(0, 0), (-2, 4), (0, 7), (-3, 12)], 1.5, .5), ([(-1, 4), (4, 5), (6, 9)], .8, .5), ([(-1, 1), (-6, 2)], .8, .5)]),
    crack=(48, [([(0, 0), (-3, 4), (1, 8), (-2, 14)], 2.2, .6), ([(-2, 3), (-8, 3), (-12, 7), (-18, 6), (-22, 10)], 1.2, .5), ([(0, 4), (7, 5), (11, 3), (17, 7), (22, 6)], 1.2, .5), ([(-11, 6), (-13, 12)], .7, .5), ([(12, 4), (13, 10), (17, 13)], .7, .5)]),
    crack_big=(80, [([(0, 0), (-4, 4), (2, 9), (-2, 15)], 3.4, 1), ([(-2, 3), (-10, 4), (-15, 8), (-24, 5), (-31, 9), (-38, 7)], 1.8, .5), ([(1, 4), (9, 6), (14, 3), (23, 7), (30, 5), (38, 9)], 1.8, .5), ([(-14, 7), (-17, 14)], 1, .5), ([(13, 4), (16, 10), (22, 14)], 1, .5), ([(-25, 5), (-28, 1)], .8, .5), ([(24, 7), (27, 12)], .8, .5), ([(-8, 4), (-6, 11)], .8, .5)]))
def lines(w, qs, k=1.):
    p = Pic(w, 16, ROCK); m = np.zeros((16, w), bool)
    for pts, r0, r1 in qs:
        for i, (u, v) in enumerate(zip(pts, pts[1:])):
            n = len(pts) - 1; a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n; m |= p.stroke([(w / 2 + u[0], u[1] + .5), (w / 2 + v[0], v[1] + .5)], max(a * k, .6), max(b * k, .6), curve=False)
    return m
FLOORS = {}
def keep(name, area, base, a, pal):
    """Only the tiles that changed."""
    h, w = a.shape; c = np.full((h // 8, w // 8), -1); out = np.zeros_like(a)
    for y in range(h // 8):
        for x in range(w // 8):
            k = (slice(y * 8, y * 8 + 8), slice(x * 8, x * 8 + 8))
            if (a[k] != base[k]).any(): c[y, x] = pal; out[k] = a[k]
    FLOORS[f'{name}_{area}'] = (area, out, c)
for area in AREAS:
    for n, (w, qs) in CRACKS.items():
        g = ground(area, w); m = lines(w, qs); thin = lines(w, qs, .45)
        hot = np.where(g == 0, 0, 2).astype(np.uint8); hot[g == 3] = 1; far = np.abs(np.arange(w) - w / 2 + .5) > w * .36
        wide = m | np.roll(m, 1, 1) | np.roll(m, -1, 1); a = hot.copy(); a[wide] = 1; a[m & ~far] = 3; keep(n + '_1', area, g, a, GLOW)
        lip = (g > 0) & (np.cumsum(g > 0, 0) == 1); a = hot.copy(); a[g == 3] = 2; a[lip] = 1; a[m] = 1; a[thin & ~far & (np.abs(np.arange(w) - w / 2 + .5) < w * .12)] = 3; keep(n + '_2', area, g, a, GLOW)
        a = g.copy(); near = m | np.roll(m, 1, 1) | np.roll(m, -1, 1) | np.roll(m, 1, 0); a[near & (np.cumsum(g > 0, 0) > 2)] = 1; a[thin & (np.cumsum(g > 0, 0) > 2)] = 2; mouth = m & (np.cumsum(g > 0, 0) <= 2); a[mouth] = 1; keep(n + '_3', area, g, a, ROCK)
    w = 32; g = ground(area, w)[:8]; X = np.arange(w) - w / 2 + .5; edge = 4.6 * np.sqrt(np.clip(1 - (X / 15.5) ** 2, 0, 1)) + np.array([0, 1, 0, -1, 1, 0, 0, 1])[np.arange(w) % 8]; Y = np.arange(8)[:, None]; m = (Y < edge) & (np.abs(X) < 15) & (g > 0)
    hot = np.where(g == 0, 0, 2).astype(np.uint8)
    a = hot.copy(); a[m] = 1; a[(Y < edge - 2) & (np.abs(X) < 9) & (g > 0)] = 3; keep('scorch_1', area, g, a, GLOW)
    a = hot.copy(); q = np.random.default_rng(4); a[m & (q.random(m.shape) < .22)] = 1; keep('scorch_2', area, g, a, GLOW)
    a = g.copy(); a[m] = 1; keep('scorch_3', area, g, a, ROCK)
    w = 96; g = ground(area, w)[:8]; top = np.argmax(g > 0, 0); X = np.abs(np.arange(w) - w / 2 + .5); Y = np.arange(8)[:, None]
    for i, (r, l, t) in enumerate(((10, 9, 4), (26, 9, 3), (42, 5, 2))):
        a = np.where(g == 0, 0, 2).astype(np.uint8); d = (X - r) / l; hgt = t * np.sqrt(np.clip(1 - d * d, 0, 1)); m = (Y >= top) & (Y < top + hgt); a[m] = 1; a[m & (Y < top + hgt * .6) & (d > -.4)] = 3; b = g.copy(); a[(np.cumsum(g > 0, 0) == 1) & (g > 0) & (a == 2)] = 1; touched = m.reshape(8, w // 8, 8).any((0, 2)).repeat(8); b[:, touched] = a[:, touched]; keep(f'shock_{i + 1}', area, g, b, GLOW)
KINDS = ['crack_small', 'crack', 'crack_big', 'scorch', 'shock']; ORDER = [f'{k}_{i}' for k in KINDS for i in (1, 2, 3)]
def over(im, name, area, x, y, lit):
    """Draws one onto a picture of a room, its top middle at x, y; x snaps to the tiles. Returns the pixels it covers."""
    _, a, c = FLOORS[f'{name}_{area}']; x = (x - a.shape[1] // 2 + 4) // 8 * 8; pal = CELLS[area]['lit' if lit else 'dark']
    for j, i in np.argwhere(c >= 0):
        for v in range(8):
            for u in range(8):
                X, Y = x + i * 8 + u, y + j * 8 + v
                if 0 <= X < im.shape[1] and 0 <= Y < im.shape[0]: im[Y, X] = to8(pal[c[j, i]][a[j * 8 + v, i * 8 + u]])
    return im
if __name__ == '__main__':
    o = Image.new('RGB', (6 * 164, 15 * 24), (60, 60, 60)); S = '..........'
    for k, area in enumerate(AREAS):
        for l in range(1):
            r = np.array(room(CELLS[area], ' '.join([S, '#' * 10]), [], k % 2, w=10, h=2))
            for j, n in enumerate(ORDER): o.paste(Image.fromarray(over(r.copy(), n, area, 80, 16, k % 2)[10:32]), (k * 164, j * 24))
    o.save(f'{gettempdir()}/fl1.png'); o.crop((0, 0, 492, 360)).resize((1476, 1080), 0).save(f'{gettempdir()}/fl.png'); o.crop((492, 0, 984, 360)).resize((1476, 1080), 0).save(f'{gettempdir()}/flb.png'); print(max((c >= 0).sum() for _, _, c in FLOORS.values()), len(FLOORS))
