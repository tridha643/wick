#!/usr/bin/env python3
"""The Match spear's second drawing: the dragon's jaws shut, its fire a step further on. Made out of the first, which is in
knight_spear.blood, where it also puts the face back on the ones on their way back. Writes the pictures at the end of
knight_spear_bite.blood, and with a path a sheet of both to look at.
Run from the root: ~/.wick-py/bin/python work/weapons/spear_bite.py [sheet.png]
"""
import re, sys
from pathlib import Path

W, H = 64, 16
ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / 'knight_spear.blood').read_text()


def tiles(name):
    return bytes.fromhex(''.join(re.search(rf'const {name}: str = """(.*?)"""', SOURCE, re.S)[1].split()))


LOW, HIGH = tiles('BG_SPEAR_LO_HEX'), tiles('BG_SPEAR_HI_HEX')


def picture(level, variant, shift):
    """level 0..6; variant 0 in his hands, 1 on its way out, 2 on its way back; shift in steps of 2 pixels."""
    data, row = (LOW, level) if level < 4 else (HIGH, level - 4)
    at = (row * 12 + variant * 4 + shift) * 256
    g = [[0] * W for _ in range(H)]
    for t in range(16):
        for y in range(8):
            a, b = data[at + t * 16 + y * 2:at + t * 16 + y * 2 + 2]
            for x in range(8):
                g[t // 8 * 8 + y][t % 8 * 8 + x] = a >> 7 - x & 1 | (b >> 7 - x & 1) << 1
    return g


def pack(g):
    out = bytearray()
    for t in range(16):
        for y in range(8):
            r = g[t // 8 * 8 + y][t % 8 * 8:t % 8 * 8 + 8]
            out += bytes([sum((c & 1) << 7 - x for x, c in enumerate(r)), sum((c >> 1) << 7 - x for x, c in enumerate(r))])
    return bytes(out)


def mouth(g, left):
    """The dark between the jaws: its rows, and the column of the hinge."""
    dark = {}
    for x in range(left, W):
        ys = [y for y in range(H) if g[y][x]]
        for y in range(ys[0], ys[-1]) if ys else ():
            if not g[y][x]: dark.setdefault(y, []).append(x)
    # The eye is dark too, but it's narrow and higher up.
    rows = [y for y, xs in dark.items() if len(xs) >= 4]
    assert rows, 'no mouth'
    return min(rows), max(rows), min(min(dark[y]) for y in rows)


def bite(g, left):
    """The lower jaw comes up until only a line of the mouth is left. A mouth that's only a line already opens instead."""
    top, low, hinge = mouth(g, left)
    out = [r[:] for r in g]
    if top == low:
        for x in range(hinge, W):
            for y in range(H - 1, low + 1, -1): out[y][x] = g[y - 1][x]
            if out[low + 2][x]: out[low + 1][x] = 0
        return out
    for x in range(hinge - 6, W):
        up = 1 if x < hinge + 2 else low - top
        rest = [g[y][x] for y in range(low + 1, H)] + [0] * up
        if not any(rest): continue
        if x >= hinge: out[top][x] = 1
        for i, c in enumerate(rest):
            if low + 1 - up + i < H: out[low + 1 - up + i][x] = c
    return out


def flow(g, left):
    """Whatever burns around the pole runs two pixels back."""
    out = [r[:] for r in g]
    for y in range(H):
        if abs(y - POLE) < 2: continue
        out[y][:left] = g[y][2:left + 2]
    return out


HEAD = 33    # where the head begins at shift 0
POLE = 8     # the pole's row
BACK = 15    # how much further left the head is on its way back


def ahead(g, face, shift):
    """The head of `face` on a spear on its way back: the fire goes ahead of it, not over it."""
    for y in range(H):
        for x in range(HEAD + 1 + shift * 2, W):
            if face[y][x] or inside(face, x, y): g[y][x - BACK] = face[y][x]
    return g


def first(level, variant, shift):
    g = picture(level, variant, shift)
    return ahead(g, picture(level, 0, shift), shift) if variant == 2 else g


def inside(g, x, y):
    return any(g[j][x] for j in range(y)) and any(g[j][x] for j in range(y + 1, H))


def second(level, variant, shift):
    left = HEAD + shift * 2
    if variant == 2:
        g, face = flow(picture(level, 2, shift), left - BACK), picture(level, 0, shift)
        for y in range(H):
            for x in range(left + 1, W):
                if face[y][x]: g[y][x - BACK] = 0
        return ahead(g, second(level, 0, shift), shift)
    return flow(bite(picture(level, variant, shift), left + 4), left)


def text(name, draw, levels):
    data = b''.join(pack(draw(lv, v, s)) for lv in levels for v in range(3) for s in range(4)).hex().upper()
    return f'const {name}: str = """\n' + ''.join(f'    {data[i:i + 96]}\n' for i in range(0, len(data), 96)) + '"""'


if __name__ == '__main__':
    if len(sys.argv) > 1:
        from PIL import Image
        fire = [(208, 72, 16), (248, 168, 24), (248, 248, 224)]; steel = [(40, 48, 96), (140, 170, 220), (248, 248, 248)]
        im = Image.new('RGB', (3 * 68, 7 * 2 * 18), (16, 48, 64))
        for lv in range(7):
            for v in range(3):
                for k, g in enumerate((first(lv, v, 1), second(lv, v, 1))):
                    for y in range(H):
                        for x in range(W):
                            if g[y][x]: im.putpixel((v * 68 + x, (lv * 2 + k) * 18 + y), (steel if lv < 2 else fire)[g[y][x] - 1])
        im.resize((im.width * 5, im.height * 5), 0).save(sys.argv[1])
    spear = SOURCE
    for name, levels in (('BG_SPEAR_LO_HEX', range(4)), ('BG_SPEAR_HI_HEX', range(4, 7))):
        spear = re.sub(rf'const {name}: str = """.*?"""', lambda _: text(name, first, levels), spear, flags=re.S)
    (ROOT / 'knight_spear.blood').write_text(spear)
    path = ROOT / 'knight_spear_bite.blood'
    head = path.read_text().split('const LO_HEX')[0]
    path.write_text(head + text('LO_HEX', second, range(4)) + '\n\n' + text('HI_HEX', second, range(4, 7)) + '\n')
