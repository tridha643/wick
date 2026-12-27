"""Pass the pre-forge wick-knight.gbc, with its .sym next to it."""

import sys
from pathlib import Path

import cart
from battery import saved
from klib import SYM
from pages import finish, title

before = Path(sys.argv[1])
cart.ROOT = str(before.with_suffix(""))
cart.SYM, cart.BANK = {}, {}
for line in before.with_suffix(".sym").read_text().splitlines():
    addr, name = line.split()
    cart.SYM[name], cart.BANK[name] = int(addr[3:], 16), int(addr[:2], 16)

for name in ("run_saved", "run_saved_end", "masks", "glow", "run_save_bytes"):
    assert cart.SYM[name] == SYM[name]
for level in range(1, 6):
    old = cart.Cart()
    old.call("blank")
    m = old.m
    m[cart.SYM["masks"]], m[cart.SYM["glow"]] = 4, 7
    m[cart.SYM["run_smoke_area"]] = 2
    for key, ids in (("blade", (0, 8)), ("smoke_blade", (6, 12))):
        at = cart.SYM[key]
        m[at : at + 8] = [ids[0], level, 5, 3, ids[1], 6 - level, 129, 2]
    old.call("save")
    expected = saved(m)
    m[0] = 10
    image = bytes(m[0xA000:0xC000])
    old.close()

    new = title(image)
    assert saved(new.p.memory) == expected, level
    finish(new)
print("Five old batteries, all", len(expected), "bytes unchanged in each")
