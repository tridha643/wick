"""The menu gives back the eight tiles a gun keeps behind the health bar: WORK=<build> pause_tiles.py, from work/engine/tools."""
import os, sys
sys.path.insert(0, os.environ['WORK'] + '/work/pages')
from arms import *
import pages

own = slice(0x94A0, 0x9520)
for weapon in range(18) if len(sys.argv) < 2 else map(int, sys.argv[1:]):
    for tab in (False, True):
        g = equip(weapon, 0)
        g.w('glow', 9)
        g.put(0, BRUTE, g.r('px') + 65, 80, 240, 1)
        for t in range(40):
            g.hold('b')
            g.step()
        g.hold()
        g.step(90)  # The Dawn bow draws its beam in them, frame by frame.
        before = bytes(g.p.memory[0, own])
        pages.tap(g, 'start', 10)
        assert pages.page(g) == pages.MAP
        assert bytes(g.p.memory[0, own]) != before or not any(before), 'the menu needs these tiles too'
        if tab:
            pages.tap(g, 'right', 8)
        pages.tap(g, 'start', 12)
        eq(bytes(g.p.memory[0, own]), before, f'weapon {weapon}, tab {tab}')
        g.p.stop(False)
print('failed: 0')
