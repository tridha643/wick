"""Run 20 first-look Pin fights per boss. A difficulty probe, separate from the gate."""
import hashlib
import random
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bosses-easier"))
from measure import BANK, ROOM, SYM, levels, rom, trial


class Beginner:
    def __init__(self, seed, level=1):
        self.level = level
        self.rng = random.Random(seed)
        self.delay = self.rng.randint(20, 25)
        self.history = deque()
        self.next = self.jump_until = self.hits = 0
        self.reach = 26

    def setup(self, g):
        m = g.p.memory
        assert m[SYM["run_novice"]] and not m[SYM["power_roll"]]
        assert m[SYM["masks"]] == m[SYM["masks_max"]] == 6
        assert m[SYM["blade"]] == 0 and m[SYM["run_blade_level"]] == self.level
        assert not m[SYM["run_blade_temper"]] and m[SYM["run_flare"]] == 255
        assert not any(m[SYM["run_oil_mask"] : SYM["run_oil_mask"] + 2])

        def hurt(_):
            # Before the game applies damage or any healing on the same frame.
            if m[SYM["masks"]] > g.p.register_file.A:
                self.hits += 1

        def wrong_weapon(label):
            raise AssertionError(label)

        g.p.hook_register(BANK["pw_felt"], SYM["pw_felt"], hurt, None)
        for label in ("free_blast", "bow_add", "equip"):
            g.p.hook_register(BANK[label], SYM[label], wrong_weapon, label)

    def keys(self, t, x, y, targets, warning, glow, facing):
        # React to old drawings and sounds. No boss state, hit boxes or attack timers.
        self.history.append((targets, warning))
        if t < self.delay:
            return ()
        targets, warning = self.history.popleft()
        if warning:
            # One generic response across bosses. Sometimes jump or miss the cue.
            response = self.rng.randrange(4)
            if response < 2:
                return ("down", "a", "right" if x < 128 else "left")
            if response == 2:
                self.jump_until = t + 13
        if t < self.jump_until:
            return ("a",)
        if not targets:
            return ()
        dx, dy = min(((a - x, b - y) for a, b in targets), key=lambda d: d[0] ** 2 + d[1] ** 2)
        face = ("left",) if dx < 0 else ("right",)
        up = dy < -20
        if abs(dx) > (14 if up else self.reach):
            return face
        if t < self.next:
            return ()
        if dy < -49:
            self.jump_until = t + 13
            return ("a",)
        self.next = t + self.rng.randint(24, 36)
        # One swing in four starts up to a tile too far away.
        self.reach = 42 if self.rng.randrange(4) == 0 else 26
        aim = ("up",) if up else face if (dx < 0) != bool(facing) else ()
        return ("b", *aim)


if __name__ == "__main__":
    print("ROM", hashlib.sha256(rom).hexdigest())
    print("boss wins hits/try timeouts unanswered/visible-contacts swings", flush=True)
    for boss in sys.argv[1:] or ROOM:
        wins = hits = timeouts = unanswered = touches = swings = 0
        for seed in range(20):
            player = Beginner(seed, levels[boss])
            row = trial((boss, "solo", "beginner", seed), player=player)
            _, _, _, contacts, missed, cuts, frames, _, won, _, _ = row
            wins += won
            hits += player.hits
            timeouts += frames == 9000 and not won
            touches += contacts
            unanswered += missed
            swings += cuts
        print(boss, f"{wins}/20", f"{hits / 20:.2f}", timeouts, f"{unanswered}/{touches}", swings, flush=True)
