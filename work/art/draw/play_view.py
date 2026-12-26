"""What the player sees, 160x144, no bar: a quiet moment, a hit, a kill, a weapon on the ground, a boss fight. Drawn through gb.py from compiled bytes, 10 sprites a line."""
import importlib, sys
from gb import *
from play import *
from ui_icons import ICONS
import export_bugs as XB
import bug_moves as BM
K = Hero(); ST = K.pal[3]; HD = K.pal[1]
def cut_up(a, x, y, pal):
    """A picture as 8x16 sprites from its top left."""
    a = np.pad(a, ((0, -a.shape[0] % 16), (0, -a.shape[1] % 8))); return [(x + i, y + j, a[j:j + 16, i:i + 8], pal, False) for j in range(0, a.shape[0], 16) for i in range(0, a.shape[1], 8) if a[j:j + 16, i:i + 8].any()]
def scene(area, grid, props, lit):
    A_ = importlib.import_module(area).area(); im = np.array(room(A_, grid, props, lit, w=10, h=9)); s = np.zeros(im.shape[:2], bool)
    for j, r in enumerate(grid.split()):
        for i, c in enumerate(r):
            if c == '#': s[j * 16 + 2:j * 16 + 16, i * 16:i * 16 + 16] = True
    return A_, im, s
def tinies(x, y, t):
    t += ' ' * (len(t) % 2); n = len(t) // 2; return [(x - n * 4 + i * 8, y, tiny(t[i * 2], t[i * 2 + 1]), 1, False) for i in range(n)]
def bug(k, st, i, x, y, pal): a, dx = BM.frame(k, BM.real(k, BM.moves(k)[st][1][i][0])).a, 0; return cut_up(a, x - a.shape[1] // 2, y - a.shape[0], pal)
def shot(area, grid, props, lit, sprites, extra=None, line=None):
    A_, im, solid = scene(area, grid, props, lit); s = Screen(160, 144); pal = {i: p for i, p in enumerate(K.pal)}; pal.update(extra or {}); o = s.show(im[:144], solid[:144], sprites, pal); assert s.lost == 0, (area, s.lost)
    if line is not None:
        for y in range(3):
            for x in range(160): o[y, x] = to8(BAR[line[y, x]])
    print(area, 'most on a line', s.line, 'sprites', s.oam); return Image.fromarray(o)
def pop(a, x, y, pal=1): return cut_up(a, x - a.shape[1] // 2, y, pal)
G = lambda *r: ' '.join(r)
E = '#........#'; F = '##########'
if __name__ == '__main__':
    out = []; W = {4: [(20, 20, 22), (31, 31, 31), (31, 31, 31)]}
    out.append(shot('crossing', G(F, E, E, E, E, E, E, F, F), [('candelabra', 5, 2), ('capital', 14, 2), *[('shaft', 14, y) for y in (4, 6, 8, 10, 12)]], 1, K.sprites('idle', 0, 60, 112)))
    pals = BM.palettes(1)
    hurt = K.sprites('hurt', 2, 62, 106, False, 1) + tinies(58, 56, 'lllsu') + bug('h', 'rush', 0, 92, 112, 5)
    out.append(shot('rootwell', G(F, E, E, E, E, E, E, F, F), [('husk', 12, 0), ('root', 2, -2)], 0, hurt, {5: pals[BM.colour('h', 'rush')]}))
    p3 = BM.palettes(3); kill = K.sprites('slash_b', 1, 60, 112, False, 3) + cut_up(points(150), 84, 70, 1) + cut_up(times(3), 84 + points(150).shape[1], 70, 1) + bug('s', 'burst', 0, 100, 112, 4)
    out.append(shot('cistern', G(F, E, E, E, E, E, E, F, F), [('outfall', 4, 1), *[('pipe', 15, y) for y in range(2, 14)]], 1, kill, {4: p3[BM.colour('s', 'burst')]}))
    ar = ICONS['arm_2'][0]; n = dict(NAMES_)['MATCH SPEAR']; w = n.shape[1] + 16; gnd = K.sprites('idle', 30, 52, 112) + cut_up(n, 104 - w // 2, 60, 1) + cut_up(MARKS_[2], 104 - w // 2 + n.shape[1], 60, 1) + cut_up(ar, 98, 95, 4)
    import arms as AR
    out.append(shot('mothwood', G(F, E, E, E, E, E, E, F, F), [('moth', 3, 2)], 1, gnd, {4: AR.TINTS[2]}))
    import stage, boss_bell as BB
    cams = []; old = stage.Stage.tick
    def tick(s): old(s); cams.append(int(s.cam)); s_[0] = s
    s_ = [None]; stage.Stage.tick = tick; BB.scene(); s = s_[0]; k = int(sys.argv[1]) if len(sys.argv) > 1 else 675
    deep = np.array(room(s.area, ' '.join(s.g + ['#' * len(s.g[0])]), [], 0, w=len(s.g[0]), h=9))[128:144, cams[k]:cams[k] + 160]; im = np.vstack([s.frames[k], deep]); ln = boss_line(.58, (7, 14))
    for y in range(3):
        for x in range(160): im[y, x] = to8(BAR[ln[y, x]])
    out.append(Image.fromarray(im))
    names = ['quiet', 'hit', 'kill', 'weapon', 'boss']
    for n_, o in zip(names, out): o.save(f'../play_{n_}.png')
    q = Image.new('RGB', (3 * 164, 2 * 148), (50, 50, 50)); [q.paste(o, (i % 3 * 164, i // 3 * 148)) for i, o in enumerate(out)]; q.save('../play_1x.png'); q.resize((q.width * 3, q.height * 3), 0).save('../play.png')
