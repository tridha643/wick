"""Generate fresh button tapes. Retry controller failures and enforce the requested loadout."""
import gzip
import hashlib
import sys
import tempfile
from collections import Counter
from pathlib import Path

from klib import K, REST, ROOT, SYM
from playthrough import RouteMiss
from replay import Replay

# Distinct title waits on each retry. A changed build may deal a different map.
LIMIT = 16
STARTS = {"pin": (0, 90), "whip": (5, 121), "hammer": (6, 101), "night1": (0, 192), "forge": (0, 132)}


class BladeRun(Replay):
    def step(self, keys="", count=1):
        # Up near a dropped weapon in Dry Fountain swaps blades mid-fight.
        if "u" in keys and self.visited and self.r("room") == 44 and self.page() is None:
            x, y = self.pos()
            if any(abs(wx - x) < 24 and abs(wy - y) < 24 for _, wx, wy, *_ in self.actors(K["weapon"])):
                keys = keys.replace("u", "")
        super().step(keys, count)

    def room(self):
        # Move away from the door before climbing Drowned Stair.
        if self.r("room") == 45 and self.r("px") > self.r("room_right") // 2:
            self.step("l", 12)
        super().room()


class Smith(Replay):
    def exit(self, side=None):
        # Stop at the anvil after choosing oil, on the seed's move deal.
        if self.r("run_kind") == REST and self.r("run_step") == 2 + (self.seed & 1):
            for i in range(12):
                at = 16 * i
                if self.r("actors", at) == K["gift"] and self.p.memory[SYM["own"] + at + 2] == 3:
                    self.move(self.r("actors", at + 1), self.r("actors", at + 2), False)
                    break
            self.play("6 u4 18")
            assert self.page() == 7, self.state()
            self.play("a3 18")
            assert self.page() == 15 and self.p.memory[SYM["run_cards"] + 1] == 8
            self.play("r3 12 a3 22")
            assert self.page() is None and self.r("run_blade_level") & 128
            self.log("forged Wave")
        super().exit(side)


def record(folder, name, claims):
    blade, start = STARTS[name]
    deaths = Counter()
    dest = folder / (name + ".keys.gz")
    for attempt in range(1, LIMIT + 1):
        g = {"forge": Smith, "pin": BladeRun, "hammer": BladeRun}.get(name, Replay)()
        g.preferred_blade = blade
        try:
            g.opening(start)
            claim = claims / f"seed-{g.seed:04x}.txt"
            if claim.exists():
                raise RouteMiss("seed already won")
            if name == "night1":
                assert not g.r("run_wins") and not g.r("run_nights")
                g.play("s2 18 a2 18 b2 18")
                assert g.r("run_night") == 1
            g.campaign()
            g.win(blade)
            if name == "night1":
                assert g.r("run_nights") == 2
            # The gate can finish two roles at once. Only one may use this seed.
            try:
                with claim.open("x") as out:
                    print(name, "wait", start, "tries", attempt, file=out)
            except FileExistsError:
                raise RouteMiss("seed already won") from None
            keys = " ".join(f"{k}{n}" for k, n in g.tape) + "\n"
            dest.write_bytes(gzip.compress(keys.encode(), mtime=0))
            summary = f"WIN {name} seed {g.seed:04x} wait {start} tries {attempt} deaths {dict(deaths)}"
            (folder / f"{name}.txt").write_text(summary + "\n")
            print(summary, dest, flush=True)
            return
        except AssertionError as error:
            if g.map_failure or not (g.deaths or isinstance(error, RouteMiss)):
                raise
            deaths.update(g.deaths)
            seed = f"{g.seed:04x}" if g.seed is not None else "unknown"
            print(name, "try", attempt, "seed", seed, "wait", start, "deaths", dict(deaths), error, flush=True)
            start += len(STARTS)
        finally:
            g.p.stop(False)
    raise SystemExit(f"FAIL {name}: no qualifying win after {LIMIT} tries, deaths {dict(deaths)}")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    print("ROM", hashlib.sha256(Path(ROOT + ".gbc").read_bytes()).hexdigest(), folder, flush=True)
    # Standalone output directories may contain recordings from a previous build.
    with tempfile.TemporaryDirectory() as tmp:
        claims = folder if len(sys.argv) > 2 else Path(tmp)
        for name in sys.argv[2:] or STARTS:
            record(folder, name, claims)
