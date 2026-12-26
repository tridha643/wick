"""From root with WORK=$PWD PYTHONPATH=work/engine/tools. Aim forward for 600 frames.
Keep every gun at the same range. Reset glow, pin the target, count actual HP lost.
The moving brute paces 20-60 px in front. The yard husk keeps its guard and vulnerability rules.
"""
from arms import *


def damage(i, case):
    g = equip(i)
    boss = case == 'husk'
    if boss:
        g.goto(YARD, 100, 144)
        g.w('layout', 1)
    xs = (16, 30, 44, 58) if case in ('four', 'line') else (24,)
    if not boss:
        for j, x in enumerate(xs):
            g.put(j, BRUTE, 72+x, 80, 240, 1)
    g.step(4)
    lost = [0]
    m = g.p.memory
    def count(_):
        for j in range(len(xs)):
            a = SYM['boss_hp'] if boss else 0xc400 + 16*j + F['hits']
            lost[0] += 240 - m[a]
            m[a] = 240
    g.p.hook_register(BANK['camera'], SYM['camera'], count, None)
    for t in range(600):
        g.w('px', 100 if boss else 72)
        g.w('push', 0)
        g.w('inv', 129)
        g.w('glow', 9)
        if boss:
            g.w('boss_x', 124)
            g.w('boss_y', 176)
            g.w('boss_dir', 1)
        else:
            for j, x in enumerate(xs):
                if case == 'pace':
                    x = 20 + abs(40 - t%80)
                y = 54 if case == 'four' and j%2 else 80
                for n,v in [('x',72+x),('y',y),('state',0),('dir',1),('rest',200),('knock',0),('open',120)]:
                    g.a(j,n,v)
        if i < 8:
            g.hold('a') if t%2 == 0 else g.hold()
        else:
            g.hold('b')
        g.step()
    g.p.stop(save=False)
    return lost[0]/Q/10


if __name__ == '__main__':
    for i in map(int,sys.argv[1:] or [2,*range(8,16)]):
        print(i, *[damage(i,c) for c in ('one','four','pace','husk','line')],flush=True)
