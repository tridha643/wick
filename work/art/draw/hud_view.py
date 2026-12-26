from tempfile import gettempdir
from ui_hud import *
import show_bugs
from kit import room
import importlib
A = importlib.import_module('rootwell').area(); g, pr, *_ = A['rooms'][0]
BP = [BAR] * 8
def fight(lit=1, y=0):
    r = room(A, g, pr, lit).convert('RGB') if hasattr(room(A, g, pr, lit), 'convert') else Image.fromarray(room(A, g, pr, lit)); im = Image.new('RGB', (160, 144)); im.paste(r.crop((0, 0, 160, 128)), (0, 0)); return im
def bar(**k): s = Page(2); status(s, 0, **k); return s.image(pals=BP)
def spr(im, x, y, a, pal):
    for j, i in np.argwhere(a > 0):
        if 0 <= x + i < 160 and 0 <= y + j < 144: im.putpixel((int(x + i), int(y + j)), to8(pal[a[j, i] - 1]))
HP = [(2, 2, 4), (31, 30, 24), (31, 21, 9)]; FP = [(19, 7, 1), (31, 19, 3), (31, 31, 24)]
if __name__ == '__main__':
    ims = []
    a = fight(); a.paste(bar(health=5, wax=0, glow=9), (0, 128)); ims.append(a)
    b = fight(); b.paste(bar(blade=4, ember=11, health=4, smoulder=1, most=7, glow=5, glow_most=11, wax=148, chain=5, burn=23, flare_on=3, left=5, lit=True), (0, 128)); spr(b, 90, 50, points(250), HP); spr(b, 60, 66, points(1800), HP); spr(b, 110, 30, word_art('CLASH'), HP); spr(b, 40, 80, glint(1), GLINT_PAL)
    for i in range(5): spr(b, 8 + i * 24, 8, flare(i, 0), FLARE_PALS[i])
    ims.append(b)
    c = fight(0); q = Page(1); boss_bar(q, 0, .62); c.paste(q.image(pals=BP), (0, 0)); c.paste(bar(blade=6, ember=15, health=2, smoulder=0, most=9, glow=12, glow_most=15, lost=2, wax=1204, chain=9, burn=32, flare_on=0, left=8), (0, 128)); ims.append(c)
    d = fight(); k = card(2, 0, 3, 1, (3, 5, 4), (5, 3, 7)); d.paste(k.image(pals=BP).crop((0, 0, 160, 69)), (0, 0)); d.paste(bar(wax=32, chain=2, burn=9, flare_on=4, left=3), (0, 128)); ims.append(d)
    print('card tiles', uniq(k), 'with picture', uniq(k, True), 'hud', len(HUD), 'points', len(VALUES))
    o = Image.new('RGB', (328, 296)); [o.paste(m, (i % 2 * 164, i // 2 * 148)) for i, m in enumerate(ims)]; o.save(f'{gettempdir()}/hud1.png'); o.resize((984 + 328, 888 + 296), 0).save(f'{gettempdir()}/hud.png')
    z = Image.new('RGB', (160, 100), to8((3, 4, 7)))
    for n in range(5):
        for f in range(3): spr(z, 2 + f * 18, 2 + n * 18, flare(n, f), FLARE_PALS[n])
        for l in range(9): z.paste(Image.fromarray(np.array([[to8(BAR[v]) for v in r] for r in flare_bar(n, 8 - l)], np.uint8)), (60 + l * 10, 2 + n * 18))
    z.resize((960, 600), 0).save(f'{gettempdir()}/flares.png')
