"""python show_hero.py   out/hero.png: every drawing of the hero and the effects on the old well's wall. out/hero.gif: a fall."""
from PIL import ImageFont
from kit import *
import commons, fx, hero, old_well

PLACE = old_well.place(); PLACE['pal'][CRATE] = commons.WOOD
OUT = HERE / 'out'
FONT = ImageFont.load_default(11)
WALLS = well(PLACE, ['#........#'] * 27)


def cell(f, n, w=44, h=52, x=22, y=42):
    """One drawing on a piece of the wall."""
    top = 16 + n * 37 % 300; left = 24 + n * 23 % 60
    s = Screen(WALLS[top:top + h, left:left + w].copy()); s.frame(f, x, y)
    return s.show(commons.SPRITES)


def strips(anims, scale=4, **k):
    """Each animation in a row, with its name."""
    out = []; n = 0
    for name, fr in anims:
        ims = []
        for f, t in fr: ims.append(cell(f, n, **k)); n += 1
        w, h = ims[0].size
        im = Image.new('RGB', (len(ims) * (w * scale + 4), h * scale + 18), (20, 20, 24)); d = ImageDraw.Draw(im)
        d.text((2, 2), name + '  ' + ' '.join(str(t) for _, t in fr), fill=(255, 190, 90), font=FONT)
        for i, q in enumerate(ims): im.paste(q.resize((w * scale, h * scale), 0), (i * (w * scale + 4), 16))
        out.append(im)
    return out


def flow(ims, width):
    """Strips packed into rows."""
    at = []; x = y = row = 0
    for im in ims:
        if x and x + im.width > width: x = 0; y += row + 6; row = 0
        at.append((x, y)); x += im.width + 14; row = max(row, im.height)
    out = Image.new('RGB', (width, y + row), (20, 20, 24))
    for im, p in zip(ims, at): out.paste(im, p)
    return out


def stack(ims):
    out = Image.new('RGB', (max(i.width for i in ims), sum(i.height + 10 for i in ims)), (20, 20, 24)); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + 10
    return out


def png():
    A, E = hero.animations(), fx.effects()
    him = flow(strips([(k, v[1]) for k, v in A.items()]), 1480)
    fxs = strips([(k, v) for k, v in E.items()], w=36, h=40, x=18, y=18)
    if hasattr(fx, 'digits'): fxs += strips([('digits, times', [(f, '') for f in fx.digits() + [fx.times()]])], w=16, h=20, x=4, y=2)
    real = [f for _, v in A.items() for f, _ in v[1]]
    small = stack([Image.fromarray(np.concatenate([np.asarray(cell(f, i + j, w=30, x=15)) for j, f in enumerate(real[i:i + 48])], 1)) for i in range(0, len(real), 48)])
    stack([him, flow(fxs, 1480), small]).save(OUT / 'hero.png')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    png()
