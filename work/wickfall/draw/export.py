"""python export.py   writes wick_data.blood: every drawing in this folder as the bytes the game loads.

Banks: 4-6 places and the title, 7 the candle, 8 sprites, letters and the card, 9 light. What the bytes mean is said at the top of
wick_show.blood, and where they are read."""
from kit import *
import bells, cistern, commons, creatures, fx, gifts, hall, hero, more, old_well, pages, roots, silk, sky

PLACES = [old_well, roots, bells, cistern, silk, hall, sky]
LOOKS = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (2, 1), (1, 1), (4, 1), (3, 1), (6, 0)]        # place, deep version
HERO = ['idle', 'run', 'rise', 'fall', 'plunge', 'launch', 'over', 'shoot', 'dry', 'stomp', 'hurt', 'land', 'slam', 'cheer', 'death']
BAR_PAL = [(1, 1, 3), (13, 6, 4), (31, 15, 6), (31, 30, 25)]
VBANK, XF, YF, FRONT = 8, 0x20, 0x40, 0x80


def planes(px):
    """8 wide pixels in the console's own order."""
    out = bytearray()
    for r in px:
        out += bytes(int(''.join(str(int(v) >> b & 1) for v in r), 2) for b in (0, 1))
    return bytes(out)


class Tiles:
    """Different 8x8 tiles, mirrored ones kept once. `base` tile sets are looked in first."""
    def __init__(s, first, bank, limit, *base): s.first, s.bank, s.limit, s.base, s.at, s.list = first, bank, limit, base, {}, []
    def find(s, t):
        for n, f in ((0, 0), (1, XF), (2, YF), (3, XF | YF)):
            q = t[:, ::-1] if n & 1 else t
            q = q[::-1] if n & 2 else q
            if q.tobytes() in s.at: return s.first + s.at[q.tobytes()], s.bank | f
    def add(s, t, new=False):
        """Tile number and the attribute bits that go with it."""
        t = np.ascontiguousarray(t, np.uint8)
        hit = None if new else next((h for h in (b.find(t) for b in (*s.base, s)) if h), None)
        if hit: return hit
        s.at.setdefault(t.tobytes(), len(s.list)); s.list.append(t)
        return s.first + len(s.list) - 1, s.bank
    def bytes(s):
        assert len(s.list) <= s.limit, f'{len(s.list)} tiles of {s.limit}'
        return b''.join(planes(t) for t in s.list).ljust(s.limit * 16, b'\0')


def flip01(t):
    """The bar's colours 0 and 1 are swapped in the console: only colours 1 to 3 can cover sprites."""
    return np.array([1, 0, 2, 3], np.uint8)[t]


def cells(a): return [a[y:y + 8, x:x + 8] for y in range(0, a.shape[0], 8) for x in range(0, a.shape[1], 8)]


def wall(tiles, back, pal):
    """Two pages: tile numbers, then attributes."""
    got = [(tiles.add(flip01(t) if p == BAR else t), p) for t, p in zip(cells(back), np.asarray(pal).ravel())]
    return bytes(n for (n, _), _ in got) + bytes(a | int(p) for (_, a), p in got)


def solid(tiles, place, common):
    """Pictures for the game's own solid tiles: the shaft's sides, crates, the gate, rock."""
    got = {}
    for i in range(8):
        for at, t in ((0, place['deep'][i]), (8, place['side'][i])):
            n, a = tiles.add(t)
            got[at + i] = n, a | ROCK
            n, a = tiles.add(t[:, ::-1])
            got[at + 16 + i] = n, a | ROCK
    for i in range(4): got[32 + i] = common['crate'][i]; got[36 + i] = common['gate'][i]
    for i in range(32):
        n, a = tiles.add(place['rock'][i]); got[40 + i] = n, a | ROCK
    return bytes(got.get(i, (0, 0))[0] for i in range(256)) + bytes(got.get(i, (0, 0))[1] for i in range(256))


# ---- sprites ----

