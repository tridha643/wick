"""The pages tests use just the starting suit. Try the fully unlocked mirror too."""

from pages import MIRROR, game, page, read, tap, visit

g = game()
try:
    g.w("run_outfits", 63)
    g.crossing()
    assert read(g, "run_outfits") == 63
    seen = set()
    for i in range(6):
        visit(g, 7)
        assert page(g) == MIRROR
        for _ in range((i - read(g, "pg_choice")) % 6):
            tap(g, "right")
        tap(g, "a", 18)
        seen.add(read(g, "outfit"))
    print("mirror choices equipped", sorted(seen))
    assert seen == set(range(6))
finally:
    g.p.stop(False)
