"""Check which openings and rewards the run offers on the built ROM."""
import io
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
os.environ['WORK'] = str(ROOT)
sys.path.insert(0, str(ROOT / 'work/engine/tools'))
sys.path.insert(0, str(ROOT / 'tools'))
from klib import FORK, G
from solve_rooms import load

SHUT = 255


def crossing():
    g = G(boot=150)
    g.crossing()
    for lamps in range(0, 32, 2):
        g.w('lit', lamps)
        g.walk(0)
        assert g.r('run_exits', 3) == 129
        assert g.r('run_exits', 2) == (130 if lamps & 4 else SHUT)
        assert g.r('run_exits', 1) == (1 if lamps & 24 else SHUT)
        if lamps & 24:
            g.walk(1)
            assert g.r('run_exits', 2) == (133 if lamps == 30 else SHUT)
            assert g.r('run_exits', 1) == 2
            g.walk(2)
            assert g.r('run_exits', 3) == (131 if lamps & 8 else SHUT)
            assert g.r('run_exits', 1) == (132 if lamps & 16 else SHUT)
    g.p.stop(save=False)
    print('Crossing exits agree with all 16 combinations of bosses')


def doors(area):
    g = G(boot=150)
    g.w('run_met', 255)
    g.w('abilities', 15)
    g.crossing(area)
    assert g.r('run_area') == area
    if area < 5:
        g.walk(g.r('run_fork'))
        a, b = g.r('run_leave'), g.r('run_side')
        signs = [g.r('run_signs', side) for side in (a, b)]
        assert 0 not in signs and signs[0] != signs[1], (area, signs)
        assert all(g.r('run_exits', side) != SHUT for side in (a, b))
        g.walk(g.r('run_fork') + 1)
    for index, kind in enumerate(('treasure', 'trial'), 1):
        node = g.r('run_plan', index)
        if node == SHUT:
            assert kind == 'trial' and area in (1, 5), (area, kind)
            continue
        need = g.r('run_lock_t' if index == 1 else 'run_lock_r')
        if area == 5:
            assert need == 8
        for abilities in (15 ^ need, 15):
            g.w('abilities', abilities)
            # Read at room load, before a fall can take him back through a floor exit.
            g.walk(node, wait=32)
            side = g.r('run_side')
            assert g.r('run_node') == node and side < 4, (area, kind, node, g.info())
            dest, sign = g.r('run_exits', side), g.r('run_signs', side)
            if need & ~abilities:
                assert (dest, sign) == (SHUT, 0), (area, kind, dest, sign)
            else:
                assert dest == g.r('run_' + kind) and dest != SHUT, (area, kind, dest)
    g.p.stop(save=False)
    print('Area', area, 'exits and signs agree with the run')


def doorway_rock():
    """Read collision from the ROM. Save both views of each fork if given a path."""
    g = G(boot=150)
    start = io.BytesIO()
    g.p.save_state(start)
    count = cells = 0
    for i, r in enumerate(load()):
        for flip in range(1 + int(r.mirror)):
            def turn(side):
                return side ^ flip if side < 2 else side

            start.seek(0)
            g.p.load_state(start)
            signs = [0] * 4
            if r.kind == FORK:
                signs[turn(r.leave)], signs[turn(r.side)] = 1, 10
            g.door(i, flip=flip, side=turn(r.enter) if r.enter < 4 else 0,
                   kind=r.kind, area=r.area, signs=signs)
            g.step(44)
            assert g.r('room') == i, (i, r.name, g.info())
            if r.kind == FORK:
                assert (g.r('room_w'), g.r('room_h')) == (10, 9)
                g.shot()
            for side in (0, 1):
                door = r.door(side)
                if not door:
                    continue
                x, y = door[0]
                edge = (r.w - 1) * turn(side)
                for row in range(max(0, y - 6), y):
                    if r.g[row][x] == '#':
                        assert g.r('cells', row * 16 + edge) == 0x82, (r.name, flip, side, row)
                        cells += 1
                count += 1
    if len(sys.argv) > 1:
        g.sheet(str(Path(sys.argv[1]).resolve()), cols=2, z=2)
    g.p.stop(save=False)
    print(count, 'side openings checked,', cells, 'rock cells with no grip')


