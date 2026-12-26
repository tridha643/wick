"""Rebuilds every page, the bar and every sprite from the compiled bytes, putting icons and words where `places` says, and compares them with the drawings."""
from tempfile import gettempdir
from ui_pack import *
rom = open('../build/ui.rom', 'rb').read(); T = {l.split()[0]: tuple(map(int, l.split()[1:])) for l in open('../build/ui.txt')}
def rd(at, n, bank): return rom[bank * 0x4000 + at - 0x4000:][:n]
def blk(name, i, size, n=1): a, b = T['ui_' + name]; return rd(a + i * size, size * n, b)
def px(b): r = np.unpackbits(np.frombuffer(b, np.uint8).reshape(-1, 8, 2), axis=2).reshape(-1, 8, 2, 8); return r[:, :, 0] | r[:, :, 1] << 1
def pic(b, w): t = px(b); return np.vstack([np.hstack(t[i:i + w]) for i in range(0, len(t), w)])
def sprites(b, w): t = px(b); return np.hstack([np.vstack(t[i * 2:i * 2 + 2]) for i in range(w)])
base = px(rd(*[T['ui_base'][0], len(BASE) * 16, T['ui_base'][1]])); place_ = {(a, b): r for a, b, *r in PLACES}; done = 0
def same(a, b, what): global done; assert a.shape == b.shape and (a == b).all(), what; done += 1
def load(i, h=18):
    r = blk('pages', i, 8); own = px(rd(r[1] | r[2] << 8, r[3] * 16, r[0])) if r[3] else []; m = rd(r[4] | r[5] << 8, h * 40, r[0]); s = Page(h)
    for y in range(h):
        for x in range(20):
            t, f = m[(y * 20 + x) * 2:][:2]; v = own[t] if f & 8 else base[t]; v = v[:, ::-1] if f & 32 else v; s.tiles(x, y, v[::-1] if f & 64 else v, f & 7)
    return s
