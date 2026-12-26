"""python show_creatures.py   out/creatures.png, out/creatures.gif and out/bar.png: the creatures, the gifts and the bar on the old well's wall."""
from PIL import ImageFont
from kit import *
import commons, old_well
from creatures import creatures

OUT = HERE / 'out'
PLACE = old_well.place(); PLACE['pal'][CRATE] = commons.WOOD
CELL, FLOOR, TALL = 28, 32, 38
big, small = ImageFont.load_default(26), ImageFont.load_default(18)


def wall(w, h):
    """The bare wall behind the well, as wide as you like."""
    a = np.array([[to8(c) for c in PLACE['pal'][WALL]]], np.uint8)[0][PLACE['back'][0]]
    return np.tile(a, (h // 128 + 1, w // 128 + 1, 1))[:h, :w].copy()


def strip(frames, w=None, sils=False, tall=TALL, floor=FLOOR):
    im = Image.fromarray(wall(w or CELL * len(frames), tall))
    pals = [[None] + [(0, 0, 0)] * 3] * 8 if sils else commons.SPRITES
    if sils: im.paste(to8((14, 15, 20)), (0, 0, im.width, tall))
    for i, f in enumerate(frames):
        s = Screen(np.array(im)); s.frame(f, i * CELL + CELL // 2, floor); im = s.show(pals)
    return im


def different(frames):
    """8x16 sprites that differ, mirrored ones counted once, and the most on any line."""
    seen, line, total = set(), 0, 0
    for f in frames:
        n = np.zeros(200, int); sp = f.sprites(); total = max(total, len(sp))
        for x, y, px, _ in sp:
            n[y + 100:y + 116] += 1
            if px.tobytes() not in {q for q in seen} and px[:, ::-1].tobytes() not in seen: seen.add(px.tobytes())
        line = max(line, n.max())
    return seen, line, total


def sheet_png():
    c = creatures()
    wide = max(sum(len(fs) for _, fs in a.values()) for a in c.values())
    Z = 4; left = 20
    out = Image.new('RGB', (left * 2 + wide * CELL * Z, 60 + len(c) * (TALL * Z + 44) + 360), (16, 16, 20)); g = ImageDraw.Draw(out)
    y = 14
    for name, anims in c.items():
        fs = [f for _, a in anims.values() for f, _ in a]
        seen, line, total = different(fs)
        g.text((left, y), name, 'white', big)
        g.text((left + 130, y + 7), f'{len(seen)} sprites, {line} a line, {total} at once', (150, 150, 165), small)
        im = strip(fs, wide * CELL)
        x = 0
        out.paste(im.resize((im.width * Z, im.height * Z), 0), (left, y + 36))
        for an, (_, a) in anims.items():
            g.text((left + x + 6, y + 40), an, (170, 175, 215), small); x += len(a) * CELL * Z
        y += TALL * Z + 44
    first = [a[0][0] for anims in c.values() for _, a in anims.values()]
    g.text((left, y), 'real size, and as black shapes', 'white', big); y += 36
    for s in (False, True): out.paste(strip(first, sils=s), (left + s * (len(first) * CELL + 20), y))
    y += TALL + 12
    main = [next(iter(a.values()))[1][k][0] for a in c.values() for k in (0, 2)]
    im = strip(main, sils=True); out.paste(im.resize((im.width * Z, im.height * Z), 0), (left, y)); y += TALL * Z + 12
    out.crop((0, 0, out.width, y)).save(OUT / 'creatures.png')
    print(len(different([f for a in c.values() for _, fs in a.values() for f, _ in fs])[0]), 'creature sprites of 96')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    sheet_png()