def unused_walls():
    """Repaint the grid with rock instead of each opening. Compare pixels and palettes in video RAM."""
    from draw_rooms import quarter, scenery
    from proofs import screen_cells
    art = scenery()
    g = G(boot=150)
    start = io.BytesIO()
    g.p.save_state(start)
    sides = checked = 0
    for i, r in enumerate(load()):
        for flip in range(1 + int(r.mirror)):
            for side in range(4):
                door = [(x, y) for x, y in r.door(side) if r.g[y][x] == '.']
                if not door:
                    continue
                exits = [0] * 4
                exits[side ^ flip if side < 2 else side] = SHUT
                start.seek(0)
                g.p.load_state(start)
                g.door(i, flip=flip, side=4, exits=exits, kind=r.kind, area=r.area)
                g.step(40)
                assert g.r('room') == i, (i, r.name, flip, side)
                sides += 1
                grid = [list(row) for row in r.g]
                for x, y in door:
                    grid[y][x] = '#'
                if r.h == 8:
                    grid.append(['.' if c in '.-' else '#' for c in grid[-1]])
                for y, row in enumerate(grid):
                    for x, c in enumerate(row):
                        if c not in '#~' or not any(abs(x-u) + abs(y-v) <= 1 for u, v in door):
                            continue
                        edges = sum(1 << k for k, (u, v) in enumerate(((x,y-1),(x,y+1),(x-1,y),(x+1,y)))
                                    if 0 <= v < len(grid) and 0 <= u < r.w and grid[v][u] not in '#~=')
                        name = 'slick' if c == '~' else 'rock2' if (7*x + 5*y) % 3 == 0 else 'rock'
                        pixels, palette = art[r.area]['pieces'][name]
                        target = r.w - 1 - x if flip else x
                        got = screen_cells(g, 2*target, 2*y, 2, 2)
                        for q, (values, colour) in enumerate(got):
                            tile = quarter(pixels, edges, q ^ flip)
                            if flip:
                                tile = tile[:, ::-1]
                            assert (values, colour) == (tuple(tile.flat), palette), (i, r.name, flip, side, x, y, q, colour, palette)
                            checked += 1
    g.p.stop(save=False)
    print(sides, 'unused openings checked,', checked, 'tiles match unbroken walls')


def check_lights(g, r, flip, arrive, barred=False):
    from proofs import screen_cells
    for side in range(4):
        door = [(x, y) for x, y in r.door(side) if r.g[y][x] == '.']
        if not door:
            continue
        actual = side ^ flip if side < 2 else side
        x, y = door[-1]
        if flip:
            x = r.w - 1 - x
        # The two brightest pixels at the mouth of the beam, across the inner tile.
        q = actual if side < 2 else flip + (side - 2) * 2
        tile, palette = screen_cells(g, 2*x + q%2, 2*y + q//2, 1, 1)[0]
        lit = palette == 2 and all(tile[j] == 3 for j in range(64)
                                   if (j%8, 7-j%8, j//8, 7-j//8)[actual] < 2)
        assert lit == (actual != arrive and not barred), (r.name, flip, arrive, actual, lit, palette, tile)


def exit_lights():
    g = G(boot=150)
    start = io.BytesIO()
    g.p.save_state(start)
    rooms = load()
    count = 0
    for i, r in enumerate(rooms):
        for flip in range(1 + int(r.mirror)):
            for side in range(4):
                if not any(r.g[y][x] == '.' for x, y in r.door(side)):
                    continue
                start.seek(0)
                g.p.load_state(start)
                arrive = side ^ flip if side < 2 else side
                g.door(i, flip=flip, side=arrive, kind=r.kind, area=r.area, state=2)
                g.step(40)
                assert g.r('room') == i, (i, r.name, flip, side, g.info())
                check_lights(g, r, flip, arrive)
                count += 1
    # The Pit. Check the bars themselves, then let the last wave end.
    r = rooms[10]
    for flip in range(2):
        start.seek(0)
        g.p.load_state(start)
        g.door(10, flip=flip, side=flip, kind=r.kind, area=r.area)
        g.step(40)
        g.w('px', 100)
        g.w('py', 144)
        g.step(30)
        assert g.r('ambush')
        check_lights(g, r, flip, flip, barred=True)
        for x in (0, 15):
            assert g.r('cells', 0x70+x) == 0x85
            assert g.p.memory[0, 0x9800+14*32+2*x] == 157  # bars
        g.w('waves', 1)
        g.clear()
        g.w('wave_wait', 1)
        g.step(40)
        assert not g.r('ambush')
        check_lights(g, r, flip, flip)
    print(count, 'entrances dark with all other ways lit, combat bars shut and reopened')
    g.p.stop(save=False)


if __name__ == '__main__':
    crossing()
    for area in range(1, 6):
        doors(area)
    unused_walls()
    exit_lights()
    doorway_rock()
