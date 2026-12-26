"""Writes ../knight_scenery.blood from the drawings. After that the Blood text is the source; edit it by hand."""
import importlib, re
from kit import *

AREAS = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']
PALS = ['BACK', 'PROP', 'ROCK', 'SLICK', 'DANGER', 'LAMP', 'GLOW']
NOTE = dict(night='A tall arched window with the night outside. Its foot is a sill: keep it a tile or more off the floor.', candelabra='Dead candles, five of them. Their flames are colour 3.',
            chain='Repeats downward.', capital='Top of a far column.', shaft='Repeats down below the capital.', husk='The shed skin of something enormous.',
            root='Repeats downward every 8 tiles.', bulb='Hang it from the ceiling.', bell='A bell the size of a house, its lip torn open.', window='A louvred arch with the sky behind it.',
            wheel='The bell wheel.', rope='Repeats downward, one tile wide.', knot='The end of a rope.', outfall='A drain mouth wide enough to swallow a house.',
            flange='Joins two runs of pipe.', pipe='Repeats downward.', tap='An ordinary tap, if you are the size of a match flame. Its left edge meets a wall.',
            fall='Falling water, repeats downward from row 6 of the drain mouth.', moth='A moth as wide as a room. The eyes on its wings open once the area is lit.', cocoon='Hang it from the ceiling.',
            cobweb='Let rock cover part of it.', bough='Hang it from the ceiling. Its leaves only show once the area is lit.', figure='The Snuffer, waiting.', cap='The snuffer itself. Hang it from the ceiling.',
            spent='A snuffed candle and its smoke. Stand it on `stub`.', stub='The rest of a snuffed candle, repeats downward.', slit='The head of a barred window.', bars='Repeats downward below `slit`.',
            glow='The light round a lamp, all colour 1.', lamp='Unlit, only its cold wick shows.', great='The Great Lamp.')


def rows(a):
    return '\n'.join('    ' + ''.join('.123'[v] for v in r) for r in a)


def art(name, a, fold, pal, note=''):
    s = f'/// {note}\n' if note else ''
    return s + f'const {name}: str = """\n{rows(a)}\n    """\n'


def fold(p):
    a = p.a
    if p.w % 16 or p.pal not in (PROP, LAMP) : return a, 'Whole'
    if (a == a[:, ::-1]).all():
        if p.h % 16 == 0 and (a == a[::-1]).all(): return a[:p.h // 2, :p.w // 2], 'Quarter'
        return a[:, :p.w // 2], 'Half'
    return a, 'Whole'


def main():
    from common import shared
    common = list(shared())
    areas = [importlib.import_module(n).area() for n in AREAS]
    out = [open('head.blood.txt').read()]
    line = {}
    out.append('// Pictures every area shares.\n')
    for n in common:
        a, f = fold(areas[0]['pics'][n])
        out.append(art('SHARED_' + n.upper(), a, f, 0)); line[n] = ('SHARED_' + n.upper(), f)
    for key, a in zip(AREAS, areas):
        mine = dict(line)
        out.append(f"// {a['name']}\n")
        names = a['soft'] + a['mid'] + a['hard']
        for n in names:
            if n in common: continue
            t, f = fold(a['pics'][n])
            c = f'{key.upper()}_{n.upper()}'
            out.append(art(c, t, f, 0, NOTE.get(n, ''))); mine[n] = (c, f)
        def pal(ps):
            return '\n'.join('        ' + ' '.join(f'rgb({r}, {g}, {b}),' for r, g, b in p) for p in ps)
        doc = re.search(r'"""(Area.*?)"""', open(key + '.py').read(), re.S).group(1)
        b = f'/// {doc}\npub fn {key}() -> Scenery {{\n    let s = start(\n        [\n' + '\n'.join('    ' + l for l in pal(a['dark']).split('\n')) + '\n        ],\n        [\n' + '\n'.join('    ' + l for l in pal(a['lit']).split('\n')) + '\n        ],\n    )\n'
        for first, group in (('0', a['soft']), ('LEDGE', ['ledge']), ('SPIKES', ['spikes']), ('WAX', ['wax']), ('SOLID', a['hard'])):
            if first != '0': b += f'    begin(mut s, {first})\n'
            for n in group:
                p = a['pics'][n]
                b += f'    add(mut s, "{n}", {PALS[p.pal]}, .{mine[n][1]}, {p.w // 8}, {mine[n][0]})\n'
        out.append(b + '    s\n}\n')
    out.append(open('tail.blood.txt').read())
    open('../knight_scenery.blood', 'w').write('\n'.join(out))


main()
