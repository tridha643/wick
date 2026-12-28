"""Every gun swapped for every other in the middle of a shot: nothing it painted stays on the wall, and the new gun has its own pictures.
Run with WORK=$PWD PYTHONPATH=work/engine/tools:work/weapons from the built checkout."""
import sys
from multiprocessing import Pool
from arms import BLADES, CRAWLER, FISTS, GREAT_HALL, WEAPON, arena

RUSH = 5
GUNS = [int(n) for n in sys.argv[1:]] or [*range(8, 17)]


def take(g, weapon, slot):
    """From the floor, at level VII. The pickup holds still for nine frames, then the new art goes first."""
    g.w('layout', 0)
    g.put(slot, WEAPON, g.r('px'), g.r('py'), weapon)
    g.q.append((0xdd02 + 16 * slot, 7))
    g.step(3)
    g.press('up', n=2)
    g.step(30)
    held = g.r('blade' if weapon in BLADES else 'ember')
    assert held == weapon, (weapon, held)
    g.w('layout', 1)


def hall(gun):
    g = arena(x=72)
    g.goto(GREAT_HALL, 44, 176)
    g.clear()
    if gun != 8:
        take(g, gun, 5)
    for name, value in dict(inv=129, glow=9, dir=0, face=0).items():
        g.w(name, value)
    g.step(20)
    return g


def pictures(g, gun):
    """The gun's own tiles. The Chain spear has 30, and six for the wall; the bow and the Scatter send theirs for the wall with each shot."""
    m = g.p.memory
    if gun == 12:
        return m[1, 0x8520:0x8700] + m[0, 0x94a0:0x9500]
    return m[1, 0x8520:0x8760]


def painted(g):
    m = g.p.memory
    return m[0, 0x9800:0x9c00] + m[1, 0x9800:0x9c00]


def swap(pair):
    old, new = pair
    fresh = hall(new)
    want = pictures(fresh, new)
    fresh.p.stop(save=False)
    found = []
    for wait in (3, 5, 8, 16):
        g = hall(old)
        clean = painted(g)
        for i, d in enumerate((38, 58, 78)):
            g.put(i, CRAWLER, g.r('px') + d, 176, 220, 1)
            g.a(i, 'open', 120)
        g.step(4)
        g.hold('b')
        g.step(wait)
        g.hold()
        touched = clean != painted(g)
        for i in range(3):
            g.a(i, 'hits', 0)
            g.a(i, 'state', 0)
        take(g, new, 5)
        g.step(20)
        left = sum(a != b for a, b in zip(clean, painted(g)))
        wrong = sum(a != b for a, b in zip(want, pictures(g, new)))
        found.append((wait, touched, left, wrong))
        g.p.stop(save=False)
    return old, new, found


def blade(pair):
    """The Match spear and the Wax fists paint too: another blade taken at any point of the combo."""
    old, wait = pair
    g = hall(8)
    take(g, old, 5)
    clean = painted(g)
    for i, d in enumerate((30, 55, 80)):
        g.put(i, CRAWLER, g.r('px') + d, 176, 220, 1)
        g.a(i, 'open', 120)
    g.step(4)
    touched = False
    for f in range(wait):
        g.hold('a') if f % 6 < 2 else g.hold()
        g.step()
        touched |= clean != painted(g)
    g.hold()
    # On his way to the Match spear he'd fly past the new blade.
    g.step(2)
    while g.r('sp_state') == RUSH:
        g.step()
    for i in range(3):
        g.a(i, 'hits', 0)
        g.a(i, 'state', 0)
    take(g, 0, 5)
    g.step(20)
    left = sum(a != b for a, b in zip(clean, painted(g)))
    g.p.stop(save=False)
    return old, wait, touched, left


if __name__ == '__main__':
    pairs = [(a, b) for a in GUNS for b in GUNS if a != b]
    bad = 0
    with Pool(4) as pool:
        for old, new, found in pool.imap(swap, pairs):
            wrong = any(left or art for _, _, left, art in found)
            bad += wrong
            print(old, 'to', new, 'BAD' if wrong else 'ok', '(frames held, wall painted, cells left, picture bytes wrong)', *found, flush=True)
        for old, wait, touched, left in pool.imap(blade, [(b, w) for b in (2, FISTS) for w in range(20, 100, 8)]):
            bad += bool(left)
            print('blade', old, 'after', wait, 'frames, wall painted:', touched, 'cells left:', left, flush=True)
    assert not bad, bad
    print('Swaps passed')
