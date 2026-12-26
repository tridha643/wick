"""What the creatures do with their poses: timings in 60ths of a second, their shots, their colours."""
from bugs import *
NAMES = dict(c='crawler', f='fly', h='hopper', x='charger', s='spitter', k='shield bearer', w='wisp', d='diver', e='lunger', p='dropper', a='acolyte', q='gunner', R='ringer')
ALL = POSES + ['burst_1', 'burst_2', 'extra_1', 'extra_2']
STATES = ['calm', 'rear', 'rush', 'tired', 'broken', 'flung', 'burst', 'special']
CALM = dict(c=8, f=3, h=14, x=8, s=11, k=10, w=9, d=6, e=9, p=6, a=9, q=10, R=15)
REAR = dict(c=(8, 14), f=(8, 12), h=(8, 12), x=(14, 22), s=(10, 14), k=(10, 14), w=(10, 14), d=(8, 14), e=(8, 12), p=(8, 12), a=(8, 12), q=(10, 16), R=(14, 24))
RUSH = dict(c=(5, 9), f=(4, 4), h=(14, 10), x=(3, 3), s=(5, 11), k=(6, 10), w=(4, 4), d=(3, 3), e=(12, 10), p=(20, 4), a=(5, 10), q=(4, 8), R=(4, 18))
AGAIN = 'fxwd'                                                          # their rush lasts as long as the engine says, so it loops


def real(kind, p):
    """The pose a slot shows; kinds with no pose of their own there stand still."""
    if not p.startswith('extra'): return p
    x = CAST['R' if kind == 'R' else kind.lower()][3]; return x[int(p[-1]) - 1] if x else 'move_' + p[-1]


def moves(kind):
    k = kind if kind == 'R' else kind.lower(); t = kind.isupper() and kind != 'R'
    r1, r2 = REAR[k]; h1, h2 = RUSH[k]; c = CALM[k] + t * 2; sp = dict(a=3, e=22, p=16).get(k, c)
    return dict(calm=(1, [('move_1', c), ('move_2', c)]), rear=(0, [('wind_1', r1), ('wind_2', r2 + (6 if t else 0))]),
                rush=(k in AGAIN, [('hit_1', h1), ('hit_2', h2)] * (3 if k == 'q' else 1)), tired=(0, [('tired', 30)]), broken=(0, [('stun', 40)]), flung=(0, [('body', 30)]),
                burst=(0, [('burst_1', 3), ('burst_2', 5)]), special=(1, [('extra_1', sp), ('extra_2', sp)]))


def small(w, h, *rows, up=0):
    b = np.zeros((16, w), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r): b[y + up, x] = 0 if c == '.' else int(c)
    return b
def wave(k):
    """The ringer's shock running along the floor."""
    b = Bug(); y = 6 - k
    b.poly([(1, 16), (6, 12), (9 + k, y), (14, y + 1.6), (11.4, y + 4), (12.6, 9), (15, 16)], 2); b.line([(5, 14), (10 + k, y + 2)], 3); b.line([(9, 15), (11, 9)], 3); b.dot((2 + k * 2, 11), (5 - k, 8), c=3); b.done(); return b.a if b.dx == 0 else b.a
SHOTS = {                                                               # name -> pictures, 8 or 16 across
    'glob': [small(8, 16, '..111...', '.12221..', '1233221.', '1232221.', '1222221.', '.12221..', '..111...', up=4), small(8, 16, '.1111...', '123221..', '1332221.', '1222221.', '.122221.', '..1111..', up=5)],
    'splat': [small(16, 16, '......1.........', '..1..121..1.....', '.121.121.121....', '..1...1...1..1..', '......11....121.', '.1...1221..1.1..', '121.123321121...', '.1.12332232211..', '..12222222222211', up=7)],
    'bolt': [small(8, 16, '.1111111', '12233333', '.1111111', up=6), small(8, 16, '..111111', '.1223333', '..111111', up=6)],
    'wave': [wave(0), wave(1)],
    'thread': [small(8, 16, *['...3....'] * 16)],
}
P_NAMES = ['PLAIN', 'TOUGH', 'DANGER', 'COLD']
TINT = [(19, 19, 25), (18, 22, 19), (18, 21, 29), (21, 19, 28), (23, 20, 25), (13, 13, 21)]
def palettes(area): return [(2, 1, 3), TINT[area], (31, 31, 31)], [(3, 1, 5), (20, 12, 28), (31, 28, 31)], [(5, 0, 2), (28, 4, 5), (31, 27, 20)], [(2, 5, 13), (8, 20, 28), (28, 31, 31)]
def colour(kind, state): return 2 if state == 'rush' else 3 if kind == 'w' else 1 if kind.isupper() else 0
