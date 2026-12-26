"""Plays whole runs on the real machine code, one a seed, and checks every rule in FULL.md from the outside."""
import random, collections, sys
from rig import *
PATHS = {1: [ENTRANCE, FIGHT, FIGHT, FORK, 'A', 'B', AMBUSH, SHRINE, LAMP, BOSS, REST],
 2: [ENTRANCE, FIGHT, 'UP', FORK, 'A', 'B', AMBUSH, SHRINE, FIGHT, LAMP, BOSS, REST],
 3: [ENTRANCE, FIGHT, 'DOWN', FORK, 'A', 'B', AMBUSH, SHRINE, FIGHT, LAMP, BOSS, REST],
 4: [ENTRANCE, FIGHT, FIGHT, FORK, 'A', 'B', AMBUSH, SHRINE, FIGHT, AMBUSH, LAMP, BOSS, REST],
 5: [ENTRANCE, CHASE, FIGHT, AMBUSH, CHASE, LAMP, BOSS]}
SIDES = {1: [(TREASURE, 0)], 2: [(TREASURE, 1), (TRIAL, 4)], 3: [(TREASURE, 1), (TRIAL, 2)], 4: [(TREASURE, 2), (TRIAL, 4)], 5: [(TREASURE, 8)]}
EMBERS = set(range(8, 16)); FIRST = {0, 1, 2, 8, 9}
WEAPON, CHOICE, SHOP, OIL, ABILITY, SHARD, OILS, START, FORGE, CACHE = range(1, 11)
OILS_MET, CABINET, FLARES, FORGE_MET, PRIZES, SHOPS, TRIALS, TOOK = (1 << i for i in range(8))
HUB = {1: (0, 'leave'), 2: (0, 'side'), 5: (1, 'side'), 4: (2, 'leave'), 3: (2, 'side')}   # which Crossing room each area's gate is in
class Bad(Exception): pass
def need(ok, *what):
    if not ok: raise Bad(' '.join(map(str, what)))
