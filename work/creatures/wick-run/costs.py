"""What the calls made during play cost, worst of many."""
from rig import *
import random, collections
g = Rig('pool-all'); R = random.Random(1); w = collections.Counter()
def do(n, **k):
    r = yield call(n, **k); w[n] = max(w[n], r.cycles // 4); return r
def test():
    for _ in range(300):
        yield from do('run_new_game', d=R.randrange(256), e=R.randrange(256)); g.w('run_opened', 1); g.w('run_runs', 1); g.w('abilities', 15); g.w('lit', 30); yield from do('run_die', a=2); g.w('run_met', 255); g.ws('run_up', [4, 3, 1, 1, 1, 1, 1, 1])
        g.w('run_gates', 62); yield from do('run_depart', a=R.randrange(1, 6))
        for _ in range(12):
            for n, k in (('run_kill', dict(a=R.randrange(4))), ('run_score', dict(b=R.randrange(1, 19), d=0x10)), ('run_hurt', dict(a=1, b=5)), ('run_earn', dict(a=R.randrange(9))), ('run_drop', dict(a=R.randrange(16))), ('run_drop_flare', {}), ('run_take_flare', dict(a=R.randrange(5))), ('run_forge', dict(a=1)), ('run_temper', dict(a=1, b=0)), ('run_take', dict(a=6, b=2)), ('run_map', dict(a=R.randrange(13))), ('run_health', dict(a=20)), ('run_power', dict(a=9, b=5)), ('run_tick', {}), ('run_clear', {}), ('run_claim', dict(a=0, b=0)), ('run_light', {})): yield from do(n, **k)
            yield from do('run_buy', a=R.randrange(5)); ways = [k for k in range(4) if g.rs('run_exits', 4)[k] != SHUT]
            if ways: yield from do('run_go' if g.rs('run_exits', 4)[ways[0]] < 128 else 'run_mark', a=ways[0])
        yield from do('run_save'); yield from do('run_load')
        g.w('run_night', 3); g.ws('wax', [9, 9, 9, 9]); yield from do('run_win'); yield from do('run_percent')
g.run(test()); print(dict(sorted(w.items(), key=lambda x: -x[1])))
