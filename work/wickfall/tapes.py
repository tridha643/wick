"""Proof that Wickfall still plays exactly as it did.

    python tapes.py record          plays the old ROM with the scripted player and keeps its buttons in tapes/
    python tapes.py check [ROM]     plays every tape on the old ROM and on ROM, and compares the game after every frame

Compared: every variable the game's rules read or write (positions, speeds, timers, health, clip, score, chain, gifts,
room, camera, queue, random seed), all monster and shot slots, the whole well and the saved best score. The seed is mixed with
the console's clock at every throw, so a rule that ran a moment earlier or later shows up there. Left out: scratch space of
the drawing code, the sparks, and the bar's text.
A frame counts as dropped when the game's own frame counter doesn't move between two pictures.
"""
import hashlib, pickle, sys, time, zlib
from multiprocessing import Pool
from bot import *

TAPES = HERE / 'tapes'
SCRATCH = {'hud', 'oam_i', 's_x', 's_y', 's_tile', 's_attr', 'spark_half', 'tint', 'm_i', 'm_kind', 'm_x', 'm_y',
           'm_dir', 'm_hp', 'm_timer', 'm_a', 'm_b'}


def variables():
    """Old name, address and size of everything compared."""
    at = {}
    for line in open(str(OLD) + '.sym'):
        a, name = line.split()
        a = int(a[3:], 16)
        if 0xC100 <= a < 0xC200:
            at[a] = name
    ends = sorted(at)[1:] + [0xC1A1]
    return [(at[a], end - a) for a, end in zip(sorted(at), ends) if at[a] not in SCRATCH]


VARS = variables()


def spans(g):
    """The compared variables as (first address, size) in this ROM, neighbours joined."""
    out = []
    for name, size in VARS:
        a = g.sym[name]
        if out and out[-1][0] + out[-1][1] == a:
            out[-1][1] += size
        else:
            out.append([a, size])
    return out + [[0xC400, 96]]


def state(g, where):
    raw = []
    for a, n in where:
        raw += g.m[a:a + n]
    # The room's address counts from where the rooms start, which may move. The two old sounds' addresses are left out.
    for at, base in g.pointers:
        v = (raw[at] | raw[at + 1] << 8) - base if base else 0
        raw[at], raw[at + 1] = v & 255, v >> 8 & 255
    return raw


def pointers(g):
    """Where in `state` the addresses are, and what each is counted from, if anything."""
    out, at = [], 0
    for name, size in VARS:
        if name in ('room_ptr', 'pulse', 'noise'):
            out.append((at + size - 2, g.sym['room_data'] if name == 'room_ptr' else 0))
        at += size
    return out


def load(path):
    data = zlib.decompress(path.read_bytes())
    head, rest = data.split(b'\n', 1)
    pokes = {}
    for word in head.split()[1:]:
        i, name, v = word.decode().split(':')
        pokes.setdefault(int(i), []).append((name, int(v)))
    return rest, pokes


def save(name, keys, pokes):
    head = ' '.join(['tape'] + [f'{i}:{n}:{v}' for i, n, v in pokes])
    TAPES.mkdir(exist_ok=True)
    (TAPES / name).write_bytes(zlib.compress(head.encode() + b'\n' + bytes(keys), 9))


def record(name, frames, seed, help_, masher=0.0):
    g = Game(OLD)
    bot = Bot(g, seed)
    r = random.Random(seed + 99)
    keys, pokes, deaths, deepest, camps = [], [], 0, 0, 0
    mash = 0
    for i in range(frames):
        was, wasb = g['state'], g['biome']
        k = bot.keys()
        if masher and r.random() < masher:
            mash = r.randrange(5, 40)
        if mash:
            mash -= 1
            k = r.choice((k, RIGHT | A, LEFT | A, B, A, 0, LEFT | RIGHT, START, UP | B, DOWN)) if i % 3 == 0 else keys[-1]
        now = []
        if help_ and i < frames - 1500 and g['hearts'] < 3 and g['state'] == 1:
            now = [('hearts', 4)]
            pokes.append((i, 'hearts', 4))
        g.step(k, now)
        keys.append(k)
        deaths += g['state'] == 2 and was != 2
        camps += g['biome'] == wasb + 1
        deepest = max(deepest, g['biome'])
    save(name, keys, pokes)
    print(f'{name}: {frames} frames, {deaths} deaths, {camps} gifts taken, deepest depth {deepest + 1}, helped {len(pokes)} times', flush=True)
    g.p.stop(save=False)


