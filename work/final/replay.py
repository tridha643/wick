"""Consume the playthrough worker's physical New-to-credits .keys files."""

import sys
from itertools import groupby
from pathlib import Path

from battery import S, cold, layout, saved
from klib import BANK
from playthrough import Player


class Replay(Player):
    def page(self):
        page = super().page()
        if page is not None:
            self.pages.add(page)
        return page


class Watch:
    def __init__(self, g):
        self.g = g
        self.copies = []
        self.attach()

    def attach(self):
        self.g.p.hook_register(BANK["rx_battery_off"], S["rx_battery_off"], Watch.capture, self)

    def capture(self):
        m = self.g.p.memory
        # The battery is also opened on boot and erase.
        if not m[S["room_w"]] or not m[S["run_count"]] and not self.copies:
            return
        state = saved(m)
        if not self.copies or self.copies[-1][2][1] != state[1]:
            self.copies.append(
                (self.g.frames, bytes(m[0xA000:0xC000]), state, m[S["run_room"]], layout(m), m[S["room"]])
            )


def check(path):
    g = Replay()
    g.pages = set()
    g.checks = Watch(g)
    try:
        g.play(path.read_text())
        print(
            path,
            "frames",
            g.frames,
            "rooms",
            g.visited,
            "wins",
            g.r("run_wins"),
            "abilities",
            g.r("abilities"),
        )
        assert {12, 14, 17} <= g.pages, ("missing title, dawn or credits", g.pages)
        assert g.r("run_wins") and g.r("abilities") == 15 and {15, 32, 48, 66, 82} <= set(g.visited), (
            "no full win"
        )
    finally:
        g.p.stop(False)
    copies = g.checks.copies
    route = [room for room, _ in groupby(t[3] for t in copies if t[3] == t[5])]
    assert route == g.visited, ("missing autosave", route, g.visited)
    errors = []
    for frame, ram, state, room, graph, displayed in copies:
        try:
            cold(ram, state, room, graph, room == displayed)
        except AssertionError as e:
            errors.append((frame, room, str(e)))
    print(len(copies), "replay cold boots,", len(route), "visits, errors", errors)
    assert not errors


if __name__ == "__main__":
    for path in sys.argv[1:]:
        check(Path(path))
