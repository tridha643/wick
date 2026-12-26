"""Run 'sim' on the host, or 'curve', 'cap', 'shops', 'stands' with the engine proof environment.
The ROM fixtures supply doors, earnings and unlocks. Purchases use the actual menus.
Replay each recording separately from New Game.
    work/playthrough/run --replay work/power/loft.keys
    work/playthrough/run --replay work/power/cabinet.keys
"""
import sys

# Net wax and points across completed areas, purse at death, recover previous smoke.
# The first purse is from retry.keys. The rest are examples, not eight recorded runs.
runs = [(0, 0, 165, False), (0, 0, 38, False), (93, 2000, 52, True),
        (115, 2800, 65, False), (112, 2400, 87, True), (228, 5400, 80, True),
        (244, 6000, 103, True), (369, 8300, 35, True)]
early = [(0, 0, n, False) for n in (70, 85, 95, 115, 140)]
empty = [(0, 0, 0, False)]*13
prices = [(140, 220, 320), (60, 120, 180), (120,), (100,), (60,), (140,), (150,), (200,)]
# The example meets flares and the forge on the first successful run
# through Rootwell, the chandler on the third. No unlocks for empty runs.
rests_needed = [0, 0, 0, 3, 0, 1, 1, 1]


def simulate(attempts, percent=100):
    bank = smoke = rests = 0
    levels = [0]*8
    for death, (wax, points, purse, recover) in enumerate(attempts, 1):
        if wax:
            rests += 1
        income = wax*percent//100 + points*percent//10000 + (smoke if recover else 0)
        purse = purse*percent//100
        kept = purse//2 if death == 1 or levels[4] else 0
        bank += income + (max(60, kept) if death == 1 else kept)
        smoke = purse - kept
        bought = []
        while True:
            choices = {i: prices[i][levels[i]] for i in [0,4,1,2,7,5,6,3]
                       if rests >= rests_needed[i] and levels[i] < len(prices[i])}
            if not bought:
                gap = min(choices.values(), default=0) - bank
                credit = gap if 0 < gap <= 60 else 0
                bank += credit
                available = bank
            item = next((i for i in choices if choices[i] <= bank), None)
            if item is None:
                break
            bank -= choices[item]
            levels[item] += 1
            bought.append(item)
        print(death, income, purse, credit, available, bought, bank, sum(levels))
        yield available, bought, bank, levels.copy(), smoke


if __name__ == '__main__' and sys.argv[1:] == ['sim']:
    print('death, rest, purse, credit, bank, purchases, left, steps')
    for percent in (100, 65):
        print(percent, '% of example earnings')
        list(simulate(runs, percent))
    for label, attempts, count in [('no rests', early, 4), ('empty', empty, 2)]:
        print(label)
        assert sum(list(simulate(attempts))[-1][3]) == count
    sys.exit()

from proofs import G, K, SYM, REST, FIGHT, LAMPS, SMOKE, CHANDLER, WEAPON, beat, die, eq, ram, rootwell, stand_at


def put(g, name, wax):
    for i, digit in enumerate(f'{wax:04}'):
        g.w(name, int(digit), i)


def node(g, kind):
    return next(i for i in range(16) if g.r('run_nodes', 8*i) == kind)


def tap(g, key):
    g.p.button(key, delay=2)
    g.step(20)


def gifts(g, page):
    return [i for i in g.find(K['gift']) if g.m(0xdd02+16*i) == page]


def buy(g, items):
    eq(g.p.memory[SYM['pg_id']], 9)
    for item in items:
        for _ in range(8):
            if g.p.memory[SYM['pg_choice']] == item:
                break
            tap(g, 'right')
        eq(g.p.memory[SYM['pg_choice']], item)
        tap(g, 'a')
        eq(g.p.memory[SYM['pg_note']], 4)
    tap(g, 'b')


