"""same_play.py OLD NEW [blade ...]: plays the same tapes on two builds (folders with build/wick-knight.gbc) and compares every
variable that has a name, frame by frame, each build read through its own symbols. Only what's in DRAWN and PLACES may differ: what
is on the screen, and where code and art lie. A difference anywhere else is reported with the first frame it's seen on, and fails.

    BEND=1 flips one bit in the new build first, of the blade's damage or of a box or time of its strokes; that has to be caught.

A tape for each blade, both ways round: his string on a pair of creatures, one that's far, up, down, in the air, while running,
rolling and jumping, a boss, then half a minute of buttons pressed at random among creatures, whose numbers come from the tape too.
The game's dice read a clock that counts cycles, and a busy frame leaves some of its work to the next by the line the screen has
reached. Any change of the drawing moves both, so both builds are given still ones."""
import glob, os, random, re, shutil, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BLADES = {n: i for i, n in enumerate('pin needles match scissors hook whip hammer cap'.split())} | {'fists': 17}     # by weapon number
DRAWN = set('''oam_i oam_was s_x s_y s_tile s_attr p_x p_y p_tile p_flip p_paint arc_wide arc_high qx qy at_x at_y feet_x feet_y fx_kind fx_x fx_y fx_next count digit rows wide list_end draw_i draw_first drawn_1 drawn_2
 anim_now anim_left anim_shown anim_count anim_steps anim_loops anim_mood anim_start mood_now mood_left mood_step mood_first mood_steps mood_hold fidget send_n send_blocks send_src send_dst shown worn_obj
 pw_x pw_y palette_dirty arm_arc arm_body arm_extras arm_gives arm_ends arm_skip arm_mark marks_due arm_count marks_from marks_to marks_ahead pips_from pips_to arm_keeps w_moves pw_at pw_follow pw_front pw_shown
 kick_left kick_row kick_flags kick_x kick_y kick_flip drop idle l_fx fx0 fx1 fx2 fx3 fx4 fx5'''.split())
PLACES = set('bank_next bank_now w_crit w_crit_2 e_crit e_crit_2 body_at body pictures anim_at sends k_bank bk_bank'.split())     # where things lie in the ROM

def still(rom):
    """The clock out of the dice, `random` and `dust`, and the line of the screen out of `lines_gone` and the wax, by which a busy frame leaves work to the next.
    A first tip (`pg_first_tip`) doesn't wait for a calm frame and a short sprite list either, nor do sparks (`SPARKS_BY`)."""
    rom = bytearray(rom)
    for was, now, n in ((b'\xC6\x2F\x47\xF0\x04\xA8', b'\xC6\x2F\x47\xAF\x00\xA8', 1), (b'\xF0\x04\x57\xFA', b'\xAF\x00\x57\xFA', 1), (b'\xF0\x44\xD6\x90', b'\x3E\x98\xD6\x90', None)):
        assert rom.count(was) == (n or rom.count(was)) > 0, (was, rom.count(was)); rom = rom.replace(was, now)
    rom, n = re.subn(rb'\xF0\x44(\xFE\x60\xD2..)\xFA..(\xFE\x40\xD2)', lambda m: b'\xAF\x00' + m[1] + b'\xAF\x00\x00' + m[2], rom, flags=re.S); assert n == 1, n
    # Nor does it wait to be drawn: until then it counts as unseen, and comes back.
    rom, n = re.subn(rb'\xF0\x44(\xFE\x68\xD0)\xFA..(\xFE\x40\xD0)', lambda m: b'\xAF\x00' + m[1] + b'\xAF\x00\x00' + m[2], rom, flags=re.S); assert n == 1, n
    rom = rom.replace(b'\xF0\x44\xFE\x76\xD2', b'\xAF\x00\xFE\x76\xD2')
    return bytearray(rom)
def symbols(root):
    out = {}
    for l in open(root + '.sym'): a, n = l.split(); out[n] = int(a[:2], 16), int(a[3:], 16)
    return out
def bend(rom, sym, blade, which):
    """One bit of the blade's damage row or of the numbers its strokes hit by."""
    name, step, at = (('weapon_table', 64, 1), ('arm_bounds', 60, 4 * 3 + 1), ('arm_times', 10, 0))[which]; bank, a = sym[name]
    rom[bank * 0x4000 + a % 0x4000 + step * blade + at] ^= 1

