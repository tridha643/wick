"""Everything of the UI as bytes and tables: what export_ui writes and verify_ui reads back."""
from ui_screens import *
import ui_signs as SG, ui_screens as SC, combos as CB, ui_menus as MN
from hero import columns
def enc(a):
    """8x8 tiles, left to right then down, two bits a pixel."""
    a = np.asarray(a, np.uint8); o = bytearray()
    for y in range(0, a.shape[0], 8):
        for x in range(0, a.shape[1], 8):
            for r in a[y:y + 8, x:x + 8]: o += bytes((int(''.join(str(v & 1) for v in r), 2), int(''.join(str(v >> 1) for v in r), 2)))
    return bytes(o)
def spr(a): return b''.join(enc(a[:, x:x + 8]) for x in range(0, a.shape[1], 8))      # 8x16 sprites, left to right
ONE = np.ones((8, 8), np.uint8); solid = MN.solid
# ---- the tiles that are always there: letters, then the bar's pieces ----
BASE = ['blank'] + list(CHARS) + list(HUD); BASE_ART = [ONE] + [small(c) for c in CHARS] + list(HUD.values()); ID = {n: i for i, n in enumerate(BASE)}; assert len(BASE) <= 128, len(BASE)
B = {}      # label -> bytes, each kept in one bank
B['ui_tall'] = b''.join(enc(tall(c)) for c in CHARS)
NAMES = list(ICONS); ARMS = ['arm_%d' % i for i in range(16)]
B['ui_slots'] = b''.join(enc(plinth_icon(n)[0]) for n in NAMES)
B['ui_slot_palettes'] = bytes(ICONS[n][1] for n in NAMES)
BIG = ARMS + ['oil_%d' % i for i in range(9)] + ['temper_%d' % i for i in range(8)]
B['ui_big'] = b''.join(enc(big_icon(n)[0]) for n in BIG) + enc(slope(48, 48)[8:40, 8:40])
B['ui_arms'] = b''.join(enc(hud_arm(n)) + enc(hud_arm(n, True)) for n in range(16))
def card_art(n): return card(n, 0, 1, 0, (1, 1, 1), (1, 1, 1)).a[16:48, 8:40]
B['ui_card_art'] = b''.join(enc(card_art(n)) for n in range(16))
B['ui_nodes'] = b''.join(enc(node(k)) for k in range(12)); B['ui_node_palettes'] = bytes(ICONS[k][1] for k in KIND)
B['ui_gaps'] = b''.join(enc(gap(k)) for k in ('straight', 'split', 'join'))
B['ui_tempers'] = b''.join(enc(solid(ICONS['temper_%d' % i][0])) for i in range(8))
B['ui_digits'] = b''.join(enc(digit(n)) for n in range(1, 10))
B['ui_flare_bar'] = b''.join(enc(flare_bar(n, l)) for n in range(5) for l in range(9))
B['ui_steps'] = b''.join(enc(SC.steps(m, n)) for m in (1, 3, 4) for n in range(5))
B['ui_shards'] = enc(SHARD[False]) + enc(SHARD[True])
wide3 = lambda a: np.pad(a, ((0, 0), (0, 24 - a.shape[1])))
B['ui_points'] = b''.join(spr(wide3(points(v))) for v in VALUES); B['ui_point_wide'] = bytes(points(v).shape[1] // 8 for v in VALUES)
B['ui_pairs'] = b''.join(spr(pair(t, w)) for w in (1, 0) for t in PAIRS); B['ui_coin'] = b''.join(spr(coin(f)) for f in range(4)); B['ui_health_pop'] = spr(health_pop(1)) + spr(health_pop(0)); B['ui_pouch'] = b''.join(spr(pouch(f)) for f in range(3))
B['ui_stamps'] = b''.join(spr(stamp2(n, k)[y:y + 16]) for n in range(2, 10) for k in range(3) for y in (0, 16))
B['ui_point_of'] = bytes(VALUES.index(b * m) for b in (10, 50, 100, 1000) for m in range(1, 19))
B['ui_words'] = b''.join(spr(word_art(w)) for w in WORDS)
B['ui_flares'] = b''.join(spr(flare(n, f)) for n in range(5) for f in range(3))
B['ui_names'] = b''.join(spr(np.pad(a, ((0, 0), (0, 64 - a.shape[1])))) for _, a in NAMES_); B['ui_name_wide'] = bytes(a.shape[1] // 8 for _, a in NAMES_); B['ui_name_marks'] = b''.join(spr(a) for a in MARKS_)
B['ui_times'] = b''.join(spr(times(n)) for n in range(2, 10)); B['ui_tiny'] = b''.join(spr(a) for a in TINIES); B['ui_full'] = b''.join(spr(full(f)) for f in range(4)); B['ui_empty'] = b''.join(spr(empty(f)) for f in range(5))
B['ui_glint'] = b''.join(spr(glint(f)) for f in range(3)); B['ui_marks'] = spr(bracket()) + spr(here_flame(0)) + spr(here_flame(1))
# ---- the menu pages ----
for k, v in MN.MENU_ART.items(): B['ui_' + k] = b''.join(map(enc, v))
for k, v in MN.MENU_SPRITES.items(): B['ui_' + k] = b''.join(map(spr, v))
for k, v in MN.MENU_MAPS.items(): B['ui_' + k] = v
# ---- combos ----
STAMPS = [CB.stamp_of(t) for t in CB.COMMON + CB.CHAIN] + [CB.signature(i) for i in range(8)]; rows_, at_ = b'', 0
B['ui_stamp_names'] = b''.join(enc(a) for a in STAMPS)
for a in STAMPS: rows_ += at_.to_bytes(2, 'little') + bytes((a.shape[1] // 8, a.shape[0] // 8)); at_ += a.size // 4
B['ui_stamp_rows'] = rows_
B['ui_moves'] = b''.join(enc(CB.move_slot(i)) for i in range(12)); B['ui_move_palettes'] = bytes(CB.MOVE_PAL); B['ui_move_glow'] = b''.join(enc(CB.move_glow(i)) for i in range(12)); B['ui_new'] = enc(CB.new_stamp())
B['ui_book'] = b''.join(bytes(ID[c] if c != ' ' else 0 for c in n.ljust(13)) + bytes([len(n)]) + p.to_bytes(1, 'little') + bytes([len(m.split())]) + bytes(CB.M[k] for k in m.split()).ljust(8, b'\xff') + b'\0' * 8 for n, p, m in CB.BOOK)
DUM, dt = [], b''
for n, (a, x, y) in CB.DUMMY.items():
    q = columns(a)[1]; big_ = np.zeros((a.shape[0] + 32, a.shape[1] + 24), np.uint8); big_[8:8 + a.shape[0], 8:8 + a.shape[1]] = a; assert len(q) <= 14, (n, len(q)); DUM.append((q, x, y, len(dt) // 32)); dt += b''.join(spr(big_[r + 8:r + 24, c + 8:c + 16]) for c, r in q)
B['ui_dummy_tiles'] = dt; B['ui_dummy'] = b''.join((bytes([len(q)]) + f.to_bytes(2, 'little') + bytes(v & 255 for c, r in q for v in (y + r, x + c))).ljust(32, b'\0') for q, x, y, f in DUM)
# ---- signs: 4x4 tiles each, two sheets of frame and four tiles of picture ----
def cut(a, sheet):
    """Map of a picture on a sheet of tiles, adding what's new. Flips are found."""
    m = []
    for y in range(0, a.shape[0], 8):
        for x in range(0, a.shape[1], 8):
            t = a[y:y + 8, x:x + 8]
            for f, v in ((0, t), (32, t[:, ::-1]), (64, t[::-1]), (96, t[::-1, ::-1])):
                k = next((i for i, q in enumerate(sheet) if (q == v).all()), None)
                if k is not None: m.append((k, f)); break
            else: sheet.append(t); m.append((len(sheet) - 1, 0))
    return m
SIGN_TILES, SIGN_MAPS = [], []
for shut in (False, True):
    sheet = []; f = SG.frame().copy(); f[8:24, 8:24] = 2; f = (np.choose(f, [0, 2, 1, 2]) if shut else f).astype(np.uint8); m = cut(f, sheet); inner = [5, 6, 9, 10]; mid = next((i for i, t in enumerate(sheet) if t.any() and (t == t[0, 0]).all()), None)
    if mid is not None: del sheet[mid]; m = [(k - (k > mid), fl) for k, fl in m]
    n = len(sheet); m = [(n + inner.index(i), 0) if i in inner else q for i, q in enumerate(m)]; SIGN_TILES.append(sheet); SIGN_MAPS.append(m)
FRAME = len(SIGN_TILES[0]); assert FRAME == len(SIGN_TILES[1])
B['ui_sign_frames'] = b''.join(enc(np.hstack(t)) for t in SIGN_TILES); B['ui_sign_map'] = bytes(v for m in SIGN_MAPS for q in m for v in q)
B['ui_signs'] = b''.join(enc(SG.sign(n, sh)[8:24, 8:24]) for sh in (False, True) for n in SG.SIGNS)
# ---- words ----
def line(t, n): assert len(t) <= n, t; return bytes(ID[c] if c != ' ' else 0 for c in t.ljust(n))
SAY = [(n.upper(), l) for n, l in zip(BLADES + EMBERS, arms.SAYS)] + [o[:2] for o in OILS] + [t[:2] for t in TEMPERS] + [u[:2] for u in UP]
B['ui_words_of'] = b''.join(line(n, 13) + line(l, 18) + bytes([len(n)]) for n, l in SAY)
B['ui_flare_names'] = b''.join(line(n, 11) + bytes([len(n)]) for n in FLARE_NAMES)
rgb16 = lambda c: (c[0] | c[1] << 5 | c[2] << 10).to_bytes(2, 'little')
B['ui_palettes'] = b''.join(rgb16(c) for p in PALS + [BAR] for c in p)
B['ui_sprite_palettes'] = b''.join(b'\0\0' + b''.join(rgb16(c) for c in p) for p in FLARE_PALS + [GLINT_PAL, CURSOR])
# ---- where the engine puts things: page, what, x, y in tiles, then step across, step down, how many across, how many ----
PLACES = [('map', 'heading', 0, 0, 0, 0, 1, 1), ('map', 'nodes', 1, 3, 3, 6, 6, 12), ('map', 'gaps', 3, 3, 3, 6, 6, 11), ('map', 'points', 1, 15, 0, 0, 1, 1), ('map', 'flare_name', 9, 15, 0, 0, 1, 1),
          ('map', 'weapons', 0, 16, 2, 0, 2, 2), ('map', 'health', 4, 16, 1, 0, 9, 9), ('map', 'glow', 5, 17, 1, 0, 8, 8), ('map', 'flare', 13, 16, 0, 0, 1, 1), ('map', 'wax', 14, 16, 0, 0, 1, 1), ('map', 'chain', 19, 16, 0, 0, 1, 1),
          ('weapons', 'slots', 1, 4, 3, 3, 4, 16), ('weapons', 'big', 14, 5, 0, 0, 1, 1), ('weapons', 'plinths', 13, 4, 0, 0, 1, 1), ('weapons', 'title', 13, 11, 0, 1, 1, 2), ('weapons', 'level', 13, 13, 0, 0, 1, 1), ('weapons', 'tempers', 13, 14, 3, 0, 2, 2), ('weapons', 'line', 1, 17, 0, 0, 1, 1),
          ('oils', 'big', 2, 5, 6, 0, 3, 3), ('oils', 'plinths', 1, 4, 6, 0, 3, 3), ('oils', 'title', 0, 14, 0, 0, 1, 1), ('oils', 'line', 0, 16, 0, 0, 1, 1),
          ('controls', 'plinths', 1, 4, 0, 6, 1, 2), ('controls', 'line', 1, 17, 0, 0, 1, 1),
          ('three', 'heading', 0, 0, 0, 0, 1, 1), ('three', 'big', 2, 6, 6, 0, 3, 3), ('three', 'plinths', 1, 5, 6, 0, 3, 3), ('three', 'title', 0, 14, 0, 0, 1, 1), ('three', 'line', 0, 16, 0, 0, 1, 1),
          ('two', 'heading', 0, 0, 0, 0, 1, 1), ('two', 'big', 4, 6, 8, 0, 2, 2), ('two', 'plinths', 3, 5, 8, 0, 2, 2), ('two', 'title', 0, 14, 0, 0, 1, 1), ('two', 'line', 0, 16, 0, 0, 1, 1),
          ('shop', 'slots', 1, 7, 4, 0, 5, 5), ('shop', 'prices', 1, 10, 4, 0, 5, 5), ('shop', 'title', 0, 13, 0, 0, 1, 1), ('shop', 'line', 0, 15, 0, 0, 1, 1), ('shop', 'purse', 15, 17, 0, 0, 1, 1),
          ('cabinet', 'slots', 2, 4, 5, 5, 4, 8), ('cabinet', 'steps', 2, 7, 5, 5, 4, 8), ('cabinet', 'title', 0, 13, 0, 0, 1, 1), ('cabinet', 'line', 0, 15, 0, 0, 1, 1), ('cabinet', 'prices', 1, 17, 0, 0, 1, 1), ('cabinet', 'shards', 7, 17, 1, 0, 4, 4), ('cabinet', 'purse', 15, 17, 0, 0, 1, 1),
          ('prizes', 'doors', 3, 3, 8, 0, 2, 2), ('prizes', 'title', 0, 14, 0, 0, 1, 1), ('prizes', 'line', 0, 16, 0, 0, 1, 1),
          ('combos', 'title', 1, 3, 0, 3, 1, 5), ('combos', 'prices', 15, 3, 0, 3, 1, 5), ('combos', 'moves', 1, 4, 0, 3, 1, 5), ('combos', 'new', 15, 4, 0, 3, 1, 5),
          ('card', 'big', 1, 2, 0, 0, 1, 1), ('card', 'title', 7, 0, 0, 0, 1, 1), ('card', 'kind', 7, 2, 0, 0, 1, 1), ('card', 'level', 13, 2, 0, 0, 1, 1), ('card', 'tempers', 17, 2, 1, 0, 2, 2), ('card', 'bars', 12, 3, 0, 1, 1, 3), ('card', 'line', 0, 7, 0, 0, 1, 1)]
# ---- pages ----
E_ = examples()
PAGES = [('map', map_page(), 'map'), ('weapons', weapons_page(), 'weapons'), ('oils', oils_page(), 'oils'), ('controls', layout_page(), 'controls'), ('three', choose_page(), 'choose oil'), ('two', choose_page(count=2), 'forge hand'),
         ('shop', shop_page(), 'shop'), ('cabinet', cabinet_page(), 'cabinet'), ('prizes', doors_page(), 'prizes'), ('combos', CB.book_page(), 'combos')]
LIVE = {'map': [(5, 0, 10, 2), (0, 3, 20, 12), (1, 15, 19, 1), (0, 16, 20, 2)], 'weapons': [(1 + c * 3, 4 + r * 3, 2, 2) for c in range(4) for r in range(4)] + [(14, 5, 4, 4)], 'oils': [(2 + i * 6, 5, 4, 4) for i in range(3)], 'three': [(2 + i * 6, 6, 4, 4) for i in range(3)], 'two': [(4 + i * 8, 6, 4, 4) for i in range(2)],
        'shop': [(1 + i * 4, 7, 2, 2) for i in range(5)], 'cabinet': [(2 + i % 4 * 5, 4 + i // 4 * 5, 2, 2) for i in range(8)] + [(2 + i % 4 * 5, 7 + i // 4 * 5, 2, 1) for i in range(8)]}
for k, s, _ in PAGES:
    for x, y, w, h in LIVE.get(k, []): s.a[y * 8:y * 8 + h * 8, x * 8:x * 8 + w * 8] = 1
def pack(s):
    """Own tiles, then two bytes a cell: tile and attribute. Own tiles sit in the second tile bank (attribute 8), letters and bar pieces in the first."""
    own, m = [], []; base = {t.tobytes(): i for i, t in reversed(list(enumerate(BASE_ART)))}
    for y in range(s.h):
        for x in range(s.w):
            t = s.a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]; p = int(s.p[y, x])
            if t.tobytes() in base: m += [base[t.tobytes()], p]; continue
            k, f = cut(t, own)[0]; m += [k, p | f | 8]
    return own, bytes(m)
for k, s, _ in PAGES: o, m = pack(s); assert len(o) <= 128, (k, len(o)); B['ui_%s_tiles' % k] = b''.join(map(enc, o)); B['ui_%s_map' % k] = m
CARD = card(0, 0, 1, 0, (0, 0, 0), (0, 0, 0)); CARD.a[0:16, 48:] = 1; CARD.a[16:24, 48:] = 1; CARD.a[24:48, 96:] = 1; CARD.a[56:64] = 1; CARD.a[16:48, 8:40] = 1
o, m = pack(CARD); B['ui_card_tiles'] = b''.join(map(enc, o)); B['ui_card_map'] = m
# ---- the block emblems: their own tiles and a map of two bytes a cell, tile then flips; and a palette each ----
import emblems as EM
WORKS = []      # name, width, height in tiles, tiles, map
for n, (a, p) in EM.E.items(): own = []; m = cut(a, own); WORKS.append((n, a.shape[1] // 8, a.shape[0] // 8, b''.join(map(enc, own)), bytes(v for q in m for v in q)))
# ---- full-screen pictures: up to 256 tiles, a map like a page's, eight palettes and four for sprites, the sprites that move, and a colour for every line ----
import pictures as PX
PICS = []       # name, tiles, map, palettes, sprite tiles, moves (frames, game frames each, then OAM entries), sprites a frame, sky
def picture(n):
    paint_, cast, fr, hold, _ = PX.PICTURES[n]; p, pg = PX.made(n); own, m = pack(pg); assert len(own) <= 256, (n, len(own)); pal = b''.join(rgb16(c) for q in pg.pals for c in q); st, sl, most = [], b'', 0
    if cast:
        fs = [cast(f)[0] for f in range(fr)]; most = max(map(len, fs)); pal += b''.join(b'\0\0' + b''.join(rgb16(c) for c in q) for q in cast(0)[1][:4])
        for f in fs:
            for x, y, px, pl, fl in f:
                k = next((i for i, q in enumerate(st) if (q == px).all()), None)
                if k is None: st.append(px); k = len(st) - 1
                sl += bytes((y + 16, x + 8, k * 2, pl | (32 if fl else 0)))
            sl += bytes(4 * (most - len(f)))
        sl = bytes((fr, hold)) + sl
    else: pal += bytes(32)
    sky = getattr(p, 'sky', None); return n, b''.join(map(enc, own)), m, pal, b''.join(spr(a) for a in st), sl, most, b''.join(rgb16(c) for c in sky) if sky else b''
B['ui_emblem_palettes'] = b''.join(rgb16(c) for _, p in EM.E.values() for c in p)
PICS = [picture(n) for n in PX.PICTURES]
if __name__ == '__main__':
    print('pictures', {q[0]: (len(q[1]) // 16, 'tiles', len(q[4]) // 32, 'sprite pictures', q[6], 'sprites') for q in PICS})
    print('emblems', {n: len(t) // 16 for n, _, _, t, _ in WORKS})
    print('base', len(BASE), 'blocks', len(B), 'bytes', sum(map(len, B.values())), 'frame', FRAME)
    for k, s, _ in PAGES + [('card', CARD, 0)]: print(k, len(B['ui_%s_tiles' % k]) // 16, end='; ')
    print(); print({k: len(v) for k, v in B.items() if len(v) > 3000})
