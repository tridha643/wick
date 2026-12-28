"""Replay each windup with and without an answer. No damage or invulnerability edits."""

import io
from fight import start, SYM

g = start(2, level=2)
m = g.p.memory
state = io.BytesIO()
g.p.save_state(state)


def reset(x, bare, attack):
    g.hold()
    state.seek(0)
    g.p.load_state(state)
    for k, v in dict(px=x, py=144, vy=0, sh_age=63, sh_bare=bare, sh_next=attack).items():
        m[SYM[k]] = v
    g.step(2)


def test(name, attack, bare, x, frames, keys, high=0):
    for avoid in (False, True):
        reset(x, bare, attack)
        m[SYM["sh_high"]] = high
        hits = []
        returned = False
        pos = []
        for t in range(frames):
            # A high throw catches a jump and misses someone who stays low.
            g.hold(*(keys(t) if avoid != bool(high) else ()))
            g.step()
            pos.append((t, g.r("px"), g.r("py"), g.r("boss_state"), g.r("sh_age"), g.r("masks")))
            if g.r("sh_return"):
                returned = True
            if g.r("masks") < 6:
                hits.append(t)
        print(name, avoid, "hurt", hits[:1], "returned", returned, flush=True)
        if avoid:
            assert not hits, (name, pos[max(hits[0] - 4, 0) : hits[0] + 1])
        else:
            assert hits and hits[0] >= 24, name
        if name == "parry" and avoid:
            assert (
                returned
                and g.r("boss_open")
                and g.r("boss_hp") + 256 * g.r("boss_hp", 1) < g.r("boss_most") + 256 * g.r("boss_most", 1)
            )


def jump(t):
    return ("a",) if 35 <= t <= 50 else ()


def early_jump(t):
    return ("a",) if 27 <= t <= 50 else ()


test("slam", 0, 0, 115, 81, jump)
test("fists", 1, 1, 115, 81, jump)
test("charge", 1, 0, 78, 76, lambda t: ("right", "down", "a") if 44 <= t <= 47 else ())
test("reach", 2, 0, 76, 73, lambda t: ("right",) if 13 <= t < 42 else ())
test("twice", 2, 1, 76, 146, lambda t: ("right",) if 13 <= t < 42 else ("left",) if 83 <= t < 112 else ())
test("low", 0, 1, 102, 83, early_jump)
test("high", 0, 1, 102, 83, early_jump, 1)
test("parry", 0, 1, 70, 82, lambda t: ("b",) if t == 47 else ())
reset(112, 0, 0)
m[SYM["masks"]] = 1
for t in range(95):
    g.hold()
    g.step()
    if g.r("killer") == 0x47:
        break
assert g.r("killer") == 0x47
print("killer", hex(g.r("killer")))
g.p.stop(False)