# ---- one build, one blade: play, and note everything after every frame ----
def play(root, blade, side, out):
    os.environ.update(ROM=root, WORK=os.path.dirname(os.path.dirname(root))); sys.path[:0] = [HERE, os.path.join(HERE, '../engine/tools')]
    import arms_proofs as A, klib
    dice = random.Random(blade * 2 + side); s = 1 - 2 * side; log = []; flush = klib.G.flush
    def note(g): log.append(bytes(g.p.memory[0xC000:0xE000]) + bytes(g.p.memory[0xFF10:0xFF27])); flush(g)
    klib.G.flush = note                                          # once the frame's work is done, before what the tape writes for the next
    g = A.equip(blade, side)
    def frames(n, *keys):
        g.hold(*keys)
        g.step(n)
    def tap(k, n=2, more=()): frames(1, k, *more); frames(n - 1, *more)
    def ring(room, x, y, *foes):
        if g.r('room') != room: g.goto(room, x, y)
        g.clear()
        for k, v in dict(px=x, py=y, vy=0, cut=0, cut_step=0, cut_next=0, cut_wait=0, chain_wait=0, dir=side, face=side, masks=9, inv=0, streak=0, glow=9, layout=1).items(): g.w(k, v)
        frames(8)
        for j, (kind, dx, dy, hits) in enumerate(foes): g.put(j, kind, x + dx * s, y + dy, hits, 1 - side); g.a(j, 'open', 250)
        frames(1)
    ahead, behind = ('left', 'right') if side else ('right', 'left')
    C, B, F = klib.CRAWLER, klib.BRUTE, klib.FLY
    for foes in ([(B, 24, 0, 120), (C, 40, 0, 120)], [(C, 12, 0, 9), (C, 30, 0, 9), (F, 36, -20, 9)], [(B, 58, 0, 200)], []):
        ring(2, 80, 144, *foes); [tap('a') for _ in range(50)]; frames(30)
    for keys in (('up',), ('down',), (ahead,), (behind,)):
        for start in (0, 6, 14):                                   # on the ground, just off it, high up
            ring(2, 80, 144, (B, 22, 0, 200), (C, 4, -44, 60)); start and frames(start, 'b')
            [tap('a', 3, keys) for _ in range(8)]; frames(26)
    for lead in (4, 12, 20):
        ring(2, 60, 144, (B, 60, 0, 200)); tap(ahead, 3); frames(lead, ahead); [tap('a', 4, (ahead,)) for _ in range(6)]; frames(20)
    g.goto(A.YARD, 100, 144); g.w('boss_x', 100 + 26 * s); g.w('boss_y', 176); g.w('masks', 9); frames(2); [tap('a') for _ in range(60)]; frames(30)
    for part in range(4):
        ring(2, 80, 144, *[(dice.choice((C, B, F)), dice.randrange(-40, 60), -dice.choice((0, 0, 24)), dice.randrange(4, 60)) for _ in range(1 + part)]); held = ()
        for _ in range(110):
            if dice.random() < .5: held = tuple(k for k in ('left', 'right', 'up', 'down') if dice.random() < .3)
            tap(dice.choice('aaaab'), dice.randrange(2, 7), held)
        g.w('masks', 9)
    g.hold(); np.save(out, np.frombuffer(b''.join(log), np.uint8).reshape(len(log), -1)); g.p.stop(save=False)

def compare(blade, side, a, b, sa, sb):
    """The names that differ outside those, with the first frame of each."""
    span = lambda s: (lambda v: {n: (q, (v + [0xE000])[bisect(v, q)] - q) for n, (_, q) in s.items() if 0xC000 <= q < 0xE000})(sorted({q for _, q in s.values() if 0xC000 <= q < 0xE000}))
    from bisect import bisect_right as bisect
    A, B = span(sa), span(sb); bad = {}; seen = 0
    if len(a) != len(b): return {'frames': 0}, 0
    for n, (p, w) in A.items():
        if n in DRAWN or n in PLACES or n not in B: continue
        q, v = B[n]; w = min(w, v); x, y = a[:, p - 0xC000:p - 0xC000 + w], b[:, q - 0xC000:q - 0xC000 + w]; seen += 1; d = (x != y).any(1)
        if d.any(): bad[n] = int(np.argmax(d)), int(d.sum())
    d = (a[:, 0x2000:] != b[:, 0x2000:]).any(1)
    if d.any(): bad['the sound chip'] = int(np.argmax(d)), int(d.sum())
    return bad, seen

if __name__ == '__main__':
    if sys.argv[1] == 'play': play(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]); sys.exit()
    old, new, *want = sys.argv[1:]; tmp = tempfile.mkdtemp(); sy = {}; jobs = []; wrong = 0; way = os.environ.get('BEND')
    for tag, d in (('old', old), ('new', new)):
        root = os.path.join(d, 'build/wick-knight'); sy[tag] = symbols(root); rom = still(open(root + '.gbc', 'rb').read())
        if tag == 'new' and way: bend(rom, sy[tag], BLADES[want[0]], int(way))
        os.makedirs(os.path.join(tmp, tag, 'build')); [shutil.copy(q, os.path.join(tmp, tag)) for q in glob.glob(os.path.join(d, '*.blood'))]; open(os.path.join(tmp, tag, 'build/wick-knight.gbc'), 'wb').write(rom); open(os.path.join(tmp, tag, 'build/wick-knight.sym'), 'w').write(open(root + '.sym').read())
    for blade in want or BLADES:
        for side in (0, 1):
            for tag in ('old', 'new'): jobs.append((blade, side, tag))
    run = []; todo = jobs[:]; bad = []
    while todo or run:
        while todo and len(run) < int(os.environ.get('JOBS', 4)):
            blade, side, tag = j = todo.pop(0); run.append((j, subprocess.Popen([sys.executable, __file__, 'play', os.path.join(tmp, tag, 'build/wick-knight'), str(BLADES[blade]), str(side), os.path.join(tmp, '%s%d%s.npy' % j)])))
        j, p = run.pop(0); p.wait() == 0 or bad.append(j)
    assert not bad, bad
    for blade in want or BLADES:
        for side in (0, 1):
            a, b = (np.load(os.path.join(tmp, '%s%d%s.npy' % (blade, side, t))) for t in ('old', 'new')); off, seen = compare(blade, side, a, b, sy['old'], sy['new'])
            print('%-9s %s  %d frames, %d names: %s' % (blade, 'left ' if side else 'right', len(a), seen, 'the same' if not off else 'DIFFERENT ' + ', '.join('%s from frame %d (%d)' % (n, *v) if isinstance(v, tuple) else n for n, v in sorted(off.items(), key=lambda q: q[1])[:int(os.environ.get('SHOW', 24))])), flush=True); wrong += bool(off)
    shutil.rmtree(tmp); sys.exit(bool(wrong))
