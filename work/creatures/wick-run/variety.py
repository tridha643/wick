"""How many different layouts an area really has, from 4,000 seeds spread over the range."""
import sys
from rig import *
rom, area, dash = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); g = Rig(rom); full = set(); rooms = set(); half = 0; tries = []; cost = []
def t():
    global half
    yield call('run_new_game')
    for i in range(4000):
        g.w('run_area', 0); g.w('abilities', dash); g.w('run_gates', 62); g.w16('run_seed', i * 40503 & 0xFFFF); g.w('run_step', 0); g.w('run_visited', 0); r = yield call('run_depart', a=area); tries.append(g.r('run_left')); cost.append(r.cycles // 4)
        n = [x for x in g.nodes() if x[1] != 255]; full.add((tuple(x[1] * 2 + x[2] for x in n), tuple(g.rs('run_plan', 3)))); rooms.add(tuple(x[1] for x in n))
g.run(t()); print(f'{rom:9} area {area} dash {dash}: {len(rooms)} orders of rooms, {len(full)} counting mirrors and side doors')
tries = sorted(160 - x for x in tries); cost.sort(); at = lambda l: [l[int(len(l) * q) - 1] for q in (.5, .9, .95, .99, 1)]
print('   looked at', at(tries), 'cycles', at(cost), 'gave up', g.r('run_canned'))
