"""The hero's flame is his health: small and guttering (1), half (2), tall (3), and doubled at WICKED (4). Every mood keeps the four well apart,
so a leap at half health is still shorter than standing at full."""
from tempfile import gettempdir
from hero_round import flame, MOODS, Pic, np
RATIO = {1: .4, 2: .64, 3: 1, 4: 2.05}; FAT = {1: .5, 2: .74, 3: 1, 4: 1.12}
def shape(size, curve, st, fat, hot, tip, dip=0):
    """32 rows for the doubled one, 16 for the rest; the base is the middle of the last row."""
    h = 32 if size == 4 else 16; ht = 11 * st
    if size < 3: ht = 11 * RATIO[size] * (1 + (st - 1) * (.35 if st > 1 else .5)) - dip
    if size == 4: ht = 11 * 2.05 * (1 + (st - 1) * (.45 if st > 1 else .8))
    ht = min(max(ht, 3), h - 1 if size == 4 else 16); wd = max(3.4 * FAT[size] * fat, 1.2 if size == 1 else 0)
    if size == 3: return flame(3, curve, st, fat, hot, tip)
    p = Pic(16, h, 0); base = h - .5; cv = curve * {1: .45, 2: .75, 4: 1.35}[size]
    for y in range(h):
        t = (base - y) / ht
        if not 0 <= t <= 1: continue
        w = wd * np.sin(np.pi * ((t + .1) / 1.1) ** .62) ** (1.0 if t < .35 else 1.25); cx = 8 + cv * t ** 1.4 + tip * (1.4 if size == 4 else .6) * np.sin(t * (6 if size == 4 else 5)); dx = np.abs(p.X[y] - cx)
        m = dx < max(w, .55); p.a[y, m] = 1; p.a[y, (dx < w - .8) | (m & (y > h - 3))] = 2; p.a[y, (dx < w * (.52 + .2 * hot)) & (t < (.55 if size == 4 else .42 + .25 * hot))] = 3
    if size == 1:                                                                    # hardly any white left, and a spark that comes loose as it dips
        b = p.a[13:]; b[b == 3] = 2; p.a[14, 8] = 3
        if dip: p.a[max(0, int(15 - ht - 3)), 8 + int(np.sign(curve or 1))] = 2
    return p
def one(mood, i, size):
    """A step of a mood at a size, thinned until it fits its sprites: one for the three, two standing on each other for the doubled one."""
    c, st, fat, tip = MOODS[mood][0][i]; hot = mood in ('flare', 'spit', 'spit_up') and i == 0; fat0 = fat
    if size == 3: c = c * .99
    while True:
        p = shape(size, c, st, fat, hot, tip, dip=1.6 * (i % 2) if size == 1 else 0)
        parts = [p.a[:16], p.a[16:]] if size == 4 else [p.a]; wide = [np.nonzero(q.any(0))[0] for q in parts]
        if all(len(x) == 0 or x[-1] - x[0] < 8 for x in wide) or fat < .5: return p.a
        if size == 3 and mood not in ('swing', 'flare', 'calm', 'rise', 'fall', 'spit_up', 'duck', 'rush'): return p.a
        if mood == 'dash' and size == 4:
            return shape(4, c * .62, st * .8, fat0 * .8, hot, tip).a
        fat -= .04
        if size == 4 and fat < fat0 - .3: c *= .93
if __name__ == '__main__':
    from kit import Image, to8
    F_ = [(19, 7, 1), (31, 19, 3), (31, 31, 24)]; o = Image.new('RGB', (31 * 18, 4 * 34), to8((3, 8, 10))); x = 0
    for m in MOODS:
        if m in ('out', 'roll'): continue
        for i in range(len(MOODS[m][0])):
            for s in (1, 2, 3, 4):
                a = one(m, i, s)
                for yy, xx in np.argwhere(a): o.putpixel((x * 18 + int(xx) + 1, (s - 1) * 34 + 33 - a.shape[0] + int(yy)), to8(F_[a[yy, xx] - 1]))
            x += 1
    o.resize((o.width * 3, o.height * 3), 0).save(f'{gettempdir()}/flames.png')
