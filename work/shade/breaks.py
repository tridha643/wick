"""The shield and the health mark must both start the same 150-turn opening."""

from fight import start, SYM, BANK

for mark in (False, True):
    g = start(2, level=1)
    m = g.p.memory
    stars = []

    def word(k):
        return m[SYM[k]] + 256 * m[SYM[k] + 1]

    def star(_):
        stars.append(m[SYM["at_y"]])

    g.p.hook_register(BANK["boss_star"], SYM["boss_star"], star, None)

    # Use a fresh guard, then hold it until nine contacts. For the mark,
    # start a single blow away, on his unshielded side.
    def guard(_):
        if not m[SYM["sh_bare"]]:
            m[SYM["sh_age"]] = 0
            m[SYM["sh_turning"]] = 0

    g.p.hook_register(BANK["sh_act"], SYM["sh_act"], guard, None)
    # The first slash in a break can recover a flame, unless a weapon is Brittle.
    g.w("masks", 5)
    if not mark:
        g.w("power_ember", 128)
    g.w("px", 159 if mark else 115)
    if mark:
        hp = word("break_at") + 1
        g.w("boss_hp", hp)
        g.w("boss_hp", hp >> 8, 1)
    g.step(2)
    for t in range(450):
        g.hold(*(["b", "left" if mark else "right"] if t % 22 == 0 else []))
        g.step()
        if m[SYM["boss_broken"]]:
            break
        if not mark:
            assert word("boss_hp") == word("boss_most")
            assert g.r("sh_crack") == (0, 20, 24)[g.r("sh_hits") // 3]
    assert m[SYM["boss_broken"]] == 150 and g.r("sh_bare")
    assert g.r("masks") == 5 and bool(g.r("smoulder")) == mark
    assert word("boss_hp") <= word("break_at") if mark else g.r("sh_hits") == 9
    last = word("boss_hp")
    turns = best = 0
    while m[SYM["boss_broken"]]:
        before = m[SYM["boss_broken"]]
        g.hold(*(["b", "left" if mark else "right"] if before == 115 else []))
        g.step()
        if m[SYM["boss_broken"]] < before:
            turns += 1
        best = max(best, last - word("boss_hp"))
        last = word("boss_hp")
    assert turns == 150 and best >= 16 and len(stars) >= 440 and max(stars) < 80, (turns, best, len(stars))
    assert g.r("masks") == (6 if mark else 5)
    assert word("break_at") == word("boss_hp") - word("boss_most") // 4
    print("mark" if mark else "shield", turns, "turns", best, "blow", len(stars), "stars")
    g.p.stop(False)
