"""WORK=$PWD PYTHONPATH=tools:work/engine/tools ~/.wick-py/bin/python work/weapons/gatling.py"""
from arms import *


def armed(level, face=0):
    g = arena(x=72)
    g.put(0, WEAPON, 72, 80, 14)
    g.q.append((0xdd02, level))
    g.step(3)
    g.press('up', n=2)
    g.step(4)
    g.clear()
    for key, value in dict(layout=1, glow=9, dir=face, face=face, inv=129).items():
        g.w(key, value)
    g.step(6)
    assert fields(g, 'ember', 'run_ember_level', 'e_damage') == (14, level, 3 + (level & 127))
    return g


def bench_gun(level, count):
    g = armed(level)
    if not count:
        g.goto(YARD, 100, 144)
        g.w('layout', 1)
    xs = (96, 114, 132)[:count]
    for j, x in enumerate(xs):
        g.put(j, BRUTE, x, 80, 240, 1)
    g.step(4)
    hp = [0xc404 + j*16 for j in range(count)] or [SYM['boss_hp']]
    m = g.p.memory
    hits = []

    def damage(_):
        for a in hp:
            if m[a] < 240:
                hits.append((g.logic, 240 - m[a]))
                m[a] = 240

    g.p.hook_register(BANK['camera'], SYM['camera'], damage, None)
    start = g.logic
    g.hold('b')
    for _ in range(600):
        for k, v in dict(px=72 if count else 100, push=0, inv=129, glow=9).items():
            g.w(k, v)
        for j, x in enumerate(xs):
            for k, v in dict(x=x, y=80, state=0, dir=1, rest=200, knock=0, open=120).items():
                g.a(j, k, v)
        if not count:
            g.w('boss_x', 124)
            g.w('boss_y', 176)
            g.w('boss_dir', 1)
        g.step()
    g.p.stop(False)
    return hits[0][0] - start, sum(n for _, n in hits) / Q / 10


def crowded(level):
    g = armed(level)
    g.goto(HALL, 100, 144)
    g.clear()
    g.w('layout', 1)
    for j, x in enumerate((40, 58, 76, 126, 144, 162)):
        g.put(j, CRAWLER, x, 144, 240, 1, rest=250)
    g.step(5)
    times = []
    g.p.hook_register(BANK['wait_frame'], SYM['wait_frame'],
                      lambda _: times.append((g.p.memory[0xff44]-144) % 154), None)
    g.hold('b')
    start = g.logic
    for _ in range(180):
        for j, x in enumerate((40, 58, 76, 126, 144, 162)):
            for k, v in dict(x=x, hits=240, knock=0, open=200).items():
                g.a(j, k, v)
        g.w('px', 100)
        g.w('glow', 9)
        g.w('inv', 129)
        g.step()
    g.p.stop(False)
    assert g.logic - start == 180
    return max(times) + 20*32/456


def flight(level, face):
    g = armed(level, face)
    g.step(90)
    assert g.r('gat_owner') == 15
    assert g.r('gat_spin')
    g.hold('b')
    g.step(12)
    assert g.r('gat_heat') and g.r('gat_old')
    assert any(g.r('shots', i) and g.r('shots', i+3) == (253 if face else 3)
               for i in range(0, 48, 8))
    g.hold()
    g.step(22)
    assert bool(g.r('gat_burn')) == (level >= 3)
    if level >= 3:
        x = g.r('gat_x')
        g.put(0, BRUTE, x, 80, 240, 1-face)
        g.a(0, 'open', 60)
        g.step(20)
        assert g.a(0, 'hits') < 240, (level, face, x)
    g.step(54)
    assert not g.r('gat_old') and not g.r('gat_burn')
    for bank in range(2):
        for row in (9, 10, 11):
            dst = 0x9800 + 32*row
            src = 0xd000 + 1024*bank + 32*row
            assert g.p.memory[bank, dst:dst+20] == g.p.memory[src:src+20], (level, bank, row)
    g.p.stop(False)


def angles(level):
    g = armed(level)
    for direction, y, speed in [('up', 74, 253), ('down', 42, 3)]:
        g.w('py', y)
        g.w('vy', 0)
        g.w('ground', 0)
        g.step(2)
        g.hold('b', direction)
        g.step(3)
        assert any(g.r('shots', i) and g.r('shots', i+4) == speed
                   for i in range(0, 48, 8)), (level, direction)
        g.hold()
        g.step(36)
    g.p.stop(False)
    g = armed(level | 128)
    g.hold('b')
    g.step(4)
    assert {g.r('shots', i+4) for i in range(0, 48, 8) if g.r('shots', i)} == {0, 253}
    g.p.stop(False)


def wall(level):
    g = armed(level)
    for row in range(1, 6):
        g.w('cells', 128, 16*row+7)
    g.hold('b')
    g.step(16)
    climbing = any(g.r('shots', i) and g.r('shots', i+4) == 252 for i in range(0, 48, 8))
    assert climbing == (level == 7)
    g.hold()
    g.step(30)
    g.w('px', 99)
    g.w('py', 42)
    g.w('vy', 0)
    g.w('ground', 0)
    g.hold('right')
    g.step(6)
    assert g.r('grip')
    g.hold('right', 'b')
    g.step(6)
    assert g.r('grip') and any(g.r('shots', i) and g.r('shots', i+3)==253
                               for i in range(0, 48, 8))
    g.p.stop(False)


def labels(g):
    glyphs = ' 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for table, offset, text in [('pg_words_of', 0, 'FIRE GATLING'),
                                ('pg_split_names', 1, 'FIRE'),
                                ('pg_split_names', 17, 'GATLING')]:
        addr = SYM[table] + 14*32 + offset
        data = g.p.memory[BANK[table], addr:addr+len(text)]
        assert ''.join(glyphs[i] for i in data) == text, (table, offset, data)


def coal():
    g = armed(3)
    labels(g)
    g.put(0, CRAWLER, 100, 80, 16, 1)
    g.hold('b')
    pictures = []
    for _ in range(60):
        g.step()
        pictures.append(g.p.memory[0xdc0c])
    assert g.a(0, 'x') > 100 and not g.a(0, 'kind')
    assert {102, 106, 110} <= set(pictures), pictures
    g.p.stop(False)


if __name__ == '__main__':
    coal()
    for level in (1, 3, 5, 7):
        angles(level)
        wall(level)
        for face in (0, 1):
            flight(level, face)
        rows = [bench_gun(level, n) for n in (3, 1, 0)]
        peak = crowded(level)
        print(level, rows, 'crowd', round(peak, 1), flush=True)
        assert all(delay == 1 for delay, _ in rows)
        for (_, dps), target in zip(rows, (48, 24, 24)):
            assert abs(dps * 4 / (3+level) - target) < 3
        assert peak < 153
