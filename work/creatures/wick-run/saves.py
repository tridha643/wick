"""The battery: round trips, power lost before every single write, and every wrong bit."""
from rig import *
import random, sys
g = Rig('pool-all'); R = random.Random(9); m = g.p.memory; pokes = []; trace = [False]
SIZE = g.sym['run_save_bytes']; SAVED = g.sym['run_saved_end'] - g.sym['run_saved']; ALL = g.sym['run_memory_end'] - g.sym['run_saved']
def sram(): return bytes(m[0, 0xA000:0xA400])
def put(b): m[0, 0xA000:0xA400] = list(b)
def poke(_):
    if trace[0]: pokes.append(sram())
g.p.hook_register(g.far, g.sym['rx_poke'], poke, None)
def state(): return bytes(g.rs('run_saved', SAVED)) + bytes(g.rs('t_masks', 34))
def answers():
    skip = {'run_ticks', 'run_points_wax', 'run_cards', 'run_dust', 'run_rng', 'run_hurt_here', 'run_warded', 'run_new_outfit', 'run_came', 'run_index', 'run_swap', 'run_digits', 'run_prices', 'run_slot', 'run_first', 'run_many', 'run_want', 'run_deny', 'run_ask', 'run_match', 'run_left', 'run_row', 'run_cursor', 'run_used'}
    names = 'run_kind run_room run_flip run_enter run_leave run_side run_exits run_locks run_signs run_reward run_offer run_hits run_pain run_level run_heal run_smoke_here run_gates run_options masks_max run_glow_max run_oil_mask run_flare_full run_forge_open run_novice run_plan run_pays run_list run_nodes'.split()
    size = dict(run_exits=4, run_locks=4, run_signs=4, run_offer=4, run_options=2, run_oil_mask=2, run_plan=3, run_pays=3, run_list=16, run_nodes=128)
    return {n: bytes(g.rs(n, size.get(n, 1))) for n in names if n != 'run_pays' or g.r('run_fork') != 0x80}
def wipe(): g.ws('run_saved', [R.randrange(256) for _ in range(ALL)]); g.ws('t_masks', [R.randrange(256)] * 34)
def wander():
    "Somewhere in the middle of some run."
    yield call('run_new_game', d=R.randrange(256), e=R.randrange(256)); g.w('run_opened', 1); g.w('run_runs', 1); g.w('run_met', R.choice([0, 3, 255, R.randrange(256)])); g.w('run_been', R.choice([0, 2, 62])); g.ws('run_up', [R.randrange(5), R.randrange(4), 1, 1, 1, R.randrange(2), R.randrange(2), R.randrange(2)]); g.w('abilities', R.choice([0, 1, 3, 15])); g.w('lit', 30); g.w16('run_found', R.randrange(65536) | 0x101); yield call('run_die', a=3)
    g.money('wax', R.randrange(10000)); g.money('run_bank', R.randrange(10000))
    if R.random() < .1: return
    g.w('run_gates', 62); yield call('run_depart', a=R.randrange(1, 6))
    for _ in range(R.randrange(14)):
        yield call('run_score', b=R.randrange(1, 19), d=0x10); yield call('run_take_flare', a=R.randrange(5)); yield call('run_temper', a=R.randrange(2), b=0)
        r = yield call('run_claim', a=0, b=0); yield call('run_boss' if g.r('run_kind') == BOSS else 'run_clear')
        if g.r('run_kind') == BOSS: yield call('run_light')
        ways = [k for k in range(4) if g.rs('run_exits', 4)[k] != SHUT]
        if ways: yield call('run_go', a=R.choice(ways))
