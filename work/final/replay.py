"""Consume the playthrough worker's physical New-to-credits .keys files."""

import gzip
from collections import Counter
from itertools import groupby
from pathlib import Path

from battery import S, cold, layout, saved
from klib import BANK
from playthrough import Player, RouteMiss
from speed import scan

# Rig part starts and the upper bound, in the boss's own tile numbers.
PARTS = {
    15: (0, 16, 20, 24, 28, 32, 36, 40, 44),  # Worm
    32: (0, 14, 26, 32, 42),                  # Bell
    48: (0, 6, 20, 34, 40, 46),              # Drain
    66: (0, 12, 26, 32, 40),                 # Moth
    82: (0, 12, 24, 36, 48, 50, 56, 66, 78, 90),  # Snuffer
}


class Replay(Player):
    def __init__(self, *args):
        self.pages = set()
        self.held_blades = set()
        self.blades = Counter()
        self.shots = Counter()
        self.final_blades = set()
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
            if m[S["room"]] == 82:
                self.final_blades.add(m[S["blade"]])
        else:
            # A finisher fires automatically. Only the other paths are gun inputs.
            self.shots[label] += 1

    def win(self, blade=None):
        print("finished", f"{self.seed:04x}", self.frames, "frames", len(self.visited),
              "visits, swings", dict(self.blades), "shots", dict(self.shots), flush=True)
        assert {12, 14, 17} <= self.pages, ("missing title, dawn or credits", self.pages)
        assert self.r("run_wins") and self.r("abilities") == 15
        assert self.r("room") == 84 and self.page() is None
        assert {15, 32, 48, 66, 82} <= set(self.visited), "missing boss"
        if blade is not None:
            assert not self.deaths
            if blade not in self.final_blades or blade not in self.held_blades:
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
        if self.checks and self.visited and page is None:
            self.checks.picture()
        return page