def finish_hook(g):
    """Notes the screen line on which each frame's work is done."""
    g.worst = 0
    g.late = 0

    def done(_):
        line = (g.m[0xFF44] - 144) % 154
        g.worst = max(g.worst, line)
    # Not on the loop's own `halt`, which would call back all through the wait.
    code = bytes([0xC3, g.sym['main_loop'] & 255, g.sym['main_loop'] >> 8])
    rom = g.rom[:0x4000]
    at = rom.find(code)
    while at >= 0:
        g.p.hook_register(0, at, done, None)
        at = rom.find(code, at + 1)


def play(rom, path):
    """The game after every frame of a tape, plus what the tape reached."""
    keys, pokes = load(path)
    g = Game(rom)
    where = spans(g)
    g.pointers = pointers(g)
    finish_hook(g)
    out = []
    drops = deaths = deepest = 0
    last = 1
    for i, k in enumerate(keys):
        was = g['frame']
        g.step(k, pokes.get(i, ()))
        drops += g['frame'] == was
        row = state(g, where)
        if i % 16 == 0 or i == len(keys) - 1:
            row += g.m[0xD000:0xD400] + g.m[0, 0xA000:0xA006]
        out.append(bytes(row))
        s = g['state']
        deaths += s == 2 and last != 2
        last = s
        deepest = max(deepest, g['biome'])
    g.p.stop(save=False)
    return out, (len(keys), deaths, deepest + 1, drops, g.worst)


def old_play(path):
    """The old ROM never changes, so what it did on a tape is worked out once."""
    mark = hashlib.sha256(path.read_bytes() + pathlib.Path(__file__).read_bytes()).hexdigest()[:16]
    kept = ROOT / 'build' / f'old-{mark}.pickle'
    if not kept.exists():
        kept.write_bytes(zlib.compress(pickle.dumps(play(OLD, path)), 1))
    return pickle.loads(zlib.decompress(kept.read_bytes()))


def explain(i, x, y):
    if len(x) != len(y):
        return f'frame {i}: sizes differ'
    at = 0
    diff = []
    for name, size in VARS + [('monsters', 96), ('map', 1024), ('save', 6)]:
        if x[at:at + size] != y[at:at + size]:
            diff.append(f'{name} {list(x[at:at + size])[:8]} -> {list(y[at:at + size])[:8]}')
        at += size
    return f'frame {i}: ' + '; '.join(diff[:6])


def compare(job):
    rom, path = job
    a, told = old_play(path)
    b, now = play(rom, path)
    wrong = next((explain(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y), '')
    ok = not wrong and now[3] <= told[3]
    print('SAME' if ok else 'FAIL', path.name, f'{told[0]} frames, {told[1]} deaths, depth {told[2]}, dropped {told[3]} -> {now[3]}, '
          f'busiest frame done at line {told[4]} -> {now[4]} of 154', wrong, flush=True)
    return ok, told[0]


def check(rom):
    """Two emulators at once: the machine is shared."""
    clock = time.time()
    paths = sorted(TAPES.glob('*.tape'), key=lambda p: -p.stat().st_size)
    with Pool(2) as pool:
        done = pool.map(compare, [(rom, p) for p in paths], chunksize=1)
    bad = sum(not ok for ok, _ in done)
    print(f'{sum(n for _, n in done)} frames, {bad} of {len(done)} tapes wrong, {time.time() - clock:.0f} s')
    return bad


if __name__ == '__main__':
    if sys.argv[1] == 'record':
        for old in TAPES.glob('*.tape'):
            old.unlink()
        jobs = [(f'fall{i}.tape', 8000, i, False) for i in range(3)] + [(f'deep{i}.tape', 11000, i + 10, True) for i in range(2)]
        jobs += [(f'mash{i}.tape', 9000, i + 20, False, rate) for i, rate in enumerate((.03, .06, .1))]
        with Pool(2) as pool:
            pool.starmap(record, jobs, chunksize=1)
    else:
        sys.exit(bool(check(pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else NEW)))
