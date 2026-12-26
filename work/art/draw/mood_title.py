"""A sample, not installed: the title as one great light with everything else black against it. python mood_title.py OUT.gif
The light is painted as one number for every pixel, 0 black to 10 white-hot, over one warm ramp. Three neighbouring steps and black make a palette, and every tile
takes the palette that shows it best. The picture's own flips are found, so the glow's right side costs next to nothing."""
from tempfile import gettempdir
from pictures import *
from paint import _4
from gb import Hero, Screen
from PIL import ImageFont
RAMP = [K, (3, 1, 1), (7, 3, 1), (12, 5, 2), (18, 8, 2), (24, 12, 2), (29, 17, 3), (31, 22, 6), (31, 26, 11), (31, 29, 17), (31, 31, 25)]
WINDOW = {0: (1, 2, 3), 5: (3, 4, 5), 6: (5, 6, 7), 7: (7, 8, 10)}                       # palette: its steps of the ramp, dark to light
CX, WAX_Y, STEPS, HOLD = 68, 95, 8, 7                                                  # the light's middle, the great candle's top, pictures in the loop, frames each
FEET = (120, 91)
SAME = 2                                                                               # pixels
Y, X = np.mgrid[0:144, 0:160] + .5
BAY = np.tile((_4 + .5) / 16, (36, 40)); BAY = np.where(X < CX, BAY, BAY[:, (2 * CX - 1 - np.arange(160)) % 160])   # mirrored where the light is
P = Paint(TITLE_PALS)                                                                  # only for its ellipses
def dead_candle(x, w, top, lean=1):
    """Black: a trunk with a melted lip, runs of old wax and a bent wick."""
    r = w / 2; m = (np.abs(X - x) < r - .5 * np.cos((Y - top) / 9)) & (Y > top + 1) | P.ell(x, top + 1.5, r + 1, max(1.6, w * .11))
    for k, n in ((-1, .5), (-.45, .2), (.9, .75)): m |= (np.abs(X - x - k * r) < 1.2 + w * .03) & (Y > top) & (Y < top + 5 + n * w)
    for k in np.linspace(0, 1, 20): m |= P.ell(x + lean * w * .16 * k * k, top - w * .34 * k, max(.7, w * .045))
    return m
def flame_skin(h, w, foot):
    """A flame standing on the great candle: narrow at the wick, a round belly, a long tip that leans."""
    t = np.clip((WAX_Y - foot - Y) / h, 0, 1); belly = np.interp(t, (0, .06, .14, .24, .36, .5, .66, .82, .93, 1), (.42, .74, .94, 1, .93, .72, .44, .2, .08, 0))
    return (np.abs(X - CX - 2.2 * np.sin(t * 6.3) * t) < w * belly) & (Y < WAX_Y - foot) & (Y > WAX_Y - foot - h)
