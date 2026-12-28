"""Rocket hammer on the ROM. From work/engine/tools run ./py ../../weapons/hammer.py."""
from sweeps import BANK, SYM, equip, CRAWLER, BRUTE, FLY, HAMMER, yard, tap, play, ledge, eq


def chamber(level, direction, step=0):
    g = yard(HAMMER, direction)
    g.w('run_blade_level', level)
    g.w('inv', 129)
    g.w('cut_next', step)
    g.w('chain_wait', 30)
    g.step(2)
    return g


def strikes(level, direction):
    side = lambda x: ledge.side(x, direction)
    for step in range(3):
        g = chamber(level, direction, step)
        for j, x in enumerate((80, 84, 88)):
            g.put(j, BRUTE if j == 2 else CRAWLER, side(x), 176, 240, 1-direction)
            g.a(j, 'open', 40)
        g.step(2)
        start = [g.a(j, 'x') for j in range(3)]
        rows = play(g, [('a',)] + [()]*4)
        assert g.a(0,'hits') < 240, (level, direction, step, 'late on a low crawler')
        rows += play(g, [()]*11)
        first = next(t for t,r in enumerate(rows) if r['cut'])
        active = next(t for t,r in enumerate(rows) if r['hit_on'])
        eq(active-first, (1,0,3)[step], 'frames to impact')
        assert all(g.a(j, 'hits') < 240 for j in range(3)), (level, direction, step)
        eq((g.a(2,'x'),g.a(2,'y')), (start[2],176), 'heavy stays put')
        if step == 0:
            assert max(g.a(j,'y') for j in range(2)) < 176
        g.p.stop(False)


def wall(level, direction):
    side = lambda x: ledge.side(x, direction)
    g = chamber(level, direction, 1)
    for row in range(1, 12):
        g.w('cells', 128, row*16 + (7 if direction else 8))
    for j, x in enumerate((80, 107, 144)):
        g.put(j, CRAWLER, side(x), 176, 240, 1-direction)
        g.a(j, 'open', 40)
    # Above the path of the flying body, in range only of the wall blast.
    g.put(3, FLY, side(110), 156, 240, 1-direction)
    g.a(3,'open',60)
    g.step(2)
    play(g, [('a',)] + [()]*23)
    eq(g.a(3,'hits') < 240, level >= 5, 'wall explosion')
    assert g.a(1,'hits') < 240, 'batted creature struck the next one'
    eq(g.a(2,'hits'), 240, 'no hit through a wall')
    assert 96 <= side(g.a(0,'x')) <= 112
    assert (g.a(0,'hits') < 208) == (level >= 3)
    g.p.stop(False)


def air(level, direction):
    g = chamber(level, direction)
    g.w("layout",0)
    g.step(2)
    ceiling = 8*16
    for x in range(16):
        g.w('cells', 128, ceiling+x)
    g.put(0, CRAWLER, ledge.side(80,direction), 176, 240, 1-direction)
    g.a(0,'open',40)
    g.step(2)
    rows = play(g, [("up","b")] + [()]*22)
    assert min(r['py'] for r in rows) < 176
    assert g.a(0,'hits') < 208 and g.a(0,'y') >= ceiling+16
    g.step(32)
    eq(g.a(0,'y'),176,'free to fall after a crush')
    g.p.stop(False)
    g = chamber(level, direction)
    g.w("layout",0)
    g.step(2)
    rows = play(g, ([("up","b")]+[()]*22)*4)
    assert 104 <= min(r['py'] for r in rows) < 140, 'no free third jump'
    g.p.stop(False)
    g = chamber(level, direction)
    g.w("layout",0)
    g.step(2)
    play(g, [("a",)]*16)
    rows = play(g, [("down","b")]+[()]*14)
    assert rows[-1]['ground'] and any(r['hit_on'] for r in rows)
    g.p.stop(False)


def cancels(direction):
    for step in range(3):
        for jump in (False, True):
            g = chamber(7, direction, step)
            keys = [('a',), ()] + ([('up',), ()] if jump else tap(direction,None,frames=4))
            rows = play(g, keys)
            end = rows[-1]
            assert any(r['cut'] for r in rows)
            assert not end['cut'] and not end['hit_on'] and not g.r('forge_age'), rows
            assert not end['ground'] if jump else end['dash_time']
            g.p.stop(False)


def fronts(level, step, reach):
    g = chamber(level, 0, step)
    g.w('px',120)
    for j, x in enumerate((120-reach,120+reach)):
        g.put(j, BRUTE, x, 176, 240, j)
        g.a(j,'open',60)
    g.step(2)
    play(g,[('a',)]+[()]*24)
    assert all(g.a(j,'hits')<240 for j in range(2)), (level, step, reach)
    eq(g.r('forge_age'), 0, 'end of fire')
    g.p.stop(False)