def test():
    longest = 0; shape = 0
    for _ in range(400):
        yield from wander(); g.ws('t_masks', [R.randrange(1, 10) for _ in range(34)]); r = yield call('run_save'); longest = max(longest, r.cycles // 4); was, said = state(), answers(); wipe()
        r = yield call('run_load'); assert r.carry and state() == was; now = answers(); assert now == said, [k for k in said if said[k] != now[k]]; shape += 1
    print(shape, 'saves came back byte for byte with the same rooms, doors and offers; a save takes', longest, 'M-cycles; loading', r.cycles // 4)
    cuts = 0
    for trial in range(6):
        yield from wander(); yield call('run_save'); old = state()
        yield call('run_kill'); yield call('run_go', a=[k for k in range(4) if g.rs('run_exits', 4)[k] != SHUT][0]); g.ws('t_masks', [R.randrange(256) for _ in range(34)])
        pokes.clear(); trace[0] = True; yield call('run_save'); trace[0] = False; new = state(); shots = pokes[:] + [sram()]; assert len(shots) == SIZE + 2 + 1 or len(shots) > SIZE, (len(shots), SIZE)
        seen = []
        for k, shot in enumerate(shots):
            put(shot); wipe(); r = yield call('run_load'); assert r.carry, ('lost everything', k); s = state(); assert s in (old, new), ('neither save', k); seen.append(s == new); cuts += 1
        assert seen == sorted(seen) and seen[-1] and not seen[-2], 'the new save counts only once whole'
    print(cuts, 'power cuts, one before every write: always the old save or the new one')
    # The same on the first save ever, over rubbish, and while erasing.
    for trial in range(3):
        put(bytes(R.randrange(256) for _ in range(1024))); r = yield call('run_load', d=1, e=trial); assert not r.carry and g.r('run_area') == 6 and g.r16('run_found') == 0x101
        pokes.clear(); trace[0] = True; yield call('run_save'); trace[0] = False; new = state()
        for k, shot in enumerate(pokes[:] + [sram()]): put(shot); wipe(); r = yield call('run_load'); assert r.carry == (k == len(pokes)) and (not r.carry or state() == new), k
    yield from wander(); yield call('run_save'); old1 = state(); yield call('run_kill'); yield call('run_save'); old2 = state(); pokes.clear(); trace[0] = True; yield call('run_new_game'); trace[0] = False; new = state()
    for shot in pokes[:] + [sram()]: put(shot); wipe(); r = yield call('run_load'); assert not r.carry or state() in (old1, old2, new)
    print('first save over rubbish, and erasing: never half a game')
    # Every single wrong bit in the newer copy, then rubbish in random places of both.
    yield from wander(); yield call('run_save'); old = state(); yield call('run_kill'); yield call('run_save'); new = state(); good = sram(); at = 0 if g.r('run_count') % 2 == 0 else 512; flips = 0
    for byte in range(SIZE):
        for bit in range(8):
            b = bytearray(good); b[at + byte] ^= 1 << bit; put(b); wipe(); r = yield call('run_load'); assert r.carry and state() == old, (byte, bit); flips += 1
    wrong = 0
    for _ in range(3000):
        b = bytearray(good)
        for half in (0, 512):
            for _ in range(R.randrange(1, 9)): b[half + R.randrange(SIZE)] = R.randrange(256)
        put(b); wipe(); r = yield call('run_load'); wrong += bool(r.carry and state() not in (old, new))
    print(flips, 'single wrong bits: always the older copy; rubbish in both copies 3000 times:', wrong, 'bad loads')
    put(good); r = yield call('run_load'); assert state() == new
    # Count wraps round.
    for _ in range(300): yield call('run_kill'); yield call('run_save'); new = state(); wipe(); r = yield call('run_load'); assert state() == new
    print('300 saves in a row across the wrap of the count: always the newest')
    for i in range(0xFF80, 0xFFFE): m[i] = 0xC3
    for _ in range(60): yield from wander(); yield call('run_die', a=2); yield call('run_load'); yield call('run_win')
    low = min(i for i in range(0xFF80, 0xFFFE) if m[i] != 0xC3); print('deepest stack', 0xFFFE - low, 'bytes, counting the 2 of the call')
g.run(test()); b = io.BytesIO(); 