def paint():
    d = np.hypot(X - CX, (Y - 66) * 1.12); v = 6.6 * np.exp(-(d / 74) ** 1.7) + .5; v = np.maximum(v, 1); dark = np.zeros(v.shape, bool); hard = dark.copy()
    for x, w, t, k in ((29, 6, 66, 3), (107, 6, 66, 3), (139, 9, 62, 2), (22, 4, 76, 2)):               # far candles, still in the haze
        m = dead_candle(x, w, t, 1 if x < CX else -1); v[m] = k; hard |= m
    band = np.floor(v); v = band + np.clip((v - band - .25) * 2, 0, .999)                                                       # clean bands, dithered only where two meet
    for h, w, foot, step in ((88, 31, 0, 6), (72, 24, 1, 7), (56, 17, 2, 8), (42, 11, 3, 10)): m = flame_skin(h, w, foot); v[m] = step; hard |= m   # the flame: four clean skins
    low = Y > 95; v[low] = np.minimum(v[low], 3.4) * np.clip((104 - Y[low]) / 9, 0, 1); hard &= ~low                                 # and the bottom sinks into black for the menu
    great = P.ell(CX, WAX_Y + 1, 37, 3.4) | (np.abs(X - CX) < 35) & (Y > WAX_Y + 1); pool = P.ell(CX, WAX_Y + .2, 33, 1.9)
    for x, n in ((CX - 34, 14), (CX - 26, 7), (CX - 12, 4), (CX + 13, 5), (CX + 27, 9), (CX + 34, 14)): great |= (np.abs(X - x) < 2.6) & (Y > WAX_Y) & (Y < WAX_Y + n) | P.ell(x, WAX_Y + n, 3, 3.6)
    dark |= great | (np.abs(X - FEET[0]) < 12) & (Y > FEET[1]) | P.ell(FEET[0], FEET[1] + 2, 14, 2.4) | dead_candle(9, 17, 74) | dead_candle(153, 15, 78, -1) | (Y > 104)
    word = np.zeros(v.shape, bool); a = EMBLEMS['wick'][0]; word[TOP:TOP + a.shape[0], 16:16 + a.shape[1]] = a == 2; dark |= word
    glow = v.copy(); v[dark] = 0; hard |= dark
    edge = lambda dx, dy: dark & ~np.roll(np.roll(dark, dy, 0), dx, 1)
    lit = 9.2 * np.exp(-(d / 78) ** 2)                                                                                       # a rim wherever black faces the light
    rim = (edge(1, 0) & (X > CX) | edge(-1, 0) & (X < CX) | edge(0, 1) & (Y > 70) | edge(0, -1) & (Y < 60)) & (Y < 103); rim[:, (0, 159)] = 0; v[rim] = np.clip(lit[rim], 2, glow[rim] + 2.4)
    v[pool] = 10; hard |= rim | pool; return v, hard
TOP = 5
def picture():
    v, hard = paint(); lin = np.array(RAMP, float); i = np.clip(np.floor(v).astype(int), 0, 9); want = lin[i] + (lin[i + 1] - lin[i]) * (v - i)[..., None]
    pg = Page(18, 20); pg.pals = [list(q) for q in TITLE_PALS]; lum = np.array([.9, 1.2, .7]); worst = 0
    for k, w in WINDOW.items(): pg.pals[k] = [RAMP[w[0]], K, RAMP[w[1]], RAMP[w[2]]]
    for y in range(18):
        for x in range(20):
            s = np.s_[y * 8:y * 8 + 8, x * 8:x * 8 + 8]; best = None
            for k, w in WINDOW.items():
                st = np.array((0,) + w, float); u = np.where((v[s] > 0) & (Y[s] < 96), np.clip(v[s], st[1], st[-1]), np.minimum(v[s], st[-1])); j = np.clip(np.searchsorted(st, u, 'right') - 1, 0, 2); part = (u - st[j]) / (st[j + 1] - st[j])
                j = j + np.where(hard[s], part > .5, part > BAY[s]); j[v[s] == 0] = 0; got = lin[st.astype(int)[j]]; smooth = lin[st.astype(int)[np.clip(np.searchsorted(st, u, 'right') - 1, 0, 2)]]
                far = (((np.clip(want[s], 0, 31) - got) * lum) ** 2).sum(-1); clip = np.maximum(v[s] - st[-1], 0) * 60 + np.where((v[s] > 0) & (v[s] < st[1]), (st[1] - v[s]) * 60, 0); e = far.sum() + clip.sum()
                if best is None or e < best[0]: best = (e, k, np.array([1, 0, 2, 3], np.uint8)[j])
            pg.tiles(x, y, best[2], best[1]); worst = max(worst, best[0])
    kept = []                                                                                                            # tiles all but the same become one
    for y in range(18):
        for x in range(20):
            t = pg.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]; near = min(((int((q[::a, ::b] != t).sum()), k, a, b) for k, q in enumerate(kept) for a in (1, -1) for b in (1, -1) if np.ptp(q) and np.ptp(t) or (q == t).all()), default=(99,))
            if near[0] <= SAME: t[:] = kept[near[1]][::near[2], ::near[3]]
            else: kept.append(t.copy())
    return pg, worst
