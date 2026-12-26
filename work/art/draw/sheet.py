"""weapons.png: every weapon's icon, its silhouette, how he holds it, its moves or shots, and the card line."""
from export_arms import *
from fighter import draw as hero
from hero_round import paint
from kit import to8
from PIL import Image, ImageDraw, ImageFont
BG = (2, 7, 9); S = 3; CW, CH = 88, 68
def cell(w=CW, h=CH): return Image.new('RGB', (w, h), to8(BG))
def lay(c, q, ox, oy, pal): paint(c, q[0], ox + q[1], oy + q[2], pal)
def man(c, f, x, y, bare=True):
    """The hero without his pin or his gun."""
    g = F[f]
    for name, a, px, py, w in reversed(E.frames[f][1]): paint(c, a, x + px, y + py, {'body': E.B, 'head': E.Hd}.get(name, E.Fi))
    fl = E.flame_at(f)
    if fl: a, dx, dy, _ = E.flames['calm', 0, 3]; paint(c, a, x + fl[0] + dx, y + fl[1] + dy, E.Fi)
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', n)
LW = 200; W = LW + 6 * CW * S; H = CH * S
out = Image.new('RGB', (W, 16 * H + 60), to8(BG)); d = ImageDraw.Draw(out)
for i, t in enumerate(['held', 'first cut / shot', 'second cut', 'heavy', 'up', 'down']): d.text((LW + i * CW * S + 8, 6), t, font=font(18), fill=(150, 175, 190))
for n in range(16):
    y0 = 30 + n * H + (30 if n > 7 else 0); pal = TINTS[n] if n < 8 else FIRE
    ic = cell(20, 20); paint(ic, icon(n), 2, 2, pal); out.paste(ic.resize((80, 80), 0), (8, y0 + 26))
    ic = Image.new('RGB', (20, 20), (175, 100, 16)); paint(ic, (icon(n) > 0).astype(np.uint8), 2, 2, [(0, 0, 0)] * 3); out.paste(ic.resize((80, 80), 0), (96, y0 + 26))
    d.text((8, y0 + 2), (BLADES + EMBERS)[n], font=font(18), fill=(255, 255, 255)); d.text((8, y0 + 114), SAYS[n], font=font(14), fill=(255, 190, 90))
    cs = []
    if n < 8:
        c = cell(); man(c, 'idle_1' if 'idle_1' in F else next(f for f in F if f.startswith('idle')), 22, 60); f = 'idle_1' if 'idle_1' in F else next(f for f in F if f.startswith('idle'))
        for k, at in E.grips(f): lay(c, held_[n, ROWS.index(k)], 22 + at[0], 60 + at[1], pal)
        cs.append(c)
        for m in range(5):
            c = cell(); an = MOVES[n][m]; i = 1 if (n, m) in ((6, 2), (5, 0), (5, 1), (5, 2), (4, 0), (4, 1), (7, 2), (7, 3), (7, 4)) else 0; f = seen(an, STARTS[an] + i * 3); y = 42 if m == 4 else 62; x = 30 if m > 2 else 16
            man(c, f, x, y); lay(c, arcs[n, m, i], x, y, FIRE if n in HOT else pal); cs.append(c)
    else:
        g = n - 8
        for r, k in enumerate(E.GUNN[:2]):
            c = cell(); f = next(f for f in F if E.gun_of(f) == k); man(c, f, 26, 62); lay(c, guns_[g, r], 26 + F[f].hand[0], 62 + F[f].hand[1], E.STEEL); cs.append(c)
        show = [['spark', 'spark_up'], ['scatter', 'pellet'], ['gob', 'gob_splash'], ['needle', 'needle_up'], ['mine', 'mine_boom'], ['halo'], ['jet', 'jet_up', 'jet_splash'], ['moth']][g]
        q = [f for f in fx if f[0] in show]
        for a in range(0, len(q), 2):
            c = cell()
            for j, f in enumerate(q[a:a + 2]): paint(c, f[2], 18 + j * 37 - f[2].shape[1] // 2, 33 - f[2].shape[0] // 2, FIRE)
            cs.append(c)
    for i, c in enumerate(cs[:6]): out.paste(c.resize((CW * S, H), 0), (LW + i * CW * S, y0))
d.text((LW + 8, 30 + 8 * H + 4), 'embers: aimed ahead, aimed up, then what comes out', font=font(18), fill=(150, 175, 190))
# the critical: the star, the ready glint, and the icon's pulse, in the free corner of the ember rows
y0 = 60 + 13 * H; x0 = LW + 4 * CW * S; d.text((x0 + 8, y0 - 4), 'critical hit star; ready: icon pulses white', font=font(16), fill=(255, 255, 255)); c = cell(CW * 2, CH)
for i, f in enumerate([f for f in fx if f[0] == 'critical']): paint(c, f[2], 20 + i * 36 - f[2].shape[1] // 2, 26 - f[2].shape[0] // 2, FIRE)
for i in range(4): a = icon(0); paint(c, np.where(a == 2, 3, a) if i % 2 else a, 6 + i * 20, 48, TINTS[0])
for i, f in enumerate([f for f in fx if f[0] == 'ready']): paint(c, f[2], 96 + i * 17 - f[2].shape[1] // 2, 56 - f[2].shape[0] // 2, FIRE)
out.paste(c.resize((c.width * S, c.height * S), 0), (x0, y0 + 16)); out.save('../weapons.png'); print(out.size)
