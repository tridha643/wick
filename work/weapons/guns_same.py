"""Do the nine guns still play the same? Two builds, the same buttons on the same frames, and everything the game keeps in memory.

    guns_same.py OLD NEW [--still] [--table FILE] [--guns 8,14]

OLD and NEW are folders with a build/ in them. One emulator each. Every gun, both ways he faces, aimed level, up, up in the air,
down, level in the air, on the run, off a wall, on one tap and held down, at nobody, a crawler, a brute, a fly, four of them
at once and the boss.
Compared after every frame of the game: all its memory but LOOKS, every sound register, every blow with its damage and whether
it's critical. A frame that comes late, a freeze or a shake shows up as well. With --still both
play without the two clocks that any change of the drawing moves: see `still`. The table is what the old build does, in numbers."""
import os, sys, pickle, zlib, shutil, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, '../engine/tools')
NAMES = dict(zip(range(8, 17), 'spark scatter gob needle mines halo jet moths bow'.split()))
AIMS = 'level up leap down air run wall'.split(); TARGETS = 'nobody crawler brute fly crowd boss'.split()
# What only drawing reads and writes, by name, with its length.
LOOKS = dict(bank_now=1, bank_next=1, room_bank=1, idle=1, anim_now=16, p_x=35, feet_x=2, page_up=2, kick_row=6, body=16, send_n=2, oam_was=5, k_loaded=1, l_fx=1,
             draw_i=8, draw_first=3, fx_next=4, count=4, wide=1, fx0=24, bx_art=15, bg_bank=1, sheet_bank=3, arm_body=1, arm_extras=1, arm_flash=1, pw_at=1, pw_shown=1, fire_x=4,
             sparks=64, sends=80, oam_i=1, gun_age=22, redraw=128, own=128, wax_x=1, wax_y=1,
             # Addresses in the cartridge, which move when anything is added to it.
             body_at=2, anim_at=4, w_crit=2, e_crit=2, k_bank=1, bk_bank=1, fidget=1,
             # The numbers of his animations, which move when one is added.
             w_moves=8,
             # Where the parts of the sprite list begin.
             marks_from=2, pips_from=1, pips_to=1, arm_gives=1)
# The words over his head. A hint waits for a picture with few sprites in it, so it may come a little later.
WORDS = dict(pw_draw_at=1, pw_delay=1, power_pop=1, pw_life=1, pw_follow=1, pw_wide=1, pw_src=1, pw_src_hi=1, pw_badge=1, pw_split=1)
SOUND = range(0xFF10, 0xFF40)

def still(root, out):
    """A copy of a build whose dice don't read the clock, and whose frames are never too full for one more hit. Any change of the
    drawing moves both by a hair, and with them a throw of the dice or a hit by a frame."""
    shutil.copytree(root, out, ignore=lambda at, names: [n for n in names if not n.endswith('.blood')])
    os.makedirs(out + '/build'); rom = bytearray(open(root + '/build/wick-knight.gbc', 'rb').read()); text = open(root + '/build/wick-knight.sym').read(); open(out + '/build/wick-knight.sym', 'w').write(text)
    for was, now in ((b'\xC6\x2F\x47\xF0\x04\xA8', b'\xC6\x2F\x47\xAF\x00\xA8'), (b'\xF0\x04\x57\xFA', b'\xAF\x00\x57\xFA')): assert rom.count(was) == 1; rom = rom.replace(was, now)
    at = next(int(l[3:7], 16) for l in text.split('\n') if l.endswith(' lines_gone')); assert rom[at:at + 4] == b'\xF0\x44\xD6\x90'; rom[at:at + 2] = b'\x3E\x98'
    open(out + '/build/wick-knight.gbc', 'wb').write(rom); return out

