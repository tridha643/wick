#!/usr/bin/env python3
"""Draws the rooms of knight_pool.blood with the real tiles into build/wick-rooms/, one sheet per area.

  python3 tools/draw_rooms.py [area or part of a name ...] [--lit] [--bare]

Needs PIL and numpy. Tiles, palettes and pieces are read from knight_scenery.blood, in the draw order it describes.
Creatures, bells, water and pick-ups have no background tiles, so they are drawn as labelled marks.
"""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solve_rooms import ROOT, POOL, AREAS, KINDS, SIDES, CREATURES, TOUGH, NO_SIDE, load

FUNCS = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']
OUT = os.path.join(ROOT, 'build', 'wick-rooms')


def scenery():
    text = open(os.path.join(ROOT, 'knight_scenery.blood')).read()
    pictures = {n: [[int(c) if c != '.' else 0 for c in l.strip()] for l in body.strip().splitlines()]
                for n, body in re.findall(r'const (\w+): str = """(.*?)"""', text, re.S)}
    pal = {n: int(v) for n, v in re.findall(r'const (BACK|PROP|ROCK|SLICK|DANGER|LAMP|GLOW): u8 = (\d)', text)}
    out = []
    for f in FUNCS:
        body = text[text.index(f'pub fn {f}() -> Scenery'):]
        body = body[:body.index('\n}\n')]
        colours = [tuple(int(v) * 255 // 31 for v in c) for c in re.findall(r'rgb\((\d+), (\d+), (\d+)\)', body)]
        pieces = {}
        for name, p, fold, across, const in re.findall(r'add\(mut s, "(\w+)", (\w+), \.(\w+), (\d+), (\w+)\)', body):
            a = np.array(pictures[const], np.uint8)
            if fold != 'Whole': a = np.concatenate([a, a[:, ::-1]], 1)
            if fold == 'Quarter': a = np.concatenate([a, a[::-1]], 0)
            assert a.shape[1] == int(across) * 8, (f, name)
            pieces[name] = (a, pal[p])
        out.append(dict(pieces=pieces, dark=np.array(colours[:32], np.uint8).reshape(8, 4, 3), lit=np.array(colours[32:], np.uint8).reshape(8, 4, 3)))
    return out


def props(text=None):
    text = text or open(POOL).read()
    out = {}
    for room, name, x, y, n in re.findall(r'\("([^"]+)", "(\w+)", (\d+), (\d+), (\d+)\)', text): out.setdefault(room, []).append((name, int(x), int(y), int(n)))
    return out


def quarter(a, edges, q):
    tall = edges & (2 if q >= 2 else 1) != 0; wide = edges & (8 if q % 2 else 4) != 0
    i = q // 2 * 8 + q % 2 + (2 if tall else 0) + (4 if wide else 0)
    return a[i // 8 * 8:i // 8 * 8 + 8, i % 8 * 8:i % 8 * 8 + 8]


def paint(r, art, decor, lit=False):
    pc, pal = art['pieces'], art['lit' if lit else 'dark']
    wide, high = r.w * 2, r.h * 2
    img = np.zeros((high * 8, wide * 8, 3), np.uint8)
    def tile(x, y, t, p):
        if 0 <= x < wide and 0 <= y < high: img[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = pal[p][t]
    back, bp = pc['back']
    for y in range(high):
        for x in range(wide): tile(x, y, back[y % 4 * 8:y % 4 * 8 + 8, x % 4 * 8:x % 4 * 8 + 8], bp)
    def stamp(name, left, top):
        a, p = pc[name]
        for j in range(a.shape[0] // 8):
            for i in range(a.shape[1] // 8):
                t = a[j * 8:j * 8 + 8, i * 8:i * 8 + 8]
                if t.any(): tile(left + i, top + j, t, p)
    cells = [(x, y, r.g[y][x]) for y in range(r.h) for x in range(r.w)]
    for x, y, c in cells:
        if c in 'LG': stamp('glow', x * 2 - 3, y * 2 - (8 if c == 'G' else 5))
    for name, x, y, n in decor:
        for i in range(n): stamp(name, x, y + i * (pc[name][0].shape[0] // 8))
    for x, y, c in cells:
        if c in 'LG': stamp('great' if c == 'G' else 'lamp', x * 2 - 3, y * 2 - (8 if c == 'G' else 5))
        if c == 'o':
            if 'chain' in pc:
                for k in range(y): stamp('chain', x * 2, k * 2)
            stamp('lantern', x * 2, y * 2)
    closed = lambda x, y: r.g[y][x] in '#~='
    for x, y, c in cells:
        if c in '#~':
            e = (y > 0 and not closed(x, y - 1)) + 2 * (y + 1 < r.h and not closed(x, y + 1)) + 4 * (x > 0 and not closed(x - 1, y)) + 8 * (x + 1 < r.w and not closed(x + 1, y))
            a, p = pc['slick' if c == '~' else 'rock2' if (x * 7 + y * 5) % 3 == 0 else 'rock']
            for q in range(4): tile(x * 2 + q % 2, y * 2 + q // 2, quarter(a, e, q), p)
        name = {'-': 'ledge', '^': 'spikes', '=': 'breakable', '%': 'web', '|': 'gate', '!': 'lever', ':': 'levergate', 'i': 'web'}.get(c)
        if name: stamp(name, x * 2, y * 2)
        if c == 'v':
            a, p = pc['wax']; deep = 16 if y and r.g[y - 1][x] == 'v' else 0
            for q in range(4): tile(x * 2 + q % 2, y * 2 + q // 2, a[deep + q // 2 * 8:deep + q // 2 * 8 + 8, q % 2 * 8:q % 2 * 8 + 8], p)
    im = Image.fromarray(img).convert('RGBA')
    over = Image.new('RGBA', im.size); d = ImageDraw.Draw(over)
    for x, y, c in cells:
        X, Y = x * 16, y * 16
        if c in 'ue':
            top = r.g[y - 1][x] not in 'ue'
            d.rectangle([X, Y + (4 if top else 0), X + 15, Y + 15], fill=(4, 6, 18, 190))
            if top: d.line([X, Y + 4, X + 15, Y + 4], fill=(150, 170, 230, 255))
        if c == 'i': d.rectangle([X, Y, X + 15, Y + 15], fill=(255, 255, 255, 40))
        if c == 'b':
            d.polygon([(X + 8, Y + 1), (X + 12, Y + 5), (X + 13, Y + 11), (X + 2, Y + 11), (X + 3, Y + 5)], fill=(240, 190, 70, 255), outline=(60, 30, 10, 255)); d.ellipse([X + 6, Y + 11, X + 9, Y + 14], fill=(240, 190, 70, 255))
        if c == '*': d.polygon([(X + 8, Y + 1), (X + 14, Y + 8), (X + 8, Y + 15), (X + 2, Y + 8)], fill=(255, 245, 190, 255), outline=(200, 120, 0, 255))
        if c == '$': d.ellipse([X + 2, Y + 4, X + 13, Y + 15], fill=(250, 200, 60, 255), outline=(90, 50, 0, 255))
        if c in 'NB': mark(d, X, Y, c, (120, 60, 200) if c == 'B' else (70, 120, 90))
        if c in CREATURES: mark(d, X, Y, c, (215, 40, 40) if c in TOUGH else (225, 110, 30))
    for i, w in enumerate(r.waves.split('/') if r.waves else []):
        for o in w.split(): mark(d, int(o[1], 16) * 16, int(o[2], 16) * 16, o[0] + str(i + 1), (150, 20, 20) if o[0] in TOUGH else [(40, 110, 170), (40, 140, 90), (140, 90, 170)][i], small=True)
    return Image.alpha_composite(im, over).convert('RGB')


FONT, SMALL = ImageFont.load_default(12), ImageFont.load_default(9)
def mark(d, x, y, text, colour, small=False):
    d.rounded_rectangle([x + 1, y + 1, x + 14, y + 14], 4, fill=colour + (235,), outline=(255, 255, 255, 255))
    d.text((x + 8, y + 7), text, font=SMALL if small else FONT, fill=(255, 255, 255, 255), anchor='mm')


def sheet(rooms, art, decor, lit, across=4):
    tiles = []
    for r in rooms:
        im = paint(r, art, decor.get(r.name, []), lit)
        box = Image.new('RGB', (16 * 16 + 8, 16 * r.h + 24), (30, 30, 34)); box.paste(im, (4, 20))
        ways = SIDES[r.enter][0] + '>' + ('-' if r.leave == NO_SIDE else SIDES[r.leave][0]) + (f' +{SIDES[r.side][0]}{r.side_needs or ""}' if r.side != NO_SIDE else '') + (f' needs {r.needs}' if r.needs else '')
        ImageDraw.Draw(box).text((4, 3), f'{r.name}  {KINDS[r.kind].lower()} {ways}', font=FONT, fill=(230, 230, 230))
        tiles.append(box)
    lines = [tiles[i:i + across] for i in range(0, len(tiles), across)]
    out = Image.new('RGB', (across * 264, sum(max(t.height for t in l) for l in lines)), (30, 30, 34))
    y = 0
    for l in lines:
        for i, t in enumerate(l): out.paste(t, (i * 264, y))
        y += max(t.height for t in l)
    return out


def main():
    asked = [a for a in sys.argv[1:] if a[0] != '-']
    lit, art, decor = '--lit' in sys.argv, scenery(), {} if '--bare' in sys.argv else props()
    os.makedirs(OUT, exist_ok=True)
    rooms = load()
    for n, area in enumerate(AREAS):
        some = [r for r in rooms if r.area == n and (not asked or area.lower() in asked or any(a in r.name for a in asked))]
        if not some: continue
        part = asked and area.lower() not in asked
        path = os.path.join(OUT, f'{area.lower()}{"-part" if part else ""}{"-lit" if lit else ""}.png')
        im = sheet(some, art[n], decor, lit)
        im.resize((im.width * 2, im.height * 2), 0).save(path); print(path, len(some))


if __name__ == '__main__': main()
