"""Lightning fork and Long needle on the ROM. From work/engine/tools run ./py ../../weapons/rays.py."""
from proofs import ARENA, BRUTE, WEAPON, arena, eq, shaft, ways
from bow import colours, wall_is_whole

FORK, NEEDLE, MOVE = 8, 11, 128


def armed(gun, level, left):
    g = arena(x=72)
    g.put(0, WEAPON, 72, 80, gun)
    g.q.append((0xdd02, level))
    g.step(3)
    g.press('up', n=2)
    g.step(4)
    eq((g.r('ember'), g.r('run_ember_level')), (gun, level))
    g.goto(ARENA, 72, 80, exits=(255,)*4)
    g.clear()
    g.w('layout', 1)
    g.w('face', left)
    g.w('dir', left)
    g.step(36)
    g.w('inv', 129)
    g.w('glow', 9)
    g.w('px', 120 if left else 32)
    g.step(2)
    g.air = colours(g)
    return g


def row(gun, level, left=0):
    g = armed(gun, level, left)
    for i in range(4):
        x = g.r('px') + (1-2*left)*(25+17*i)
        g.put(i, BRUTE, x, 80, 240, 1-left, rest=240)
    g.step(4)
    g.hold('b')
    poses = {}
    first = None
    phases = set()
    for tick in range(15):
        if tick == 2:
            g.hold()
        g.step()
        age = g.r('gun_age')
        if age < 8:
            # The six-byte row selects both the streamed tiles and their grip.
            poses[age] = g.r('pictures') + 256*g.r('pictures', 1)
            bank = g.r('pictures', 3)
            address = g.r('pictures', 4) + 256*g.r('pictures', 5)
            eq(address % 16, 0, 'DMA must start at a tile boundary')
            if age == 0:
                first = bytes(g.p.memory[bank, address:address+128])
        if g.r('ray_time'):
            phases.add(g.r('ray_phase'))
        if tick == 1:
            eq(age, 0, 'fire on the first update')
            eq(g.r('shots'), 126 if gun == FORK else 123)
        assert g.r('ray_n') <= 40
    grade = ((level & 7)-1)//2
    damage = [240-g.a(i, 'hits') for i in range(4)]
    if gun == FORK:
        eq(phases, set(range(4*grade, 4*grade+4)), 'fork core and blue fade')
        hit = 3*(3+(level & 7))
        eq(damage, [hit, hit//2, hit//2, hit//2 if level & MOVE else 0])
        eq([poses[i]-poses[0] for i in range(8)], list(range(0, 48, 6)), 'eight phases')
    else:
        # The three ember frames are shared. Only the core grows by grade.
        eq(max(phases), 22+4*grade, 'hot needle')
        hit = 9*(3+(level & 7))
        eq(damage, [hit, 2*hit, 2*hit, 2*hit])
        if level & MOVE:
            eq(g.r('shots', 8), 127, 'needle stuck in the wall')
            g.step(12)
            g.w('glow', 9)
            g.hold('b')
            g.step(2)
            eq(g.r('shots', 8), 62, 'recalled by the next shot')
            assert (g.r('shots', 11) < 128) == bool(left)
            g.hold()
    g.step(45)
    wall_is_whole(g, (gun, level, left))
    g.p.stop(False)
    assert first
    return first


def aim(gun, key):
    g = armed(gun, 7, 0)
    g.w('py', 48 if key == 'down' else 70)
    g.w('ground', 0)
    g.w('vy', 0)
    g.hold('b', key)
    g.step(4)
    eq(g.r('gun_aimed') & 3, 1 if key == 'up' else 2, (gun, key))
    g.hold()
    g.step(50)
    wall_is_whole(g, (gun, key))
    g.p.stop(False)


def wall(gun, left):
    g = shaft(left, layout=1, y=50)
    to, off = ways(left)
    g.w('ember', gun)
    g.w('run_ember_level', 7)
    g.w('glow', 9)
    g.hold(to)
    g.step(8)
    g.hold(to, 'b')
    g.step(2)
    assert g.r('grip') and g.r('shots')
    eq(g.r('shots', 3) >= 128, not left, 'shoot away from the wall')
    g.hold(off, 'up')
    g.step(4)
    assert not g.r('grip') and g.r('vy') > 128
    g.p.stop(False)


if __name__ == '__main__':
    for gun in (FORK, NEEDLE):
        eq(len({row(gun, n) for n in range(1, 8)}), 7)
        for left in (0, 1):
            row(gun, MOVE | 7, left)
            wall(gun, left)
        for key in ('up', 'down'):
            aim(gun, key)
        print('PASS', gun, 'seven levels, both walls, vertical aim, forge and map restoration', flush=True)
