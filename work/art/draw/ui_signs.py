"""Pictures over doors: a hanging board in the area's own colours. Open: GLOW (0 wall, 1 orange, 2 ink, 3 pale). Shut: ROCK (0 wall, 1 black, 2 stone), so it goes grey with the wall."""
from tempfile import gettempdir
from ui import *
SIGNS = ['weapon', 'bottle', 'anvil', 'shop', 'pile', 'skull', 'clock', 'dash', 'cling', 'wings', 'flare', 'chest', 'shard', 'lamp']
GLOW, ROCK = 6, 2
def frame():
    """32x32: two links of chain and a board 24x24, cut corners."""
    a = np.zeros((32, 32), np.uint8); a[3:29, 3:29] = 2; a[4:28, 4:28] = 1; a[5:27, 5:27] = 2
    for y, x in ((3, 3), (3, 28), (28, 3), (28, 28)): a[y, x] = 0
    for y, x in ((4, 4), (4, 27), (27, 4), (27, 27)): a[y, x] = 2
    for x in (9, 22): a[0:3, x - 1:x + 2] = 2; a[0:3, x] = 1
    return a
def sign(n, shut=False):
    a = frame(); p = ICONS[n][0]; q = np.choose(p, [2, 2, 1, 3]); a[8:24, 8:24] = q
    return np.choose(a, [0, 2, 1, 2]).astype(np.uint8) if shut else a.astype(np.uint8)
if __name__ == '__main__':
    import importlib; names = 'crossing rootwell belfry cistern mothwood snuffer'.split(); o = Image.new('RGB', (14 * 34, 6 * 4 * 34 // 2))
    for i, n in enumerate(names):
        A = importlib.import_module(n).area()
        for lit in (0, 1):
            for j, k in enumerate(SIGNS):
                sh = j % 4 == 3 if lit else j % 3 == 1; pal = A['lit' if lit else 'dark'][ROCK if sh else GLOW]; o.paste(Image.fromarray(np.array([[to8(pal[v]) for v in r] for r in sign(k, sh)], np.uint8)), (j * 34, (i * 2 + lit) * 34))
    o.save(f'{gettempdir()}/signs1.png'); o.resize((o.width * 3, o.height * 3), 0).save(f'{gettempdir()}/signs.png')
