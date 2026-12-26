"""Generate fresh button tapes. Only retry missed manoeuvres or a lethal hit."""
import gzip
import hashlib
import sys
from collections import Counter
from pathlib import Path

from klib import ROOT
from playthrough import RouteMiss
from replay import Replay

# Distinct title waits on each retry. A changed build may deal a different map.
STARTS = {"pin": (0, 90), "whip": (5, 91), "hammer": (6, 98)}


def record(folder, name):
    blade, start = STARTS[name]
    deaths = Counter()
    for attempt in range(1, 9):
        g = Replay()
        g.preferred_blade = blade
        try:
            g.opening(start)
            g.campaign()
            g.win(blade)
            keys = " ".join(f"{k}{n}" for k, n in g.tape) + "\n"
            dest = folder / (name + ".keys.gz")
            dest.write_bytes(gzip.compress(keys.encode(), mtime=0))
            print("WIN", name, f"{g.seed:04x}", "start", start, "tries", attempt,
                  "deaths", dict(deaths), dest, flush=True)
            return g.seed
        except AssertionError as error:
            if g.map_failure or not (g.deaths or isinstance(error, RouteMiss)):
                raise
            deaths.update(g.deaths)
            g.log("retry from New", attempt, "deaths", dict(deaths), error)
            start += len(STARTS)
        finally:
            g.p.stop(False)
    raise AssertionError((name, "no win", deaths))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    print("ROM", hashlib.sha256(Path(ROOT + ".gbc").read_bytes()).hexdigest(), folder, flush=True)
    names = sys.argv[2:] or STARTS
    seeds = {record(folder, name) for name in names}
    assert len(seeds) == len(names), "repeated seed"