def record(out, guns):
    "in a process of its own, with WORK set: every scene, as memory after each frame of the game"
    sys.path.insert(0, TOOLS); os.chdir(TOOLS); import ledge; from arms import G, SYM, BANK, F, BRUTE, CRAWLER, FLY, YARD, equip, hit_log
    logs = {}; frames = []; plain = G.flush
    def flush(s): plain(s); frames.append(bytes(s.p.memory[0xC000:0xE000]) + bytes(s.p.memory[a] for a in SOUND))
    G.flush = flush
    for i in guns:
        for d in (0, 1):
            g = equip(i, d); g.w('pin_flash', 0); g.step(60); blows = hit_log(g); states = {}
            def save(name):
                f = __import__('io').BytesIO(); g.p.save_state(f); states[name] = (f, g.snap)
            save('room'); g.goto(YARD, 100, 144)
            for n, v in dict(inv=0, dir=d, face=d, layout=1, glow=9).items(): g.w(n, v)
            g.step(30); save('yard')
            # a tall wall beside him
            g.goto(ledge.LAST, 40, 176, exits=(255, 255, 0, 0)); g.clear(); g.w('waves', 0); g.w('ambush', 0)
            for y in range(1, 14):
                for x in range(16): g.w('cells', 0x80 if y == 12 or y == 13 or x == (0 if d else 15) else 0, y * 16 + x)
            g.w('px', ledge.side(227, d)); g.step(3); save('wall')
            for aim in AIMS:
                for who in TARGETS:
                    if who == 'boss' and aim == 'wall': continue
                    for held in ((1, 0) if who == 'nobody' and aim != 'up' else (1,)):
                        where = 'wall' if aim == 'wall' else 'yard' if who == 'boss' else 'room'
                        f, snap = states[where]; f.seek(0); g.hold(); g.p.load_state(f); g.snap = snap; g.q = []
                        s = 1 - 2 * d; x = dict(wall=ledge.side(227, d), yard=120 if not d else 136, room=60 if not d else 84)[where]; far = {10: 51, 12: 18}.get(i, 30)
                        # On the ground only the first layout aims up, with a slash that's held on.
                        for n, v in dict(px=x, dir=d, face=d, inv=0, glow=9, vy=0, layout=aim != 'up').items(): g.w(n, v)
                        high = aim in ('leap', 'down', 'air'); base = 144 if where == 'yard' else 80
                        if high: g.w('py', base - 34)
                        if where == 'wall': g.w('py', 60 if who in ('nobody', 'fly') else 140); g.w('coyote', 0)
                        tx = x if aim in ('up', 'leap', 'down') else x - far * s if where == 'wall' else x + far * s
                        if who == 'boss': g.w('boss_x', tx); g.w('boss_y', 176); g.w('boss_dir', 1 - d)
                        elif who != 'nobody':
                            ty = base - 40 if aim == 'up' else base - 60 if aim == 'leap' else (84 if who == 'fly' else 176) if where == 'wall' else base - 8 if who == 'fly' else base
                            g.put(0, dict(crawler=CRAWLER, brute=BRUTE, fly=FLY, crowd=CRAWLER)[who], tx, ty, 240, 1 - d, rest=250); g.a(0, 'open', 60)
                            if who == 'crowd':
                                for n, k in enumerate((FLY, BRUTE, CRAWLER)): g.put(n + 1, k, tx + (9 * n + 9) * s, ty - 8 * (k == FLY), 240, 1 - d, rest=250)
                        ahead = 'left' if d else 'right'; keys = ['b'] + dict(up=['up'], leap=['up'], down=['down'], run=[ahead], wall=[ahead]).get(aim, [])
                        g.step(1 if high or aim == 'run' else 3)
                        if aim in ('run', 'wall'): g.hold(ahead); g.step(6)
                        frames.clear(); blows.clear(); n = 60 if aim in ('run', 'leap', 'down', 'air') else 100
                        for t in range(n): g.hold(*(keys if held or t < 2 else [k for k in keys if k != 'b'])); g.step(1)
                        logs[NAMES[i], 'left' if d else 'right', aim, who, 'held' if held else 'tap'] = (len(frames), zlib.compress(b''.join(frames), 1), [(k, *q[1:]) for k, q in enumerate(blows)])
            g.p.stop(save=False)
    pickle.dump(dict(sym=SYM, logs=logs, F=F), open(out, 'wb'))

