"""Saves at every doorway of a run, and after each one starts a cold machine that has only the battery."""
from rig import *
one = Rig('pool'); kept = []; look = 'run_area run_node run_room run_flip run_arrive run_reward abilities run_step'.split()
def facts(g): return [g.r(n) for n in look] + [bytes(g.rs('run_exits', 4)), bytes(g.rs('run_nodes', 120)), bytes(g.rs('t_masks', 34))]
def walk():
    yield call('run_new_game', d=7, e=7); g = one
    for step in range(60):
        g.ws('t_masks', [step + 1] * 34); yield call('run_save'); kept.append((bytes(g.p.memory[0, 0xA000:0xA400]).ljust(8192, b"\xff"), facts(g)))
        if g.r('run_area') == 0: r = yield call('run_depart', a=1); continue
        yield call('run_claim', a=0, b=0)
        if g.r('run_kind') == BOSS: yield call('run_light')
        if g.r('run_area') == 5 and g.r('run_kind') == BOSS: return
        r = yield (call('run_go', a=g.r('run_leave')) if g.r('run_leave') < 4 else call('run_depart', a=0)); assert r.carry
one.run(walk()); one.p.stop(save=False)
for ram, want in kept:
    two = Rig('pool', ram)
    def load(): r = yield call('run_load', d=1, e=2); assert r.carry
    two.run(load()); assert facts(two) == want; two.p.stop(save=False)
print(len(kept), 'doorways from the opening to area', kept[-1][1][0], 'each restarted cold in the right room')
