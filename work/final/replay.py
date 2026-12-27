"""Consume the playthrough worker's physical New-to-credits .keys files."""

import gzip
from collections import Counter
from itertools import groupby
from pathlib import Path

from battery import S, cold, layout, saved
from klib import BANK
from playthrough import Player, RouteMiss


class Replay(Player):
    def __init__(self, *args):
        self.pages = set()
        self.held_blades = set()
        self.blades = Counter()
        self.shots = Counter()
        self.seed = None
        super().__init__(*args)

    def boot(self, ram):
        super().boot(ram)
        self.p.hook_register(BANK["equip"], S["equip"], self.equipped, None)
        for label in ("arm_start", "free_blast", "bow_add", "execute"):
            self.p.hook_register(BANK[label], S[label], self.attack, label)

    def equipped(self, _):
        self.held_blades.add(self.p.memory[S["blade"]])

    def attack(self, label):
        m = self.p.memory
        if self.seed is None:
            self.seed = self.word("run_seed")
        if label == "arm_start":
            self.blades[m[S["blade"]]] += 1
        else:
            # A finisher fires automatically. Only the other paths are gun inputs.
            self.shots[label] += 1

    def win(self, blade=None):
        print("finished", f"{self.seed:04x}", self.frames, "frames", len(self.visited),
              "visits, swings", dict(self.blades), "shots", dict(self.shots), flush=True)
        assert {12, 14, 17} <= self.pages, ("missing title, dawn or credits", self.pages)
        assert self.r("run_wins") and self.r("abilities") == 15
        assert {15, 32, 48, 66, 82} <= set(self.visited), "missing boss"
        if blade is not None:
            assert not self.deaths
            if not self.blades[blade] or blade not in self.held_blades:
                raise RouteMiss(("required blade unused", blade, self.held_blades))
            if blade == 0:
                self.pin_only()

    def pin_only(self):
        if self.held_blades - {0} or self.blades.keys() - {0} or self.shots["free_blast"] or self.shots["bow_add"]:
            raise RouteMiss(("Pin only", self.frames, self.held_blades, dict(self.shots)))

    def page(self):
        # Player.step calls this after every LCD frame, including menus.
        # The equip hook also catches a swap between two samples.
        if self.visited:
            self.equipped(None)
            if self.preferred_blade == 0:
                self.pin_only()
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


def boots(g, continued=False):
    copies = g.checks.copies
    route = [room for room, _ in groupby(t[3] for t in copies if t[3] == t[5])]
    expected = g.visited[1:] if continued else g.visited
    assert route == expected, ("missing autosave", route, expected)
    errors = []
    for frame, ram, state, room, graph, displayed in copies:
        try:
            cold(ram, state, room, graph, room == displayed)
        except AssertionError as e:
            errors.append((frame, room, str(e)))
    print(len(copies), "replay cold boots,", len(route), "visits, errors", errors, flush=True)
    assert not errors


def deaths(ram):
    for area in range(1, 6):
        g = Replay(ram)
        g.checks = Watch(g)
        try:
            g.play("95 s2 58")
            assert g.r("room") == 84 and g.r("run_wins")
            g.gate(area)
            assert g.r("run_area") == area
            if area == 5:
                g.room()  # The Hall entrance is empty. Walk into the chase.
            g.die()
            assert 13 in g.pages and sum(g.deaths.values()) == 1
        finally:
            g.p.stop(False)
        boots(g, continued=True)


def check(path, blade=None, restart=False):
    if blade is None and path.name in ("pin.keys", "pin.keys.gz"):
        blade = 0
    g = Replay()
    g.preferred_blade = blade
    g.checks = Watch(g)
    try:
        tape = path.read_bytes()
        if tape.startswith(b"\x1f\x8b"):
            tape = gzip.decompress(tape)
        g.play(tape.decode())
        g.win(blade)
    finally:
        g.p.stop(False)
    boots(g)
    if restart:
        deaths(g.checks.copies[-1][1])
    return g.seed


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--blade", type=int)
    parser.add_argument("--deaths", action="store_true")
    parser.add_argument("tapes", type=Path, nargs="+")
    args = parser.parse_args()
    for i, path in enumerate(args.tapes):
        check(path, args.blade, args.deaths and i == 0)