def flip(side, f): return side ^ 1 if f and side < 2 else side
class Check:
    def __init__(s, g, ready): s.g = g; s.ready = ready; s.n = collections.Counter(); s.worst = collections.Counter(); s.orders = set()
    def bits(s, name): return {i for i in range(16) if s.g.r16(name) >> i & 1}
    def faces(s, out, into): m = s.g.r('run_loose'); s.n['facing %d' % m] += 1; return into == out ^ 1 if m == 0 else into != out if m == 1 else True
    def area(s, area, run_rooms, strict=True):
        "The chain as built, against the pool and the tables above."
        g = s.g; nodes = g.nodes(); path = PATHS[area]; end = len(path); fork = path.index(FORK) if FORK in path else -9
        need(g.r('run_end') == end, 'length'); had = g.r('run_had'); pays = g.rs('run_pays', 2); used = []
        plan = g.rs('run_plan', 3); allowed = had & 1; s.n['canned'] += g.r('run_canned')
        def facts(i):
            kind, room, f, enter, leave, side = nodes[i][:6]; r = g.rooms[room]
            need(kind == r['kind'], 'kind', i); need(kind in (REST, CHANDLER) or r['area'] == area, 'area', i)
            need(not f or r['mirror'], 'mirrored words', i)
            need((enter, leave, side) == tuple(flip(r[k], f) for k in ('enter', 'leave', 'side')), 'sides', i)
            if kind not in (REST, CHANDLER): need(room not in used and room not in run_rooms, 'repeat', i, room); used.append(room)
            return kind, enter, leave, side, r
        got = [facts(i) for i in range(end)]
        for i, want in enumerate(path):
            kind, enter, leave, side, r = got[i]
            if want in ('A', 'B'):
                pay = pays[want == 'B']; need(pay in ((WEAPON, SHOP, OIL, FORGE) if s.knew & OILS_MET else (WEAPON, CACHE)), 'fork pays', pay); need((kind == CHANDLER) == (pay == SHOP), 'shop room'); need(pay not in (SHOP, OIL, FORGE) or s.knew & {SHOP: SHOPS, OIL: OILS_MET, FORGE: FORGE_MET}[pay], 'too soon', pay)
                if kind != CHANDLER: need(kind == FIGHT, 'branch')
            elif want == 'UP': need(kind == FIGHT and leave == 2, 'climb')
            elif want == 'DOWN': need(kind == FIGHT and leave == 3, 'drop')
            else: need(kind == want, 'path', i)
            need(r['needs'] & ~allowed == 0, 'needs', i)
            if kind == SHRINE and area == 1: allowed |= 1
            if i:
                before = got[fork][3] if want == 'B' else got[i - 2][2] if i == fork + 3 else got[i - 1][2]
                need(s.faces(before, enter), 'doors face', i, before, enter); 
                if i == fork + 3: need(s.faces(got[i - 1][2], enter), 'rejoin')
        if fork > 0: need(pays[0] != pays[1], 'same reward twice'); s.n['pays %d %d' % tuple(pays)] += 1
        for way in ((4, 5) if fork > 0 else (0,)):
            seq = [got[i][0] for i in range(end) if i != way or fork < 0]
            need(all(not (a == b == AMBUSH) for a, b in zip(seq, seq[1:])), 'ambush twice'); need(seq[seq.index(BOSS) - 1] == LAMP, 'quiet before boss')
        hosts = {}; s.hidden = None
        for k, (kind, lock) in enumerate(SIDES[area]):
            i = end + k; need(g.r('run_treasure' if kind == TREASURE else 'run_trial') == i, 'side node')
            host = plan[1 if kind == TREASURE else 2]; need(host < end and path[host] not in ('A', 'B', FORK, BOSS, REST), 'host', host)
            f = facts(i); hk = got[host]; need(f[0] == kind and hk[3] != 0xFF and hk[4]['side_needs'] & ~lock == 0, 'side door')
            need(s.faces(hk[3], f[1]), 'side doors face')
            need(host not in hosts, 'one door two rooms')
            if kind == TREASURE or s.knew & TRIALS: hosts[host] = (i, lock)
            else: s.hidden = (host, hk[3])
        s.orders.add((area, tuple(n[1] * 2 + n[2] for n in nodes[:end + len(hosts)]))); s.n['areas'] += 1
        return used, hosts, fork, end
    def offers(s, count):
        g = s.g; o = g.rs('run_offer', 3)[:count]; pool = (s.bits('run_found') | FIRST) & s.ready
        need(len(set(o)) == count and 0xFF not in o, 'offers', list(o)); held = {g.r('blade'), g.r('ember')}
        need(not held & set(o), 'offers what you hold', list(o), held); need(set(o) <= pool, 'not in the pool', list(o), pool); return set(o)
    def temper(s, rnd):
        "Two different cards, or three, none on the weapon already. Taking one adds it and a level."
        g = s.g; hand = rnd.randrange(2); at = g.sym[('blade', 'ember')[hand]]; _, level, had, _ = g.p.memory[at:at + 4]; r = yield call('run_forge', a=hand)
        if bin(had).count('1') == 2: need(not r.carry and r.a == 3, 'a third temper'); return False
        count = 2 + g.r('run_up', 6); need(r.carry, 'forge shut'); cards = list(g.rs('run_cards', 3)); need(len(set(cards[:count])) == count and max(cards[:count]) < 8 and cards[count:] == [255] * (3 - count) and not any(had >> c & 1 for c in cards[:count]), 'cards', cards, had)
        pick = rnd.randrange(count); s.n['temper %d' % cards[pick]] += 1; r = yield call('run_temper', a=hand, b=pick); s.worst['temper'] = max(s.worst['temper'], r.cycles)
        need(r.carry and list(g.p.memory[at + 1:at + 3]) == [min(5, level + 1), had | 1 << cards[pick]], 'temper'); r = yield call('run_forge', a=hand); need(not r.carry and r.a == 2, 'forge twice'); return True
    def play(s, seed, abilities, lit, rnd, up=0, found=None, night=0, strict=True, met=255, been=62):
        "One run from the Crossing to the Snuffer, or as far as the doors go."
        g = s.g; yield call('run_new_game', d=rnd.randrange(256), e=seed & 255); g.w('run_opened', 1); g.w('run_runs', 1)
        g.w('abilities', abilities); g.w('lit', lit); g.w('run_nights', 3); g.w('run_night', night); g.w16('run_seed', seed); g.w('run_met', met); g.w('run_been', been); g.w('run_knew', met); been = {a for a in range(8) if been >> a & 1}
        if up: g.ws('run_up', [4, 3, 1, 1, 1, 1, 1, 1])
        if found is not None: g.w16('run_found', found)
        while True:   # leave the opening or stay in the Crossing
            if g.r('run_area') == 0: break
            r = yield (call('run_go', a=1) if g.r('run_leave') == 1 else call('run_depart', a=0)); need(r.carry, 'opening')
        gates = {a for a in range(8) if g.r('run_gates') >> a & 1}
        # Rules 4 and 5, and Rootwell always.
        need(gates == {1} | {a for a in range(1, 5) if lit >> a & 1} | ({5} if lit & 30 == 30 else set()), 'gates', gates)
        for a in range(8):
            if a not in gates: r = yield call('run_depart', a=a); need(not r.carry, 'opened a shut gate', a)
        area = rnd.choice(sorted(gates - {5})) if rnd.random() < .9 else rnd.choice(sorted(gates)); rooms = set(); visited = set(); came = None; came_from = 'gate'
        # Through the Crossing's own doors, trying the locked ones on the way.
        node, way = HUB[area]
        for room in range(3):
            need(g.r('run_node') == room and g.r('run_kind') == CROSSING, 'crossing', room); ex = g.rs('run_exits', 4); lk = g.rs('run_locks', 4)
            for a, (n, w) in HUB.items():
                if n == room:
                    k = g.r('run_' + w); need(ex[k] == TO_AREA | a and lk[k] == (0 if a in gates else 0x80), 'gate', a, list(ex), list(lk))
                    if a not in gates: r = yield call('run_go', a=k); need(not r.carry and r.a == 0x80, 'through a dark gate')
            if room == node: r = yield call('run_go', a=g.r('run_' + way)); break
            r = yield call('run_go', a=g.r('run_enter' if room == 0 else 'run_leave')); need(r.carry and g.r('run_arrive') == 0, 'along the crossing')
        while True:
            need(r.carry, 'depart', area); s.worst['enter area'] = max(s.worst['enter area'], r.cycles)
            need(g.r('run_area') == area and g.r('run_node') == 0 and area not in visited, 'arrive', area); visited.add(area); need(g.r('run_step') == len(visited), 'step')
            been.add(area)
            if len(been) > 1: met |= OILS_MET | FLARES | FORGE_MET | PRIZES
            if len(been) > 2: met |= SHOPS | TRIALS
            need(g.r('run_met') == met, 'met', g.r('run_met'), met); s.knew = met
            # Campaign rule 1 to 3: what the way here needed is owned.
            if area in (2, 3): need(g.r('abilities') & 1, 'no dash')
            if area == 4: need(g.r('abilities') & 6, 'no cling or wings')
            if area == 5: need(g.r('lit') & 30 == 30, 'the seal')
            used, hosts, fork, end = s.area(area, rooms, strict); rooms |= set(used); seen = set(); offered = set(); main = set(); goal = end - 1
            while True:
                need(g.r('blade') < 8 <= g.r('ember') < 16, 'wrong hand', g.r('blade'), g.r('ember')); s.n['hands'] += 1; n = g.r('run_node'); seen_before = n in seen; seen.add(n); nodes = g.nodes(); kind = nodes[n][0]; ex = g.rs('run_exits', 4); lk = g.rs('run_locks', 4)
                need(list(g.rs('run_kind', 6)) == list(nodes[n][:6]), 'answers'); pay = g.r('run_reward'); enter, leave, side = nodes[n][3:6]
                for k in range(4):
                    if k not in (enter, leave, side): need(ex[k] == SHUT, 'a door in a wall', n, k)
                m = yield call('run_map', a=n); need(m.carry and m.d == kind, 'map')
                if kind == AMBUSH and not seen_before: need(pay == CHOICE, 'ambush pays', pay); got = s.offers(2); offered |= got; main |= got
                if pay == WEAPON: 
                    if g.r('run_offer') in (11, 12) and kind == TREASURE: offered.add(g.r('run_offer'))
                    else: offered |= s.offers(1)
                if pay == SHOP: offered |= s.offers(3 if up else 2)
                ability = [0, 1, 2, 4, 8, 0][area]
                if kind == SHRINE:
                    if g.r('abilities') & ability: need(pay == WEAPON and list(g.rs('run_offer', 4))[1:] == [255] * 3, 'shrine')
                    else:
                        need(pay == ABILITY and lk[leave] == ability, 'shrine lock'); r = yield call('run_go', a=leave); need(not r.carry and r.a == ability, 'left the shrine')
                if n in hosts:
                    i, lock = hosts[n]; need(ex[side] == i and lk[side] == lock & ~g.r('abilities') & 255, 'side door', ex[side], lk[side])
                if s.hidden and s.hidden[0] == n: need(ex[s.hidden[1]] == SHUT, 'a trial too soon')
                if kind == BOSS:
                    if not g.r('lit') >> area & 1 and area < 5: need(lk[leave] == 0x80, 'dark arena')
                    r = yield call('run_boss'); r = yield call('run_light')
                    if area == 5: s.n['reached the Snuffer'] += 1; need(ex[leave & 3] == SHUT or leave == 0xFF, 'end'); need(len(main) >= 2, 'two weapons'); r = yield call('run_win'); return
                if kind == REST:
                    left = {e & 127 for e in g.rs('run_exits', 4) if e != SHUT}; litnow = g.r('lit'); dark = {a for a in range(1, 5) if not litnow >> a & 1}
                    want = ({2, 3} - visited if area == 1 and {2, 3} - visited else {4}) if 4 not in visited else (dark - visited or {5})
                    need(left == want, 'rest leads to', left, want); need(pay == OILS, 'oils'); o = set(g.rs('run_offer', 3)); held = set(g.rs('run_oils', 3))
                    need(len(o) == 3 and max(o) < 9 and not o & held, 'oils', o, held); need(g.digits('wax') == 0, 'banked')
                    r = yield call('run_claim', a=rnd.randrange(3), b=rnd.randrange(3)); need(r.carry, 'oil'); met |= OILS_MET; need(g.r('run_met') == met, 'met at rest'); need(g.r('run_forge_open') == bool(met & FORGE_MET), 'rest forge'); g.w('run_prize', g.r('run_prize') | 3); r = yield call('run_open_prize', a=0); need(r.carry == bool(met & PRIZES), 'prize doors')
                    if met & FORGE_MET: yield from s.temper(rnd)
                    need(len(main) >= 2, 'fewer than two weapons'); s.n['fewest weapons %d' % len(offered)] += 1
                    need(seen >= set(range(end)) - {fork + 1, fork + 2} and (fork < 0 or len(seen & {fork + 1, fork + 2}) == 1), 'unseen', seen)
                    area = rnd.choice(sorted(left)); r = yield call('run_go', a=[k for k in range(4) if ex[k] == TO_AREA | area][0]); break
                if pay in (WEAPON, CHOICE) and rnd.random() < .7 or pay in (OIL, ABILITY, SHARD, CACHE):
                    r = yield call('run_claim', a=rnd.randrange(2 if pay == CHOICE else 1), b=0); need(r.carry, 'claim', pay); s.worst['claim'] = max(s.worst['claim'], r.cycles); need(g.r('run_reward') == 0, 'paid twice')
                if pay == FORGE: need(g.r('run_forge_open') == 1, 'forge'); yield from s.temper(rnd)
                if pay == SHOP:
                    g.money('wax', 500); r = yield call('run_buy', a=rnd.randrange(2)); need(r.carry, 'buy')
                r = yield call('run_clear')
                # Side rooms first, then on. Now and then, back and forth.
                ex = g.rs('run_exits', 4); lk = g.rs('run_locks', 4); way = leave
                if n == fork:
                    need(ex[leave] == n + 1 and ex[side] == n + 2, 'fork'); way = rnd.choice((leave, side))
                elif n in hosts and hosts[n][0] not in seen and lk[side] == 0:
                    r = yield call('run_go', a=side); need(r.carry and g.r('run_node') == hosts[n][0], 'side room'); s.n['side rooms'] += 1; came = n; came_side = side; seen.add(hosts[n][0])
                    k = g.nodes()[hosts[n][0]]; need(g.r('run_arrive') == k[3], 'arrive in side room'); p = g.r('run_reward'); need(p != OIL or s.knew & OILS_MET, 'oil too soon'); need(p != SHARD or s.knew & TRIALS, 'shard too soon'); need(p in (WEAPON, OIL, CACHE, SHARD) if k[0] == TREASURE else p == SHARD, 'side pays', p); s.n['treasure %d' % p] += k[0] == TREASURE
                    if p == WEAPON and g.r('run_offer') not in (11, 12): offered |= s.offers(1)
                    r = yield call('run_claim', b=rnd.randrange(3)); need(r.carry, 'side claim')
                    r = yield call('run_go', a=k[3]); need(r.carry and g.r('run_node') == came and g.r('run_arrive') == side, 'back from side room'); continue
                elif n in hosts and lk[side]: r = yield call('run_go', a=side); need(not r.carry and r.a == lk[side], 'locked')
                r = yield call('run_go', a=way); need(r.carry, 'on', n, way, list(ex), list(lk)); s.worst['door'] = max(s.worst['door'], r.cycles)
                m = g.r('run_node'); need(m == ex[way] and g.r('run_arrive') == g.nodes()[m][3], 'arrival')
                if m != end - 1 and rnd.random() < .15:
                    r = yield call('run_go', a=g.r('run_enter')); need(r.carry and g.r('run_node') == n and g.r('run_arrive') == way, 'back', g.r('run_node'), n)
                    if n == fork: need(sum(e == SHUT for e in g.rs('run_exits', 4)) == 2, 'other door open')
                    r = yield call('run_go', a=way); need(r.carry and g.r('run_node') == m, 'again')