def ember(n): a = np.zeros((16, 8), np.uint8); a[7:7 + n, 3:3 + n] = 4 - n; return a
def cast(f):
    H = Hero(); him = H.sprites('idle', f * HOLD, *FEET, True, 2); out = list(him)
    for k, (x, y0, rise, sway) in enumerate(((34, 88, 40, 3), (96, 78, 48, -4), (50, 70, 44, -4), (88, 92, 36, 3))):               # sparks: one path each, half a loop apart
        for half in (0, 4):
            t = ((f + half + k) % STEPS) / STEPS; out += cut_sprites(ember(1 if t > .5 else 2), int(x + sway * np.sin(t * 5)), int(y0 - rise * t) - 8, 2)
    out += cut_sprites(big_flame(f % 4), CX - 8, 3, 2)                                                                        # the light's tip licks over the I
    return out + cut_sprites(drift(f), 146, 26, 4), [[(18, 8, 2), (31, 22, 6), K], [K, (31, 22, 6), (24, 12, 2)], [(29, 17, 3), (31, 26, 11), (31, 31, 25)], [K, K, (31, 22, 6)], [(12, 5, 2), (18, 8, 2), K]]
def drift(f):
    """Smoke off a dead wick, 16x48, one wave a loop."""
    a = np.zeros((48, 16), np.uint8); y, x = np.mgrid[0:48, 0:16] + .5; u = (47 - y) / 47; c = 6 + 4 * u * np.sin(2 * np.pi * (y / 24 + f / STEPS)) + 2 * u; w = 1.3 + 1.7 * u
    a[np.abs(x - c) < w] = 1; a[(np.abs(x - c + .6) < w * .5)] = 2; a[(u > .55) & (np.tile(_4, (12, 4)) > 15 * (1.9 - 1.9 * u))] = 0; return a
def new(f):
    pg, _ = PG; q = Page(); q.a, q.p, q.pals = pg.a.copy(), pg.p.copy(), pg.pals; words_on('title', q); s = Screen(160, 144); im = s.show(np.array(q.image()), np.zeros((144, 160), bool), *cast(f)); assert s.lost == 0, s.lost; return Image.fromarray(im), s
if __name__ == '__main__':
    PG = picture(); im, s = new(0); print('tiles', tiles_of(PG[0]), 'today', tiles_of(made('title')[1]), 'palettes', sorted(set(PG[0].p.ravel().tolist())), 'sprites', max(new(f)[1].oam for f in range(STEPS)), 'a line', max(new(f)[1].most for f in range(STEPS)))
    news = [new(f)[0] for f in range(STEPS)]; olds = [shown('title', f)[0] for f in range(4)]; news[0].save(f'{gettempdir()}/mood_1x.png'); Z = 4; W, H = 160 * Z, 144 * Z; TOP_, GAP = 28, 16
    font = ImageFont.load_default(18); ends = 168; cuts = sorted({*range(0, ends, HOLD), *range(0, ends, 6)}) + [ends]; out = []; ms = []                      # both loops, for as long as they take to meet again
    for a, b in zip(cuts, cuts[1:]):
        o = Image.new('RGB', (W * 2 + GAP, H + TOP_), (16, 16, 20)); d = ImageDraw.Draw(o); d.text((4, 3), 'SAMPLE', fill=(255, 190, 90), font=font); d.text((W + GAP + 4, 3), 'TODAY', fill=(170, 170, 185), font=font)
        o.paste(news[a // HOLD % STEPS].resize((W, H), 0), (0, TOP_)); o.paste(olds[a // 6 % 4].resize((W, H), 0), (W + GAP, TOP_)); out.append(o); ms.append((round(b * 100 / 60) - round(a * 100 / 60)) * 10)
    pal = out[0].quantize(255, dither=0); out = [o.quantize(palette=pal, dither=0) for o in out]; out[0].save(sys.argv[1], save_all=True, append_images=out[1:], duration=ms, loop=0); print(len(out), 'pictures', sum(ms), 'ms')
