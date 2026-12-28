"""Moth Queen on the cartridge. From work/engine/tools run ./py ../../weapons/queen.py."""
from arms import BRUTE, SYM, WEAPON, arena


def queen(level, forged=False):
    g = arena(x=72)
    g.put(0, WEAPON, 72, 80, 15)
    g.q.append((0xDD02, level | (128 if forged else 0)))
    g.step(3)
    g.press('up', n=2)
    g.step(4)
    g.clear()
    g.w('layout', 1)
    g.w('glow', 9)
    g.step(135)
    assert g.r('ember') == 15 and g.r('e_damage') == level + 3
    return g


def picture(g):
    row = g.r('pictures') + 256 * g.r('pictures', 1)
    return (row - SYM['queen_rows']) // 8


def beat(level):
    g = queen(level)
    base = (level - 1) * 8
    idle = []
    for _ in range(64):
        idle.append(picture(g) - base)
        g.step()
    assert idle.count(0) == 40 and idle.count(1) == 24, idle
    g.hold('b')
    g.step(2)
    assert g.r('shots_n') == (3 if level < 3 else 4)
    g.hold()
    for pose in [2] * 2 + [3] * 3 + [4] * 4 + [5] * 7:
        assert picture(g) == base + pose, (level, pose, picture(g))
        g.step()
    g.p.stop(save=False)


def three_neighbours(level):
    g = queen(level)
    xs = (96, 116, 136)
    for i, x in enumerate(xs):
        g.put(i, BRUTE, x, 80, 240, 1)
    missing = [0] * 4
    for t in range(220):
        for i, x in enumerate(xs):
            g.a(i, 'x', x)
            g.a(i, 'knock', 0)
            g.a(i, 'rest', 200)
            g.a(i, 'open', 200)
        g.hold(*(['b'] if 20 <= t < 24 or t >= 160 else []))
        g.step()
        # The first ten sprites on a scanline win, even if a row is transparent.
        m = g.p.memory
        oam = m[0xfe00:0xfea0]
        seen = set()
        for j in range(0, 160, 4):
            y, x, tile, attr = oam[j:j+4]
            if not (0 < x < 168 and 0 < y < 160 and 200 <= tile < 208):
                continue
            for row in range(16):
                if sum(top <= y+row < top+16 for top in oam[:j:4]) >= 10:
                    continue
                at = 0x8000 + tile*16 + 2*(15-row if attr & 64 else row)
                if any(m[(attr >> 3) & 1, at:at+2]):
                    seen.add((tile-200)//2)
                    break
        for piece in range(4):
            missing[piece] = 0 if piece in seen else missing[piece]+1
        assert max(missing) <= 2, (level, t, missing)
    g.p.stop(save=False)


def dive(level):
    g = queen(level, True)
    g.put(0, BRUTE, 128, 80, 240, 1)
    g.a(0, 'open', 240)
    g.step(3)
    m = g.p.memory
    before = [m[bank, 0x9800:0x9c00] for bank in range(2)]
    g.hold('b')
    g.step(32)
    assert [g.r('shots', i * 8) for i in range(4)] == [47] * 4
    assert g.a(0, 'hits') == 240
    g.hold()
    g.step(2)
    assert [g.r('shots', i * 8) for i in range(4)] == [37] * 4
    assert [g.r('swarm_locks', i) for i in range(4)] == [0] * 4
    burn, changed = [], set()
    for _ in range(68):
        g.step()
        if g.r('queen_burn'):
            burn.append(g.r('queen_burn'))
        if g.r('fi_tiles') == 64 and g.r('queen_stage') == 6:
            for bank in range(2):
                for i, tile in enumerate(m[bank, 0x9800:0x9c00]):
                    if tile != before[bank][i]:
                        changed.add((bank, i))
        assert not g.r('stop') and not g.r('shake')
    assert burn == list(range(20, 0, -1)), burn
    assert g.a(0, 'hits') == 240 - 4 * (level + 3)
    assert changed and not g.r('fi_tiles')
    assert all(m[b, 0x9800 + i] == before[b][i] for b, i in changed)
    g.p.stop(save=False)


if __name__ == '__main__':
    for level in range(1, 8):
        beat(level)
    for level in (1, 3, 5, 7):
        dive(level)
        three_neighbours(level)
    print('Queen poses, visibility, volleys, simultaneous dive, burn and map restoration passed')
