"""python show_more.py   out/more.png: the night, the anvil, the golden crawler, two gifts and the four suits."""
from PIL import ImageFont
from kit import *
import bells, cistern, commons, creatures, fx, gifts, hall, hero, more, old_well, pages, roots, silk, sky
from show_creatures import different, strip, CELL

OUT = HERE / 'out'
big, small = ImageFont.load_default(22), ImageFont.load_default(15)
GREY = (150, 150, 165)
HERO, SIX, FX, FIVE, ANVIL, GOLD, GIFTS = hero.animations(), gifts.gifts(), fx.effects(), creatures.creatures(), more.anvil(), more.gold(), more.gifts()


def dressed(place):
    place['pal'] = [c or commons.WOOD for c in place['pal']]
    return place


def scene(place, rows, first, panels, cast, suit=0):
    """cast: (Frame, x, feet y, flip)."""
    s = Screen(well(place, rows, panels, first)[:144])
    for f, x, y, l in cast: s.frame(f, x, y, l)
    im = s.show([more.SUITS[suit]] + commons.SPRITES[1:])
    if s.lost: print('lines lost', s.lost)
    return im


A = lambda set_, name, k: set_[name][1][k][0]


def glint(f):
    g = FX['glint'][1][0]
    return Frame(*[(p, a, x - 3, y - 13) for p, a, x, y in g.layers], *f.layers)


FLOOR = ['#........#'] * 8 + ['##########']
STEP = ['#........#'] * 3 + ['###....###', '#........#', '#........#', '#..====..#', '#........#', '####...###']


def rooms_():
    n = dressed(sky.place())
    say = lambda k, i: A(HERO, k, i)
    a = scene(n, STEP, 0, (1, 2, 0), [(say('fall', 1), 88, 60, False), (A(ANVIL, 'walk', 0), 34, 48, False), (A(FIVE['moth'], 'fly', 1), 112, 88, True), (A(GOLD, 'walk', 1), 72, 96, False), (A(ANVIL, 'walk', 2), 40, 128, False), (A(FIVE['eye'], 'float', 0), 130, 26, True), (A(FIVE['urchin'], 'walk', 1), 124, 128, False)])
    b = scene(n, ['#........#'] * 4 + ['#.####...#', '#........#', '#........#', '#........#', '######...#'], 0, (2, 0, 1), [(say('shoot', 0), 116, 70, True), (FX['bullet'][0][0], 116, 92, False), (A(FIVE['crawler'], 'walk', 0), 72, 64, False), (A(FIVE['shell'], 'walk', 0), 44, 128, False), (A(ANVIL, 'walk', 1), 80, 128, False), (A(FIVE['moth'], 'fly', 0), 40, 100, False)])
    c = scene(n, FLOOR, 0, (0, 1, 2), [(say('idle', 0), 60, 128, False), (A(ANVIL, 'walk', 0), 92, 128, True), (A(GOLD, 'walk', 0), 124, 128, True), (A(FIVE['eye'], 'float', 1), 112, 60, True)])
    d = scene(n, ['#........#'] * 5 + ['####..####'] + ['#........#'] * 3, 5, (1, 2, 0), [(say('rise', 0), 80, 60, False), (GIFTS['shield'][0][0], 40, 80, False), (GIFTS['crates'][0][0], 120, 80, False)])
    return [a, b, c, d]


def camp_():
    n = dressed(sky.place()); page = pages.camp(n['back'][0])
    q = dict(n, back=[page['back']] * 3, backpal=[page['pal']] * 3)
    return scene(q, rooms()[16] + ['#........#'], 0, (0, 1, 2), [(A(HERO, 'idle', 0), 58, 96, False)] + [(f, x, 94, False) for x, f in ((32, GIFTS['shield'][0][0]), (80, SIX['heal'][0][0]), (128, GIFTS['crates'][0][0]))])