def losses(attempts):
    g = rootwell()
    for n, ((wax, points, purse, recover), expected) in enumerate(zip(attempts, simulate(attempts)), 1):
        if n > 1:
            g.crossing(1)
        if recover:
            owed = g.wax('smoke_wax')
            g.walk(node(g, LAMPS))
            beat(g, g.find(SMOKE)[0])
            eq(g.wax(), owed)
        if wax:
            # Aggregate the completed areas at a single rest. Points include smoke kills.
            put(g, 'wax', g.wax()+wax)
            for i in range(3):
                g.w('run_area_points', int(f'{points:06}'[2*i:2*i+2], 16), i)
            before = g.wax('run_bank') + g.wax()
            g.walk(node(g, REST))
            eq((g.wax(), g.wax('run_bank')), (0, before+wax+points//100))
            g.walk(0)
            g.w('run_met', 31 if n < 5 else 127)
        g.clear()
        g.w('run_found', 7)
        put(g, 'wax', purse)
        g.step(4)
        die(g)
        available, bought, bank, levels, smoke = expected
        eq((g.wax('run_bank'), g.wax('smoke_wax')), (available, smoke))
        eq((len(gifts(g, 7)), g.r('run_exits', 1)), (1, 1))
        g.press('right', n=95)
        g.step(10)
        eq((g.r('run_node'), len(gifts(g, 5)), g.r('run_exits', 1)), (1, 1, 255))
        tap(g, 'up')
        buy(g, bought)
        eq([g.r('run_up', i) for i in range(8)], levels)
        eq((g.wax('run_bank'), g.r('masks')), (bank, 6+levels[0]))
        if n == 2:
            eq(g.wax('run_banked'), max(60, attempts[0][2]//2) + purse//2)
    return g


def curve():
    g = losses(runs)
    bank, smoke = g.wax('run_bank'), g.wax('smoke_wax')
    levels = [g.r('run_up', i) for i in range(8)]
    eq((bank, sum(levels)), (137, 12))
    data = ram(g)
    g.p.stop(False)
    g = G(ram=data, boot=200)
    eq((g.wax('run_bank'), g.wax('smoke_wax')), (bank, smoke))
    eq([g.r('run_up', i) for i in range(8)], levels)
    eq(len(gifts(g, 5)), 1)
    g.press('left', n=30)
    g.step(16)
    eq(len(gifts(g, 4)), 2)
    stand_at(g, gifts(g, 4)[1])
    g.step(20)
    eq(len(g.find(WEAPON)), 2)
    eq((len(gifts(g, 5)), len(gifts(g, 7))), (0, 1))
    g.p.stop(False)
    print('Eight deaths, recovery, points, cabinet, restart, starting oil and weapons passed')


def shops():
    # Includes both sides of the fork, a no-shop control and the two recorded purses.
    for area, seed, purse in [(1,2,0), (1,1,0), (2,2,10), (3,4,4), (4,1,7)]:
        g = G(boot=150)
        g.w('run_met', 127)
        g.w('run_seed', seed)
        g.w('run_seed', 0, 1)
        g.w('abilities', 15)
        g.crossing(area)
        fork, side = g.r('run_fork'), g.r('run_plan')
        eq(bool(side), (area,seed) != (1,2))
        put(g, 'wax', purse)
        g.walk(fork-1, wait=30)
        eq((g.r('run_kind'), g.wax()), (FIGHT, purse+10*bool(side)))
        if side:
            eq((g.r('power_pop'), g.r('pw_follow'), g.r('pw_tiles', 1)), (1, 1, 0x10))
        g.step(30)
        eq(g.r('power_pop'), 0)
        if not side:
            g.p.stop(False)
            continue
        data = ram(g)
        g.p.stop(False)
        g = G(ram=data, boot=200)
        eq(g.wax(), purse+10)
        g.walk(fork, wait=35)  # Leave before falling back down a floor entrance.
        g.walk(fork-1)
        eq(g.wax(), purse+10)
        g.walk(fork, wait=35)
        out = next(i for i in range(4) if g.r("run_exits", i) == fork+side)
        g.walk(fork+side, out)
        eq(g.r('run_kind'), CHANDLER)
        eq([g.r('run_prices', i) for i in range(10)], [0, 0x10]*5)
        first, second = gifts(g, 2)[:2]
        stand_at(g, first)
        g.step(20)
        eq((g.wax(), g.r('run_sold')), (purse, 1))
        stand_at(g, second)
        if purse < 10:
            tap(g, 'b')
        g.step(20)
        eq((g.wax(), g.r('run_sold')), (purse % 10, 3 if purse >= 10 else 1))
        print('area, side, room, carried, left', area, side, g.r('room'), purse+10, g.wax())
        g.p.stop(False)


def stands():
    for forge in (False, True):
        g = rootwell()
        if forge:
            g.w('run_met', 29)
        put(g, 'wax', 160)
        g.walk(node(g, REST))
        stand_at(g, gifts(g, 4)[0])
        g.step(20)
        eq((len(gifts(g, 3)), len(gifts(g, 5))), (int(forge), 1))
        stand_at(g, gifts(g, 5)[0])
        tap(g, 'b')
        eq((g.wax('run_bank'), g.r('run_up'), g.r('masks')), (20, 1, 7))
        g.p.stop(False)
    print('Deathless rests with and without forge')


def cap():
    # Only the final 320-wax health step remains. Exercise a decimal
    # borrow at the limit, a full hundred short, and an already rich bank.
    for balance, expected in [(260,320), (259,259), (220,220), (0,0),
                              (319,320), (320,320), (9999,9999), (None,0)]:
        g = rootwell()
        g.w('run_met', 127)
        put(g, 'run_bank', balance or 0)
        for i, row in enumerate(prices):
            g.w('run_up', len(row)-int(i == 0 and balance is not None), i)
        for _ in range(2):
            g.clear()
            g.step(4)
            die(g)
            eq((g.wax('run_bank'), g.wax('run_banked'), g.wax('smoke_wax')), (expected, 0, 0))
            g.crossing(1)
        g.p.stop(False)
        print('bank', balance, 'after two empty deaths', expected)
    for attempts, count in [(empty, 2), (early, 4)]:
        g = losses(attempts)
        eq(sum(g.r('run_up', i) for i in range(8)), count)
        g.p.stop(False)


if __name__ == '__main__':
    for case in sys.argv[1:]:
        {'curve': curve, 'cap': cap, 'shops': shops, 'stands': stands}[case]()
