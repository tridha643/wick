"""Poses of an outfit, enlarged: dress_view.py OUT.png 'beeswax' [pose or start of one ...]. `all` for every outfit, one a row."""
import json, sys
from wardrobe import *
import fit
FIT = json.load(open('hero_fit.json'))
def shown(im, n, outfit, x, y):
    body, fire = OUTFITS[outfit]; a, (h, hx, hy) = dressed(n, outfit, FIT[n].get(outfit, (0, 1.)), fit.room_of(FIT[n]['spots'])); g = F[n]
    if n in SHELL: paint(im, SHELL[n].a, x - 24, y - 16, fire); paint(im, a, x - CX, y - GY, body); return
    fl = FLAMES['calm_1', 3]; fx, fy = flame_root(n); paint(im, fl.a, x + fx - 8, y + fy - 15, fire)
    paint(im, a, x - CX, y - GY, body); paint(im, h, x + hx, y + hy, LOOKS['suit'][1])
    for aim, at in ((g.aim, g.hand), (g.aim2, g.palm)):
        if aim is not None:
            q = np.zeros((37, 37), np.uint8)
            for (u, v), c in blade(aim).items(): q[v + 18, u + 18] = c
            paint(im, q, x + at[0] - 18, y + at[1] - 18, STEEL)
if __name__ == '__main__':
    out, look, *want_ = sys.argv[1:]; names = [n for n in F if not want_ or any(n == q or n.startswith(q + '_') for q in want_)]
    looks = list(OUTFITS) if look == 'all' else [look]; CW, CH, Z = 46, 54, 4 if len(want_) and len(names) < 13 else 3; per = 14 if len(looks) == 1 else len(names)
    lines = [(l, names[i:i + per]) for l in looks for i in range(0, len(names), per)]
    im = Image.new('RGB', (per * CW, len(lines) * CH), to8((2, 7, 9)))
    for r, (l, ns) in enumerate(lines):
        for k, n in enumerate(ns): shown(im, n, l, k * CW + 24, r * CH + 48)
    im.resize((im.width * Z, im.height * Z), 0).save(out); print(im.size, len(names))