def table(sym, logs):
    "what the shots do, read from memory: rate, life, the way they go, their box, and what every scene cost its target"
    rows = []
    for g in NAMES.values():
        for aim in ('level', 'up', 'down', 'wall'):
            key = (g, 'right', aim, 'nobody', 'held')
            if key not in logs: continue
            n, z, _ = logs[key]; b = zlib.decompress(z); size = len(b) // n; at = lambda t, a: b[t * size + a - 0xC000]
            shot = lambda t, i: [at(t, sym['shots'] + i * 8 + k) for k in range(8)]; fired = [t for t in range(1, n) if at(t, sym['pw_trigger']) != at(t - 1, sym['pw_trigger'])]
            if not fired: rows.append(f'{g:8}{aim:6} never fires'); continue
            t0 = fired[0]; mine = [i for i in range(6) if shot(t0, i)[0] and not shot(t0 - 1, i)[0]]; px, py = at(t0, sym['px']), at(t0, sym['py'])
            rows.append(f'{g:8}{aim:6} fires at {fired}, glow {at(t0 - 1, sym["glow"])} to {at(n - 1, sym["glow"])}')
            for i in mine:
                path = []; t = t0
                while t < n and shot(t, i)[0] and (t == t0 or shot(t, i)[0] < shot(t - 1, i)[0]): q = shot(t, i); path.append((q[1] - px, q[2] - py, q[7] >> 7)); t += 1
                rows.append(f'{"":14} shot {i}: {len(path)} frames, box 8 by 14 from 4 under (x, y): ' + ' '.join(f'{x},{y}{"*" if z else ""}' for x, y, z in path))
    for key, (n, z, blows) in logs.items():
        if key[3] in ('nobody', 'crowd', 'boss'): continue
        b = zlib.decompress(z); size = len(b) // n; hits = [b[t * size + 0x404] for t in range(n)]; lost = [(t, hits[t - 1] - hits[t]) for t in range(1, n) if hits[t] < hits[t - 1]]
        rows.append(f'{" ".join(key[:4]):28} in quarters of a hit: ' + ', '.join(f'{q} at {t}' for t, q in lost))
    return '\n'.join(rows) + '\n'

def cut(q, extras):
    "lines of sprites up to the last creature's that the console leaves out: it shows ten to a line. `extras` is where those end"
    n = 0
    for f in q[::3]:
        end = f[extras]; lines = np.zeros(256, int)
        for y in f[:end:4]: lines[y:y + 16] += 1 if 0 < y < 160 else 0
        n += np.maximum(lines[16:160] - 10, 0).sum()
    return n

def put_off(x, y, d, at):
    "every difference is over when the freeze it began in is, but for the frames a combo has left"
    stop, hold = at; t = d[0][0]; end = t
    while end < len(x) - 1 and x[end, stop]: end += 1
    return x[t, stop] > 0 and (x[:, stop] == y[:, stop]).all() and all(i == hold or u <= end for u, i in d)

