"""python show_creatures.py   out/creatures.png, out/creatures.gif and out/bar.png: the creatures, the gifts and the bar on the old well's wall."""
from PIL import ImageFont
from kit import *
import commons, old_well
from creatures import creatures
import gifts

OUT = HERE / 'out'
PLACE = old_well.place(); PLACE['pal'][CRATE] = commons.WOOD
CELL, FLOOR, TALL = 28, 32, 38
big, small = ImageFont.load_default(26), ImageFont.load_default(18)


def wall(w, h):
    """The bare wall behind the well, as wide as you like."""
    a = np.array([[to8(c) for c in PLACE['pal'][WALL]]], np.uint8)[0][PLACE['back'][0]]
    return np.tile(a, (h // 128 + 1, w // 128 + 1, 1))[:h, :w].copy()


def strip(frames, w=None, sils=False, tall=TALL, floor=FLOOR):
    im = Image.fromarray(wall(w or CELL * len(frames), tall))
    pals = [[None] + [(0, 0, 0)] * 3] * 8 if sils else commons.SPRITES
    if sils: im.paste(to8((14, 15, 20)), (0, 0, im.width, tall))
    for i, f in enumerate(frames):
        s = Screen(np.array(im)); s.frame(f, i * CELL + CELL // 2, floor); im = s.show(pals)
    return im


def different(frames):
    """8x16 sprites that differ, mirrored ones counted once, and the most on any line."""
    seen, line, total = set(), 0, 0
    for f in frames:
        n = np.zeros(200, int); sp = f.sprites(); total = max(total, len(sp))
        for x, y, px, _ in sp:
            n[y + 100:y + 116] += 1
            if px.tobytes() not in {q for q in seen} and px[:, ::-1].tobytes() not in seen: seen.add(px.tobytes())
        line = max(line, n.max())
    return seen, line, total


def sheet_png():
    c = creatures()
    wide = max(sum(len(fs) for _, fs in a.values()) for a in c.values())
    Z = 4; left = 20
    out = Image.new('RGB', (left * 2 + wide * CELL * Z, 60 + len(c) * (TALL * Z + 44) + 640), (16, 16, 20)); g = ImageDraw.Draw(out)
    y = 14
    for name, anims in c.items():
        fs = [f for _, a in anims.values() for f, _ in a]
        seen, line, total = different(fs)
        g.text((left, y), name, 'white', big)
        g.text((left + 130, y + 7), f'{len(seen)} sprites, {line} a line, {total} at once', (150, 150, 165), small)
        im = strip(fs, wide * CELL)
        x = 0
        out.paste(im.resize((im.width * Z, im.height * Z), 0), (left, y + 36))
        for an, (_, a) in anims.items():
            g.text((left + x + 6, y + 40), an, (170, 175, 215), small); x += len(a) * CELL * Z
        y += TALL * Z + 44
    g_ = gifts.gifts(); fs = [f for a in g_.values() for f, _ in a]
    seen, line, total = different(fs)
    g.text((left, y), 'gifts', 'white', big); g.text((left + 130, y + 7), f'{len(seen)} sprites, {line} a line', (150, 150, 165), small)
    im = strip(fs, wide * CELL, tall=30, floor=23); out.paste(im.resize((im.width * Z, im.height * Z), 0), (left, y + 36))
    for i, n in enumerate(g_): g.text((left + 2 * i * CELL * Z + 6, y + 38), n, (170, 175, 215), small)
    print(len(seen), 'gift sprites of 24'); y += 30 * Z + 44
    alphabet = Image.fromarray(np.concatenate([paint(t) for t in gifts.font().values()], 1))
    out.paste(alphabet.resize((alphabet.width * 3, 24), 0), (left, y)); out.paste(alphabet, (left, y + 32)); y += 52
    g.text((left, y), 'real size, and as black shapes', 'white', big); y += 36
    first = [next(iter(a.values()))[1][0][0] for a in c.values()] + [a[0][0] for a in g_.values()]
    for s in (False, True): out.paste(strip(first, sils=s), (left + s * (len(first) * CELL + 20), y))
    y += TALL + 12
    main = [next(iter(a.values()))[1][k][0] for a in c.values() for k in (0, 2)]
    im = strip(main, sils=True); out.paste(im.resize((im.width * Z, im.height * Z), 0), (left, y)); y += TALL * Z + 12
    out.crop((0, 0, out.width, y)).save(OUT / 'creatures.png')
    print(len(different([f for a in c.values() for _, fs in a.values() for f, _ in fs])[0]), 'creature sprites of 96')


def paint(tile): return np.array([to8(c) for c in PLACE['pal'][BAR]], np.uint8)[tile]


def bar_png():
    b, f = gifts.bar(), gifts.font_bar()
    line = ['blank'] + ['heart'] * 4 + ['heart_empty', 'blank'] + ['shots2', 'shots2', 'shots1', 'shots0', 'blank', 'blank'] + ['blank'] * 2 + list('1234') + ['blank']
    assert len(line) == 20
    im = Image.fromarray(np.concatenate([paint(b.get(n, f.get(n))) for n in line], 1))
    out = Image.new('RGB', (680, 100), (40, 40, 44))
    room = Image.fromarray(wall(160, 24)); out.paste(room, (20, 10)); out.paste(im, (20, 34))
    more = Image.fromarray(np.concatenate([paint(t) for t in (b['button_b'], b['rule'], *(f[c] for c in 'SHOOT!'))], 1)); out.paste(more, (200, 34))
    out.paste(im.resize((640, 32), 0), (20, 56)); out.save(OUT / 'bar.png')


# ---- alive ----

ROOM = ['#........#'] * 3 + ['####..####'] + ['#........#'] * 4 + ['##########']
END = 384                                                                    # six of the eye's rounds of 64
DIES = dict(crawler=120, moth=170, urchin=230, shell=300, eye=354)


def at(anim, t):
    """The drawing of an animation at tick t, or None when it's over."""
    loops, fs = anim
    n = sum(k for _, k in fs)
    if t >= n and not loops: return None
    t %= n
    for f, k in fs:
        if t < k: return f
        t -= k


def pace(t, a, b):
    """There and back between a and b, twice in the loop: x and whether it faces left."""
    u = t % 192
    return round(a + (b - a) * (u / 96 if u < 96 else 2 - u / 96)), u >= 96


def alive(c, name, t, x, y, left, anim, s):
    """One creature: struck white for two frames, then its death, then gone for a while."""
    d = t - DIES[name]
    if 0 <= d < 4: s.frame(c[name]['death'][1][0][0], x, y, left, FLASH); return
    if 0 <= d < 56:
        f = at(c[name]['death'], d - 4)
        if f: s.frame(f, x, y, left)
        return
    if name == 'shell' and any(0 <= t - h < 3 for h in (240, 270)): s.frame(anim, x, y, left, FLASH); return
    s.frame(anim, x, y, left)


def scene(c, back, t):
    s = Screen(back)
    x, l = pace(t, 27, 53); alive(c, 'crawler', t, x, 48, l, at(c['crawler']['walk'], t), s)
    x, l = pace(t + 60, 107, 133); alive(c, 'urchin', t, x, 48, l, at(c['urchin']['walk'], t), s)
    x, l = pace(t + 20, 40, 120)
    hit = [t - h for h in (240, 270) if 0 <= t - h < 6]
    alive(c, 'shell', t, x, 128, l, at(c['shell']['chip'], hit[0]) if hit else at(c['shell']['walk'], t), s)
    a = t / END * 2 * np.pi
    alive(c, 'moth', t, round(118 + 11 * np.sin(2 * a)), round(92 + 5 * np.sin(6 * a)), np.cos(2 * a) < 0, at(c['moth']['fly'], t), s)
    k = t % 64; e = c['eye']; y = round(98 + 2 * np.sin(a * 6))
    alive(c, 'eye', t, 72, y, False, at(e['warn'], k - 30) if 30 <= k < 54 else at(e['spit'], k - 54) if k >= 54 else at(e['float'], k), s)
    d = Pic(8, 16); d.put(d.ell(4, 4, 3.6), 1); d.put(d.ell(4, 4, 2.7), 2); d.put(d.ell(4, 3.6, 1.4), 3)
    k = (t - 54) % 64
    if k < 46: s.sprite(68, 74 - k * 2, d.a, DANGER)
    return s.show(commons.SPRITES)


def gif():
    c = creatures(); back = well(PLACE, ROOM); ims = []
    for t in range(0, END, 2):
        im = scene(c, back, t); ims.append(im.resize((im.width * 3, im.height * 3), 0))
    look = Image.new('RGB', (480, 432 * 4))
    for i in range(4): look.paste(ims[i * 47 + 20], (0, i * 432))
    pal = look.quantize(255)
    ims = [i.quantize(palette=pal, dither=0) for i in ims]
    ims[0].save(OUT / 'creatures.gif', save_all=True, append_images=ims[1:], duration=[30, 30, 40] * (len(ims) // 3), loop=0)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    sheet_png(); bar_png(); gif()