def at(p, what, i=0): x, y, dx, dy, ac, n = place_[p, what]; assert i < n, (p, what, i); return x + i % ac * dx, y + i // ac * dy
ix = NAMES.index; slot_ = lambda n: (pic(blk('slots', ix(n), 64), 2), blk('slot_palettes', ix(n), 1)[0]); bigs = lambda i: pic(blk('big', i, 256), 4)
def word(i): r = blk('words_of', i, 32); return r[:r[31]], r[13:31].rstrip(b'\0')
def small_(s, x, y, ids, pal=STEEL): [s.tiles(x + i, y, base[v], pal) for i, v in enumerate(ids)]
def tall_(s, x, y, ids, pal=GOLD): [s.tiles(x + i, y, pic(blk('tall', v - 1, 32), 1) if v else np.ones((16, 8), np.uint8), pal) for i, v in enumerate(ids)]
ids = lambda t: [ID[c] if c != ' ' else 0 for c in t]
def said(s, p, i, over=None):
    n, l = word(i) if over is None else (ids(over[0]), ids(over[1])); y = at(p, 'title')[1]; tall_(s, (20 - len(n)) // 2, y, n); small_(s, (20 - len(l)) // 2, at(p, 'line')[1], l)
def big_(s, p, i, k, pal):
    x, y = at(p, 'plinths', i); s.p[y:y + 6, x:x + 6] = pal; 
    if k is not None: s.tiles(*at(p, 'big', i), bigs(k), pal)
def put(s, p, i, n, pal=None): a, q = slot_(n); x, y = at(p, 'slots', i); s.tiles(x, y, a, q if pal is None else pal); return x, y
def ring(s, x, y, p): 
    for i in range(-1, 3):
        for j in range(-1, 3): s.p[y + j, x + i] = p
def built(k, s):
    if k == 'map':
        s.pals = PALS[:7] + [BAR]
        path = [(0, 1, 6, 2), (1, 1, 0, 2), (1, 0, 3, 2), (2, 1, 0, 2), (3, 1, 2, 2), (4, 0, 0, 2), (4, 2, 0, 0), (5, 1, 1, 2), (6, 1, 7, 2), (7, 1, 0, 1), (8, 1, 1, 0), (8, 2, 4, 0), (9, 1, 5, 0), (10, 1, 8, 0), (11, 1, 9, 0)]
        for c, r, n, st in path: x, y = at('map', 'nodes', c); s.tiles(x, y + r * 2, pic(blk('nodes', n, 64), 2), [GREY, blk('node_palettes', n, 1)[0], GOLD][st])
        for c in range(11): x, y = at('map', 'gaps', c); s.tiles(x, y, pic(blk('gaps', {3: 1, 4: 2}.get(c, 0), 96), 1), GOLD if c <= 7 else GREY)
        tall_(s, 6, 0, ids('ROOTWELL')); small_(s, *at('map', 'points'), ids('12450'), 7); small_(s, 9, 15, ids('QUICKSILVER'), 7); g = lambda i, n: s.tiles(*i, base[ID[n]], 7)
        for i, w in enumerate((2, 11)): s.tiles(*at('map', 'weapons', i), pic(blk('arms', w * 2, 64), 2), 7)
        for i, n in enumerate(('health', 'health', 'health', 'health_smoulder', 'health_empty')): g(at('map', 'health', i), n)
        g((4, 17), 'flame'); [g(at('map', 'glow', i), n) for i, n in enumerate(('glow_on_on',) * 3 + ('glow_off_off', 'glow_off_none'))]
        s.tiles(*at('map', 'flare'), pic(blk('flare_bar', 3 * 9 + 5, 32), 1), 7); s.tiles(19, 16, pic(blk('digits', 6, 32), 1), 7); g((18, 17), 'times'); g((15, 16), 'wax'); small_(s, 16, 16, ids('148'), 7); s.p[16:18] = 7
    if k == 'weapons':
        found = {0, 1, 2, 4, 6, 8, 9, 11, 13}
        for i in range(16): n = i // 4 * 2 + i % 4 % 2 + (8 if i % 4 > 1 else 0); put(s, k, i, 'arm_%d' % n if n in found else 'unknown', None if n in found else GREY)
        big_(s, k, 0, 2, STEEL); n = word(2)[0]; c = n.index(0); small_(s, *at(k, 'title', 0), n[:c], GOLD); small_(s, *at(k, 'title', 1), n[c + 1:], GOLD); small_(s, *at(k, 'level'), ids('LV III'))
        for i, t in enumerate((0, 5)): s.tiles(*at(k, 'tempers', i), pic(blk('tempers', t, 64), 2), ICONS['temper_%d' % t][1])
        small_(s, *at(k, 'line'), word(2)[1])
    if k == 'oils': [big_(s, k, i, q and 16 + o if q else 33, p) for i, (o, q, p) in enumerate([(0, 1, BLUE), (7, 1, GOLD), (0, 0, GREY)])]; said(s, k, 23)
    if k == 'controls':
        x, y = at(k, 'plinths', 0); s.p[y:y + 5, x:x + 18] = FIRE; small_(s, *at(k, 'line'), ids('DOWN + A: ROLL'))
    if k == 'three': [big_(s, k, i, 16 + o, ICONS['oil_%d' % o][1]) for i, o in enumerate((3, 5, 8))]; tall_(s, 3, 0, ids('CHOOSE AN OIL')); said(s, k, 24)
    if k == 'two': [big_(s, k, i, o, ICONS['arm_%d' % o][1]) for i, o in enumerate((2, 11))]; tall_(s, 5, 0, ids('THE FORGE')); said(s, k, 0, ('MATCH SPEAR', 'LEVEL III'))
    if k == 'shop':
        for i, (n, c, ok) in enumerate([('arm_4', 25, 1), ('arm_13', 40, 1), ('arm_6', 55, 0), ('health', 15, 1), ('oil_7', 50, 1)]):
            x, y = put(s, k, i, n, None if ok else GREY); ring(s, x, y, ICONS[n][1] if ok else GREY); small_(s, *at(k, 'prices', i), ids(str(c)), GOLD if ok else GREY)
        said(s, k, 13); small_(s, *at(k, 'purse'), ids('  52'), GOLD)
    if k == 'cabinet':
        for i, h in enumerate([2, 1, 1, 0, 0, 0, 0, 0]): put(s, k, i, 'up_%d' % i); m = (1, 3, 4).index(MAX[i]); s.tiles(*at(k, 'steps', i), pic(blk('steps', m * 5 + h, 32), 2), GOLD)
        said(s, k, 38); small_(s, *at(k, 'prices'), ids('180'), FIRE); small_(s, *at(k, 'purse'), ids(' 212'), GOLD); [s.tiles(*at(k, 'shards', i), pic(blk('shards', i < 3, 16), 1), GOLD) for i in range(4)]
    if k == 'prizes':
        x, y = at(k, 'doors', 0); s.p[y:y + 8, x:x + 6] = GOLD; said(s, k, 0, ('IN TIME', 'ROOTWELL IN 3:40'))
    if k == 'combos':
        for r in range(5):
            b = blk('book', r, 32); ok = r in {0, 1, 2, 5, 10, 12}; small_(s, *at(k, 'title', r), b[:b[13]] if ok else [ID['?']] * b[13], GREY if not ok else FIRE if r == 1 else STEEL); small_(s, *at(k, 'prices', r), ids('+%d' % b[14]), GOLD if ok else GREY); x, y = at(k, 'moves', r)
            for i in range(b[15]): m = b[16 + i]; s.tiles(x + i * 2, y, pic(blk('moves', m, 64), 2) if ok or i == 0 else slot_('unknown')[0], blk('move_palettes', m, 1)[0] if ok else GREY)
        s.tiles(*at(k, 'new', 1), pic(blk('new', 0, 160), 5), FIRE)
    return s
for i, (k, _, e) in enumerate(PAGES):
    s = built(k, load(i)); w = E_[e]; a, b = np.array(s.image(sprites=False)), np.array(w.image(sprites=False)); bad = (a != b).any(2)
    if bad.any(): Image.fromarray(np.hstack([a, b])).resize((960, 432), 0).save(f'{gettempdir()}/bad.png'); ys, xs = np.nonzero(bad); raise SystemExit(f'{k}: {bad.sum()} pixels differ, first at tile {xs[0] // 8},{ys[0] // 8}')
    done += 1
c = load(len(PAGES), 9); w = card(2, 0, 3, 1, (3, 5, 4), (5, 3, 7)); n, l = word(2); c.tiles(*at('card', 'big'), pic(blk('card_art', 2, 256), 4), 7); tall_(c, *at('card', 'title'), n, 7); small_(c, *at('card', 'kind'), ids('BLADE'), 7); small_(c, *at('card', 'level'), ids('III'), 7)
for i in range(2): c.tiles(*at('card', 'tempers', i), base[ID['pip' if i else 'pip_full']], 7)
for r in range(3):
    for i in range(8): a, b = (3, 5, 4)[r], (5, 3, 7)[r]; x, y = at('card', 'bars', r); c.tiles(x + i, y, base[ID['bar_same' if i < min(a, b) else 'bar_more' if i < b else 'bar_less' if i < a else 'bar_none']], 7)
small_(c, (20 - len(l)) // 2, at('card', 'line')[1], l, 7); same(c.a, w.a, 'card'); assert (c.p == 7).all()
for i in range(16): same(pic(blk('arms', i * 2, 64), 2), hud_arm(i), 'arm'); same(pic(blk('arms', i * 2 + 1, 64), 2), hud_arm(i, True), 'lit'); same(pic(blk('card_art', i, 256), 4), card_art(i), 'card art')
for i, n in enumerate(BIG): same(bigs(i), big_icon(n)[0], n)
for i, n in enumerate(NAMES): same(slot_(n)[0], plinth_icon(n)[0], n); assert slot_(n)[1] == ICONS[n][1]
for i in range(9): same(pic(blk('digits', i, 32), 1), digit(i + 1), 'digit')
for n in range(5):
    for l in range(9): same(pic(blk('flare_bar', n * 9 + l, 32), 1), flare_bar(n, l), 'flare bar')
    for f in range(3): same(sprites(blk('flares', n * 3 + f, 64), 2), flare(n, f), 'flare')
for b, v in enumerate((10, 50, 100, 1000)):
    for m in range(18): k = blk('point_of', b * 18 + m, 1)[0]; w = blk('point_wide', k, 1)[0]; same(sprites(blk('points', k, 96)[:w * 32], w), points(v * (m + 1)), 'points')
for i, n in enumerate(WORDS): same(sprites(blk('words', i, 96), 3), word_art(n), n)
for i, (n, a) in enumerate(NAMES_): w = blk('name_wide', i, 1)[0]; same(sprites(blk('names', i, 256)[:w * 32], w), a, n)
for i, (o, a) in enumerate(zip((0, 1, 2), MARKS_)): same(sprites(blk('name_marks', o, 32, a.shape[1] // 8), a.shape[1] // 8), a, 'mark')
for n in range(8): same(sprites(blk('times', n, 64), 2), times(n + 2), 'times')
for i, a in enumerate(TINIES): same(sprites(blk('tiny', i, 32), 1), a, 'tiny')
for f in range(4): same(sprites(blk('full', f, 64), 2), full(f), 'full')
for f in range(5): same(sprites(blk('empty', f, 64), 2), empty(f), 'empty')
for h in (1, .7, .5, .31, .004, 0): n = 0 if h == 0 else max(1, round(h * 160)); same(np.hstack([base[ID[('tick_%d' if i in (6, 13) else 'line_%d') % max(0, min(8, n - i * 8))]] for i in range(20)])[:3], boss_line(h, (6, 13)), 'line')
for f in range(3): same(sprites(blk('glint', f, 64), 2), glint(f), 'glint')
for i, t in enumerate(PAIRS): same(sprites(blk('pairs', i, 32), 1), pair(t, 1), t); same(sprites(blk('pairs', i + 130, 32), 1), pair(t, 0), t)
for f in range(4): same(sprites(blk('coin', f, 32), 1), coin(f), 'coin')
for f in range(3): same(sprites(blk('pouch', f, 64), 2), pouch(f), 'pouch')
for f in range(2): same(sprites(blk('health_pop', f, 64), 2), health_pop(1 - f), 'health')
for n in range(8):
    for k in range(3): b = blk('stamps', n * 3 + k, 128); same(np.vstack([sprites(b[:64], 2), sprites(b[64:], 2)]), stamp2(n + 2, k), 'stamp')
for i, a in enumerate(STAMPS): r = blk('stamp_rows', i, 4); same(pic(rd(T['ui_stamp_names'][0] + (r[0] | r[1] << 8), r[2] * r[3] * 16, T['ui_stamp_names'][1]), r[2]), a, 'stamp name')
for i in range(12): same(pic(blk('move_glow', i, 64), 2), CB.move_glow(i), 'glow')
for i, (n, (a, x, y)) in enumerate(CB.DUMMY.items()):
    b = blk('dummy', i, 32); o = np.zeros((120, 120), np.uint8); w = o.copy(); w[60 + y:60 + y + a.shape[0], 60 + x:60 + x + a.shape[1]] = a; f = b[1] | b[2] << 8
    for j in range(b[0]): sy, sx = [(v ^ 128) - 128 + 60 for v in b[3 + j * 2:5 + j * 2]]; q = sprites(blk('dummy_tiles', f + j, 32), 1); m = q > 0; o[sy:sy + 16, sx:sx + 8][m] = q[m]
    same(o, w, n)
sm = blk('sign_map', 0, 64)
for sh in (0, 1):
    fr = px(blk('sign_frames', sh, FRAME * 16)); o = np.zeros((32, 32), np.uint8)
    for i, n in enumerate(SG.SIGNS):
        q = px(blk('signs', sh * len(SG.SIGNS) + i, 64))
        for c_ in range(16): t, f = sm[sh * 32 + c_ * 2:][:2]; v = fr[t] if t < FRAME else q[t - FRAME]; v = v[:, ::-1] if f & 32 else v; v = v[::-1] if f & 64 else v; o[c_ // 4 * 8:c_ // 4 * 8 + 8, c_ % 4 * 8:c_ % 4 * 8 + 8] = v
        same(o, SG.sign(n, bool(sh)), n)
for i, (n, l) in enumerate(SAY): a, b = word(i); assert a == bytes(ids(n)) and b == bytes(ids(l)), n
def turned(t, f): t = t[:, ::-1] if f & 32 else t; return t[::-1] if f & 64 else t
for i, (n, (a, p)) in enumerate(EM.E.items()):
    b = blk('emblems', i, 8); t = px(rd(b[1] | b[2] << 8, b[3] * 16, b[0])); m = rd(b[4] | b[5] << 8, b[6] * b[7] * 2, b[0])
    same(np.vstack([np.hstack([turned(t[m[(y * b[6] + x) * 2]], m[(y * b[6] + x) * 2 + 1]) for x in range(b[6])]) for y in range(b[7])]), a, n); assert blk('emblem_palettes', i, 8) == b''.join(map(rgb16, p))
for i, n in enumerate(PX.PICTURES):
    b = blk('pictures', i, 16); w = lambda k: b[k] | b[k + 1] << 8; own = px(rd(w(1), (b[3] or 256) * 16, b[0])); m = rd(w(4), 720, b[0]); c = rd(w(6), 96, b[0]); q = Page(); un = lambda k: tuple((c[k] | c[k + 1] << 8) >> 5 * z & 31 for z in range(3)); q.pals = [[un(p * 8 + z * 2) for z in range(4)] for p in range(8)]
    for y in range(18):
        for x in range(20): t, f = m[(y * 20 + x) * 2:][:2]; q.tiles(x, y, turned((own if f & 8 else base)[t], f), f & 7)
    p, pg = PX.made(n); assert (np.array(q.image()) == np.array(pg.image())).all(), n; done += 1; cast = PX.PICTURES[n][1]
    if cast:
        from gb import Screen
        k = b[13]; mv = rd(w(11), 2 + rd(w(11), 1, b[0])[0] * k * 4, b[0]); assert (mv[0], mv[1]) == PX.PICTURES[n][2:4]; sp = px(rd(w(8), b[10] * 32, b[0])); pal4 = [[un(64 + p * 8 + z * 2) for z in range(1, 4)] for p in range(4)]; g = np.zeros((144, 160, 3), np.uint8); no = np.zeros((144, 160), bool)
        for f in range(mv[0]):
            l = [mv[2 + (f * k + j) * 4:][:4] for j in range(k)]; got = Screen(160, 144).show(g, no, [(x - 8, y - 16, np.vstack(sp[t:t + 2]), a & 7, bool(a & 32)) for y, x, t, a in l if y], pal4); assert (got == Screen(160, 144).show(g, no, *cast(f))).all(), (n, f); done += 1
for k, v in MN.MENU_ART.items():
    at_, bank_ = T['ui_' + k]
    for a in v: same(pic(rd(at_, a.size // 4, bank_), a.shape[1] // 8), a, k); at_ += a.size // 4
for k, v in MN.MENU_SPRITES.items():
    for i, a in enumerate(v): same(sprites(blk(k, i, 32), 1), a, k)
m = blk('cupboard_map', 0, 162); q = px(blk('cupboard', 0, 16 * len(MN.CUPBOARD))); same(np.vstack([np.hstack([q[m[y * 18 + x]] for x in range(18)]) for y in range(9)]), MN.cupboard(), 'cupboard')
print(done, 'pictures and pages match; banks', T['banks'][0], 'base tiles', len(BASE), 'frame', FRAME)
