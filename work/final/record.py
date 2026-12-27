"""Generate fresh button tapes. Retry controller failures and enforce the requested loadout."""
import gzip
import hashlib
import sys
import tempfile
from collections import Counter
from pathlib import Path

from klib import ROOT
from playthrough import RouteMiss
from replay import Replay

# Distinct title waits on each retry. A changed build may deal a different map.
LIMIT = 16
STARTS = {"pin": (0, 90), "whip": (5, 91), "hammer": (6, 98)}


def record(folder, name, claims):
    blade, start = STARTS[name]
    deaths = Counter()
    dest = folder / (name + ".keys.gz")
    for attempt in range(1, LIMIT + 1):
        g = Replay()
        g.preferred_blade = blade
        try:
            g.opening(start)
            claim = claims / f"seed-{g.seed:04x}.txt"
            if claim.exists():
                raise RouteMiss("seed already won")
            g.campaign()
            g.win(blade)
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
