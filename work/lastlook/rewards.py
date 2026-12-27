"""Check placed rewards and both possible fight payouts after blood run."""
import os
import sys
from itertools import combinations, product
from pathlib import Path

root = Path(__file__).resolve().parents[2]
os.environ.setdefault("WORK", str(root))
sys.path[:0] = [str(root / "work/engine/tools"), str(root / "tools")]
from klib import AMBUSH, BANK, FIGHT, ROOT, SYM
from solve_rooms import load


def bounds(cell):
    x, y, kind = cell
    x, y = x * 16, y * 16
    if kind == "b":
        # Full bell, including the lip and clapper, centred on the hook.
        return x - 6, y, x + 22, y + 36
    # A gift can bob up one pixel. A thin ledge occupies the upper tile.
    return x, y - int(kind in "*+"), x + 16, y + (8 if kind == "-" else 16)


rom = Path(ROOT + ".gbc").read_bytes()
table = BANK["room_table"] * 0x4000 + SYM["room_table"] % 0x4000
views = checked = 0
for number, room in enumerate(load()):
    for view in (room, room.flip()):
        cells = [(x, y, c) for y, row in enumerate(view.g) for x, c in enumerate(row)]
        rewards = [p for p in cells if p[2] in "b$*o"]
        ground = [p for p in cells if p[2] in "#-~%=|:L!G^v"]
        if view.kind in (FIGHT, AMBUSH) and not any("*" in row for row in view.g):
            at = table + number * 16 + 9
            for spot in rom[at:at + 2]:
                x = spot % 16
                rewards.append((view.w - 1 - x if view.flipped else x, spot // 16, "+"))
        for pairs in (combinations(rewards, 2), product(rewards, ground)):
            for a, b in pairs:
                x, y, right, bottom = bounds(a)
                u, v, end, base = bounds(b)
                if x < end and u < right and y < base and v < bottom:
                    raise AssertionError((room.name, view.flipped, a, b))
        views += 1
        checked += len(rewards)
print(views, "room views,", checked, "reward and bell positions clear")