def main(old, new, guns, where):
    outs = [f'/tmp/guns_same_{os.getpid()}_{n}.pkl' for n in 'ab']; py = [sys.executable, os.path.abspath(__file__), '--record']
    jobs = [subprocess.Popen(py + [o, ','.join(map(str, guns))], env=dict(os.environ, WORK=os.path.abspath(r), ROM='')) for o, r in zip(outs, (old, new))]
    assert not any([j.wait() for j in jobs]); a, b = (pickle.load(open(o, 'rb')) for o in outs); [os.remove(o) for o in outs]
    sym = a['sym']; skip = set()
    for n, k in LOOKS.items():
        at = sym.get(n) or b['sym'][n]; skip |= set(range(at - 0xC000, at - 0xC000 + k))
    skip |= set(range(0x100)) | set(range(0xF30, 0xF80))     # the sprites on screen, and what the stack left behind
    names = sorted((v, n) for n, v in sym.items() if 0xC000 <= v < 0xE000); new = b['sym']; mine = [v for n, v in new.items() if n not in sym and 0xC000 <= v < 0xE000]; keep = []; there = []
    # Each byte by the name of what it belongs to, as those may move. What only one of the builds has a name for isn't compared.
    for i in range(0x2000 + len(SOUND)):
        if i in skip: continue
        v, n = max((q for q in names if q[0] <= i + 0xC000), default=(0xC000, None)) if i < 0x2000 else (0xC000, None)
        at = i if n is None else new.get(n, 0) - v + i
        if n is None or n in new and not any(new[n] < q <= at + 0xC000 for q in mine): keep.append(i); there.append(at)
    called = lambda i: f'sound {0xFF10 + i - 0x2000:04x}' if i >= 0x2000 else max((v, n) for v, n in names if v <= i + 0xC000)[1] + f' ({i + 0xC000:04x})'
    bad = 0; total = 0; hits = 0; row = [0, 0]; lost = {}; late = []; hints = []; words = {sym[n] - 0xC000 for n in WORDS}
    for key in a['logs']:
        (n, za, ha), (m, zb, hb) = a['logs'][key], b['logs'][key]; total += n; hits += len(ha); why = None
        if n != m: why = f'{n} frames of the game against {m}'
        elif ha != hb: why = f'blows {ha[:4]} against {hb[:4]}'
        else:
            x, y = (np.frombuffer(zlib.decompress(z), np.uint8).reshape(n, -1) for z in (za, zb)); row = [r + int((q[:, sym['pw_shown'] - 0xC000] > 0).sum()) for r, q in zip(row, (x, y))]
            if key[3] != 'boss': lost[key[0]] = [r + cut(q, sym['arm_extras'] - 0xC000) for r, q in zip(lost.get(key[0], (0, 0)), (x, y))]
            x, y = x[:, keep], y[:, there]; d = np.argwhere(x != y)
            if len(d) and put_off(x, y, d, [keep.index(sym[v] - 0xC000) for v in ('stop', 'pw_hold')]): late.append(' '.join(key))
            elif len(d) and {keep[i] for i in d[:, 1]} <= words: hints.append(' '.join(key))
            elif len(d): t = d[0][0]; why = f'frame {t}: ' + ', '.join(f'{called(keep[i])} {x[t, i]} now {y[t, i]}' for u, i in d if u == t)[:300]
        if why: bad += 1; print('DIFFERENT', *key, why) if bad < 25 else 0
    print(f'{len(a["logs"])} scenes, {total} frames, {hits} blows, {len(keep)} bytes a frame compared: {bad} differ. The glow over his head shows on {row[0]} of them, now on {row[1]}. Lines of creatures the console leaves out: ' + ', '.join(f'{g} {a}, now {b}' for g, (a, b) in lost.items()))
    if late: print(f'{len(late)} more where a hit waits for the freeze it causes, as the engine has it when a frame is full, and all is the same after it:', ', '.join(late))
    if hints: print(f'{len(hints)} more where only a hint over his head comes at another frame:', ', '.join(hints))
    if where: open(where, 'w').write(table(sym, a['logs']))
    return bad

if __name__ == '__main__':
    v = sys.argv[1:]
    if v[0] == '--record': record(v[1], [int(n) for n in v[2].split(',')])
    else:
        opt = lambda k, e: v[v.index(k) + 1] if k in v else e
        with tempfile.TemporaryDirectory() as t:
            old, new = (still(b, f'{t}/{i}') for i, b in enumerate(v[:2])) if '--still' in v else v[:2]
            sys.exit(1 if main(old, new, [int(n) for n in opt('--guns', '8,9,10,11,12,13,14,15,16').split(',')], opt('--table', None)) else 0)
