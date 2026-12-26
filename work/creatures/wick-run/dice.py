"""The generator in the machine against the model whose full period is proven by its matrix."""
from rig import *
def step(x, y, z, w): t = x ^ (x << 3 & 255); return y, z, w, w ^ (w >> 2) ^ t ^ (t >> 5)
cols = [int.from_bytes(bytes(step(*(1 << i).to_bytes(4, 'big'))), 'big') for i in range(32)]
def ap(A, v): 
    r = 0
    for i in range(32): r ^= A[i] if v >> i & 1 else 0
    return r
def power(M, e):
    R = [1 << i for i in range(32)]
    while e:
        if e & 1: R = [ap(M, b) for b in R]
        M = [ap(M, b) for b in M]; e >>= 1
    return R
N = 2 ** 32 - 1; one = [1 << i for i in range(32)]
assert power(cols, N) == one and all(power(cols, N // q) != one for q in (3, 5, 17, 257, 65537)); print('the model visits all 2^32-1 states')
g = Rig('run'); seen = []
g.p.hook_register(g.far, g.sym['rx_random'], lambda _: seen.append(tuple(g.rs('run_rng', 4))), None)
def t():
    yield call('run_new_game')
    for s in range(200): g.w16('run_seed', s * 257); g.w('run_area', 0); g.w('run_gates', 62); yield call('run_depart', a=1)
g.run(t()); follow = sum(b == step(*a) for a, b in zip(seen, seen[1:])); starts = sum(s[3] == 0x6D for s in seen)
print(len(seen), 'rolls,', follow, 'follow the model and', len(seen) - 1 - follow, 'restart the dice'); assert len(seen) - 1 - follow <= starts