class Sprites:
    """8x16 pictures of what is always in memory, in the free slots of both banks."""
    SLOTS = [(n, 0) for n in range(0, 128, 2)] + [(n, 8) for n in range(0, 128, 2)] + [(n, 0) for n in range(160, 256, 2)]
    def __init__(s): s.at, s.list, s.frames, s.known = {}, [], [], {}
    def tile(s, px):
        for f, q in ((0, px), (XF, px[:, ::-1]), (YF, px[::-1]), (XF | YF, px[::-1, ::-1])):
            if q.tobytes() in s.at: n = s.at[q.tobytes()]; break
        else:
            f = 0; n = s.at[px.tobytes()] = len(s.list); s.list.append(px.copy())
        t, bank = s.SLOTS[n]
        return t, bank | f
    def frame(s, f, flip=False, new=False):
        """The number of a drawing. `new` always gives it the next number, for tables that count on it."""
        out = b''
        for x, y, px, pal in f.sprites():
            t, a = s.tile(px)
            if flip: x = -8 - x; a ^= XF
            out += bytes([y + 16 & 255, x + 8 & 255, t, a | pal])
        out = bytes([len(out) // 4]) + out
        if new or out not in s.known: s.known[out] = len(s.frames); s.frames.append(out)
        return s.known[out]
    def sheets(s):
        both = {}
        for (t, bank), px in zip(s.SLOTS, s.list): both[bank, t] = planes(px)
        page = lambda bank, a, b: b''.join(both.get((bank, t), bytes(32)) for t in range(a, b, 2))
        return page(0, 0, 128), page(8, 0, 128), page(0, 160, 256)


def candle():
    A = hero.animations(); known = {}; art_, lists, blocks, anims = [], [], [], {}
    for name in HERO:
        loop, fr = A[name]; out = b''; at = []
        for f, t in fr:
            sp = f.sprites(); at.append(len(out))
            assert len(sp) <= 8, name
            px = b''.join(planes(q[2]) for q in sp)
            row = bytes([len(sp)]) + b''.join(bytes([y + 16 & 255, x + 8 & 255, i * 2, pal]) for i, (x, y, _, pal) in enumerate(sp))
            if (px, row) not in known:
                known[px, row] = len(lists); art_.append(px.ljust(256, b'\0')); lists.append(row); blocks.append(len(sp) * 2)
            out += bytes([known[px, row], t])
        out += b'\xff' if loop is None else bytes([0xFE, len(out) + 1 - at[loop]])
        anims[name] = out
    assert len(lists) <= 64
    return b''.join(art_), lists, bytes(blocks), anims


# ---- light ----

def colours(pals): return b''.join((int(r) | int(g) << 5 | int(b) << 10).to_bytes(2, 'little') for p in pals for r, g, b in p)
def blend(a, b, k): return [[[u + (v - u) * k for u, v in zip(c, d)] for c, d in zip(p, q)] for p, q in zip(a, b)]


def lights(looks):
    """Pages of four steps each: up from the dark, down to death's half-light, from each depth to the next, and from half-light to black."""
    r = lambda s: [[[round(v) for v in c] for c in p] for p in s]
    black = [[(0, 0, 0)] * 4] * 8
    up = b''.join(colours(r(blend(black, l, k))) for l in looks for k in (.25, .6, .85, 1))
    low, out = [], []
    for l in looks:
        d = [[[c[0] * .3, c[1] * .3, c[2] * .42] for c in p] for p in l]; d[BAR] = l[BAR]
        low += [colours(r(blend(l, d, k))) for k in (.3, .6, .85, 1)]
        night = [d[p] if p == BAR else black[p] for p in range(8)]
        out += [colours(r(blend(d, night, k))) for k in (.25, .5, .75, 1)]
    turn = bytes(512)
    for a, b in zip(looks, looks[1:]):
        turn += b''.join(colours(r(blend(a, b, k / 8))) for k in range(1, 9))
    return up + b''.join(low) + turn + b''.join(out)


# ---- all of it ----

def build():
    C = {}                       # constants
    T = {}                       # tables in the code's bank
    common = Tiles(128, VBANK, 128)
    font = pages.FONT
    glyph = {}
    for c in '0123456789' + ''.join(k for k in font if k not in '0123456789O'): glyph[c] = common.add(flip01(font[c]), True)[0]
    glyph['O'] = glyph['0']
    bar = {n: common.add(flip01(np.where(np.arange(8)[:, None] == 0, 0, t)))[0] for n, t in gifts.bar().items() if n != 'rule'}
    glyph[' '] = bar['blank']
    C.update(DIGIT_TILES=glyph['0'], BAR_DIGITS=glyph['0'], BAR_BLANK=bar['blank'], BAR_HEART=bar['heart'], BAR_NO_HEART=bar['heart_empty'], BAR_LOST_HEART=bar['heart_lost'], BAR_SHOTS=bar['shots0'])
    assert [bar['shots1'], bar['shots2']] == [bar['shots0'] + 1, bar['shots0'] + 2]
    bricks_ = {n: [(lambda q: (q[0], q[1] | CRATE))(common.add(t)) for t in cells(a)] for n, a in (('crate', commons.crate()), ('gate', commons.gate()))}

    # The card over the lower half of the screen when he dies.
    face = pages.card()
    def tiles_of(a):
        got = [common.add(flip01(t)) for t in cells(a)]
        return bytes(n for n, _ in got), bytes(a_ | BAR | FRONT for _, a_ in got)
    nums, atts = tiles_of(face)
    heads = {}
    for n, words in pages.HEADS.items():
        a = face[16:32].copy(); a[:, 40:120] = pages.big_text(words)
        heads[n] = tiles_of(a)
        assert set(heads[n][1]) == {VBANK | BAR | FRONT}, 'headline letters must not need flips'
    T['card_top'], T['card_over'], T['card_new'] = nums[:20], heads['over'][0], heads['new'][0]
    C.update(CARD_HEAD=0x9C40, CARD_HEAD_BYTES=40, CARD_SCORE=0x9C00 + 5 * 32 + 12, CARD_BEST=0x9C00 + 7 * 32 + 12)
    row = lambda b, y, fill: b[y * 20:y * 20 + 20] + bytes([fill]) * 12
    card = b''.join(row(nums, y, bar['blank']) for y in range(1, 10)).ljust(512, b'\0') + b''.join(row(atts, y, atts[0]) for y in range(1, 10)).ljust(512, b'\0')

    # Places, two banks of three, each with its camp. Then the title.
    looks, data, sets, plain = [], [], [], []
    for i, m in enumerate(PLACES):
        q = m.place()
        if count(q) > 124: q = roots.fit(q, 124)
        s = Tiles(0, VBANK * (i & 1), 128, common)
        body = solid(s, q, bricks_)
        room = pages.camp(q['back'][0])
        for t, p in zip(cells(room['back']), room['pal'].ravel()):
            if p == GLOW: common.add(t)
        walls = b''.join(wall(s, b, g) for b, g in zip(q['back'] + [room['back']], q['backpal'] + [room['pal']]))
        data.append(s.bytes() + body + walls); sets.append(s); plain.append(q['back'][0])
        print(f'{q["name"]}: {len(s.list)} tiles of 128')
    own = Tiles(0, VBANK, 128, common, sets[0])
    face = pages.title(plain[0])
    name = wall(own, face['back'], face['pal'])
    print(f'title: {len(own.list)} tiles of 128')
    C.update(BEST_ROW=pages.BEST[1], BEST_AT=0xC800 + pages.BEST[1] // 8 * 32 + pages.BEST[0] // 8 + 2)
    places = [b''.join(data[:3]) + own.bytes() + name, b''.join(data[3:6]), data[6]]
    print(f'common: {len(common.list)} tiles of 128')
    for i, deep in LOOKS:
        pal = [list(c or commons.WOOD) for c in (PLACES[i].deep_place() if deep else PLACES[i].place())['pal']]
        pal[BAR] = [BAR_PAL[1], BAR_PAL[0], *BAR_PAL[2:]]
        looks.append(pal)

    # Sprites.
    S = Sprites()
    E = fx.effects()
    E['ouch'] = [(Frame(*((DANGER, *layer[1:]) for layer in f.layers)), t) for f, t in E['pop']]
    num = lambda n: [(S.frame(f), t) for f, t in E[n]]
    shots = []
    for n, flip in (('bullet', 0), ('bullet_left', 0), ('bullet_right', 0), ('blast', 1), ('blast', 0), ('ember', 0)):
        fr = E[n] * 2; shots += [(f, flip) for f, _ in fr[:2]]
    run = lambda frames: [S.frame(f, flip, True) for f, flip in frames][0]
    C['SHOT_FRAMES'] = run(shots)
    C['DIGIT_FRAMES'] = run([(f, 0) for f in fx.digits()])
    G = gifts.gifts() | more.gifts()
    C['GIFT_FRAMES'] = run([(f, 0) for n in ('heal', 'clip', 'triple', 'pierce', 'reload', 'blast', 'shield', 'crates') for f, _ in (G[n] * 2)[:2]])
    # Name, dx, dy, falls, drawings.
    defs = dict(DRY=(0, 0, 0, 'dry'), FLASH=(0, 0, 0, 'flash'), SHELL_LEFT=(-1, -2, 1, 'shell'), SHELL_RIGHT=(1, -2, 1, 'shell'), DUST=(0, 0, 0, 'dust'),
                PUFF=(0, 0, 0, 'puff'), OUCH=(0, 0, 0, 'ouch'), HEART=(0, -1, 0, 'heart'), POP=(0, 0, 0, 'pop'), RING=(0, 0, 0, 'ring'), CHIP=(0, 0, 0, 'chip'),
                SPLINTERS=(0, 0, 1, 'splinters'), GLINT=(0, 0, 0, 'glint'), SMOKE=(0, -1, 0, 'smoke'))
    fxs = []
    for i, (n, (dx, dy, falls, what)) in enumerate(defs.items()):
        C['FX_' + n] = i
        fr = num(what) * (2 if what == 'shell' else 1)
        fxs.append(bytes([dx & 255, dy & 255, falls]) + b''.join(bytes(q) for q in fr) + b'\xff')
    K = creatures.creatures() | dict(anvil=more.anvil(), gold=more.gold())
    living, dying, calm = bytearray(144), bytearray(32), {2: 48, 6: 128}
    for kind, n in ((1, 'crawler'), (2, 'moth'), (3, 'urchin'), (5, 'shell'), (6, 'eye'), (7, 'anvil'), (8, 'gold')):
        c = {k: [S.frame(f) for f, _ in v[1]] for k, v in K[n].items()}
        go = c.get('walk') or c.get('fly') or c['float']
        slow = n != 'moth'
        for i in range(16):
            pose = go[(i >> slow) % len(go)]
            living[(kind - 1) * 16 + i] = pose
            if kind in calm:
                # These two spit every 64 pictures when he is above them, and glow for 24 before. Otherwise they use their calm row.
                living[calm[kind] + i] = pose
                if i < 3 and 'spit' in c: living[(kind - 1) * 16 + i] = c['spit'][min(1, i)]
                if i >= 10: living[(kind - 1) * 16 + i] = c['warn'][(i - 10) // 2]
        dying[(kind - 1) * 4:kind * 4] = bytes(c['death'][min(i, 2)] for i in range(4))
    assert len(S.list) <= len(S.SLOTS) and len(S.frames) < 256
    print(f'sprites: {len(S.list)} of {len(S.SLOTS)}, {len(S.frames)} drawings')
    T.update(living=bytes(living), dying=bytes(dying))
    words = lambda w: bytes([bar['blank'], bar['button_b'], bar['blank']]) + bytes(glyph[c] for c in w.ljust(17))
    T['gift_words'] = b''.join(words(w) for w in ('HEAL 2 HEARTS', '2 MORE SHOTS', 'TRIPLE SHOT', 'PIERCING SHOT', 'KILLS RELOAD', 'STOMP BLAST', 'ONE FREE HIT', 'CRATES RELOAD'))
    dim = [[q and tuple(v * .35 for v in q) if n in (DANGER, SOFT, STEEL, FLASH) else q for q in p] for n, p in enumerate(commons.SPRITES)]
    T['object_light'], T['object_dark'] = (colours([[tuple(round(v) for v in q or (0, 0, 0)) for q in p] for p in s]) for s in (commons.SPRITES, dim))
    T['suits'] = colours([[q or (0, 0, 0) for q in p] for suit in more.SUITS for p in (suit, commons.SPRITES[WAX])])
    art_, lists, blocks, anims = candle()
    T['hero_blocks'] = blocks
    print(f'candle: {len(lists)} drawings')
    pointers = dict(fx_table=fxs, frame_table=S.frames, hero_table=[anims[n] for n in HERO], hero_lists=lists)
    a, b, c = S.sheets()
    sheets = a + b + c.ljust(2048, b'\0') + common.bytes() + card
    return C, T, pointers, dict(PLACES0=(4, places[0]), PLACES1=(5, places[1]), PLACES2=(6, places[2]), HERO=(7, art_), SHEETS=(8, sheets), LIGHT=(9, lights(looks))), colours([[q or (0, 0, 0) for q in p] for p in commons.SPRITES])


def block(name, data):
    """Bytes as text: 48 a line, two letters each from `a` (0) to `p` (15)."""
    rows = [''.join(chr(97 + (v >> 4)) + chr(97 + (v & 15)) for v in data[i:i + 48]) for i in range(0, len(data), 48)]
    return f'const {name}: [str; {len(rows)}] = [\n' + ''.join(f'    "{r}",\n' for r in rows) + ']\n'


def write():
    C, T, pointers, data, sprites = build()
    out = ['''/// Every picture in Wickfall, as bytes. Made by `work/wickfall/draw/export.py`: change the drawings there, not here.
namespace pepper.wick_data
''']
    small = {'FX_', 'SHO', 'DIG', 'GIF', 'BAR', 'CAR', 'BES'}
    for n, v in C.items(): out.append(f'pub const {n}: {"u64" if v > 255 else "u8"} = {v}')
    out.append('')
    for n, d in T.items(): out.append(block(n.upper(), d))
    for n, d in pointers.items():
        at = np.cumsum([0] + [len(q) for q in d])[:-1]
        out.append(f'const {n.upper()}_AT: [u64; {len(d)}] = [{", ".join(map(str, at))}]')
        out.append(block(n.upper(), b''.join(d)))
    out.append(block('SPRITE_COLOURS', sprites))
    for n, (_, d) in data.items():
        assert len(d) <= 0x4000, (n, len(d))
        out.append(block(n, d.rstrip(b'\0')))
    out.append('''/// Turns text back into bytes.
priv fn bytes(text: [str]) -> Vec<u8> {
    let out: Vec<u8> = []
    for line in text {
        for i in 0..line.len() / 2 { out.push((line.byte(i * 2) - 'a') << 4 | (line.byte(i * 2 + 1) - 'a')) }
    }
    out
}

pub fn sprite_colours() -> Vec<u8> { bytes(SPRITE_COLOURS) }

/// Lists of different lengths behind a table of their addresses.
priv fn listed(mut p: pepper.sm83.Asm, name: str, starts: [u64], text: [str]) {
    let first = 0x4000 + p.rom.len() % 0x4000 + starts.len() * 2
    p.label(name)
    for at in starts { p.op([((first + at) & 0xFF).to_u8(), ((first + at) >> 8).to_u8()]) }
    p.op(bytes(text))
}

/// Small tables that go with the code that reads them.
pub fn tables(mut p: pepper.sm83.Asm) {''')
    for n in pointers: out.append(f'    listed(mut p, "{n}", {n.upper()}_AT, {n.upper()})')
    for n in T: out.append(f'    p.data("{n}", bytes({n.upper()}))')
    out.append('''}

pub fn banks(mut p: pepper.sm83.Asm) {''')
    for n, (bank, _) in data.items(): out.append(f'    p.bank({bank})\n    p.op(bytes({n}))')
    out.append('}\n')
    (ROOT / 'wick_data.blood').write_text('\n'.join(out))


if __name__ == '__main__': write()
