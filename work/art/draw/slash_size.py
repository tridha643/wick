"""How big and bright every slash is, old beside new: python3 slash_size.py [blade ...]. From the pictures alone, without him.

The old ones come out of the game file as it was in OLD, the new ones from blade_moves.py, less the weapon itself. The Match
isn't drawn there, so it's measured in the game file, weapon and all. For each stroke, by picture: lit pixels (all but the darkest colour), white ones,
the thickest point, width by height, and the frames it's on screen. `peak` is the most lit picture."""
import re, subprocess, sys
import numpy as np
import blade_moves as M
from blade_write import OLD, ROOT

def thick(m):
    """The side of the biggest square that fits."""
    n = 0; a = m.astype(bool)
    while a.any(): n += 1; a = a[1:, 1:] & a[:-1, 1:] & a[1:, :-1] & a[:-1, :-1]
    return n
def size(a):
    m = a > 1
    if not m.any(): return 0, 0, 0, 0, 0
    ys, xs = np.nonzero(m); return int(m.sum()), int((a == 3).sum()), thick(m), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1
def old_ones():
    s = subprocess.run(['git', '-C', ROOT, 'show', OLD + ':knight_weapons.blood'], capture_output=True, text=True, check=True).stdout; i = s.index('fn arcs() ->'); out = []
    for n in re.findall(r'(?m)^ +(?:part\(\w+|lit\(\d+), (\w+),', s[i:s.index('\n}\n', i)]):
        out.append(np.array([['.123'.index(c) for c in l.strip()] for l in re.search(r'const ' + n + r': str = """\n(.*?)\n +"""', s, re.S)[1].split('\n')]))
    return out
def slash(pic, name):
    """What of a picture isn't the weapon, as it ends up on the sprites."""
    q = M.pack(M.floor(pic, name)); a = np.zeros((M.H, M.W), np.uint8); y, x = q['y'] + M.OY, q['x'] + M.OX; a[y:y + q['a'].shape[0], x:x + q['a'].shape[1]] = q['a']; a[pic.blade] = 0; return a
def rows(blades=None):
    old = old_ones(); out = []
    for b, blade in enumerate(M.BLADES):
        for m, name in enumerate(M.NAMES):
            if blades and blade not in blades: continue
            was = [(size(old[(b * 5 + m) * 3 + k]), 3) for k in range(3)]
            now = [(size(slash(f(), name)), n) for f, n in M.MOVES[blade][name].pictures] if blade in M.MOVES else None; out.append((blade, name, was, now))
    return out
def text(blades=None):
    out = ['%-9s %-7s %-34s %-34s %s' % ('', '', 'old peak: lit white thick size frames', 'new', 'lit, picture by picture')]
    for blade, name, was, now in rows(blades):
        p = lambda q: '%3d %3d %2d %2dx%-2d %2d' % (*max(q)[0], sum(n for s, n in q if s[0] > 8)) if q else '-'
        ok = '' if not now else 'ok' if max(now)[0][0] >= max(was)[0][0] and max(s[1] for s, _ in now) >= max(s[1] for s, _ in was) else 'LESS'
        out.append('%-9s %-7s %-34s %-29s %-4s %s | %s' % (blade, name, p(was), p(now), ok, ' '.join(str(s[0]) for s, _ in was), ' '.join('%dx%d' % (s[0], n) for s, n in now or [])))
    return '\n'.join(out)
if __name__ == '__main__': print(text(sys.argv[1:]))
