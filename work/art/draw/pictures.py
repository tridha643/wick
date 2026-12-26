"""The full-screen pictures: title, death, dawn, credits, mirror."""
from paint import *
from paint import _4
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
# ---- death: his sword stands in the floor where he stopped, his stub at its foot, and the last smoke goes up through the moon ----
NIGHT = [(2, 3, 8), K, (6, 9, 17), (14, 20, 28)]; IRON = [(4, 5, 10), K, (13, 17, 23), (30, 31, 31)]; TALLOW = [(5, 4, 9), K, (16, 14, 16), (30, 28, 23)]; EMBER = [(8, 3, 2), K, (24, 10, 2), (31, 25, 9)]
def outline(m, n=1):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def claim(p, mask, k):
    """Every tile the mask touches wears palette k."""
    for y, x in np.argwhere(mask.reshape(p.h // 8, 8, p.w // 8, 8).any((1, 3))): p.force[int(x), int(y)] = k
def death():
    p = Paint([NIGHT, PALS[1], PALS[2], PALS[3], PALS[4], IRON, TALLOW, EMBER]); cx, cy = 80, 29; d = np.hypot(p.X - cx, p.Y - cy); ang = np.arctan2(p.Y - cy, p.X - cx); wide = 17 + (p.Y - cy) * .42
    beam = (np.abs(p.X - cx) < wide) & (p.Y > cy) & (p.Y < 80); p.soft(beam, 1.35 * np.clip(1.2 - (p.Y - cy) / 80, 0, 1) * np.clip(1.6 - np.abs(p.X - cx) / wide, 0, 1), 0)
    p.flat(d < 27, 1, 0); p.soft((d < 26) & (d > 23.5), np.clip(1.5 - (p.Y - 4) / 55, .6, 2), 0); glass = d < 22; p.soft(glass, 1.7 + 1.3 * np.clip(1 - np.hypot(p.X - 73, p.Y - 22) / 24, 0, 1), 0)
    for k in range(8): a = np.abs((ang - np.pi / 8 - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); p.flat(glass & (a * d < 1.1) & (d > 9), 1, 0)
    p.flat(glass & (np.abs(d - 9.5) < 1.1), 1, 0)
    q = np.sqrt(((p.X - 80) / 64) ** 2 + ((p.Y - 81) / 9) ** 2); p.soft((p.Y > 78) & (p.Y < 88), 2.4 * np.clip(1 - q, 0, 1), 0)                                # the floor, only where the moon reaches
    for x, y, w in ((34, 82, 11), (110, 83, 15), (118, 80, 9)): p.flat(p.rect(x, y, w, 1), 1, 0)
    sx = 92; edge = p.poly([(sx - 4.5, 24), (sx + 4.5, 24), (sx + 4, 81), (sx - 4, 81)]); hilt = p.rect(sx - 2, 7, 4, 16) | p.ell(sx, 5.5, 3.4); guard = p.poly([(sx - 12, 19), (sx - 11, 18), (sx, 21), (sx + 11, 18), (sx + 12, 19), (sx + 11, 23), (sx + 4, 25), (sx - 4, 25), (sx - 11, 23)]); whole = edge | hilt | guard
    p.flat(outline(whole) & ~whole, 1, 5); p.flat(edge, 2, 5); p.soft(edge & (p.X > sx), np.clip(2.2 - (p.Y - 24) / 46, 1, 2), 5); p.flat(p.rect(sx - 1, 26, 1.6, 44) & edge, 1, 5); p.flat(edge & (p.X < sx - 2) & (p.Y < 74), 3, 5)
    p.flat(guard, 2, 5); p.flat(guard & ~np.roll(guard, 1, 0), 3, 5); p.flat(guard & ~np.roll(guard, -1, 0), 0, 5); p.flat(hilt, 0, 5); p.flat(hilt & (p.X < sx), 2, 5); p.flat(hilt & (np.floor(p.Y / 2) % 2 == 0) & (p.Y > 9) & (p.Y < 19), 1, 5); p.flat(p.ell(sx - 1, 4.6, 1.3), 3, 5)
    stub = p.poly([(60, 81), (60.5, 60), (62, 57.5), (66, 58.6), (72, 56), (77.6, 58), (79, 61), (80, 81)]); pool = p.poly([(50, 84), (54, 81.4), (60, 79), (80, 79), (90, 81), (100, 84), (94, 86.6), (80, 87.6), (62, 87.6), (52, 86.4)]); body = stub | pool            # what is left of him
    p.flat(outline(body) & ~body, 1, 6); p.flat(pool, 2, 6); p.flat(pool & ~np.roll(pool, 1, 0), 3, 6); p.flat(pool & ~np.roll(pool, -1, 0), 0, 6); p.flat(p.rect(66, 83, 16, 1) | p.rect(74, 85, 9, 1), 3, 6); p.flat(stub, 3, 6); p.flat(stub & (p.X < 65), 2, 6); p.flat(stub & (p.X < 62), 0, 6)
    for x, y, h in ((63.6, 61, 9), (69, 59, 5), (77, 61, 16)): run = p.rect(x - 1.3, y, 2.6, h) | p.ell(x, y + h, 1.8, 2.2); p.flat(np.roll(run, 1, 1) & ~run & stub, 2, 6); p.flat(run & body, 3, 6)
    p.flat(p.rect(68, 68, 2, 4) | p.rect(73, 68, 2, 4), 1, 6); p.flat(p.rect(67, 67, 4, 1) | p.rect(72, 67, 4, 1), 2, 6)                      # eyes, half shut
    p.flat(p.poly([(69, 59), (69.4, 53), (71.6, 50.6), (72.8, 51.6), (71, 54), (71, 59)]), 1, 6); claim(p, body, 6); claim(p, whole & (p.Y < 78), 5); p.only = (0, 5, 6, 7); return p
def smoke(f):
    """The last of him, 16x56: one thread that widens as it climbs, moving up an eighth of its wave each picture, over an ember going out."""
    a = np.zeros((64, 16), np.uint8); Y, X = np.mgrid[0:64, 0:16] + .5; u = np.clip((58 - Y) / 56, 0, 1); cx = 8 + (1 + 4.4 * u) * np.sin(2 * np.pi * (Y / 30 + f / 8)); w = .9 + 1.5 * np.sin(np.pi * u) ** 2 * (1 + .5 * np.sin(2 * np.pi * (Y / 15 + f / 8 * 2)))
    on = (Y < 58) & (Y > 9) & (np.abs(X - cx) < w); thin = on & (u > .55); a[on] = 2; a[on & (X < cx)] = 3; bay = np.tile(_4, (16, 4)); a[thin & (bay >= 16 * np.clip(2.1 - 2 * u, 0, 1))] = 0; return a
def death_sprites(f):
    e = np.zeros((16, 8), np.uint8); g = (0, 0, 1, 2, 2, 1, 1, 0)[f]; e[5:8, 3:6] = 2; e[6, 4] = 3; e[4, 4] = e[6, 2] = e[6, 6] = 1 if g else 0
    if g == 2: e[8, 3] = e[8, 5] = 1; e[5, 4] = 3
    return cut_sprites(e, 68, 45, 1) + cut_sprites(smoke(f), 64, -6, 0), [[(3, 4, 8), (9, 12, 19), (20, 24, 29)], [(19, 6, 1), (31, 15, 2), (31, 28, 12)]] * 2
# ---- dawn: he stands on the hill with the night behind him, and every place he lit is burning down there ----
HIGH = [(5, 4, 12), K, (10, 6, 16), (18, 9, 17)]; LOW = [(18, 9, 17), K, (26, 13, 13), (31, 21, 11)]; SUN = [(26, 13, 13), K, (31, 21, 11), (31, 30, 21)]; LAND = [(5, 4, 12), K, (14, 7, 15), (31, 25, 9)]
def dawn():
    p = Paint([HIGH, PALS[1], PALS[2], PALS[3], PALS[4], LOW, SUN, LAND]); sx, sy, hz = 104, 62, 66; d = np.hypot(p.X - sx, (p.Y - sy) * 1.15); q = p.Y - np.clip(1 - d / 90, 0, 1) * -16
    p.soft(p.Y < hz, 1 + 2 * np.clip(q / 34, 0, 1), 0); p.soft((p.Y < hz) & (q >= 34), 1 + 2 * np.clip((q - 34) / 42, 0, 1), 5); p.soft((p.Y < hz) & (d < 36), 1.7 + 1.1 * np.clip(1 - (d - 17) / 19, 0, 1), 6)
    p.flat((d < 17) & (p.Y < hz), 3, 6)
    for x, y in ((9, 5), (30, 14), (57, 4), (78, 11), (131, 6), (150, 15), (18, 25), (112, 3), (44, 26)): p.flat(p.rect(x, y, 1, 1), 3, 0)              # the last stars
    for x, y, w, h in ((24, 30, 30, 2.2), (34, 33, 38, 2), (120, 27, 34, 2.2), (133, 30, 40, 2), (66, 42, 26, 1.7), (128, 45, 30, 1.8)): p.soft(p.ell(x, y, w / 2, h), np.clip(p.v + .9, 0, 3), 5 if y > 26 else 0)
    water = (p.Y >= hz) & (p.Y < 86); p.soft(water, 2.1 - (p.Y - hz) / 14, 5); g = np.abs(p.X - sx) < 15 + 2 * np.sin(p.Y * 2.1) - (p.Y - hz) * .2; p.soft(water & g, 2.9 - (p.Y - hz) / 13, 6); p.flat(water & g & (np.floor(p.Y) % 3 == 0) & (np.abs(p.X - sx) < 9), 3, 6)   # the Cistern, given back its light
    far = p.Y > 61 - 9 * np.exp(-((p.X - 20) / 26) ** 2) - 6 * np.exp(-((p.X - 62) / 13) ** 2) - 8 * np.exp(-((p.X - 152) / 17) ** 2); far &= (p.Y < 72 - np.clip((p.X - 60) / 5, 0, 5)) & ((p.X < 80) | (p.X > 126)); p.soft(far, 2, 7)
    tower = p.rect(136, 24, 16, 48) | p.poly([(134, 25), (144, 10), (154, 25)]) | p.rect(143.4, 8, 1.2, 6) | p.rect(134.5, 40, 19, 2) | p.rect(128, 56, 32, 16); p.flat(tower, 0, 7); p.flat(tower & (p.X < 137.4) & (p.Y > 24), 2, 7); p.flat(p.rect(141, 31, 6, 7) | p.ell(144, 31, 3), 3, 7); p.flat(p.rect(143, 31, 2, 3) | p.rect(142, 34, 4, 2), 1, 7); claim(p, tower & (p.Y > 24) & (np.abs(p.X - 144) < 8), 7)
    for x, y in ((132, 60), (143, 60), (154, 60)): p.flat(p.rect(x, y, 2, 4), 3, 7)
    wood = np.zeros_like(far)                                                                                                    # Mothwood along the shore
    for x, h, w in ((3, 26, 9), (12, 33, 11), (22, 24, 9), (76, 12, 6), (69, 16, 7), (62, 13, 7)): wood |= p.poly([(x, 72 - h), (x + w * .5, 72 - h * .5), (x + w * .32, 72 - h * .52), (x + w * .75, 72), (x - w * .75, 72), (x - w * .32, 72 - h * .52), (x - w * .5, 72 - h * .5)]) | p.rect(x - 1, 70, 2, 8)
    p.flat(wood, 0, 7)
    for x, y in ((12, 60), (6, 65), (68, 66), (20, 67)): p.flat(p.rect(x, y, 2, 2), 3, 7)
    near = p.Y > 80 + 7 * np.clip((p.X - 58) / 30, 0, 1) ** 1.5 - 4 * np.clip((p.X - 128) / 32, 0, 1) + .8 * np.sin(p.X * .7) * (p.X > 62); p.flat(near, 1, 7); lip = near & ~np.roll(near, 1, 0); p.flat(lip & (p.X > 36) & (p.X < 126), 2, 5); p.flat(lip & (p.X > 88) & (p.X < 116), 3, 5)
    p.only = (0, 5, 6, 7); return p
def bird(f):
    rows = ("........ ........ .11...11 ...1.1.. ....1...", "........ ........ ........ ..11.11. .1..1..1")[f].split(); a = np.zeros((16, 8), np.uint8)
    for y, r in enumerate(rows): a[y] = [int(c.replace('.', '0')) for c in r]
    return a
def dawn_sprites(f):
    from gb import Hero
    H = Hero(); q = [(4, 3, 10), (31, 21, 11), (31, 30, 21)]; return H.sprites('idle', f * 6, 46, 80) + [s for k, (x, y) in enumerate(((88, 30), (98, 25), (109, 32))) for s in cut_sprites(bird((f // 2 + k) % 2), x, y, 3)], H.pal[:3] + [q]
# ---- credits: the hall of the title again, and nothing in it is dead ----
BLAZE = [(10, 4, 2), K, (22, 10, 3), (31, 23, 9)]
def credits():
    p = Paint([COLD, PALS[1], PALS[2], PALS[3], PALS[4], BLAZE, [BLAZE[0], K, WAX, BLAZE[3]], [BLAZE[0], K, BLAZE[2], WAX]])
    for x, t, r in LIT: d = np.hypot(p.X - x, (p.Y - t + 8)); p.soft((d < r) & (p.v < 2.6 * np.clip(1 - d / r, 0, 1) ** 1.3), 2.6 * np.clip(1 - d / r, 0, 1) ** 1.3, 5)
    for x, t, r in LIT: candle(p, x, r * .56, t, 146, (x + (12 if x < 80 else -12), t + 4, 46), 5)
    a = EMBLEMS['wick'][0]; a = np.where(np.isin(a, (0, 3)), 1, a); p.stamp(a, 16, 3, 6, skip=1, out=2)
    for y in range(7):
        for x in range(2, 18):
            if (p.m[y * 8:y * 8 + 8, x * 8:x * 8 + 8] == 6).any(): p.force[x, y] = 6
    p.only = (0, 5, 6, 7); p.words = [(2, 8, 'EVERY LAMP BURNS', FIRE), (3, 10, 'MADE IN BLOOD', STEEL), (6, 12, 'FOR THE', GREY), (3, 13, 'GAME BOY COLOR', STEEL), (4, 16, 'PRESS START', GOLD)]; return p
LIT = [(9, 101, 30), (151, 101, 30), (26, 129, 16), (134, 129, 16)]
def credits_sprites(f):
    out = cut_sprites(big_flame(f), 62, 1, 0)
    for k, (x, t, r) in enumerate(LIT[:2]): out += cut_sprites(big_flame((f + 1 + 2 * k) % 4), x - 8, t - 28, 0)
    for k, (x, t, r) in enumerate(LIT[2:]): out += cut_sprites(little_flame((f + 2 + k) % 4), x - 4, t - 14, 0)
    return out, [FLAME] * 4
def little_flame(f):
    Y, X = np.mgrid[0:16, 0:8] + .5; a = np.zeros((16, 8), np.uint8); lean, h, w = ((0, 12, 3.4), (.9, 13, 3.2), (.2, 11, 3.6), (-.9, 12.5, 3.3))[f]
    for c, k, u in ((1, 1, 1), (2, .8, .8), (3, .5, .5)): t = np.clip((15 - Y) / (h * u), 0, 1.2); cx = 4 + lean * np.maximum((15 - Y) / h, 0) ** 2; a[(Y < 15) & (t < 1) & (np.abs(X - cx) < w * k * np.sqrt(np.clip(t * 5, 0, 1)) * np.clip(1 - t, 0, 1) ** .75 * 1.18)] = c
    return a
# ---- the mirror: himself, larger than he has ever seen himself ----
GILT = [(3, 5, 9), K, (21, 13, 4), (31, 26, 12)]; GLASS = [(3, 5, 9), K, (6, 10, 15), (12, 18, 23)]; SUIT = [(3, 5, 9), K, (11, 14, 20), (30, 31, 31)]; HEAD = [(3, 5, 9), K, (31, 21, 9), (31, 30, 24)]
def mirror():
    p = Paint([GLASS, PALS[1], PALS[2], PALS[3], PALS[4], SUIT, HEAD, GILT]); cx, cy = 80, 53; e = lambda a, b: p.ell(cx, cy, a, b); o = outline
    foot = p.poly([(74, 96), (86, 96), (90, 106), (118, 108), (120, 111), (40, 111), (42, 108), (70, 106)]); p.flat(o(foot), 1, 7); p.soft(foot, np.clip(2.8 - (p.Y - 98) / 9, .8, 3), 7); p.flat(foot & ~np.roll(foot, 1, 0), 3, 7)
    fr = e(48, 51); p.flat(o(fr), 1, 7); a = np.arctan2(p.Y - cy, p.X - cx); lit = np.cos(a + 2.2); p.soft(fr, 2 + lit, 7); r = np.sqrt(((p.X - cx) / 48) ** 2 + ((p.Y - cy) / 51) ** 2); p.flat((r > .925) & (r < .945), 1, 7); p.flat((r > .97) & (r < 1) & (lit > -.2), 3, 7)
    crest = p.poly([(68, 5), (72, 1), (80, -2), (88, 1), (92, 5), (86, 7), (74, 7)]); p.flat(o(crest), 1, 7); p.flat(crest, 2, 7); p.flat(p.ell(80, 3, 2.6, 2.4), 3, 7)
    gl = e(41.5, 44.5); p.flat(e(43, 46), 1, 7); d = np.hypot(p.X - cx, p.Y - 30); p.soft(gl, .7 + 1.5 * np.clip(1 - d / 46, 0, 1), 0)
    for k, w in ((44, 5), (54, 2)): p.soft(gl & (np.abs((p.X - 40) + (p.Y - 20) * .8 - k + 22) < w), np.clip(p.v + .8, 0, 3), 0)
    body = p.poly([(72, 64), (89, 64), (93, 68), (108, 73), (114, 80), (118, 100), (118, 112), (42, 112), (42, 100), (46, 80), (52, 73), (67, 68)]) & gl; p.flat(o(body) & gl, 1, 5); hi = np.clip(1.9 - (p.Y - 66) / 22, 0, 1.6) * np.clip(1.3 - np.abs(p.X - 80) / 48, 0, 1); p.soft(body, hi, 5); rim = body & ~np.roll(body, 1, 0); p.flat(rim & (np.abs(p.X - 80) > 9), 2, 5)
    v = p.poly([(72, 65), (90, 65), (82, 92), (79, 92)]); p.flat(v & gl, 3, 5); p.flat(p.poly([(78, 69), (84, 69), (85, 73), (84, 90), (80.5, 95), (77.5, 90), (77, 73)]) & gl, 1, 5); p.flat(p.rect(77, 73, 8, 1), 0, 5)
    for s in (-1, 1):
        q = lambda pts: p.poly([(80.5 + s * x, y) for x, y in pts]); lap = q([(9, 64), (14, 69), (17, 78), (12, 80), (14, 83), (1.5, 98), (3, 88), (9, 70)]); p.flat(lap & gl, 0, 5); p.flat(lap & ~np.roll(lap, -s, 1) & gl, 2, 5); p.flat(lap & ~np.roll(lap, 1, 0) & gl, 2, 5)
        p.flat(q([(1, 64), (8.6, 63), (9.4, 70), (4, 74), (1, 68)]) & gl, 3, 5); c = q([(1, 65), (4, 74), (9, 70)]); p.flat(c & ~np.roll(c, 1, 0) & gl, 2, 5)
    head = p.poly([(66, 62), (65.5, 40), (68, 36.5), (74, 35), (86, 35), (92, 36.5), (94.5, 40), (94, 62), (91, 65.5), (69, 65.5)]); p.flat(o(o(head)), 1, 6); p.soft(head, np.clip(3.3 - np.clip((72 - p.X) / 5.5, 0, 2.4), 0, 3), 6)
    melt = head & (p.Y < 41 + 2.2 * np.sin(p.X * .55) + 1.6 * np.sin(p.X * 1.1 + 1)); p.flat(melt, 2, 6); p.flat(p.rect(71, 36.5, 18, 1.2) & head, 3, 6)
    for x, y, h in ((68.5, 41, 11), (90.6, 40, 7), (75, 41, 4)): m = p.rect(x - 1.4, y, 2.8, h) | p.ell(x, y + h, 1.9, 2.4); p.flat(m & head, 2, 6); p.flat(np.roll(m, 1, 1) & ~m & head & (p.Y > 43), 3, 6)
    p.flat(p.rect(79, 47, 3.6, 9) | p.rect(88, 47, 3.6, 9), 1, 6); p.flat(p.rect(79, 47, 1.4, 2) | p.rect(88, 47, 1.4, 2), 2, 6); p.flat(p.rect(79.4, 29, 1.8, 7), 1, 6)
    claim(p, head | melt, 6); p.only = (0, 5, 6, 7); return p
def mirror_sprites(f): return cut_sprites(big_flame(f), 72, 6, 0), [FLAME] * 4
# name: how to paint it, its moving sprites (frame -> sprites, palettes), frames, game frames each, where the engine writes: what, x, y, step across, step down, across, count
PICTURES = {
 'title': (title, title_sprites, 4, 6, [('menu', 6, 13, 0, 2, 1, 3), ('hold', 12, 17, 1, 0, 7, 7)]),
 'death': (death, death_sprites, 8, 7, [('candle', 1, 3, 0, 1, 1, 2), ('beaten', 13, 3, 0, 0, 1, 1), ('by', 2, 11, 0, 0, 1, 1), ('banked', 14, 13, 1, 0, 4, 4), ('kept', 14, 15, 1, 0, 4, 4), ('go', 2, 17, 0, 0, 1, 1)]),
 'dawn': (dawn, dawn_sprites, 4, 6, [('points', 12, 11, 1, 0, 7, 7), ('time', 10, 13, 1, 0, 8, 8), ('complete', 14, 15, 1, 0, 4, 4), ('go', 5, 17, 0, 0, 1, 1)]),
 'credits': (credits, credits_sprites, 4, 6, [('go', 4, 16, 0, 0, 1, 1)]),
 'mirror': (mirror, mirror_sprites, 4, 6, [('name', 2, 14, 0, 0, 1, 1), ('go', 2, 16, 0, 0, 1, 1)]),
}
_made = {}
def made(n):
    if n not in _made:
        p = PICTURES[n][0](); pg = p.page(getattr(p, 'only', range(8)))
        for x, y, s, c in getattr(p, 'words', ()): pg.text(x, y, s, c)
        _made[n] = (p, pg)
    return _made[n]
def words_on(n, pg):
    """Example words where the engine will write them."""
    for x, y, s, c in {'title': [(6, 13, 'CONTINUE', FIRE), (4, 13, '>', FIRE), (6, 15, 'NEW CANDLE', STEEL), (6, 17, 'ERASE', GREY)],
                       'death': [(1, 3, 'CANDLE', STEEL), (1, 4, '   12', GOLD), (13, 3, 'BEATEN', GREY), (4, 11, 'GREAT  BELL', FIRE), (1, 13, 'BANKED WAX', STEEL), (14, 13, '0240', GREY), (1, 15, 'LAMPS KEPT', STEEL), (14, 15, '++--', GOLD), (2, 17, 'A  LIGHT ANOTHER', GOLD)],
                       'dawn': [(1, 11, 'POINTS', STEEL), (12, 11, '0184250', GOLD), (1, 13, 'TIME', STEEL), (12, 13, '38', GOLD), (15, 13, ':', STEEL), (16, 13, '07', GOLD), (1, 15, 'COMPLETE', STEEL), (14, 15, '86%', GOLD), (5, 17, 'A  RETURN', GOLD)],
                       'mirror': [(1, 14, '<', GOLD), (18, 14, '>', GOLD), (5, 14, 'BLACK SUIT', GOLD), (2, 16, 'A WEAR    B BACK', STEEL)]}.get(n, ()): pg.text(x, y, s, c)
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
