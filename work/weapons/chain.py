"""Run with WORK=$PWD PYTHONPATH=work/engine/tools from the built checkout."""
from arms import BANK, SYM, BRUTE, CRAWLER, FLY, WEAPON, K, GREAT_HALL, arena


def yard(level, face=0):
    g = arena(x=72)
    g.put(0, WEAPON, 72, 80, 12)
    g.q.append((0xdd02, level))
    g.step(3)
    g.press('up', n=2)
    g.step(4)
    assert (g.r('ember'), g.r('run_ember_level')) == (12, level)
    g.goto(GREAT_HALL, 172 if face else 44, 176)
    g.clear()
    for k, v in dict(layout=1, inv=129, glow=9, waves=0, dir=face, face=face).items():
        g.w(k, v)
    g.step(9)
    return g


def pack(level, face):
    g = yard(level, face)
    sign = 1 - 2 * face
    g.w("inv", 0)
    masks = g.r("masks")
    px = g.r('px')
    for i, d in enumerate((38, 58, 78)):
        g.put(i, CRAWLER, px + d * sign, 176, 220, 1 - face)
        g.a(i, 'open', 120)
    g.step(4)
    m = g.p.memory
    restored = [m[b, 0x9aa0:0x9b00] for b in (0, 1)]
    g.press('b', n=2)
    g.step(2)
    assert 74 in m[0, 0x9aa0:0x9ac0] and g.r('wax_first')
    g.step(18)
    hooks = min(3, (level + 1) // 2)
    for i, d in enumerate((38, 58, 78)):
        x = (g.a(i, 'x') - px) * sign
        assert x == (16 + 4 * i if i < hooks else d), (level, face, i, x)
        if i < hooks:
            assert g.a(i, 'hits') == 220 - 8 * (3 + level)
            assert g.r('dazed', i) and g.a(i, 'open')
    assert g.r("masks") == masks and not g.r("inv")
    assert not g.r('shots') and not g.r('wax_first')
    assert restored == [m[b, 0x9aa0:0x9b00] for b in (0, 1)]
    if level == 1:
        key = 'left' if face else 'right'
        g.press(key, n=2)
        g.step(2)
        g.hold(key)
        g.step(7)
        assert g.r('carry') and g.a(0, 'state') == 8
        g.press('a', n=2)
        g.step(9)
        assert g.r('hurled') or g.r('throw_time')
    g.p.stop(save=False)


def barrier(cell, tall=False):
    g = yard(1)
    g.put(0, K['acolyte'] if tall else CRAWLER, 112, 176, 200, 1)
    g.a(0, 'open', 120)
    g.step(3)
    g.hold('b')
    for _ in range(10):
        g.step()
        if g.a(0, 'hits') < 200:
            break
    assert g.a(0, 'hits') < 200
    # Close a door, raise a wall or remove a floor *after* the bite.
    where = (10 if tall else 11 if cell else 12) * 16 + 5
    g.w('cells', cell, where)
    g.hold()
    g.step(12)
    assert g.r('cells', where) == cell
    assert g.a(0, 'x') >= (95 if cell else 88), (cell, g.a(0, 'x'))
    g.p.stop(save=False)


def overhead(level, down):
    g = yard(level)
    for row in range(4, 12):
        for x in (2, 3):
            g.w('cells', 0, row * 16 + x)
    g.w('py', 124)
    g.w('vy', 0)
    g.w('ground', 0)
    g.put(0, FLY, 44, 164 if down else 84, 200, 1)
    g.a(0, 'open', 120)
    g.step(2)
    g.press('down' if down else 'up', 'b', n=3)
    assert g.r('ch_aim') == 1 + down
    g.step(6)
    assert g.a(0, 'hits') == 200 - 8 * (3 + level), (level, down, g.a(0, 'hits'))
    assert g.a(0, 'x') != 44 or g.r('ch_n')
    g.p.stop(save=False)


def wall(level):
    g = yard(level)
    for row in range(1, 12):
        for x in range(2, 9):
            g.w('cells', 128 if x == 8 else 0, row * 16 + x)
    g.w('px', 115)
    g.w('py', 96)
    g.w('vy', 0)
    g.hold('right')
    g.step(8)
    assert g.r('grip')
    g.put(0, FLY, 68, g.r('py'), 200, 0)
    g.a(0, 'open', 120)
    g.hold('right', 'b')
    g.step(9)
    assert g.r('grip') and g.r('ch_face') == 1 and g.a(0, 'hits') < 200
    g.p.stop(save=False)


def objects():
    g = yard(1)
    for i, name in enumerate(('lever', 'wax_cache', 'lantern')):
        g.put(i, K[name], 62 + i * 12, 176, 40)
    g.put(3, BRUTE, 110, 176, 200, 1)
    g.a(3, 'open', 120)
    g.step(3)
    g.press('b', n=2)
    g.step(18)
    for i in range(3):
        assert g.a(i, 'x') == 62 + i * 12 and g.a(i, 'hits') == 40
    assert g.a(3, 'hits') == 168 and g.a(3, 'x') == 110 and not g.r('ch_n')
    g.p.stop(save=False)


def exchange():
    g = yard(7)
    m = g.p.memory
    g.put(0, WEAPON, g.r('px'), 176, 8)
    g.q.append((0xdd02, 1))
    g.step(4)
    old = [m[b, 0x9aa0:0x9ac0] for b in (0, 1)]
    g.press('b', n=6)
    assert g.r('wax_first') and 74 in m[0, 0x9aa0:0x9ac0]
    g.press('select', n=3)
    g.step(8)
    assert g.r('ember') == 8 and g.r('ch_owner') != 13
    assert not g.r('wax_first') and not g.r('wax_pass')
    assert old == [m[b, 0x9aa0:0x9ac0] for b in (0, 1)]
    g.press('select', n=3)
    g.step(6)
    assert g.r('ember') == 12 and g.r('ch_owner') == 13
    assert not g.r('ch_n') and not g.r('ch_blood')
    g.p.stop(save=False)


def moving():
    g = yard(131)
    for row in range(6, 12):
        for x in range(2, 9):
            g.w('cells', 0, row * 16 + x)
    g.w('py', 120)
    g.w('vy', 0)
    g.w('ground', 0)
    for i, y in enumerate((120, 144)):
        g.put(i, FLY, 100, y, 200, 1)
        g.a(i, 'open', 120)
    g.step(2)
    g.press('right', 'b', n=3, then=('right',))
    g.step(5)
    assert g.r('shots') and g.r('shots', 8) and g.r('px') > 44
    assert all(g.a(i, 'hits') == 152 for i in range(2))
    g.press('a', n=3)
    assert g.r('shots') and g.r('cut')
    g.p.stop(save=False)


def finish(level, swap):
    g = yard(level)
    g.put(0, K['acolyte'], 100, 176, 12, 1)
    g.a(0, 'open', 120)
    if swap:
        g.put(1, WEAPON, g.r('px'), 176, 8)
        g.q.append((0xdd12, 1))
    g.w('inv', 0)
    g.step(6)
    masks = g.r('masks')
    m = g.p.memory
    floor = [m[b, 0x9ae0:0x9b00] for b in (0, 1)]
    g.press('b', n=2)
    flash, halves, spray = 0, False, 0
    for _ in range(45):
        g.step()
        assert g.r('masks') == masks and not g.r('inv')
        if g.r('ch_blood'):
            assert not g.r('pin_flash')
        sprites = [m[j:j+4] for j in range(0xfe00, 0xfea0, 4) if m[j]]
        if any((ink & 8) and t in (102, 104) for y, x, t, ink in sprites):
            flash += 1
        if not g.a(0, 'kind') and g.r('ch_pop'):
            cols = [x for y, x, t, ink in sprites if ink & 15 == 1 and t < 8]
            if len(cols) >= 2 and max(cols)-min(cols) > 12:
                halves = True
            spray = max(spray, sum(ink & 15 == 11 and t in (96, 98, 106, 108)
                                   for y, x, t, ink in sprites))
    assert flash == (2 if level == 7 else 0), (level, flash)
    assert halves and spray >= 10, (level, halves, spray)
    assert 50 <= g.r('ch_floor') <= 90 and 75 in m[0, 0x9ae0:0x9b00]
    if swap:
        g.press('select', n=3)
        g.step(9)
        assert g.r('ember') == 8
    else:
        g.step(35)
        assert 75 in m[0, 0x9ae0:0x9b00]
        g.step(60)
    assert not g.r('ch_floor') and floor == [m[b, 0x9ae0:0x9b00] for b in (0, 1)]
    g.p.stop(save=False)


def on_line(level):
    # Count actual OAM matches, including invisible pixels of earlier sprites.
    g = yard(level)
    g.goto(78, 32, 160, area=3, exits=[255]*4)
    g.clear()
    g.w('waves', 0)
    g.w('inv', 129)
    g.step(16)
    for i, x in enumerate((76, 96, 116)):
        g.put(i, K['acolyte'], x, 160, 230, 1)
        g.a(i, 'open', 220)
    g.w('gun_wait', 24)
    g.step()
    g.hold('b')
    g.step(6)
    m = g.p.memory
    missing = dict.fromkeys((82, 84, 90, 92), 0)
    for frame in range(56):
        g.w('glow', 9)
        g.step()
        sprites = [m[j:j+4] for j in range(0xfe00, 0xfea0, 4)]
        seen = set()
        for i, (y, x, tile, ink) in enumerate(sprites):
            if tile not in missing or not ink & 8 or not y or not x:
                continue
            at = 0x8000 + tile * 16
            rows = [r for r in range(16) if any(m[1, at+2*r:at+2*r+2])]
            if rows and all(sum(a <= y+r < a+16 for a, *_ in sprites[:i]) < 10 for r in rows):
                seen.add(tile)
        for tile in missing:
            missing[tile] = 0 if tile in seen else missing[tile] + 1
            assert missing[tile] <= 2, (level, frame, tile, missing)
    g.p.stop(save=False)


def crowded():
    g = yard(135)
    for i, x in enumerate((76, 96, 116, 82, 102, 124)):
        g.put(i, CRAWLER if i < 3 else FLY, x, 176 if i < 3 else 150, 230, 1)
        g.a(i, 'open', 120)
    for i in range(8):
        for j, v in enumerate((1, 80 + i * 3, 150, 1, 1)):
            g.w('beads', v, 8 * i + j)
        for j, v in enumerate((64, 64 + i * 12, 0, 126 + i * 5, 0, 0, 0, 1, 14, 6)):
            g.w('throws', v, 16 * i + j)
    g.step(3)
    lines = []
    g.p.hook_register(BANK['wait_frame'], SYM['wait_frame'],
                      lambda _: lines.append((g.p.memory[0xff44] - 144) % 154), None)
    start = g.logic
    g.press('b', n=2)
    blood = False
    for t in range(34):
        g.step()
        if g.r('ch_blood'):
            blood = True
            for j in range(0xfe00, 0xfea0, 4):
                y, x, tile, ink = g.p.memory[j:j+4]
                if y and ink & 8 and 82 <= tile < 110:
                    assert ink & 7 != 6
        assert not g.r('stop') and not g.r('shake')
    print('Split, six enemies, eight shots and eight wax drops:', max(lines), 'lines')
    assert blood and g.logic - start == 36 and max(lines) < 149
    assert all(g.a(i, 'hits') < 230 for i in range(3))
    assert sum(g.a(i, 'hits') < 230 for i in range(3, 6)) == 1
    g.p.stop(save=False)


def swapped():
    """Another gun taken in mid-throw: the painted chain and its blood come off the wall, whoever has their memory next."""
    for other in (14, 9, 8):
        g = yard(7)
        m = g.p.memory
        clean = [m[b, 0x9800:0x9c00] for b in (0, 1)]
        for i, d in enumerate((38, 58, 78)):
            g.put(i, CRAWLER, g.r('px') + d, 176, 220, 1)
            g.a(i, 'open', 120)
        g.step(4)
        g.press('b', n=2)
        g.step(6)
        assert clean != [m[b, 0x9800:0x9c00] for b in (0, 1)]
        for i in range(3):
            g.a(i, 'hits', 0)
            g.a(i, 'state', 0)
        g.w('layout', 0)
        g.put(5, WEAPON, g.r('px'), 176, other)
        g.q.append((0xdd52, 7))
        g.step(3)
        g.press('up', n=2)
        g.step(30)    # the pickup holds still for nine, then the new gun's art goes first
        assert g.r('ember') == other
        left = [i for b in (0, 1) for i, (x, y) in enumerate(zip(clean[b], m[b, 0x9800:0x9c00])) if x != y]
        print('Swapped for', other, 'in mid-throw, cells left painted:', len(left))
        assert not left, [hex(0x9800 + i) for i in left]
        g.p.stop(save=False)


if __name__ == '__main__':
    for level in range(1, 8):
        for face in (0, 1):
            pack(level, face)
    for level in (1, 3, 5, 7):
        overhead(level, False)
        overhead(level, True)
        wall(level)
    finish(1, True)
    finish(7, False)
    exchange()
    moving()
    objects()
    barrier(128, tall=True)
    for cell in (128, 133, 0):
        barrier(cell)
    for level in (1, 5, 7):
        on_line(level)
    crowded()
    swapped()
    print('Chain spear passed')
