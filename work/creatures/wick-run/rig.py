"""Runs the real machine code of knight_run in PyBoy. A test is a generator: `r = yield call('run_go', a=1)`.
Every call happens inside one emulated loop, driven from a hook, so no frame is wasted between calls."""
import sys, os, io, warnings; warnings.filterwarnings('ignore')
from pyboy import PyBoy
HERE = os.path.dirname(os.path.abspath(__file__))
SHUT, TO_AREA, NOTHING, NO_SIDE = 0xFF, 0x80, 0xFF, 0xFF
FIGHT, AMBUSH, FORK, TREASURE, TRIAL, LAMP, ENTRANCE, SHRINE, BOSS, REST, CHANDLER, CHASE, CROSSING, OPENING = range(14)
def call(name, a=0, b=0, c=0, d=0, e=0): return (name, a, b, c, d, e)
class Result:
    __slots__ = 'a carry zero b c d e cycles'.split()
class Rig:
    def __init__(s, rom='run', ram=None):
        base = f'{HERE}/rom/build/{rom}'
        s.sym = {}
        for l in open(base + '.sym'):
            bank, at, name = l.split()
            s.sym[name] = int(at); 
            if name == "rx_poke": s.far = int(bank)
        s.rooms = [dict(zip('area kind enter leave side needs side_needs mirror'.split(), [int(x) if x.isdigit() else x == 'true' for x in l.split()])) for l in open(base + '.rooms')]
        s.p = PyBoy(base + '.gbc', window='null', cgb=True, sound_emulated=False, ram_file=io.BytesIO(ram) if ram else None)
        s.p.set_emulation_speed(0); s.gen = None; s.done = True; s.error = None; s.base = 0
        s.p.hook_register(0, s.sym['t_loop'], Rig.loop, s)
        s.p.hook_register(0, s.sym['t_go'], Rig.start, s)
        s.p.hook_register(0, s.sym['t_back'], Rig.back, s)
    def start(s): s.t0 = s.p._cycles()
    def back(s): s.t1 = s.p._cycles()
    def loop(s):
        if s.done or s.gen is None: s.w16('t_call', s.sym['run_tick']); return
        m = s.p.memory; at = s.sym['t_a']
        if s.first: s.first = False; r = None
        else:
            v = m[at:at + 6]; r = Result(); r.a, f, r.b, r.c, r.d, r.e = v
            r.carry = bool(f & 16); r.zero = bool(f & 128); r.cycles = s.t1 - s.t0
        try: q = s.gen.send(r)
        except StopIteration: s.done = True; s.w16('t_call', s.sym['run_tick']); return
        except BaseException as x: s.error = x; s.done = True; return
        m[at:at + 6] = [q[1], 0, q[2], q[3], q[4], q[5]]; s.w16('t_call', s.sym[q[0]])
    def run(s, gen, frames=10**9):
        s.gen = gen; s.done = False; s.first = True
        while not s.done and frames: s.p.tick(8, False); frames -= 1
        if s.error: x = s.error; s.error = None; raise x
        assert s.done, 'the machine never came back'
    def r(s, n, o=0): return s.p.memory[s.sym[n] + o]
    def rs(s, n, count): return s.p.memory[s.sym[n]:s.sym[n] + count]
    def r16(s, n): return s.r(n) | s.r(n, 1) << 8
    def w(s, n, v, o=0): s.p.memory[s.sym[n] + o] = v
    def ws(s, n, v): v = list(v); s.p.memory[s.sym[n]:s.sym[n] + len(v)] = v
    def w16(s, n, v): s.ws(n, [v & 255, v >> 8])
    def digits(s, n): return int(''.join(map(str, s.rs(n, 4))))
    def money(s, n, v): s.ws(n, [int(c) for c in f'{v:04}'])
    def nodes(s):
        raw = s.rs('run_nodes', 128); return [raw[i:i + 8] for i in range(0, 128, 8)]
