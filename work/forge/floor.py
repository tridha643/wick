"""Inspect the LCD after DMA, with a grounded brute on each side of the candle."""

from blows import BRUTE, armed

FLOOR = 96
GOLD = {(200, 144, 48), (248, 232, 136)}
FIRE = {
    # The bright hammer arc crosses the tip for one frame.
    *GOLD,
    (248, 248, 192),
    (248, 152, 24),
    (152, 56, 8),
    (248, 248, 248),
    (248, 176, 64),
    (248, 248, 232),
}


def check(weapon, finisher=False, landing=False, face=0):
    quake = weapon == 6
    g = armed(weapon, True, face)
    px = 72 if quake else 46
    g.w("px", px)
    for i, dx in enumerate((-58, 58) if quake else (-28, 91 if landing else 33)):
        g.put(i, BRUTE, px + dx, 80, 240, int(dx > 0))
        g.a(i, "open", 120)
    g.step(6)
    if finisher:
        g.w("cut_next", 2)
        g.w("chain_wait", 24)
    g.step()
    errors = set()
    seen = set()
    flames = set()
    bell = set()
    hold = 28 if finisher else 22
    for t in range(60):
        if t == 0:
            g.hold("a" if quake else "b")
        if t == 3:
            g.hold()
        # Leave all three flames unobscured after impact.
        if not quake and not landing and t >= 5:
            g.a(1, "x", 116)
        age = g.r("forge_age")
        life = g.r("shots")
        mask = g.r("shots", 7)
        east, west = g.r("forge_east"), g.r("forge_west")
        pool = g.r("shots", 1) + 4
        # The game is already at the next VBlank when step returns.
        oam = g.p.memory[0xFE00:0xFEA0]
        feet = g.r("feet_x") - 8
        cut = g.r("cut")
        g.step()
        im = g.p.screen.image.convert("RGB")
        if any(
            im.getpixel((x, y)) in FIRE
            for y in range(FLOOR, FLOOR + 12)
            for x in range(160)
        ):
            errors.add((t, "fire under floor"))
        if quake and 8 <= cut <= hold:
            # Count the bell itself on the LCD, including hit freeze and
            # the hold after the pillars die. The upper arc can't reach here.
            bell.add(cut)
            left = feet - 21 if face else feet + 5
            head = im.crop((left, FLOOR - 12, left + 16, FLOOR))
            if sum(n for n, colour in head.getcolors() if colour in GOLD) < 90:
                errors.add((t, "missing bell"))
        if quake and 3 <= age <= 8:
            centres = [west, east]
            height = 40 if age in (3, 8) else 48
            seen.add(age)
        elif not quake and life and mask & 128:
            centres = [pool]
            height = (8 if life >= 5 else 3) if mask & 32 else (23 if life == 1 else 39)
            seen.add((mask & 32, life))
        else:
            continue
        # Check hardware selection too. Eight brute pieces and the candle
        # must survive on every line, including the hit freeze.
        sprites = [(y - 16, k) for y, k in zip(oam[::4], oam[2::4]) if 0 < y < 160]
        if sum(k < 16 for _, k in sprites) != 8:
            errors.add((t, "brute"))
        for y in range(48, FLOOR):
            line = [k for top, k in sprites if top <= y < top + 16]
            if any(k < 16 or k >= 240 or k == 212 for k in line[10:]):
                errors.add((t, "actor overflow"))
        for x in centres:
            rows = [
                sum(im.getpixel((u, y)) in FIRE for u in range(x - 4, x + 4))
                for y in range(FLOOR - height, FLOOR)
            ]
            if not all(rows):
                errors.add((t, x, "gap"))
            if not quake and mask & 32 and life >= 6:
                art = im.crop((x - 12, FLOOR - 8, x + 12, FLOOR))
                flames.add(art.tobytes())
                if sum(art.getpixel((u, 6)) in FIRE for u in range(24)) < 22:
                    errors.add((t, x, "short pool"))
    g.p.stop(False)
    assert len(seen) == (6 if quake else 38), seen
    if quake:
        assert len(bell) == hold - 7, bell
    if not quake and len(flames) < 2:
        errors.add((0, "still"))
    print(
        weapon,
        finisher,
        landing,
        face,
        len(seen),
        "ages",
        len(errors),
        "broken",
        sorted(errors, key=str)[:8],
        flush=True,
    )
    return not errors


if __name__ == "__main__":
    assert all(
        [check(6, heavy, face=face) for face in (0, 1) for heavy in (False, True)]
        + [check(10), check(10, landing=True)]
    )
