from tempfile import gettempdir
from beasts import *
INK = (2, 1, 3)
P = dict(husk=[INK, (19, 19, 25), (31, 31, 31)], red=[(5, 0, 2), (28, 4, 5), (31, 27, 20)], cold=[(2, 5, 13), (8, 20, 28), (28, 31, 31)], smoke=[(15, 13, 21), (4, 3, 8), (31, 31, 31)])
bgs = [(2, 7, 9), (21, 12, 2), (2, 5, 4), (12, 14, 3), (3, 4, 10), (22, 10, 11), (5, 4, 9), (4, 17, 17), (7, 5, 8), (24, 17, 6), (4, 4, 5), (19, 19, 18)]
S = 5
out = Image.new('RGB', (5 * 18 * S * 2 + 20, len(KINDS) * 18 * S))
for i, k in enumerate(KINDS):
    for side, bg in enumerate((bgs[(i * 2) % 12], bgs[(i * 2 + 1) % 12])):
        im = Image.new('RGB', (90, 18), to8(bg))
        for j, f in enumerate(FRAMES + ['stunned']):
            a = pics[k]['move_a'].a[::-1] if f == 'stunned' else pics[k][f].a
            pal = P['red'] if f == 'attack' else P['cold'] if k == 'wisp' else P['smoke'] if k == 'smoke' else P['husk']
            for y in range(16):
                for x in range(16):
                    if a[y, x]: im.putpixel((j * 18 + 1 + x, y + 1), to8(pal[a[y, x] - 1]))
        out.paste(im.resize((90 * S, 18 * S), 0), (side * (90 * S + 20), i * 18 * S))
out.save(f'{gettempdir()}/beasts.png')
