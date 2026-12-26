"""One real frame of the old game, and the same moment in the new look. python style.py OUT.png [seed frame]"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from kit import *
import commons, old_well, hero, fx, creatures
from bot import Bot
from wf import Game, OLD

seed, when = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 2 else (0, 0)
g = Game(OLD, view=True); b = Bot(g, seed)
best = None
for i in range(when + 1 if when else 1500):
    g.step(b.keys())
    ms = [m for m in g.monsters() if m[0] < 4 and 40 < ((m[2] - g['cam']) & 255) < 112]
    shots = sum(g.at('b0', 40)[k * 4] in (1, 2, 3) for k in range(10))
    crates = sum(32 <= t < 36 for t in g.m[0xD000:0xD400])
    score = len({m[0] for m in ms}) * 4 + min(shots, 2) * 3 + min(crates, 16) / 8 + (not g['inv']) if not g['biome'] else 0
    if (when and i == when) or (not when and (best is None or score > best[0])):
        raw = g.m[0xD000:0xD400]
        best = (score, i, g.image(), dict(px=g['px'], py=g['py'], cam=g['cam'], dir=g['dir'], ground=g['ground'], vy=g['vy'], wait=g['seed_wait'], hearts=g['hearts'], ammo=g['ammo'], chain=g['chain']), g.monsters(), [g.at('b0', 40)[k * 4:][:4] for k in range(10)], raw)
_, i, old, s, ms, shots, raw = best
print('frame', i, s, ms)
place = old_well.place(); place['pal'][CRATE] = commons.WOOD
top = s['cam'] >> 4
rows = []
for r in range(-1, 11):
    line = raw[((top + r) & 15) * 64:][:20:2]
    rows.append(''.join('.' if t < 32 else '=' if t < 36 else '|' if t < 40 else '#' for t in line))
im = well(place, rows, (0, 1, 2), first=(top - 1) & 15)
y0 = 16 + s['cam'] % 16
im = im[y0:y0 + 144]
sc = Screen(im)
A, F, C = hero.animations(), fx.effects(), creatures.creatures()
at = lambda y: ((y - s['cam'] + 60) & 255) - 60
name, k = ('shoot', 0) if s['wait'] > 5 else ('shoot', 1) if s['wait'] > 3 else ('idle', 1) if s['ground'] else ('fall', 1)
hx, hy = s['px'] + 8, at(s['py']) + 16
sc.frame(A[name][1][k][0], hx, hy, bool(s['dir']))
if s['wait'] > 3: sc.frame(F['flash'][0 if s['wait'] > 5 else 1][0], hx, hy)
for q in shots:
    if q[0] in (1, 2, 3): sc.frame(F['bullet'][0][0], q[1] + 4, at(q[2]) + 6)
for m in ms:
    n = {1: ('crawler', 'walk'), 2: ('moth', 'fly'), 3: ('urchin', 'walk')}.get(m[0])
    if n: sc.frame(C[n[0]][n[1]][1][m[6] // 8 % 4][0], m[1] + 8, at(m[2]) + 16, bool(m[3]))
new = sc.show(commons.SPRITES)
try:
    import gifts
    B = gifts.bar(); T = gifts.font_bar() if hasattr(gifts, 'font_bar') else {}
    line = ['blank'] + ['heart' if n < s['hearts'] else 'heart_empty' if n < 4 else 'blank' for n in range(5)] + ['blank'] + ['shots%d' % max(0, min(2, s['ammo'] - 2 * n)) if n < 4 else 'blank' for n in range(6)] + ['blank'] * 2 + list('0016') + ['blank']
    px = np.array(new)
    for x, n in enumerate(line):
        t = B.get(n) if n in B else T[n]
        px[136:, x * 8:x * 8 + 8] = np.array([to8(c) for c in place['pal'][BAR]], np.uint8)[t]
    new = Image.fromarray(px)
except Exception as e: print('no bar yet', e)
sheet([old, new], 2, 3).save(sys.argv[1])
