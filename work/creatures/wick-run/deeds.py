"""Rewards, prices, oils, death, smoke, nights and the clock, one by one on the real machine code."""
from rig import *
import random, collections, sys
g = Rig(sys.argv[1] if len(sys.argv) > 1 else 'pool-all'); R = random.Random(5); passed = []
def ok(name, cond, *info):
    assert cond, (name, *info)
    if name not in passed: passed.append(name)
def fresh(area=1, **set_):
    yield call('run_new_game', d=R.randrange(256), e=R.randrange(256))
    g.w('run_opened', 1); g.w('run_runs', 1); g.w('run_met', 255); g.w('run_been', 62); g.w('run_area', 6); r = yield call('run_depart', a=0); assert r.carry
    for k, v in set_.items():
        if isinstance(v, int): g.w(k, v)
        else: g.ws(k, v)
    if area: g.w('run_gates', 62); r = yield call('run_depart', a=area); assert r.carry
def stand(kind, nth=0):
    "Moves to a node of this kind without walking, through the engine's own way in."
    n = [i for i, x in enumerate(g.nodes()) if x[0] == kind and x[1] != 0xFF][nth]
    g.w('run_node', n - 1 if n else 1); g.ws('run_exits', [n, 0xFF, 0xFF, 0xFF]); g.ws('run_locks', [0] * 4); f = g.r('run_fork'); keep = g.r('run_branch')
    r = yield call('run_go', a=0); assert r.carry and g.r('run_node') == n, kind