def label(g, x, y, t, more_=''):
    g.text((x, y), t, 'white', big)
    if more_: g.text((x + g.textlength(t, big) + 14, y + 6), more_, GREY, small)


def main():
    W = 1340; out = Image.new('RGB', (W, 3000), (16, 16, 20)); g = ImageDraw.Draw(out); y = 10
    put = lambda im, x, y, z: out.paste(im.resize((im.width * z, im.height * z), 0), (x, y))
    label(g, 10, y, 'the night', f'{count(sky.place())} tiles'); y += 32
    r = rooms_()
    for i, im in enumerate(r): put(im, 10 + i % 2 * 490, y + i // 2 * 442, 3); put(im, 1000 + i % 2 * 168, y + i // 2 * 152, 1)
    e = ['#........#'] * 24
    n = Image.fromarray(well(dressed(sky.place()), e, (1, 0, 2))); put(n, 1000, y + 320, 1)
    n = Image.fromarray(well(dressed(sky.place()), e, (0, 1, 2))); put(n, 1168, y + 320, 1)
    put(camp_(), 1000, y + 720, 1)
    y += 890
    kinds = [('anvil', ANVIL), ('gold', GOLD), ('shell', FIVE['shell'])]
    for i, (name, c) in enumerate(kinds):
        fs = [f for _, a in c.values() for f, _ in a]
        if name == 'shell': fs = [fs[0], A(FIVE['urchin'], 'walk', 0), A(ANVIL, 'walk', 0), A(FIVE['crawler'], 'walk', 0), A(GOLD, 'walk', 0), glint(A(GOLD, 'walk', 0))]
        seen, line, total = different(fs)
        label(g, 10, y, name if i < 2 else 'to compare: shell, urchin, anvil, crawler, gold, gold with a glint', f'{len(seen)} sprites, {line} a line' if i < 2 else ''); im = strip(fs, 7 * CELL)
        put(im, 10, y + 28, 4); put(im, 810, y + 28, 1); put(strip(fs, 7 * CELL, True), 810, y + 74, 1)
        y += 38 * 4 + 40
    label(g, 10, y, 'gifts', ', '.join(f'{k}: {len(different([f for f, _ in v])[0])} sprites' for k, v in GIFTS.items()))
    fs = [f for v in GIFTS.values() for f, _ in v] + [v[0][0] for v in SIX.values()]
    im = strip(fs, tall=30, floor=23); put(im, 10, y + 28, 4); put(im, 660, y - 6, 1); put(strip(fs, None, True, 30, 23), 960, y - 6, 1); y += 160
    label(g, 10, y, 'suits', 'on every wall'); y += 30
    walls = [dressed(m.place()) for m in (old_well, roots, bells, cistern, silk, hall, sky)]
    for s in range(4):
        x = 10
        for k, w in enumerate(walls):
            im = scene(w, FLOOR, 0, (k == 6,) * 3, [(A(HERO, 'idle', 0), 48, 128, False), (A(HERO, 'fall', k % 3), 72, 112, False)], s).crop((30, 84, 92, 132))
            put(im, x, y, 3); x += 62 * 3 + 4
        y += 48 * 3 + 4
    y += 6; x = 10
    for s in range(4):
        for k, w in enumerate(walls):
            put(scene(w, FLOOR, 0, (k == 6,) * 3, [(A(HERO, 'run', 1), 56, 128, False)], s).crop((36, 92, 80, 132)), x, y, 1); x += 46
        x += 12
    out.crop((0, 0, W, y + 50)).save(OUT / 'more.png')
    mine = [f for _, a in FIVE['crawler'].values() for f, _ in a]
    gold = [f for _, a in GOLD.values() for f, _ in a]
    print('anvil', len(different([f for _, a in ANVIL.values() for f, _ in a])[0]), 'gold adds', len(different(mine + gold)[0]) - len(different(mine)[0]))


if __name__ == '__main__': main()
