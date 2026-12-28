"""Weapon weight on the cartridge. WORK=$PWD PYTHONPATH=work/engine/tools python work/weapons/weight.py"""
from itertools import product
from unittest.mock import patch
from proofs import *

RIGHT = ('right',)


def take(g, item, level):
    g.put(0, WEAPON, g.r('px'), g.r('py'), item)
    g.q.append((0xDD02, level))
    g.step(3)
    g.press('up', n=2)
    g.step(4)
    hand = 'blade' if item in BLADES else 'ember'
    eq((g.r(hand), g.r('run_'+hand+'_level')), (item, level))
    g.clear()
    g.step(2)


def loadout(n):
    # Same Pin. The Fire gatling gains a pound at II, IV and VI, with or without a forge move.
    g = arena(x=72)
    if n:
        take(g, 14, 2 if n == 1 else 6)
    eq(g.r('heft'), n)
    g.goto(GREAT_HALL, 40, 176)
    g.clear()
    g.w('waves', 0)
    g.w('inv', 0)
    for y in range(1, 14):
        for x in range(16):
            g.w('cells', 128 if y >= 12 else 0, y*16+x)
    g.step(4)
    saved, snap = io.BytesIO(), g.snap
    g.p.save_state(saved)

    # Reuse the room and both equipped weapons for the engine's ledge tests.
    def bench(rows, left=False, **fields):
        saved.seek(0)
        g.p.load_state(saved)
        g.held, g.snap = set(), snap
        for y,row in rows.items():
            for x,c in enumerate(row):
                g.w('cells', 128 if c == '#' else 0, y*16+(15-x if left else x))
        for key,value in fields.items():
            g.w(key, value)
        g.step(2)
        return g
    return bench


def play(g, keys, field):
    values = []
    for buttons in keys:
        g.hold(*buttons)
        g.step()
        values.append(g.r(field))
    return values


def motion(n, bench):
    g = bench({})
    speed = play(g, [RIGHT]*20 + [()]*14, 'speed')[1:]
    top = max(speed)
    start = speed.index(top) + 1
    stop = speed[20:].index(0) + 1
    g = bench({})
    x = play(g, [RIGHT]*20 + [()]*14, 'px')
    coast = x[-1] - x[20]
    g = bench({})
    x = play(g, [RIGHT]*20 + [('left',)]*12, 'px')[20:]
    skid = max(x) - x[0]
    g = bench({})
    swing = [('right','b')] + [RIGHT]*12
    advance = play(g, swing, 'px')[-1]-40
    eq(play(bench({}), swing, 'cut')[1:], list(range(1,13)))
    for held, frames, distance in [(2,12,42), (25,24,90)]:
        g = bench({})
        x = play(g, [RIGHT]*2 + [()]*2 + [RIGHT]*held + [()]*(frames+2-held), 'px')
        eq(x[4+frames]-x[4], distance)
        rest = g.r('dash_rest') + (frames==24)  # the held dash resets rest on its final step
        eq(rest, (16,20,26)[n])
    g = bench({}, abilities=1)
    x = play(g, [('a',)]*14+[RIGHT]*2+[()]*2+[RIGHT]*14, 'px')
    eq(x[30]-x[18],42)
    g = bench({})
    play(g, [RIGHT]*2+[()]*2+[RIGHT]*14, 'px')
    g.hold('right','a')
    g.step()
    x = g.r('px')
    y = play(g, [('right','a')]*35, 'py')
    assert g.r('ground')
    eq((176-min(y), g.r('px')-x), (26,71))
    # Leap out of a held dash at the lip. A late second jump clears three more cells.
    for width, again in [(5, None), (8, 24)]:
        floor = '#####' + '.'*width + '#'*(11-width)
        g = bench({12:floor, 13:floor}, px=36)
        play(g, [RIGHT]*2+[()]*2+[RIGHT]*10, 'px')
        for f in range(90):
            g.hold(*(RIGHT if f==again else ('right','a')))
            g.step()
            if (f>2 and g.r('ground')) or g.r('py')>180:
                break
        eq((g.r('ground'),g.r('px'),g.r('py')), (1,149 if width==5 else 199,176))
    row = (start, top, stop, coast, skid, rest, advance)
    print('start, top, stop, coast, skid, dash rest, Pin travel', row)
    eq(row, [(7,21,3,1,0,16,11), (11,21,6,2,0,20,13), (8,16,8,4,2,26,16)][n])


def jump(bench, hold, rush, twice):
    g = bench({}, haste=200*rush)
    g.hold('right')
    g.step(24)
    # Different runs end on different fractions of a pixel. Start each flight on the same one.
    g.w('hfrac', 0)
    g.hold('right','a')
    g.step()
    x = g.r('px')
    path = []
    again = False
    for f in range(100):
        if f+1 == hold or twice and g.r('vy') == 252:
            g.hold('right')
        if twice and path and not again and g.r('vy') < 128:
            g.hold('right','a')
            again = True
        g.step()
        path.append((g.r('px')-x, g.r('hfrac'), 176-g.r('py'), g.r('vy')))
        if g.r('ground'):
            return path
    raise AssertionError('never landed')


