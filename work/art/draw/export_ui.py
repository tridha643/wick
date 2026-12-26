"""Writes ../knight_ui.blood from the UI drawings."""
from ui_pack import *
wrap = lambda b: '\n'.join('    ' + b.hex().upper()[i:i + 128] for i in range(0, len(b) * 2, 128))
B = {'ui_base': b''.join(map(enc, BASE_ART)), **B}
pages = [k for k, _, _ in PAGES] + ['card']; skip = {f'ui_{k}_{t}' for k in pages for t in ('tiles', 'map')}
out = [open('ui_head.blood.txt').read()]
for n, t, *_, most, sky in PICS: out[0] = out[0].replace('{' + n.upper() + '}', f'{len(t) // 16} tiles, {most} sprites')
out.append(f'''/// Tiles that stay loaded.
pub const BASE: u64 = {len(BASE)}
/// Where the bar's pieces start among them.
pub const FIRST_PIECE: u8 = {1 + len(CHARS)}
/// Tiles of a sign's frame.
pub const FRAME: u64 = {FRAME}
/// Different numbers in `ui_points`.
pub const POINTS: u64 = {len(VALUES)}
const LETTERS: str = "{CHARS}"
const PIECES: str = "{' '.join(HUD)}"
const ICONS: str = "{' '.join(NAMES)}"
const SIGNS: str = "{' '.join(SG.SIGNS)}"
const PAGES: str = "{' '.join(pages)}"
const PICTURES: str = "{' '.join(q[0] for q in PICS)}"
const EMBLEMS: str = "{' '.join(w[0] for w in WORKS)}"
''')
out.append('pub fn places() -> Vec<Place> {\n    [\n' + ''.join(f'        place("{a}", "{b}", {", ".join(map(str, r))}),\n' for a, b, *r in PLACES) + '    ]\n}\n')
def const(n, b): out.append(f'const {n}: str = """\n{wrap(b)}\n    """\n')
use = [k for k in B if k not in skip]; bins = []                       # biggest first into the first bank with room, then written bank by bank
for k in sorted(use, key=lambda k: -len(B[k])):
    n = -(-len(B[k]) // 16) * 16
    for b in bins:
        if b[0] + n <= 16384: b[0] += n; b[1].append(k); break
    else: bins.append([n, [k]])
use = [k for b in sorted(bins, key=lambda b: -b[0]) for k in b[1]]
for k in use: const(k[3:].upper() + '_HEX', B[k])
for k in pages: const(k.upper() + '_TILES', B[f'ui_{k}_tiles']); const(k.upper() + '_MAP', B[f'ui_{k}_map'])
out.append('/// Every block, by what its label ends in.\nfn blocks() -> Vec<(str, str)> {\n    [\n' + ''.join(f'        ("{k[3:]}", {k[3:].upper()}_HEX),\n' for k in use) + '    ]\n}\n')
out.append('fn screens() -> Vec<Screen> {\n    [\n' + ''.join(f'        Screen {{ name: "{k}", tiles: {k.upper()}_TILES, map: {k.upper()}_MAP }},\n' for k in pages) + '    ]\n}\n')
for n, _, _, t, m in WORKS: const(f'EMBLEM_{n.upper()}_TILES', t); const(f'EMBLEM_{n.upper()}_MAP', m)
out.append('fn works() -> Vec<Work> {\n    [\n' + ''.join(f'        Work {{ name: "{n}", w: {w}, h: {h}, tiles: EMBLEM_{n.upper()}_TILES, map: EMBLEM_{n.upper()}_MAP }},   // {len(t) // 16} tiles\n' for n, w, h, t, _ in WORKS) + '    ]\n}\n')
for n, t, m, pal, st, sl, *_, sky in PICS:
    for k, b in (('TILES', t), ('MAP', m), ('COLOURS', pal), ('CAST', st), ('MOVES', sl), ('SKY', sky)): const(f'PICTURE_{n.upper()}_{k}', b)
out.append('fn pictures() -> Vec<Picture> {\n    [\n' + ''.join(f'        Picture {{ name: "{n}", tiles: {P}_TILES, map: {P}_MAP, colours: {P}_COLOURS, cast: {P}_CAST, moves: {P}_MOVES, sprites: {k}, sky: {P}_SKY }},   // {len(t) // 16} tiles\n' for n, t, m, pal, st, sl, k, sky in PICS for P in ['PICTURE_' + n.upper()]) + '    ]\n}\n')
out.append('/// The same for the pictures.\npub fn picture_places() -> Vec<Place> {\n    [\n' + ''.join(f'        place("{n}", "{w}", {", ".join(map(str, r))}),\n' for n, q in PX.PICTURES.items() for w, *r in q[4]) + '    ]\n}\n')
out.append(open('ui_tail.blood.txt').read())
if __name__ == '__main__': t = '\n'.join(out); open('../knight_ui.blood', 'w').write(t); print(len(t), 'bytes of source,', sum(map(len, B.values())), 'in the cartridge')
