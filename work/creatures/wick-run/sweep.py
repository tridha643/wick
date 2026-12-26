"""Builds every area from every one of the 65,536 seeds and times it."""
import sys, collections
from rig import *
from seeds import Check, Bad
def main(area, dash, lo, hi, rom):
    g = Rig(rom); c = Check(g, set(range(16))); worst = []; bad = collections.Counter(); shops = collections.Counter(); hist = collections.Counter(); picks = collections.Counter()
    def t():
        yield call('run_new_game'); 
        for seed in range(lo, hi):
            g.w('run_area', 0); g.w('abilities', dash | 14 * (area > 1)); g.w('run_gates', 62); g.w16('run_seed', seed); g.w('run_visited', 0); g.w('run_step', 0); met = 255 if dash or area > 1 else 0; g.w('run_met', met); g.w('run_been', 62 if met else 0); c.knew = met
            r = yield call('run_depart', a=area); worst.append((r.cycles // 4, seed)); hist[r.cycles // 4 // 10000] += 1
            if seed % 8 == 0:
                try: c.area(area, set(), 'flat' not in rom)
                except Bad as x: bad[str(x)] += 1
            else: c.n['canned'] += g.r('run_canned')
            shops[tuple(g.rs('run_pays', 2))] += 1; picks[g.p.memory[g.sym['run_nodes'] + 9]] += 1
    g.run(t()); worst.sort(); return area, dash, worst[-1], worst[len(worst) // 2][0], dict(bad), c.n['canned'], dict(shops), dict(hist), dict(picks), len(c.orders)
if __name__ == '__main__':
    from multiprocessing import Pool
    rom, step = sys.argv[1], int(sys.argv[2]); jobs = [(a, d, k * 65536 // 8, k * 65536 // 8 + 8192 // step, rom) for a, d in ((1, 0), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1)) for k in range(8)]
    with Pool(6) as p: out = p.starmap(main, jobs)
    for i in range(0, len(out), 8):
        rs = out[i:i + 8]; add = lambda k: dict(sorted(sum((collections.Counter(r[k]) for r in rs), collections.Counter()).items()))
        print('area', rs[0][0], 'dash', rs[0][1], 'worst', max(r[2] for r in rs), 'median', rs[0][3], 'bad', add(4), 'canned', sum(r[5] for r in rs), 'pays', add(6), 'x10k', add(7), 'second room', add(8))
