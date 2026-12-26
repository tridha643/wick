"""The three rooms of the Crossing and a chandler's, as they'd stand with none, two and four lamps lit: ../crossing.png."""
from toys import *
from gb import Hero, Screen
from kit import room
H = Hero(); A = CELLS['crossing']; W = hall.WINDOWS
ROOMS = dict(
    wake=("""#######..####### ####........#### ##............## #.....----.....# #..............# #..--......--..# #..............# #.....----...... #............L.. #####..#########""", (16, 32), ('idle', 126, 144)),
    door=("""#######..####### #####......##### ###..........### ##....----....## #..............# #...--....--...# #..............# #.--........--.# #..............# ......####...... .....######..... ################""", (48, 48), ('idle', 160, 144)),
    end=("""############## #............# #............# #............# #............. #............. #.........#### .......--##### .........##### #####---.##### #####....##### #######..#####""", (64, 0), ('idle', 104, 144)),
    shop=("""############## ###........### ##..........## #............# #............# #............# #............. ....------.... .............. ##############""", (16, 16), ('idle', 92, 144)))
def things(r, k, t=0):
    lit = [i < k for i in range(4)]; win = lambda i, x, y: (f"window_{W[i]}_{'lit' if lit[i] else 'dark'}", x, y)
    if r == 'wake': return [win(0, 10, 8), win(1, 18, 8), ('shelf', 2, 12)] + [(f'stub_{s}', 2 + x, 12 + y) for s, (x, y) in zip((1, 1, 2, 1, 3, 5, 6, 0), hall.SPOTS)] + [('mirror_2', 6, 12)]
    if r == 'door': return [('seal_door_open' if k == 4 else 'seal_door', 13, 10)] + [(f'seal_{W[i]}', 13 + (1, 3, 1, 3)[i], 10 + (2, 2, 4, 4)[i]) for i in range(4) if lit[i] and k < 4] + [('elder_1', 8, 18)]
    if r == 'end': return [win(2, 14, 6), win(3, 20, 4), ('puddle_1', 9, 14)]
    return [('stall', 2, 9), ('chandler_1', 3, 13), ('forge_2', 15, 13)]
def view(r, k):
    g, (cx, cy), (an, hx, hy) = ROOMS[r]; q = [list(p) for p in WARMTH[k]]; w, h = len(g.split()[0]), len(g.split())
    if r == 'door': q[SLICK], q[DANGER] = COLOURS[4:]
    else:
        two = (0, 1) if r == 'wake' else (2, 3); q[SLICK], q[DANGER] = COLOURS[two[0]], COLOURS[two[1]]
    b = dict(A); b['lit'] = q; b['pics'] = dict(A['pics']); T = things(r, k)
    for n, *_ in T: a, pal, _ = PICS[n]; p = Pic(a.shape[1], a.shape[0], pal); p.a[:] = a; b['pics'][n] = p
    im = np.array(room(b, g, T, 1, None, w, h)); im = np.pad(im, ((0, 64), (0, 0), (0, 0)))[cy:cy + 144, cx:cx + 160]; s = Screen(160, 144)
    return Image.fromarray(s.show(im, np.zeros(im.shape[:2], bool), H.sprites(an, 5, hx - cx, hy - cy), dict(enumerate(H.pal))))
if __name__ == '__main__': sheet([view(r, k) for k in (0, 2, 4) for r in ROOMS], 4, 2, 4).save('../crossing.png')