# What each profile has met, and the areas it has been in: a first run, a second one after Rootwell, then everything.
MET = {0: (0, 0), 1: (3, 2)}
PROFILES = [('nothing', 0, 0, 0, None, 0)] + [('abilities %d' % a, a, sum(2 << i for i in range(4) if a >> i & 1), 0, None, 0) for a in (1, 3, 5, 7, 11, 13, 15)] + [('odd lamps', 7, 0b01110, 0, None, 1), ('all', 15, 30, 1, 0xFFFF, 3)]
def main(which, first, count, rom):
    g = Rig(rom); c = Check(g, set(range(16)) if 'all' in rom else FIRST); name, ab, lit, up, found, night = PROFILES[which]
    if found and rom != 'pool-all': found = 0x307
    bad = collections.Counter()
    def all():
        for seed in range(first, first + count):
            try: yield from c.play(seed * 40503 & 0xFFFF, ab, lit, random.Random(seed), up, found, night, True, *MET.get(which, (255, 62)))
            except Bad as x: bad[str(x)] += 1; bad['e.g. %d' % seed] += len(bad) < 3
    g.run(all()); return name, dict(bad), dict(c.n), dict(c.worst), len(c.orders)
if __name__ == '__main__':
    from multiprocessing import Pool
    rom, count = sys.argv[1], int(sys.argv[2]); K = 10; jobs = [(w, k * count // K, count // K, rom) for w in range(len(PROFILES)) for k in range(K)]
    with Pool(5) as p: out = p.starmap(main, jobs, 1)
    for w in range(len(PROFILES)):
        rs = out[w * K:w * K + K]; bad = sum((collections.Counter(r[1]) for r in rs), collections.Counter()); n = sum((collections.Counter(r[2]) for r in rs), collections.Counter())
        worst = {k: max(r[3].get(k, 0) for r in rs) // 4 for r0 in rs for k in r0[3]}
        print(f"{rs[0][0]:13} bad {dict(bad)} | {dict(sorted(n.items()))} | M-cycles {worst} | orders {sum(r[4] for r in rs)}")
