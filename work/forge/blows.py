"""Real pickup, swing, single target and pack. All at level I, 60 LCD frames/sec."""

from arms import BANK, BRUTE, SYM, WEAPON, F, Q, arena


def armed(weapon, forged, face=0):
    g = arena(x=72)
    hand = "blade" if weapon < 8 else "ember"
    g.put(0, WEAPON, 72, 80, weapon)
    g.q.append((0xDD02, 129 if forged else 1))
    g.step(3)
    g.press("up", n=2)
    g.step(5)
    assert g.r(hand) == weapon and g.r("run_" + hand + "_level") == (129 if forged else 1)
    g.clear()
    for key, value in {"layout": 1, "glow": 9, "dir": face, "face": face, "inv": 0}.items():
        g.w(key, value)
    g.step(165)
    return g


def swing(weapon, forged, face=0):
    g = armed(weapon, forged, face)
    targets = {0: [58], 6: [-51, 55], 8: [23, 62], 12: [22, 67]}[weapon]
    px = 54 if weapon != 6 else 72
    if face:
        px = 144 - px
    g.w("px", px)
    for i, offset in enumerate(targets):
        g.put(i, BRUTE, px + (1 - 2 * face) * offset, 80, 240, 1 - face)
        g.a(i, "open", 110)
    g.step(6)
    if weapon == 0:
        g.w("chain_wait", 24)
        g.w("cut_next", 2)
    g.step()
    g.hold("a" if weapon < 8 else "b")
    for f in range(36):
        if f == 3:
            g.hold()
        g.step()
        g.shots.append(g.p.screen.image.convert("RGB"))
    damage = [240 - g.a(i, "hits") for i in range(len(targets))]
    g.p.stop(False)
    return damage, g.shots


def bench(weapon, forged, offsets, real=False):
    g = armed(weapon, forged)
    for i, offset in enumerate(offsets):
        g.put(i, BRUTE, 72 + offset, 80, 48 if real else 240, int(offset > 0))
    g.step(2)
    lost = [0] * len(offsets)
    if not real:

        def count(_):
            for i in range(len(offsets)):
                at = 0xC400 + F["hits"] + 16 * i
                lost[i] += 240 - g.p.memory[at]
                g.p.memory[at] = 240

        g.p.hook_register(BANK["camera"], SYM["camera"], count, None)
    for f in range(120 if real else 600):
        for k, v in {"px": 72, "push": 0, "inv": 129, "glow": 9, "dir": 0}.items():
            g.w(k, v)
        for i, x in enumerate(offsets):
            if real and (g.p.memory[0xC400 + 16 * i] != BRUTE or g.p.memory[0xC406 + 16 * i] >= 5):
                continue
            for k, v in {"x": 72 + x, "y": 80, "state": 0, "rest": 200, "knock": 0}.items():
                if not real or k != "state":
                    g.a(i, k, v)
        if weapon < 8:
            g.hold("a") if not f % 2 else g.hold()
        else:
            g.hold("b")
        g.step()
    kills = sum(
        g.p.memory[0xC400 + 16 * i] != BRUTE or g.p.memory[0xC406 + 16 * i] in (5, 6)
        for i in range(len(offsets))
    )
    g.p.stop(False)
    return kills if real else sum(lost) / Q / 10


if __name__ == "__main__":
    for w in (0, 6, 8, 12, 16):
        for upgraded in [False, True] if w != 16 else [False]:
            if w != 16:
                for d in (0, 1):
                    damage, frames = swing(w, upgraded, d)
                    print(w, upgraded, d, damage, flush=True)
                    if upgraded:
                        assert all(damage)
            pack = (24, 46, 66, -46)
            print(
                "DPS, pack DPS, kills in 2s",
                w,
                upgraded,
                bench(w, upgraded, (24,)),
                bench(w, upgraded, pack),
                bench(w, upgraded, pack, True),
                flush=True,
            )
