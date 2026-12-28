"""Use the published beginner's Pin inputs. On the other trials use each weapon in turn."""

import io, statistics
from hall import enter, root, SYM, BANK, sys
from klib import BLADES

sys.path.insert(0, str(root / "work/final"))
from beginner import Beginner


def start(area, weapon=0, level=1):
    def plain(m):
        m[SYM["blade" if weapon in BLADES else "ember"]] = weapon
        m[SYM["run_blade_level"]] = m[SYM["run_ember_level"]] = level
        m[SYM["run_oils"] : SYM["run_oils"] + 3] = [255] * 3
        m[SYM["run_oil_mask"] : SYM["run_oil_mask"] + 2] = [0, 0]

    g, _ = enter(area, equip=plain)
    g.hold("right")
    g.step(43)
    g.hold()
    g.p.hook_deregister(BANK["equip"], SYM["equip"])
    g.step(4)
    assert g.r("boss_phase") == 2 and g.r("blade" if weapon in BLADES else "ember") == weapon
    return g


def beginner(area, seeds):
    level = {2: 2, 3: 2, 4: 4}[area]
    g = start(area, level=level)
    m = g.p.memory
    save = io.BytesIO()
    g.p.save_state(save)
    wins = []
    for seed in seeds:
        save.seek(0)
        g.p.load_state(save)
        g.held = set()
        m[SYM["power_roll"]] = 0
        m[SYM["seed"]] = (17 + seed * 23) % 256
        player = Beginner(seed, level)
        player.setup(g)
        old = None
        for t in range(6000):
            state = g.r("boss_state")
            cue = state in (1, 2, 3, 4, 7) and (
                state != old or state == 3 and g.r("sh_age") == 0 and not g.r("stop")
            )
            old = state
            keys = player.keys(
                t, g.r("px") + 8, g.r("py") + 8, [(g.r("rig_x_2"), 144)], cue, g.r("glow"), g.r("face")
            )
            g.hold(*keys)
            g.p.tick(1, False)
            if g.r("boss_phase") == 3 or not g.r("masks") or g.r("lost"):
                break
        won = g.r("boss_phase") == 3
        if won:
            wins.append(t)
        print(
            area,
            seed,
            won,
            t,
            player.hits,
            g.r("masks"),
            g.r("boss_hp") + 256 * g.r("boss_hp", 1),
            flush=True,
        )
        for k in ("pw_felt", "free_blast", "bow_add", "equip"):
            g.p.hook_deregister(BANK[k], SYM[k])
    g.p.stop(False)
    print(
        area,
        len(wins),
        "wins of",
        len(seeds),
        "mean seconds",
        statistics.mean(wins) / 60 if wins else "-",
        flush=True,
    )


if __name__ == "__main__":
    beginner(int(sys.argv[1]), range(int(sys.argv[2]), int(sys.argv[3])))
