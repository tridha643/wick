"""Combos: name stamps, chain words, move icons, the combo book, NEW, and the straw dummy."""
from tempfile import gettempdir
from block import word, fit, stack
from ui_hud import *
from big import Big
COMMON = ['TRIPLE', 'BEHIND YOU', 'UPPERCUT', 'JUGGLE', 'HANGTIME', 'PINBALL', 'DRIVE-BY', 'SKEET', 'NO LOOK', 'RAIN', 'ONE TWO BANG', 'DOUBLE TAP', 'DANCE', 'BOWLING', 'CURTAIN CALL']
CHAIN = ['WARM', 'LIT', 'BURNING', 'BLAZING', 'WICKED']
def centred(a, h):
    w = -(-a.shape[1] // 8) * 8; o = np.ones((h, w), np.uint8); y, x = (h - a.shape[0]) // 2, (w - a.shape[1]) // 2; o[y:y + a.shape[0], x:x + a.shape[1]] = a; return o
def stamp_of(t): return centred(word(t, 14), 16)
SIGN = [(['PIN'], [30], 72), (['TWIN', 'NEEDLES'], [14, 14], 96), (['MATCH', 'SPEAR'], [14, 14], 88), (['SCISSORS'], [30], 120), (['FISHHOOK'], [30], 120), (['THORN', 'WHIP'], [14, 14], 88), (['BELL', 'HAMMER'], [14, 14], 88), (["SNUFFER'S", 'CAP'], [14, 14], 120)]
def signature(n): l, h, w = SIGN[n]; return centred(stack(l, h, w, main=3, accent=2, g=2 if len(l) > 1 else 3), 32)
# ---- moves, 16x16: blades steel, shots fire, feet blue, bodies gold ----
MOVES_ = ['slash', 'up', 'down', 'shoot', 'shoot_down', 'roll', 'bounce', 'throw', 'turn', 'jump', 'run', 'finish']
MOVE_PAL = [STEEL, STEEL, STEEL, FIRE, FIRE, BLUE, BLUE, GOLD, BLUE, BLUE, BLUE, GOLD]
def cres():
    y, x = np.mgrid[0:16, 0:16] + .5; o = (x - 5) ** 2 + (y - 8) ** 2 < 8.6 ** 2; i = (x - .4) ** 2 + (y - 8) ** 2 < 9.4 ** 2; a = np.zeros((16, 16), np.uint8); a[o & ~i] = 2; i2 = (x - 3) ** 2 + (y - 8) ** 2 < 8.6 ** 2; a[o & ~i & ~i2] = 3; return a
def move(n):
    k = MOVES_[n]; c = cres()
    if k == 'slash': return ink(np.roll(c, -3, 1))
    if k in ('up', 'down'):
        a = np.rot90(c); ar = rows('...3... ..333.. .33333. 3333333 ..333.. ..333..'); q = a.copy(); stamp(q, ar, 4, 9); a = ink(q); return a if k == 'up' else a[::-1].copy()
    if k == 'shoot': return ink(full('................ ................ ................ ................ ................ .....2222....... .2.222333322.... ...2233333332... 22.2233333332... .2.222333322.... .....2222....... ................ ................ ................ ................ ................'))
    if k == 'shoot_down': return ink(np.rot90(np.where(move(3) > 1, move(3), 0), -1).copy())
    if k == 'roll': return ink(full('................ ................ .....33333...... ...333333333.... ..333.....333... ..33.......33... .33.........33.. .33.........33.. .33...22222222.. .33....222222... ..33....2222.... ..333....22..... ...3333......... .....33......... ................ ................'))
    if k == 'bounce': return ink(full('................ ..........3..... .........333.... ........33333... .......3333333.. ..2.......3..... ..2......33..... ...2.....33..... ...22...33...... ....2...33...... ....22.33....... .....2333....... ......33........ .33333333333333. .22222222222222. ................'))
    if k == 'throw': return ink(full('................ .....2...2...2.. ......2..2..2... .......22222.... ......2222222... .....212122222.. .....221222222.. .....212122222.. ......2222222... .......22222.... ..........3..... ..........333... 33333333333333.. 33333333333333.. ..........333... ..........3.....'))     # a beaten creature on its back, legs up, an x for an eye, and the way it goes
    if k == 'turn': return ink(full('................ ................ ....33333333.... ....333333333... ...........333.. ............33.. ............33.. ....2.......33.. ...22......333.. ..22333333333... .2223333333..... ..222........... ...22........... ....2........... ................ ................'))
    if k == 'jump': return ink(full('................ .......33....... ......3333...... .....333333..... ....33333333.... ...3333333333... ......3333...... ......3333...... ......3333...... ......3333...... ......2222...... ................ ..222......222.. .22222222222222. ................ ................'))
    if k == 'run': return ink(full('................ ................ .22....33....... ..22....33...... ...22....33..... ....22....33.... .....22....33... ......22....33.. .....22....33... ....22....33.... ...22....33..... ..22....33...... .22....33....... ................ ................ ................'))
    return ink(full('.......3........ .......3........ ......333....... ......333....... .....33333...... ....3333333..... .333333333333... 333333333333333. .333333333333... ....3333333..... .....33333...... ......333....... ......333....... .......3........ .......3........ ................'))
def move_slot(n): a = move(n); return np.where(a > 0, a, SLOPE).astype(np.uint8)
def move_glow(n): return np.choose(move(n), [0, 2, 1, 3]).astype(np.uint8)          # on the wall behind the dummy, in the area's GLOW palette
def new_stamp(): return centred(word('NEW', 14, main=3, accent=2), 16)
M = {k: i for i, k in enumerate(MOVES_)}
BOOK = [('TRIPLE', 10, 'slash slash slash'), ('BEHIND YOU', 20, 'roll slash'), ('UPPERCUT', 20, 'slash slash up'), ('JUGGLE', 30, 'throw slash slash'), ('HANGTIME', 30, 'jump slash slash slash'), ('PINBALL', 40, 'bounce bounce bounce'),
        ('DRIVE-BY', 20, 'run shoot shoot shoot'), ('SKEET', 30, 'up shoot'), ('NO LOOK', 40, 'slash turn shoot'), ('RAIN', 30, 'jump shoot_down shoot_down shoot_down'), ('ONE TWO BANG', 20, 'slash slash shoot'), ('DOUBLE TAP', 20, 'shoot shoot slash'),
        ('DANCE', 50, 'roll slash shoot roll'), ('BOWLING', 40, 'throw throw throw'), ('CURTAIN CALL', 100, 'slash shoot roll up finish'),
        ('PIN', 0, 'roll slash slash slash'), ('TWIN NEEDLES', 0, 'slash slash slash slash slash up'), ('MATCH SPEAR', 0, 'slash slash roll slash'), ('SCISSORS', 0, 'roll slash slash'), ('FISHHOOK', 0, 'slash up shoot'), ('THORN WHIP', 0, 'slash up down'), ('BELL HAMMER', 0, 'down slash'), ("SNUFFER'S CAP", 0, 'slash slash down'),
        ('SKEWER', 30, 'run slash slash'), ('WILDFIRE', 50, 'run finish run finish'), ('LEAPFROG', 20, 'run jump slash'), ('PARTING SHOT', 30, 'run turn shoot'),
        ('STRIKE', 40, 'run throw throw'), ('ALLEY OOP', 50, 'jump run throw')]
QUERY = np.where(plinth_icon('unknown')[0] > 0, plinth_icon('unknown')[0], 0)
def book_page(done=None, first=0, at=0, fresh=()):
    """Five combos a page: name and what it pays, its moves under them. Until it's done only its first move shows."""
    from ui_screens import base, tabs
    s = base('COMBOS'); tabs(s, 3); s.black(0, 3, 20, 15)
    if done is not None:
        for r in range(5):
            if first + r >= len(BOOK): break
            n, pay, mv = BOOK[first + r]; mv = mv.split(); y = 3 + r * 3; ok = first + r in done; s.text(1, y, n if ok else '?' * len(n), (FIRE if r == at else STEEL) if ok else GREY, True)
            if pay: s.text(15, y, '+%d' % pay, GOLD if ok else GREY, True)
            for i, m in enumerate(mv):
                a = move_slot(M[m]) if ok or i == 0 else plinth_icon('unknown')[0]; s.tiles(1 + i * 2, y + 1, a, (MOVE_PAL[M[m]] if ok else GREY), True)
            if first + r in fresh: s.tiles(15, y + 1, new_stamp(), FIRE, True)
            if r == at: s.spr.append((0, y * 8 + 8, pointer(), CURSOR))
    return s
def pointer(): a = np.zeros((16, 8), np.uint8); a[4:11, 1:6] = np.where(GLYPH['>'] > 0, 3, 0); return ink(a)
# ---- the straw dummy: hung from a beam by its hat. HEAD palette: 1 ink, 2 cream, 3 orange ----
def dummy(ang, bend=0, fly=0, hit=0):
    """Round the knot of its rope at (0, 0)."""
    b = Big()
    with b.at(rot=ang):
        if not fly: b.line([(0, 0), (0, 10)], 2)
        with b.at(y=0 if fly else 8, rot=bend, py=10):
            for x, k in ((-1, -1), (1, 1)): b.limb([(x * 2, 24), (x * (3.4 + (hit > 0)), 31 - 2 * fly)], 1.7, 1.2, 2); b.line([(x * 3, 29 - 2 * fly), (x * 3 + k, 32 - 2 * fly)], 3)
            sp = 3.5 * hit + 5 * fly; b.limb([(-3, 14), (-8, 14.6 - sp), (-10.6, 16 - sp * 1.6)], 1.6, 1.2, 2); b.limb([(3, 14), (8, 14.6 - sp), (10.6, 16 - sp * 1.6)], 1.6, 1.2, 2)
            m = b.poly([(-4, 12), (4, 12), (5.2, 18), (4.2, 26), (-4.2, 26), (-5.2, 18)], 2, curve=True); b.shade(m, 1, 1, 1)
            for x, y in ((-2, 16), (1, 20), (-1, 23)): b.line([(x, y), (x + 1, y + 2)], 1)
            b.line([(-5, 19), (4, 19)], 1); m = b.ell(0, 9.4, 4.3, 3.9, 2); b.shade(m, 1, 1, 0)
            if hit: b.line([(-2, 8), (-1, 9)], 1); b.line([(-1, 8), (-2, 9)], 1); b.line([(1, 8), (2, 9)], 1); b.line([(2, 8), (1, 9)], 1); b.dot((0, 11), c=1)
            else: b.dot((-2, 9), (1, 9), c=1); b.line([(-2, 11), (1, 11)], 1)
            b.poly([(-6, 7), (6, 7), (4, 5), (2.6, 2.4), (-2.6, 2.4), (-4, 5)], 2); b.line([(-6, 6), (5, 6)], 3)
    a, x, y = b.done(); return np.choose(a, [0, 1, 3, 2]).astype(np.uint8), x, y
DUMMY = {'hang_1': dummy(0), 'hang_2': dummy(2), 'hit_1': dummy(-6, 14, 0, 1), 'hit_2': dummy(-22, 18, 0, 1), 'swing_1': dummy(-38, 6), 'swing_2': dummy(-22), 'swing_3': dummy(-10), 'up_1': dummy(0, 0, .6, 1), 'up_2': dummy(-50, 0, 1, 1), 'up_3': dummy(-115, 0, .8, 1), 'up_4': dummy(-180, 0, .5, 1)}
if __name__ == '__main__':
    BP = [BAR] * 8; im = Image.new('RGB', (328, 270), (40, 40, 40)); q = lambda a, pal: Image.fromarray(np.array([[to8(pal[v]) for v in r] for r in a], np.uint8))
    for i, t in enumerate(COMMON + CHAIN): im.paste(q(stamp_of(t), BAR), (2 + i % 2 * 165, 2 + i // 2 * 17))
    y = 174
    for i in range(8): a = signature(i); im.paste(q(a, BAR), (2 + i % 2 * 130, y + i // 2 * 34)) if i < 4 else im.paste(q(a, BAR), (2 + i % 2 * 130, y + i // 2 * 34)) if 0 else None
    im.save(f'{gettempdir()}/combo1.png'); im.resize((im.width * 4, im.height * 4), 0).save(f'{gettempdir()}/combo.png')
    o = Image.new('RGB', (328, 250), to8((21, 12, 2)))
    for i in range(8): a = signature(i); o.paste(q(a, BAR), (2 + i % 2 * 130, 2 + i // 2 * 34))
    for i in range(12): o.paste(q(move_slot(i), PALS[MOVE_PAL[i]]), (2 + i * 18, 142))
    GL = [(21, 12, 2), (31, 22, 7), (4, 2, 1), (31, 31, 22)]
    for i in range(12): o.paste(q(move_glow(i), GL), (2 + i * 18, 162))
    o.paste(q(new_stamp(), PALS[FIRE]), (230, 142)); HEAD = [(0, 0, 0), (2, 2, 4), (31, 30, 24), (31, 21, 9)]; X = 16
    for k, (a, x, yy) in DUMMY.items():
        for j, i in np.argwhere(a > 0):
            if 0 <= X + x + i < 328 and 0 <= 180 + yy + j < 250: o.putpixel((int(X + x + i), int(180 + yy + j + (34 if k == 'up_4' else 20 if k == 'up_3' else 0))) if 180 + yy + j + 34 < 260 else (0, 0), to8(HEAD[a[j, i]]))
        X += 29
    o.save(f'{gettempdir()}/combo2_1.png'); o.resize((o.width * 4, o.height * 4), 0).save(f'{gettempdir()}/combo2.png')
    for i, s in enumerate((book_page({0, 1, 2, 5, 10, 12}, 0, 1, {1}), book_page({0, 15, 17, 20}, 15, 0))): s.image(4).save(f'{gettempdir()}/book{i}.png')
