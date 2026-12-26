"""The five outfits for the player to choose from, in a few poses: art/outfits.png in the root. None of it is in the game yet.
An outfit is a BODY palette, a FIRE palette and one small piece worn at the head or the neck, in the body's own colours. HEAD never changes, because the points and
the smoke wear it too. BODY: 1 the edge that catches light, 2 shirt and cuffs, 3 cloth."""
from fighter import *
from PIL import ImageDraw, ImageFont
BLUE_FIRE = [(3, 6, 22), (8, 20, 31), (28, 31, 31)]; HEAD_PAL = LOOKS['suit'][1]
# A worn piece: how it hangs, and how it streams when he moves fast. (picture, where its top left goes from the anchor)
SCARF = [(rows(".1122112 11221122 .1221122 222..... 222..... 111..... 111..... 222..... 222..... 111..... 1.1....."), (-5, -2)),
         (rows(".........1122112 ..11122211221122 2221112221122112 222111.......... 22.1............"), (-13, -2))]
HOOD = [(rows(".11..... 1331.... 1333.... 1333.... 133..... 133..... 1333.... 13333331 .1332331 ..1331.."), (-5, -4)),
        (rows("..11..... 11331.... 133333... .13333... ..133.... ..133.... ..13333.. ..1333331 ....13231"), (-6, -4))]
RUFF = [(rows("..2...2..2.. .2222222222. 222322322322 .232.232.232 ..2...2...2."), (-6, -2)),
        (rows(".2..2...2... 2222222222.. .2322322322. 232.232.232. .2...2...2.."), (-7, -2))]
CHAR = [(rows("..3333.. .333333. 33333333 33233233 32..32.. .2......"), (-4, -4)), (rows("...3333. ..333333 .3333333 .3323323 .32..32. ..2....."), (-4, -4))]
OUTFITS = {     # name: what it is, BODY, FIRE, the worn piece, its anchor
    'black suit': ('what he wears now', LOOKS['suit'][0], FIRE, None, None),
    'plain wax': ('a candle and nothing else', [(12, 6, 4), (22, 16, 11), (31, 29, 23)], FIRE, None, None),
    'beeswax': ('honey, and a striped scarf', [(10, 3, 2), (31, 30, 24), (31, 22, 5)], FIRE, SCARF, 'neck'),
    'bell ringer': ('blue, a small hood, a brass clasp', [(13, 20, 31), (31, 24, 7), (4, 8, 20)], FIRE, HOOD, 'head'),
    'moth cloak': ('plum, and a ragged ruff', [(21, 12, 23), (30, 26, 21), (10, 4, 14)], FIRE, RUFF, 'neck'),
    'burnt out': ('charcoal, embers in the cracks, a blue flame', [(15, 14, 17), (31, 16, 3), (5, 5, 7)], BLUE_FIRE, CHAR, 'head'),
}
FAST = ('run', 'fall', 'rise', 'dash', 'slash', 'quick', 'thrust', 'land')
def dressed(im, name, look, x, y, fl=('calm_1', 3)):
    _, body, fire, worn, where = OUTFITS[look]; LOOKS['worn'] = (body, HEAD_PAL, fire, None); draw(im, name, FLAMES[fl], x, y, look='worn')
    if worn and name not in SHELL:
        g = F[name]; a, (dx, dy) = worn[name.startswith(FAST)]; ax, ay = g.neck if where == 'neck' else g.head[0]; paint(im, a, x + ax + dx, y + ay + dy, body)
POSES = [('idle_1', 'calm_1'), ('run_1', 'run_1'), ('run_3', 'run_2'), ('rise', 'rise_1'), ('fall_2', 'fall_1'), ('land_1', 'calm_2'), ('sit_1', 'calm_1')]
WALLS = [('dark', (2, 7, 9)), ('lit', (21, 12, 2))]; CW, CH, Z = 40, 50, 4
def sheet_():
    left = 200; out = Image.new('RGB', (left + CW * Z * (len(POSES) + 3), len(OUTFITS) * CH * Z + 30), (18, 18, 22)); d = ImageDraw.Draw(out); f = ImageFont.load_default
    d.text((left + 8, 6), 'on a dark wall', font=f(16), fill=(170, 180, 190)); d.text((left + len(POSES) * CW * Z + 8, 6), 'on a lit wall', font=f(16), fill=(170, 180, 190))
    for r, (look, (says, *_)) in enumerate(OUTFITS.items()):
        y = 30 + r * CH * Z; d.text((12, y + 60), look, font=f(24), fill=(255, 255, 255))
        for k, line in enumerate(says.split(', ')): d.text((12, y + 92 + k * 18), line, font=f(14), fill=(190, 185, 170))
        for c, (pose, fl) in enumerate(POSES + [POSES[0], POSES[1], POSES[4]]):
            im = Image.new('RGB', (CW, CH), to8(WALLS[c >= len(POSES)][1])); air = 5 if pose in ('rise', 'fall_2') else 0; dressed(im, pose, look, 19, 47 - air, (fl, 3)); out.paste(im.resize((CW * Z, CH * Z), 0), (left + c * CW * Z, y))
    return out
if __name__ == '__main__': im = sheet_(); im.save('../../../art/outfits.png'); print(im.size)