def reach(bench):
    paths = [jump(bench,*args) for args in product((1,2,4,6,8,12,60), (0,1), (0,1))]
    print('jump height, frames and distance', [(max(r[2] for r in p),len(p)-1,p[-1][0]) for p in paths])
    with patch.object(ledge, 'bench', bench):
        late_and_early_presses_count()
        he_kicks_off_a_wall()
        assert all(ledge.go((6,d,left))[3] for d,left in product(range(25),range(2)))
        for cells,wings in product(range(2,9),(0,4)):
            eq(ledge.climb((cells,wings))[-1], cells <= (7 if wings else 4))
        # Include off-the-edge presses and both sides of each distance limit.
        gaps = {}
        for rush,again in product(range(2),(0,20,28,34,38)):
            for width,late in product(range(5,11) if again else range(3,7), (-6,-3,0,2,4,6,8)):
                key = width,late,again,rush
                gaps[key] = ledge.gap(key)[-1]
    print('ledge approaches 50, climbs 14, gap attempts', len(gaps))
    return paths,gaps


def landing(n, bench):
    for height in (47,48,72):
        g = bench({})
        for key,v in dict(px=80,py=176-height,ground=0,coyote=0,vy=0).items():
            g.w(key,v)
        offsets = (-49,-48,48,49,34,20)
        for i,dx in enumerate(offsets):
            g.put(i, BRUTE if i==4 else CRAWLER, 80+dx,176,32,1)
        for frame in range(50):
            for i,dx in enumerate(offsets):
                g.a(i,'x',80+dx)
            g.step()
            if g.r('ground'):
                break
        assert g.r('ground') and g.r('masks')==4
        dazed = [g.r('dazed',i) for i in range(len(offsets))]
        eq(dazed, [0,49,49,0,0,49] if n==2 and height>=48 else [0]*6)
    if n==2:
        assert max(play(g,[RIGHT]*2+[()]*2+[RIGHT]*2+[()]*10,'carry'))
        assert max(play(g,[('b',)]*2+[()]*12,'hurl_n')) >= 1
        eq(g.r('masks'),4)


def kick(n, bench):
    g = bench({}, layout=1, glow=9)
    eq(min(play(g, [('b',)]*30 + [()]*12, 'px')), 40, 'the gatling fires too fast to slide him')
    recoil = 0
    if n:
        # The Gob weighs the same at every level.
        g = arena(x=72)
        take(g, 10, 2 if n == 1 else 6)
        for name, value in [('px',72),('layout',1),('glow',9)]:
            g.w(name, value)
        g.step(6)
        recoil = 72-min(play(g, [('b',)] + [()]*12, 'px'))
        g.p.stop(save=False)
    for gate in (0,1,2,4,8):
        g = bench({}, layout=1, glow=9, py=66, ground=0, vy=0, abilities=0, room_gated=gate)
        g.step(10)
        y, boosts = [], []
        g.hold('down','b')
        for f in range(90):
            g.step()
            y.append(g.r('py'))
            if g.r('vy')==228:
                boosts.append(f)
            if g.r('ground'):
                break
        assert g.r('ground') and g.r('glow') < 9
        eq(len(boosts), int(n>0 and not gate))
        if not gate:
            lift = y[boosts[0]]-min(y[boosts[0]:]) if boosts else 0
    print('kick back, lift', recoil,lift)
    eq((recoil,lift), (4,7) if n else (0,0))


def safety(bench):
    g = bench({12:'########........',13:'########........'}, px=96)
    play(g,[RIGHT]*2+[()]*2+[RIGHT]*2+[()]*16,'px')
    assert not g.r('ground'), 'a tapped dash still crosses an edge'
    for left in (0,1):
        way = 'left' if left else 'right'
        back = 'right' if left else 'left'
        g = bench({12:'########........',13:'########........'}, left,
                  px=ledge.side(123,left), dir=1-left, face=1-left, layout=1, glow=9)
        play(g, [('b',)]+[()]*14, 'ground')
        assert g.r('ground') and g.r('py')==176 and g.r('glow')<9
        for action in [(), (back,), (way,'b')]:
            g = bench({12:'########........',13:'########........'}, left,
                      px=ledge.side(122 if action==(way,'b') else 123,left), dir=left, face=left, speed=16)
            play(g,[action]+[()]*16,'ground')
            assert g.r('ground') and g.r('py')==176, (action,g.info())
        for kind,dist in product((CRAWLER,BRUTE),range(14,33)):
            g = bench({}, px=ledge.side(40,left), dir=left, face=left)
            g.put(0,kind,ledge.side(40+dist,left),176,128,1-left)
            g.step(3)
            play(g,[(way,'b')]+[(way,)]*6+[()]*15,'px')
            eq(g.r('masks'),4,(kind,dist,left))


if __name__ == '__main__':
    g = arena(x=72)
    for gun,level,tier in [(12,7,0),(14,1,0),(14,2,1),(14,3,1),(14,4,1),(14,5,1),(14,6,2),(14,135,2),(8,7,0)]:
        take(g,gun,level)
        eq(g.r('heft'),tier)
    g.p.stop(save=False)
    for n in range(3):
        bench = loadout(n)
        motion(n,bench)
        kick(n,bench)
        landing(n,bench)
        safety(bench)
        paths,gaps = reach(bench)
        if n==0:
            expected,limits = paths,gaps
        else:
            for i,path in enumerate(paths):
                eq(path,expected[i],i)
            eq([k for k in gaps if gaps[k]!=limits[k]],[])
        bench({}).p.stop(save=False)
    print('PASS weight')