def go_(area): g.w('run_gates', 62); r = yield call('run_depart', a=area); assert r.carry
def test():
    # Purse arithmetic against Python.
    for _ in range(300):
        yield from fresh(0); have, more = R.choice([0, 7, 95, 999, 9990, R.randrange(10000)]), R.randrange(256)
        g.money('wax', have); greedy = R.random() < .5; g.ws('run_oil_mask', [128 if greedy else 0, 0])
        yield call('run_earn', a=more); ok('earning', g.digits('wax') == min(9999, have + more * (2 if greedy else 1)), have, more, greedy)
    price = [[60, 240, 400, 650], [100, 220, 380], [200], [150], [300], [180], [220], [350]]
    yield from fresh(0); g.money('run_bank', 9999); spent = 0
    for i, row in enumerate(price):
        for p in row:
            r = yield call('run_quote', a=i); ok('quotes', r.carry and f'{r.b:02x}{r.c:02x}' == f'{p:04}', i, p, r.b, r.c)
            g.money('run_bank', p - 1); r = yield call('run_upgrade', a=i); ok('too dear', not r.carry and r.a == 1 and g.digits('run_bank') == p - 1)
            left = R.randrange(9999 - p); g.money('run_bank', p + left); r = yield call('run_upgrade', a=i); ok('upgrades', r.carry and g.digits('run_bank') == left, i, p, left, g.digits('run_bank'))
        r = yield call('run_upgrade', a=i); ok('no more steps', not r.carry and r.a == 2); r = yield call('run_quote', a=i); ok('no more steps', not r.carry)
    ok('vessels', g.r('masks_max') == 9 and g.r('run_glow_max') == 15, g.r('masks_max'), g.r('run_glow_max'))
    ok('longer flares', g.r('run_flare_full') == 210)
    for a in (8, 255): r = yield call('run_upgrade', a=a); ok('no such upgrade', not r.carry)
    # The shop, at every step of a run.
    base = [25, 40, 55, 15, 50]
    for step in range(5):
        for item in range(5):
            while True:
                yield from fresh(1, run_step=step, run_up=[0, 0, 0, 1, 0], run_night=0)
                if 3 in g.rs('run_pays', 2): break
            yield from stand(CHANDLER); ps = g.rs('run_prices', 10); p = int(f'{ps[item*2]:02x}{ps[item*2+1]:02x}')
            ok('shop prices', p == int(base[item] * (4 / 3) ** step + .5), step, item, p); o = list(g.rs('run_offer', 4)); old = (g.r('blade'), g.r('ember'))
            ok('shelf', len(set(o[:3])) == 3 and not set(o[:3]) & set(old) and o[3] < 9)
            g.money('wax', p - 1); r = yield call('run_buy', a=item); ok('too dear', not r.carry and r.a == 1); g.money('wax', p + 3)
            r = yield call('run_buy', a=item); ok('buying', r.carry and g.digits('wax') == 3, item, r.a)
            now = (g.r('blade'), g.r('ember'))
            if item < 3: ok('buying', o[item] in now and r.a in old and r.a not in now and r.b == 1 and g.r('run_blade_level' if o[item] in range(8) else 'run_ember_level') == g.r('run_level'))
            if item == 4: ok('buying', g.r('run_oils') == o[3] and g.r16('run_oil_mask') == 1 << o[3])
            g.money('wax', 999); r = yield call('run_buy', a=item); ok('sold out', not r.carry and r.a == 2 and g.digits('wax') == 999)
            yield call('run_go', a=g.r('run_enter')); before = o
            r = yield call('run_go', a=[k for k in range(4) if g.rs('run_exits', 4)[k] != 0xFF and g.nodes()[g.rs('run_exits', 4)[k]][0] == CHANDLER][0])
            ok('shelf stays put', all(x == y for i, (x, y) in enumerate(zip(g.rs('run_offer', 4), before)) if i != [0, 1, 2, 9, 3][item]), before, list(g.rs('run_offer', 4)))
    # Oils: three at most, then one gives way.
    yield from fresh(1, run_oils=[0, 1, 2]); yield from stand(REST); yield call('run_claim', a=9); r = yield call('run_claim', a=0, b=9); 
    ok('hands full', not r.carry and r.a == 3 and g.r('run_reward') == 7); r = yield call('run_claim', a=1, b=1); ok('oil gives way', r.carry and g.rs('run_oils', 3)[1] == g.r('run_oils', 1) != 1 and g.r('run_reward') == 0)
    # Hurt: first hit, greed, last spark, each against a model.
    for _ in range(400):
        yield from fresh(1); m = R.randrange(512); g.ws('run_oil_mask', [m & 255, m >> 8]); ward = spent = 0
        for _ in range(4):
            hp, dmg = R.randrange(1, 10), R.randrange(1, 4); g.w('run_streak', 9)
            if m & 4 and not ward: want = hp; ward = 1; unhurt = 1
            else:
                want = max(0, hp - dmg * (2 if m & 128 else 1)); unhurt = 0
                if want == 0 and m & 256 and not spent: want = 1; spent = 1
            r = yield call('run_hurt', a=dmg, b=hp); ok('being hurt', r.a == want and r.zero == (want == 0) and g.r('run_streak') == (9 if unhurt else 0), m, hp, dmg, want, r.a)
    # Kills: fifth fills the glow, fifteen unhurt open a door, 24-bit count.
    yield from fresh(1); g.ws('run_oil_mask', [2, 0]); g.ws('run_kills', [250, 255, 0])
    for k in range(1, 21): r = yield call('run_kill'); ok('fifth kill', (r.a & 1) == (k % 5 == 0)); ok('unhurt streak', (g.r('run_prize') & 1) == (k >= 15))
    ok('kill count', list(g.rs('run_kills', 3)) == [14, 0, 1], list(g.rs('run_kills', 3)))
    # Unhurt ambush, once.
    for hurt in (0, 1):
        yield from fresh(1); yield from stand(AMBUSH)
        if hurt: yield call('run_hurt', a=1, b=5)
        r = yield call('run_clear'); ok('unhurt ambush', r.a == (0 if hurt else 15) and g.digits('wax') == r.a and g.r('run_outfits') == (1 if hurt else 3)); r = yield call('run_clear'); ok('paid once', r.a == 0)
    # The prize doors: under the time, streak, one weapon and one wax, each once.
    for t, quick in ((0, 1), (239, 1), (240, 0), (600, 0)):
        for streak in (0, 1):
            yield from fresh(1); g.w16('run_area_time', t); g.w('run_prize', streak); g.money('wax', 30); yield from stand(REST); ok('banked at rest', g.digits('run_bank') == 30 and g.digits('wax') == 0)
            got = []
            for door, open_ in ((0, quick), (1, streak), (2, 0)):
                r = yield call('run_open_prize', a=door); ok('prize doors', r.carry == bool(open_), t, door); 
                if r.carry: got.append(r.a); ok('prize weapon', r.a == 0xFF or r.a not in (g.r('blade'), g.r('ember')) and r.b == g.r('run_level'))
                r = yield call('run_open_prize', a=door); ok('prize once', not r.carry)
            if len(got) == 2: ok('one of each', (got[0] == 0xFF) != (got[1] == 0xFF)); ok('one of each', g.digits('wax') == 40)
    # Drops: always the first time, then about one in four, never what you hold.
    first = later = 0
    for _ in range(200):
        yield from fresh(1); w = R.choice([x for x in range(16) if x not in (0, 8)]); r = yield call('run_drop', a=w); ok('first drop', r.carry and r.a == w and r.b == g.r('run_level') and g.r16('run_found') >> w & 1)
        g.w('run_kills', R.randrange(128)); r = yield call('run_drop', a=w); later += r.carry; r = yield call('run_drop', a=0); ok('not what you hold', not r.carry); r = yield call('run_drop', a=0xFF); ok('no weapon', not r.carry)
    ok('later drops', 25 < later < 80, later)
    # Shards, start choice, bosses, outfits.
    yield from fresh(2, abilities=15); t = [i for i, x in enumerate(g.nodes()) if x[0] == TRIAL][0]
    for k in range(1, 21):
        g.ws('run_state', [0] * 16); yield from stand(TRIAL); r = yield call('run_claim'); assert r.carry; ok('shards', g.r('run_shards') == k % 4 and g.r('run_up') == min(4, k // 4), k)
    ok('shards become wax', g.digits('run_bank') == 40)
    for area, weapon, outfit in ((1, 5, 0), (2, 6, 3), (3, 14, 0), (4, 15, 4), (5, 7, 0)):
        yield from fresh(area, abilities=15, lit=30); yield from stand(BOSS); ok('burnt out', bool(g.r('run_outfits') & 32) == (area == 5)); g.ws('run_oil_mask', [0, 0]); r = yield call('run_boss'); ok('boss', r.carry and r.a == weapon and g.digits('wax') == 60, area, r.a); ok('boss outfit', not outfit or g.r('run_new_outfit') == outfit)
    yield from fresh(0, run_up=[0, 0, 1, 0, 0], run_found=[0x17, 1]); g.w('run_area', 6); yield call('run_depart', a=0)
    ok('start choice', g.r('run_reward') == 8 and set(g.rs('run_offer', 2)) <= {1, 2, 4} and g.r('run_offer') != g.r('run_offer', 1) and g.r('run_offer', 2) == 255, list(g.rs('run_offer', 3)))
    r = yield call('run_claim', a=1); ok('start choice', r.carry and r.a in (0, 8) and g.r('run_reward') == 0)
    for w in range(16):
        yield from fresh(1); old = (g.r('blade'), g.r('ember')); r = yield call('run_take', a=w, b=3); ok('right hand', (g.r('blade'), g.r('ember')) == ((w, old[1]) if w < 8 else (old[0], w)) and r.a == old[w > 7], w)
    yield call('run_new_game', d=7, e=7); ok('starts with Pin and Spark', (g.r('blade'), g.r('ember'), g.r16('run_found')) == (0, 8, 0x101)); at = g.sym['run_first_pool']
    # Banking 500 in all earns Beeswax.
    yield from fresh(1); g.money('run_banked', 480); g.money('wax', 19); yield from stand(REST); ok('beeswax', not g.r('run_outfits') & 4); yield from fresh(1); g.money('run_banked', 480); g.money('wax', 20); yield from stand(REST); ok('beeswax', g.r('run_outfits') & 4 and g.r('run_new_outfit') == 2)
    # Death, with and without the upgrade, in every area; then taking the smoke back.
    for _ in range(300):
        area = R.randrange(1, 6); keep = R.random() < .5; w = R.choice([0, 1, 9, 10, 55, 9999, R.randrange(10000)]); bank = R.choice([0, 9990, 100])
        yield from fresh(area, abilities=15, lit=30, run_up=[0, 0, 0, 0, int(keep)], blade=6, run_blade_level=2, ember=12, run_ember_level=4, run_blade_temper=33, run_blade_kills=4, run_ember_temper=6, run_ember_kills=7); g.money('wax', w); g.money('run_bank', bank); g.w16('run_time', 700); g.w('run_node', 3); old = list(g.rs('run_shelf', 14)); seed = g.r16('run_seed')
        yield call('run_die', a=17); half = w // 2 if keep else 0
        ok('death', g.digits('smoke_wax') == w - half and g.digits('run_bank') == min(9999, bank + half) and g.digits('wax') == 0, w, keep, g.digits('smoke_wax'), g.digits('run_bank'))
        ok('shelf of candles', list(g.rs('run_shelf', 16)) == [area * 16 + 3, 17] + old); ok('next candle', (g.r('run_area'), g.r('run_node'), g.r('blade'), g.r('ember'), g.r('run_blade_level'), g.r('run_step')) == (0, 0, 0, 8, 1, 0) and list(g.rs('run_oils', 3)) == [255] * 3); ok('time kept', g.r16('run_last_time') == 700 and g.r('run_total') + g.r('run_total', 1) * 256 == 700)
        ok('abilities stay', g.r('abilities') == 15 and g.r('lit') == 30)
        g.w('run_gates', 62); yield call('run_depart', a=area); yield from stand(LAMP); ok('smoke waits', g.r('run_smoke_here') == 1); g.money('wax', 5); g.ws('smoke_blade', [6, 2, 33, 4, 12, 4, 6, 7]) if list(g.rs('smoke_blade', 8)) == [6, 2, 33, 4, 12, 4, 6, 7] else ok('smoke keeps tempers', False, list(g.rs('smoke_blade', 8))); r = yield call('run_smoke'); ok('smoke beaten', g.digits('wax') == min(9999, w - half + 5) and g.r('run_smoke_area') == 0)
        ok('smoke gone', g.r('run_smoke_here') == 0)
    # Winning: nights open in turn, best time, percent.
    yield from fresh(5, abilities=15, lit=30)
    for night, time in ((0, 900), (1, 800), (2, 1000), (3, 850), (0, 990)):
        g.w('run_gates', 62); yield call('run_depart', a=5); g.w('run_night', night); g.w16('run_time', time); yield call('run_win')
        ok('nights open', g.r('run_nights') == min(3, night + 1) or night == 0, night, g.r('run_nights')); ok('on the shelf', g.r('run_shelf', 1) == 0xFE)
    ok('best time', g.r16('run_best') == 800 and g.r('run_wins') == 5); r = yield call('run_set_night', a=3); ok('nights', r.carry); r = yield call('run_set_night', a=4); ok('nights', not r.carry)
    yield from fresh(0); r = yield call('run_percent'); ok('percent', r.a == 4, r.a)
    yield from fresh(0, abilities=15, lit=30, run_found=[255, 255], run_outfits=63, run_up=[4, 3, 1, 1, 1, 1, 1, 1], run_wins=1, run_nights=3); r = yield call('run_percent'); ok('percent', r.a == 100, r.a)
    # Outfits skip what is locked.
    yield from fresh(0, run_outfits=0b100101); seq = []
    for step in (1, 1, 1, 255, 255): yield call('run_dress', a=step); seq.append(g.r('outfit'))
    ok('outfits', seq == [2, 5, 0, 5, 2], seq)
    # Hardship.
    for area in range(1, 6):
        for night in range(4):
            yield from fresh(area, abilities=15, lit=30, run_night=night); depth = [0, 0, 1, 1, 2, 3][area]
            ok('hardship', g.r('run_hits') == 4 + 2 * (depth + night) and g.r('run_level') == min(5, 1 + depth + [0, 1, 1, 2][night]) and g.r('run_heal') == [3, 4, 4, 5][night])
            h = R.randrange(1, 40); r = yield call('run_health', a=h); ok('health', r.a == min(255, h * g.r('run_hits')))
    for dmg in range(1, 9):
        for level in range(1, 6): r = yield call('run_power', a=dmg, b=level); ok('power', r.a == dmg * (3 + level))
    # The clock: 60 frames a second, stops at the top.
    yield from fresh(1); g.w('run_ticks', 0)
    for _ in range(600): yield call('run_tick')
    ok('clock', g.r16('run_time') == 10 == g.r16('run_area_time')); g.w16('run_time', 0xFFFF); g.w('run_ticks', 59); yield call('run_tick'); ok('clock', g.r16('run_time') == 0xFFFF)
    # Points: decimal sums against Python, the wax they are worth, and the shelf.
    bcd = lambda n, k=6: list(bytes.fromhex(f'{n:0{k}}')); un = lambda b: int(bytes(b).hex())
    for _ in range(400):
        yield from fresh(1); total, area = R.choice([0, 99, 999990, R.randrange(10**6)]), R.randrange(10**6); base, times = R.choice([10, 50, 100, 1000, R.randrange(10000)]), R.randrange(1, 19)
        g.ws('run_points', bcd(total)); g.ws('run_area_points', bcd(area)); b = bcd(base, 4); r = yield call('run_score', b=times, d=b[0], e=b[1])
        ok('points', un([r.c, r.d, r.e]) == base * times and un(g.rs('run_points', 3)) == min(999999, total + base * times) and un(g.rs('run_area_points', 3)) == min(999999, area + base * times), total, area, base, times)
    for _ in range(100):
        yield from fresh(1); n, w = R.choice([0, 99, 100, 999999, R.randrange(20000)]), R.randrange(300); g.ws('run_points', bcd(n)); g.ws('run_area_points', bcd(n)); g.money('wax', w); yield from stand(REST)
        ok('points buy wax', g.digits('run_bank') == min(9999, n // 100 + w) and un(g.rs('run_points_wax', 2)) == n // 100 and un(g.rs('run_area_points', 3)) == 0 and un(g.rs('run_points', 3)) == n, n, w)
    yield from fresh(0); shelf = []; best = 0; mark = None
    for k in range(120):
        n = R.randrange(3000 if k % 13 else 200000); g.ws('run_points', bcd(n)); yield call('run_win' if R.random() < .2 else 'run_die', a=3); shelf = [n] + shelf[:7]
        mark = 0 if n > best else None if mark is None or mark == 7 else mark + 1; best = max(best, n)
        ok('points on the shelf', [un(g.rs('run_shelf_points', 24)[i * 3:i * 3 + 3]) for i in range(len(shelf))] == shelf and un(g.rs('run_best_points', 3)) == best and g.r('run_shelf_best') == (255 if mark is None else mark), k)
        ok('points start again', un(g.rs('run_points', 3)) == 0)
    # Flares: every twelfth unhurt kill, a quarter of tough ones, never the one burning, ten seconds or fourteen.
    yield from fresh(1); seen = set()
    for k in range(1, 97): r = yield call('run_kill'); ok('twelfth kill', (r.b != 255) == (k % 12 == 0), k, r.b); seen.add(r.b)
    for k in range(8): yield call('run_kill')
    yield call('run_hurt', a=1, b=5)
    for k in range(1, 13): r = yield call('run_kill'); ok('being hurt starts the count again', (r.b != 255) == (k == 12), k)
    drops = collections.Counter(); hit = 0
    for k in range(3000):
        burning = R.choice([0, 1, 2, 3, 4, 255]); g.w('run_flare', burning); g.w('run_flare_kills', 0)
        if not k % 100: g.w16('run_seed', R.randrange(65536))
        r = yield call('run_kill', a=1); hit += r.b != 255; drops[r.b] += 1; ok('not the one burning', r.b == 255 or r.b < 5 and r.b != burning)
        r = yield call('run_drop_flare'); drops[r.a] += 1; ok('ambush flare', r.a < 5 and r.a != burning)
    ok('a quarter of tough ones', 650 < hit < 850, hit); ok('all five flares', all(500 < drops[i] < 1000 for i in range(5)), drops)
    for long_ in (0, 1):
        yield from fresh(1, run_up=[0] * 5 + [long_, 0, 0]); yield call('run_upgrade', a=99); g.w('run_flare_full', 210 if long_ else 150); g.w('run_ticks', 0)
        r = yield call('run_take_flare', a=5); ok('no such flare', not r.carry); r = yield call('run_take_flare', a=1); ok('take a flare', r.carry and g.r('run_flare') == 1); frames = 0
        while g.r('run_flare') != 255: yield call('run_tick'); frames += 1
        ok('flare time', frames == (840 if long_ else 600), frames)
    yield from fresh(1); yield call('run_take_flare', a=2); g.w('run_streak', 7)
    for k, want in ((1, 2), (2, 2), (3, 255)): r = yield call('run_hurt', a=3, b=2); ok('hard wax', r.a == 2 and not r.zero and g.r('run_flare') == want and g.r('run_streak') == 7, k)
    r = yield call('run_hurt', a=3, b=2); ok('hard wax', r.a == 0 and r.zero)
    for magnet, greed in ((0, 0), (0, 1), (1, 0), (1, 1)): yield from fresh(1); g.ws('run_oil_mask', [128 * greed, 0]); g.w('run_flare', 4 if magnet else 0); yield call('run_earn', a=7); ok('magnet doubles', g.digits('wax') == 7 * 2 ** (magnet + greed), magnet, greed)
    # Forge and tempers.
    for third in (0, 1):
        for _ in range(60):
            yield from fresh(1, run_up=[0] * 6 + [third, 0]); r = yield call('run_forge', a=0); ok('no forge here', not r.carry and r.a == 2); yield from stand(REST); lots = []
            for hand in (0, 1, 0): r = yield call('run_forge', a=hand); assert r.carry; lots.append(tuple(g.rs('run_cards', 3)))
            ok('cards stay the same', lots[0] == lots[2]); ok('two cards or three', (lots[0][2] != 255) == bool(third)); drops['same'] += lots[0] == lots[1]; [drops.update(['card %d' % c]) for c in lots[0][:2]]
            had = R.choice([0, 1, 128]); g.w('run_ember_temper', had); g.w('run_ember_level', R.choice([1, 5])); lv = g.r('run_ember_level'); r = yield call('run_forge', a=1); card = g.r('run_cards', 1); r = yield call('run_temper', a=1, b=3); ok('no such card', not r.carry)
            r = yield call('run_temper', a=1, b=1); ok('tempering', r.carry and g.r('run_ember_temper') == had | 1 << card and g.r('run_ember_level') == min(5, lv + 1)); r = yield call('run_temper', a=0, b=0); ok('one free use', not r.carry and r.a == 2 and g.r('run_forge_open') == 0)
    ok('every card turns up', all(drops['card %d' % i] > 10 for i in range(8)), drops); ok('blade and ember differ', drops['same'] < 20, drops['same'])
    yield from fresh(1, run_blade_temper=9); yield from stand(REST); r = yield call('run_temper', a=0, b=0); ok('two tempers at most', not r.carry and r.a == 3 and g.r('run_forge_open') == 1)
    yield from fresh(1, run_blade_temper=9, run_blade_level=3); r = yield call('run_take', a=6, b=2, c=0); ok('tempers go with the weapon', (r.a, r.b, r.c) == (0, 3, 9) and list(g.rs('blade', 3)) == [6, 2, 0]); r = yield call('run_take', a=0, b=3, c=9); ok('tempers go with the weapon', (r.a, r.b, r.c) == (6, 2, 0) and list(g.rs('blade', 3)) == [0, 3, 9])
    yield from fresh(1, run_blade_temper=2, run_ember_temper=4)
    for k in range(1, 31): r = yield call('run_kill'); ok('greedy', r.a == 4); r = yield call('run_kill', a=2); ok('hungry', r.a == (2 if k % 10 == 0 else 0), k, r.a)
    # Treasure of every kind, and the free first oil.
    seen = collections.Counter()
    for _ in range(300):
        yield from fresh(1); yield from stand(TREASURE); pay = g.r('run_reward'); seen[pay] += 1; ok('treasure', pay in (1, 4, 6, 10)); g.money('wax', 0); r = yield call('run_claim'); ok('treasure', r.carry and g.r('run_reward') == 0)
        ok('treasure', {1: g.r('blade') != 0 or g.r('ember') != 8, 4: g.r('run_oils') < 9, 6: g.r('run_shards') == 1, 10: g.digits('wax') == 30}[pay], pay)
    ok('treasure odds', 80 < seen[1] < 145 and 50 < seen[4] < 100 and 50 < seen[10] < 100 and 18 < seen[6] < 60, seen)
    for oil, start in ((0, 0), (1, 0), (0, 1), (1, 1)):
        yield from fresh(0, run_up=[0, 0, start, 0, 0, 0, 0, oil], run_found=[0x17, 1]); g.w('run_area', 6); yield call('run_depart', a=0)
        if oil: ok('first oil', g.r('run_reward') == 7 and g.r('run_offer', 1) < 9 and g.r('run_offer', 2) == 255); o = g.r('run_offer', 1); r = yield call('run_claim', a=1); ok('first oil', r.carry and g.r('run_oils') == o)
        ok('then the weapons', g.r('run_reward') == (8 if start else 0))
        if start: r = yield call('run_claim', a=0); ok('then the weapons', r.carry and g.r('run_reward') == 0)
        if oil: yield from go_(1); ok('first oil', g.r('run_oils') == o)
    # One new thing at a time: a whole first run, step by step.
    def go(area): g.w('run_gates', 62); r = yield call('run_depart', a=area); assert r.carry
    def prices():
        out = []
        for i in range(8): r = yield call('run_quote', a=i); out.append(r.carry)
        return out
    for trial in range(40):
        yield call('run_new_game', d=trial, e=9); ok('first run: 6 health', g.r('masks_max') == 6 and g.r('run_novice') == 1 and g.r('run_met') == 0)
        r = yield call('run_drop', a=1); ok('no weapon in the opening', not r.carry); g.w('run_area', 6); yield call('run_depart', a=0); yield call('run_depart', a=1); ok('Rootwell brings nothing yet', g.r('run_met') == 0 and g.r('masks_max') == 6)
        r = yield call('run_drop', a=1); ok('first weapon in Rootwell', r.carry); ok('first fork: weapon or wax', sorted(g.rs('run_pays', 2)) == [1, 10] and g.r('run_pays', 2) in (1, 10))
        for k in range(14): r = yield call('run_kill', a=1); ok('no flares yet', r.b == 255)
        r = yield call('run_drop_flare'); ok('no flares yet', r.a == 255); yield from stand(REST); g.w('run_prize', 3)
        ok('first rest: oils', g.r('run_met') == 1 and g.r('run_reward') == 7 and g.r('run_forge_open') == 0); r = yield call('run_open_prize', a=0); ok('no prize doors yet', not r.carry); r = yield call('run_temper', a=0, b=0); ok('no forge yet', not r.carry)
        ps = yield from prices(); ok('no cabinet yet', not any(ps)); r = yield call('run_upgrade', a=0); ok('no cabinet yet', not r.carry)
        yield call('run_save'); yield call('run_load'); ok('kept in the save', g.r('run_met') == 1 and sorted(g.rs('run_pays', 2)) == [1, 10])
        early = trial % 2
        if early:
            yield call('run_die', a=1); ok('first death: the cabinet', g.r('run_met') == 3 and g.r('masks_max') == 5 and g.r('run_novice') == 0); g.w16('run_found', 0x105); ps = yield from prices(); ok('cabinet shows what is known', ps == [True, True, True, False, True, False, False, True], ps)
            yield from go(1); ok('Rootwell again is not a second area', g.r('run_met') == 3 and sorted(g.rs('run_pays', 2)) == [1, 4]); yield from stand(REST)
        yield from go(2 + trial % 4 // 2); n = g.r('run_node'); ok('second area', g.r('run_met') & 0x7D == 0x1D and 3 not in g.rs('run_pays', 2) and 10 not in g.rs('run_pays', 2) and g.r('run_pays', 2) != 6)
        host = g.r('run_plan', 2); g.w('run_node', host); g.w('abilities', 15); yield call('run_go', a=9); yield from stand(g.nodes()[host][0], [i for i, x in enumerate(g.nodes()) if x[0] == g.nodes()[host][0] and x[1] != 255].index(host)); ok('no trials yet', g.r('run_exits', g.r('run_side')) == 0xFF); r = yield call('run_map', a=g.r('run_trial')); ok('no trials yet', not r.carry)
        r = yield call('run_kill'); ok('the first flare always drops', r.b == 1); r = yield call('run_kill'); ok('one a room', r.b == 255); yield from stand(FIGHT); r = yield call('run_kill'); ok('again until one is taken', r.b == 1); yield call('run_take_flare', a=1); yield from stand(LAMP); r = yield call('run_kill'); ok('then by luck and skill', r.b == 255)
        yield from stand(REST); g.w('run_prize', 1); r = yield call('run_open_prize', a=1); ok('forge and prizes', r.carry and g.r('run_forge_open') == 1); yield from go(4); ok('third area', g.r('run_met') & 0x7D == 0x7D)
        yield from stand(g.nodes()[g.r('run_plan', 2)][0], [i for i, x in enumerate(g.nodes()) if x[0] == g.nodes()[g.r('run_plan', 2)][0] and x[1] != 255].index(g.r('run_plan', 2))); ok('trials', g.r('run_exits', g.r('run_side')) == g.r('run_trial')); r = yield call('run_map', a=g.r('run_trial')); ok('trials', r.carry)
        drops['shop'] += 3 in g.rs('run_pays', 2)
        yield call('run_win' if early else 'run_die', a=1); ok('winning brings everything', g.r('run_met') == (255 if early else 254 | 1)); g.w16('run_found', 0x105); ps = yield from prices(); ok('whole cabinet', all(ps)); ok('normal health after the first run', g.r('masks_max') == 5)
    ok('chandlers from the third area', 10 < drops['shop'] < 32, drops['shop'])
    for w in [0, 1, 59, 119, 120, 121, 122, 199, 1200, 9999] + [R.randrange(400) for _ in range(40)]:
        yield call('run_new_game', d=w & 255, e=3); g.w('run_area', 1); g.money('wax', w); yield call('run_die', a=1); bank = max(60, w // 2)
        ok('first death fills the bank', g.digits('run_bank') == bank and g.digits('smoke_wax') == w - w // 2, w, g.digits('run_bank'), g.digits('smoke_wax')); r = yield call('run_upgrade', a=0); ok('first health step is in reach', r.carry and g.digits('run_bank') == bank - 60 and g.r('masks_max') == 6)
        g.w('run_area', 1); g.money('wax', w); yield call('run_die', a=1); ok('only the first', g.digits('run_bank') == bank - 60 and g.digits('smoke_wax') == w, w)
    sides = collections.Counter(); blades = set(range(8))
    for _ in range(200):
        yield from fresh(R.randrange(1, 5), abilities=15); lv = [R.randrange(1, 6), R.randrange(1, 6)]; g.w('run_blade_level', lv[0]); g.w('run_ember_level', lv[1])
        yield from stand(SHRINE); o = list(g.rs('run_offer', 4)); ok('shrine gives one', g.r('run_reward') == 1 and o[0] not in (0, 8, 255) and o[1:] == [255] * 3, o); weak = (o[0] in blades) == (lv[0] < lv[1]); sides[lv[0] != lv[1], weak] += 1; r = yield call('run_claim', a=0); ok('shrine gives one', r.carry and r.a in (0, 8) and g.r('run_reward') == 0)
    ok('mostly for the weaker hand', sides[True, True] > 2 * sides[True, False], sides)
    yield call('run_new_game', d=1, e=2); g.w('run_area', 5); yield call('run_win'); ok('winning brings everything', g.r('run_met') == 255 and g.r('masks_max') == 5)
    # First run ever: the opening, once.
    yield call('run_new_game', d=1, e=1); ok('opening', g.r('run_area') == 6 and g.r('run_kind') == OPENING); yield call('run_die', a=1); ok('opening once', g.r('run_area') == 0 and g.r('run_smoke_area') == 1)
g.run(test()); print(len(passed), 'behaviours hold:', ', '.join(passed))
