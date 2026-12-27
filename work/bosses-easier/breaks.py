"""Every boss breaks at its mark, and lies open for as long as it should: WORK=<build> breaks.py [worm ...]

A scripted player with endless health fights each boss to the end on both sides. Whenever it breaks: it had been hit down to
the mark, it stays down for 150 frames, hit-stops not counted, a blow does at least double a plain one to the body, there are stars
to see until it stirs, and it gets up with the next mark a quarter of its health further down."""
import sys
from multiprocessing import Pool

from measure import BANK, ROOM, SYM, Player, counts, pictures, sounds, start, warnings

BREAK = 150
STARS = 3


def fight(job):
    boss, seed = job
    g = start(boss, "pin", seed)
    m = g.p.memory

    def v(name, i=0):
        return m[SYM[name] + i]

    def word(name):
        return v(name) + 256 * v(name, 1)

    art, player, cue = pictures(boss), Player(boss, "pin", seed, "seen"), [None]

    def heard(_):
        sound = sounds[g.p.register_file.A]
        if sound in warnings:
            cue[0] = sound

    turns = [0]

    def turn(_):
        turns[0] += 1

    g.p.hook_register(0, SYM["sfx_world"], heard, None)
    g.p.hook_register(BANK["open_stars"], SYM["open_stars"], turn, None)
    stars = [0]
    g.p.hook_register(BANK["boss_star"], SYM["boss_star"], lambda _: stars.__setitem__(0, stars[0] + 1), None)
    down, was, last, began, first, best = [], 0, word("boss_hp"), 0, 0, 0
    floor = 144 if boss == "worm" else 160
    for t in range(9000):
        cam, targets = v("cam_x"), []
        for i in range(counts[boss]):
            look = m[0xCE60 + i]
            if look != 255:
                dx, dy, w, h = art[look]
                x, y = m[0xCE01 + i * 8] + dx, m[0xCE03 + i * 8] + dy
                if x < cam + 160 and x + w > cam and y < floor:
                    targets.append((x + w // 2, y + h // 2))
        m[SYM["masks"]] = 6
        mark = word("break_at")
        g.hold(*player.keys(t, v("px") + 8, v("py") + 8, targets, cue[0], v("glow"), v("face")))
        cue[0] = None
        g.p.tick(1, False)
        hp, broken = word("boss_hp"), v("boss_broken")
        if broken and not was:
            assert hp <= mark, (boss, seed, t, "broke early", hp, mark)
            began, first, best, stars[0], turns[0] = t, broken, 0, 0, 0
        elif was and broken:
            assert was - broken in (0, 1), (boss, seed, t, was, broken)
            best = max(best, last - hp)
        elif was and boss == "snuffer" and v("snuf_end"):
            pass  # his last tenth takes over
        elif was and v("boss_phase") == 2 and hp:
            assert first in (BREAK, BREAK - 1) and turns[0] >= BREAK, (boss, seed, t, first, turns[0])
            # None while it picks itself up: its soft spot is out of reach by then.
            assert stars[0] >= STARS * turns[0] * 0.8, (boss, seed, t, "stars", stars[0], turns[0])
            left = max(0, hp - word("boss_most") // 4)
            # A blow may land in the very frame the mark is set.
            assert 0 <= word("break_at") - left <= max(0, last - hp), (boss, seed, t, word("break_at"), left)
            down.append((t - began, best))
        was, last = broken, hp
        if v("boss_phase") != 2:
            break
    assert v("boss_phase") != 2, (boss, seed, "never fell")
    assert down and max(best for _, best in down) >= 8, (boss, seed, down)
    g.p.stop(False)
    return f"{boss} seed {seed}: {len(down)} breaks got up from (frames, best blow) {down}, dead at {t}"


if __name__ == "__main__":
    bosses = sys.argv[1:] or list(ROOM)
    with Pool(4) as pool:
        for line in pool.imap(fight, [(boss, seed) for boss in bosses for seed in (1, 2)]):
            print(line, flush=True)
