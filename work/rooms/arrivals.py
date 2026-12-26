"""Wait one second in each live doorway, with arrival invulnerability disabled."""
import io

from glance import G, SHUT, load
from klib import BANK, SYM
from proofs import living


def arrivals():
    g = G(boot=150)
    m = g.p.memory
    frames = None
    hits = []

    def entered(_):
        nonlocal frames
        if frames is None:
            frames = 0

    def player(_):
        nonlocal frames
        if frames is not None:
            m[SYM['inv']] = 0
            frames += 1

    def hurt(_):
        if frames is not None and frames <= 60:
            hits.append((frames, m[SYM['m_kind']], m[SYM['m_x']], m[SYM['m_y']]))

    for name, hook in [('remember_door', entered), ('player', player), ('hurt', hurt)]:
        g.p.hook_register(BANK[name], SYM[name], hook, None)
    start = io.BytesIO()
    g.p.save_state(start)
    count = 0
    failures = []
    for i, r in enumerate(load()):
        for flip in range(1 + int(r.mirror)):
            for side in range(4):
                if not any(r.g[y][x] == '.' for x, y in r.door(side)):
                    continue
                start.seek(0)
                g.p.load_state(start)
                frames = None
                hits.clear()
                arrive = side ^ flip if side < 2 else side
                # Give an upward arrival a floor, or idling can send him back to the previous room.
                exits = [0, 0, 0, SHUT if side == 3 else 0]
                g.door(i, flip=flip, side=arrive, exits=exits, kind=r.kind, area=r.area)
                for _ in range(150):
                    g.step()
                    if hits or frames == 61:  # through the end of the 60th player update
                        break
                count += 1
                if hits or frames != 61 or g.r('room') != i:
                    failures.append((i, r.name, flip, arrive, frames, hits[:1], g.info()))
    g.p.stop(save=False)
    assert not failures, failures
    print(count, 'entrances safe through 60 player updates without grace')


def opening():
    g = G(boot=150)
    g.walk(2)
    assert not living(g)
    g.w('px', 56)
    g.w('py', 144)
    for wave, size in ((2, 2), (1, 3)):
        for _ in range(100):
            g.step()
            if g.r('waves') == wave and living(g):
                break
        assert g.r('ambush') and len(living(g)) == size, (wave, living(g))
        g.clear()
    g.step(60)
    assert not g.r('ambush')
    g.walk(3)
    assert g.r('room') == 95 and len(living(g)) == 1
    assert all(g.r('cells', 0x80+x) >= 0x80 for x in range(6))
    g.p.stop(save=False)
    print('Broken Hall opens after two then three, Needle Pit has six safe cells and one fly')


if __name__ == '__main__':
    opening()
    arrivals()