class Watch:
    def __init__(self, g):
        self.g = g
        self.copies = []
        self.longest = self.waves = 0
        self.hidden = Counter()
        self.nights = []
        self.attach()

    def attach(self):
        self.missing = {}
        self.shown = self.sampled = None
        self.last = None
        self.playing = False
        self.g.p.hook_register(BANK["rx_battery_off"], S["rx_battery_off"], Watch.capture, self)
        for label in ("pg_night", "forge_ground.start", "after_scene", "page_open", "main_loop", "vblank"):
            self.g.p.hook_register(BANK[label], S[label], self.event, label)

    def event(self, label):
        g = self.g
        if label == "pg_night":
            self.nights.append((g.r("room"), g.r("run_wins"), "a" in g.held))
        elif label == "forge_ground.start":
            self.waves += g.r("room") == 82
        elif label in ("after_scene", "page_open"):
            self.last = None
        elif label == "main_loop":
            self.playing = True
        else:
            # Track the blank that starts an update. Its end can move
            # across PyBoy's tick boundary during hit stop.
            if self.playing and self.last and g.frames > self.last + 1:
                g.log("update gap", g.frames - self.last - 1)
            self.last = g.frames if self.playing else None
            self.playing = False

    def group(self, t, f):
        if t >= 240:
            return "hero"
        if 200 <= t < 212:
            return "blade" if t < 206 else "gun"
        room = self.g.r("room")
        if room not in PARTS or not self.g.r("boss_phase"):
            return t // 8 if t < 56 else None
        # Undo knight_rig.tile: skip the shot tiles and the arena’s creature slots.
        if 56 <= t < 78 or t >= 128:
            return
        n = t if t < 56 else t - 22
        if room in (15, 32, 66):
            if n < 24:
                return n // 8
            n -= 24
        # The Bell and Snuffer alternate sheets. The Moth mirrors its wings.
        if room == 32 and 44 <= n < 80:
            n = n - 44 if n < 70 else n - 38
        if room == 48 and n >= 56:
            return "head"
        if room == 66 and (12 <= n < 26 or 32 <= n < 40):
            return ("wing", n >= 32, f & 32)
        if room == 82:
            if 50 <= n < 56:
                # The two background lamps go last in the sprite list.
                return "lamp"
            if 24 <= n < 48:
                n -= 24
        starts = PARTS[room]
        if n < starts[-1]:
            return ("part", max(i for i in starts if i <= n))

    def lamps(self, hidden):
        """The Snuffer's lamp flames. One that a full list drops counts. One behind the hero, the cloak or the fallen cap doesn't."""
        g = self.g
        r = g.r
        if r("room") != 82 or r("boss_phase") != 2 or not g.p.memory[S["snuf_ready"]]:
            return hidden
        oam = bytes(g.p.memory[0xFE00:0xFEA0])
        if not any(oam[::4]):
            return hidden  # his last tenth fills the screen
        flames = {oam[i + 1] for i in range(0, 160, 4) if 0 < oam[i] < 160 and self.group(oam[i + 2], oam[i + 3]) == "lamp"}
        m = g.p.memory
        lit = [r("room_flip") * 16 + 53 + 128 * k for k in (0, 1) if m[S["snuf_lamps"]] & 1 << k]
        cap, down = m[S["rig_parts"] + 9], m[S["rig_parts"] + 11] >= 112
        lit = [x for x in lit if abs(x - r("px") - 4) > 8 and not (down and abs(x + 4 - cap) <= 16)]
        if r("bg_on") != 254:
            lit = [x for x in lit if not 10 <= (x - r("bg_x") * 8) % 256 < 80]
        clear = [x for x in (x - r("cam_x") + 8 for x in lit) if 8 <= x <= 160]
        if not clear:
            return hidden - {"lamp"}
        # The camera is read a moment after the list was made.
        there = any(abs(x - f) <= 4 for x in clear for f in flames)
        return hidden if there else hidden | {"lamp"}

    def quiet(self, i):
        """What may wait longer for its place on a line. None of it can hurt him."""
        r = self.g.r
        if i in ("gun", "blade") and r("blade") == 6:
            return "fire of the hammer"
        # A leaving room's goods are still on screen after its slots are emptied.
        if isinstance(i, int) and not r("boss_phase") and not self.g.p.memory[0xC400 + 16 * i]:
            return "ware of the room he left"
        if isinstance(i, tuple) and r("boss_phase") == 3:
            return "part of a dying boss"

    def picture(self):
        g = self.g
        if self.sampled == g.frames:
            return
        self.sampled = g.frames
        # The last hit holds the same picture for two or three LCD frames.
        # As in speed.py, count it once. Hit stop still rotates sprites.
        shown = bytes(g.p.memory[0xFE00:0xFEA0]) if g.r("slow") else None
        if shown and shown == self.shown:
            return
        self.shown = shown
        _, hidden = scan(g.p.memory, self.group)
        hidden = self.lamps(hidden)
        self.missing = {i: self.missing.get(i, 0) + 1 for i in hidden}
        for i, frames in self.missing.items():
            quiet = self.quiet(i)
            if quiet:
                if frames > self.hidden[quiet]:
                    self.hidden[quiet] = frames
                    g.log(quiet, "hidden", frames)
                continue
            if frames > self.longest:
                self.longest = frames
                g.log("sprite loss", frames, "slot", i)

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
    print("longest sprite loss", g.checks.longest, "quiet", dict(g.checks.hidden), "combat gaps", g.late, flush=True)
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
            if area == 3:
                # In mirrored Overflow, waiting above the lungers is safe.
                for _ in range(90):
                    if g.r("py") >= 144:
                        break
                    if g.r("on_ledge"):
                        g.play("db3 5")
                    else:
                        g.step(g.steer(80))
            if area == 5:
                g.room()  # The Hall entrance is empty. Walk into the chase.
            g.die()
            assert 13 in g.pages and sum(g.deaths.values()) == 1
        finally:
            g.p.stop(False)
        boots(g, continued=True)
        assert g.checks.longest <= 2 and not g.late


def check(path, blade=None, restart=False):
    role = path.name.removesuffix(".gz").removesuffix(".keys")
    if blade is None:
        blade = {"pin": 0, "whip": 5, "hammer": 6, "forge": 0, "night1": 0}.get(role)
    g = Replay()
    g.preferred_blade = blade
    g.checks = Watch(g)
    try:
        tape = path.read_bytes()
        if tape.startswith(b"\x1f\x8b"):
            tape = gzip.decompress(tape)
        g.play(tape.decode())
        g.win(blade)
        if role == "night1":
            assert g.checks.nights == [(84, 0, True)] and g.r("run_nights") == 2
            print("first win unlocked night 2")
        if role == "forge":
            assert {7, 15} <= g.pages and g.checks.waves
            print("Wave casts against the Snuffer", g.checks.waves)
    finally:
        g.p.stop(False)
    boots(g)
    if restart:
        deaths(g.checks.copies[-1][1])
    assert g.checks.longest <= 2 and not g.late
    return g.seed


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--blade", type=int)
    parser.add_argument("--deaths", action="store_true")
    parser.add_argument("tapes", type=Path, nargs="+")
    args = parser.parse_args()
    for path in args.tapes:
        check(path, args.blade, args.deaths)