def ride_art(level, direction):
    g = chamber(level, direction)
    for keys in tap(direction, hold=26):
        g.hold(*keys)
        g.step()
        if 0 < g.r('cut') < 6:
            oam = g.p.memory[0xc000:0xc000+g.r('oam_i')]
            rows = [y for y in oam[::4] if y]
            assert any(218 <= tile < 240 for tile in oam[2::4])
            assert max(sum(y <= t < y+16 for y in rows) for t in rows) <= 10, (level,direction,g.r('arm_arc'),rows)
    g.p.stop(False)


def ride(level, direction):
    g = chamber(level, direction)
    side = lambda x: ledge.side(x, direction)
    for y in range(1,12):
        g.w('cells',128,y*16+(8 if direction else 7))
    for j,x in enumerate((84,92,96,128)):
        g.put(j,CRAWLER,side(x),176,240,1-direction)
        g.a(j,'open',80)
    g.step(2)
    rows = play(g,tap(direction,1,28))
    assert all(side(r['px']) < 112 for r in rows)
    for j in range(3):
        assert 88 <= side(g.a(j,'x')) <= 96 and g.a(j,'hits') < 208, (level,direction,j,g.a(j,'x'),g.a(j,'hits'))
    eq(g.a(3,'hits'),240,'ride through wall')
    g.p.stop(False)


def visible(level,direction,quake=False):
    # The same three neighbours as in the film. Read the displayed row
    # from the DMA cache and run the PPU's first-ten test on each line.
    g = equip(HAMMER,direction)
    g.w('run_blade_level',level)
    x = 100 if direction else 60
    g.w('px',x)
    g.step(68)
    for j,dx in enumerate((24,37,57)):
        g.put(j,CRAWLER,x+(1-2*direction)*dx,80,180,1-direction)
        g.a(j,'open',50)
    g.step(4)
    if quake:
        g.w('cut_next',2)
        g.w('chain_wait',30)
    keys = [('a',),()]*(1 if quake else 27)
    missing = 0
    worst = 0
    for t,buttons in enumerate([()]*6 + keys + [()]*30):
        g.hold(*buttons)
        g.w('inv',129)
        g.step()
        m = g.p.memory
        # The head, and its fire in one part or two.
        expected = set()
        for slot,tile,rows,end in ((12,218,'rocket_rows','rocket_burns'),(0,200,'rocket_burns','rocket_end_bank'),(6,206,'rocket_burns','rocket_end_bank')):
            p = g.r('pictures',slot)+256*g.r('pictures',slot+1)
            if slot == 6 and not m[BANK[rows],first+6]: continue
            assert SYM[rows] <= p < SYM[end], (slot,hex(p))
            first = p
            expected.update(range(tile,tile+2*m[BANK[rows],p+3],2))
        o = m[0xfe00:0xfea0]
        blocked = set()
        for j in range(0,160,4):
            y,_,tile,_ = o[j:j+4]
            if not y or tile not in expected: continue
            expected.remove(tile)
            if any(sum(a<=line<a+16 for a in o[:j:4])>=10 for line in range(y,y+16)):
                blocked.add(tile)
        missing = missing+1 if blocked or expected else 0
        worst = max(worst,missing)
        assert missing<=2,(level,direction,t,g.r('cut'),p,expected,blocked)
    g.p.stop(False)
    return worst


def exhaust(level, direction):
    "the big fire: on the wall or in the top of the floor, never through anything solid, and everything back afterwards"
    g = chamber(level, direction)
    for row in range(1, 12):
        g.w('cells', 128, row*16 + (7 if direction else 8))
    m = g.p.memory
    solid = {i for i in range(1024) if m[1,0xD000+i] >= 128}
    changed = set()
    kinds = {}
    for t in range(100):
        g.hold('a') if t%2 == 0 and t < 56 else g.hold()
        g.w('inv',129)
        g.step()
        cells = {i for i in range(1024) if 82 <= m[0,0x9800+i] < 128 and m[1,0x9800+i]&15 == 6}
        for i in cells & solid:
            assert i//32 == 24 and i-32 not in solid, ('fire in the stone',level,direction,t,divmod(i,32))
        if cells: k = (g.r('fi_kind')-128)%6; kinds[k] = max(kinds.get(k,0),len(cells))
        changed |= cells
    eq(sorted(kinds),[0,1,2],'arc, cone and burst')
    assert min(kinds.values()) >= 10, kinds
    for i in changed:
        for bank in (0,1):
            eq(m[bank,0x9800+i],m[1,0xD000+bank*1024+i],'room restored')
    g.p.stop(False)
    return kinds


if __name__ == '__main__':
    for level in (1,3,5,7):
        for d in (0,1):
            strikes(level,d)
            wall(level,d)
            air(level,d)
            ride(level,d)
            ride_art(level,d)
            print('cells',exhaust(level,d))
            print('hidden',level,d,visible(level,d),flush=True)
        print('ok', level, flush=True)
    for d in (0,1):
        cancels(d)
        print('hidden Quake',d,visible(131,d,True),flush=True)
    fronts(131,0,56)
    fronts(131,2,56)
    fronts(7,2,96)
    fronts(135,2,96)
    print('ok cancels, Quake and both ram fronts')
