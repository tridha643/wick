"""How long does any boss part go wholly unseen because of the sprite limits? Counts frames in a row, in the preview fights."""
import sys, os; os.environ['ROM'] = '1'
import importlib, collections, gb, boss_rig, stage
P0 = boss_rig.Player.sprites; S0 = gb.Screen.show; now = {}
def sprites(s, *a, **k):
    out = []; r = P0(s, *a, **k); now['own'] = {}
    for i, p in enumerate(s.shown):
        if p != 255:
            for t in s.r.pics[p]['tiles']: now['own'].setdefault(id(t), []).append(i)
    return r
LOG = []; SHOW = list(map(int, sys.argv[2:]))
run = collections.Counter(); worst = collections.Counter()
def show(s, back, solid, sp, pals):
    im = S0(s, back, solid, sp, pals); n = [0] * 128; on = 0; seen = collections.Counter(); want = collections.Counter()
    for x, y, px, pal, f in sp:
        if not (-8 < x < 160 and -16 < y < 128): continue
        on += 1; ok = 0
        for l in range(max(0, y), min(128, y + 16)):
            if on <= 40 and n[l] < 10: ok += l < 112
            if on <= 40: n[l] += 1
        vis = sum(1 for l in range(max(0, y), min(112, y + 16)))
        for i in now.get('own', {}).get(id(px), [])[:1]:
            if vis >= 4: want[i, x // 40] += vis; seen[i, x // 40] += ok
    for k in list(run):
        if k not in want: run[k] = 0
    for k in want: run[k] = run[k] + 1 if seen[k] == 0 else 0; worst[k[0]] = max(worst[k[0]], run[k]); run[k] > 2 and print('at', len(LOG), k, run[k], 'wants', want[k], 'on screen', on)
    LOG.append(0); return im
boss_rig.Player.sprites = sprites; gb.Screen.show = show; stage.Screen.show = show
s = importlib.import_module('boss_' + sys.argv[1]).scene(); [print('  ', i, s.log[i][1:3]) for i in SHOW if i < len(s.log)]; print('RUNS', sys.argv[1], {s.rig.parts[k]['name']: v for k, v in worst.items() if v})
