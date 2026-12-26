"""The six outfits as the game has them, in a few poses on a dark and a lit wall: art/outfits.png in the root."""
from dress_view import *
from PIL import ImageDraw, ImageFont
SAYS = {'black suit': 'what he starts in', 'plain wax': 'a candle and nothing else', 'beeswax': 'honey, and a striped scarf', 'bell ringer': 'blue, a small hood, a brass clasp', 'moth cloak': 'plum, and a ragged ruff', 'burnt out': 'charcoal, embers in the cracks, a blue flame'}
POSES = ('idle_1', 'run_1', 'run_3', 'rise', 'fall_2', 'dash_3', 'cling_2', 'sit_1'); LIT = ('idle_1', 'run_1', 'fall_2')
WALLS = (((2, 7, 9), POSES), ((21, 12, 2), LIT)); CW, CH, Z, LEFT = 44, 50, 4, 200
def sheet_():
    out = Image.new('RGB', (LEFT + CW * Z * (len(POSES) + len(LIT)), len(SAYS) * CH * Z + 30), (18, 18, 22)); d = ImageDraw.Draw(out); f = ImageFont.load_default
    for x, t in ((LEFT, 'on a dark wall'), (LEFT + len(POSES) * CW * Z, 'on a lit wall')): d.text((x + 8, 6), t, font=f(16), fill=(170, 180, 190))
    for r, (look, says) in enumerate(SAYS.items()):
        y = 30 + r * CH * Z; d.text((12, y + 60), look, font=f(24), fill=(255, 255, 255))
        for k, line in enumerate(says.split(', ')): d.text((12, y + 92 + k * 18), line, font=f(14), fill=(190, 185, 170))
        for c, (wall, n) in enumerate((w, n) for w, ns in WALLS for n in ns):
            im = Image.new('RGB', (CW, CH), to8(wall)); shown(im, n, look, 22, 47); out.paste(im.resize((CW * Z, CH * Z), 0), (LEFT + c * CW * Z, y))
    return out
if __name__ == '__main__': im = sheet_(); im.save('../../../art/outfits.png'); print(im.size)
