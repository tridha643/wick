"""How much light a gun puts on the screen, from the picture alone: WORK=<build> guns_seen.py [gun ...]

One tap of the trigger at a brute, whoever stands furthest for that gun. Every sprite is taken as the console shows it, the
first ten on a line and the first one on top, and sorted into muzzle, shot, trail and impact by its tiles. For each: frames
on screen, the most dots lit in one frame, the most light (dots times their brightness, 0 to 1), and the widest and tallest."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, '../engine/tools')
sys.path.insert(0, TOOLS); os.chdir(TOOLS)
import numpy as np
from arms import *
NAMES = 'spark scatter gob needle mines halo jet moths'.split(); FAR = dict(gob=51, scatter=34, jet=42)
KINDS = 'muzzle shot trail impact'.split()

def pictures():
    "which of a gun's 18 sprites are what, from the art's own tables. An old build has none, and one sprite a shot"
    out = {}; path = os.path.join(os.environ['WORK'], 'knight_shots.blood'); s = open(path).read() if os.path.exists(path) else ''
    for block in re.split(r'shots: (?=[A-Z]+_SHOTS)', s)[1:]:
        q = dict(re.findall(r'(side|up|tail|tail_up|hit|hit_right|blast): "([^"]*)"', block)); name = block.split('_')[0].lower(); kind = {}
        for k, c in dict(shot=q['side'] + q['up'], trail=q['tail'] + q['tail_up'], impact=q['hit'] + q['hit_right'] + q['blast']).items():
            for l in c: kind[ord(l.upper()) - 65] = k
        out[name] = kind
    return out

def see(i, d=0, far=None, frames=70, each=None):
    name = NAMES[i - 8]; mine = PICTURES.get(name); g = equip(i, d); g.step(70); x = 72 + (far or FAR.get(name, 48)) * (1 - 2 * d)
    g.put(0, BRUTE, x, 80, 240, 1 - d, rest=250); g.w('pin_flash', 0); g.w('inv', 0); g.step(6); seen = {k: [] for k in KINDS}; mem = g.p.memory; last = None
    for t in range(frames):
        g.hold(*(['b'] if t < 2 else [])); g.step(1); scr = np.asarray(g.p.screen.image.convert('RGB')).astype(float); who = np.full((144, 168), -1); on = np.zeros(144, int)
        for n in range(40):
            y, X, tile, at = mem[0xFE00 + 4 * n:0xFE00 + 4 * n + 4]; y -= 16; X -= 8
            if y <= -16 or y >= 144: continue
            bank = at >> 3 & 1; kind = None; own = tile - 82
            if bank and 0 <= own < 36: kind = (mine or {}).get(own // 2, 'impact' if own // 2 >= 16 else 'shot')
            elif not bank and 218 <= tile < 240 and mine and g.r('gun_age') < 8: kind = 'muzzle'
            elif not bank and tile in STAR: kind = 'impact'
            for v in range(16):
                Y = y + v
                if not 0 <= Y < 144 or on[Y] >= 10: continue
                on[Y] += 1; r = 15 - v if at & 0x40 else v; a = 0x8000 + (tile & 254) * 16 + r * 2; lo, hi = mem[bank, a], mem[bank, a + 1]
                for u in range(8):
                    b = u if at & 0x20 else 7 - u
                    if (lo >> b | hi >> b) & 1 and 0 <= X + u < 160 and who[Y, X + u] < 0: who[Y, X + u] = KINDS.index(kind) if kind else 9
        # What's in the list now is what the next picture shows.
        who, last = last, who
        if who is None: continue
        for k, kind in enumerate(KINDS):
            m = who[:, :160] == k
            if m.any(): ys, xs = np.nonzero(m); seen[kind].append((t, int(m.sum()), float((scr[m].max(1) / 255 * scr[m].mean(1) / 255).sum()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1))
        if each: each(t, scr, who[:, :160])
    g.p.stop(save=False); return seen

PICTURES = pictures(); STAR = range(0x80, 0x88)     # what every blow leaves
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        for kind, q in see(NAMES.index(n) + 8).items():
            print(f'{n:8}{kind:8}' + (f'{len(q):3} frames  {max(a[1] for a in q):4} dots  {max(a[2] for a in q):6.1f} light at frame {max(q, key=lambda a: a[2])[0]:2}  {max(a[3] for a in q):2} by {max(a[4] for a in q):2}' if q else '  nothing'))
