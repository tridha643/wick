"""Exercise the linked generator, including both fork choices and all visible side trips."""

import ctypes
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from cart import BANK, END, ROOT, START, SYM, Cart
from klib import AMBUSH, BOSS, CHANDLER, FIGHT, FISTS, FORK, REST, SHRINE, TREASURE, TRIAL
from solve_rooms import load

ROOMS = load()
s = SYM
m = bytearray(65536)
buf = (ctypes.c_ubyte * len(m)).from_buffer(m)
totals = Counter()
errors = Counter()
examples = {}
generated = set()


def build():
    bank = BANK["rx_build"] * 16384
    m[16384:32768] = Path(ROOT + ".gbc").read_bytes()[bank : bank + 16384]
    with tempfile.TemporaryDirectory() as tmp:
        for path in Path(__file__).parent.glob("*.blood"):
            shutil.copy(path, tmp)
        subprocess.run(["blood", "build", "host", "--emit", "cdylib", "-o", "host.so"], cwd=tmp, check=True)
        lib = ctypes.CDLL(tmp + "/host.so")
        lib.invoke.argtypes = ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint64, ctypes.c_ubyte
        return lib.invoke


def r(name, offset=0):
    return m[s["run_" + name] + offset]


def state():
    return m[START:END]


def restore(snapshot):
    m[START:END] = snapshot
    if cart:
        cart.m[START:END] = list(snapshot)


def call(name, a=0):
    ret = invoke(buf, len(m), s["rx_" + name], a)
    if ret not in (1, 2):
        raise RuntimeError((seed, name, "host trap or unsupported PC", hex(ret)))
    if cart:
        carry = cart.call(name, a)
        got = bytes(cart.m[START:END])
        assert got == state() and carry == (ret == 2), (
            seed,
            name,
            a,
            carry,
            ret,
            [(hex(i + START), m[START + i], b) for i, b in enumerate(got) if m[START + i] != b][:8],
        )
        totals["ROM calls"] += 1
    return ret == 2


def check(ok, reason, *details):
    if not ok:
        failed.add(reason)
        examples.setdefault(reason, (seed, r("area"), r("node"), r("room"), *details))


def go(side):
    dest = r("exits", side) if side < 4 else 255
    assert dest != 255 and not r("locks", side) and call("go", side), ("dead door", side, dest)
    assert dest == (128 + r("area") if dest >= 128 else r("node")), ("wrong destination", side, dest)


def visit():
    room, flip, kind = r("room"), r("flip"), r("kind")
    ref = ROOMS[room]
    key = r("area"), r("node")
    generated.add((room, flip))
    check(room not in seen or seen[room] == key, "repeat", seen.get(room), ref.name)
    seen[room] = key
    check(kind == ref.kind and (flip == 0 or flip == 1 and ref.mirror), "wrong room", kind, flip)
    check(ref.needs & ~m[s["abilities"]] == 0, "early ability", ref.needs, m[s["abilities"]])
    for side in range(4):
        if r("exits", side) != 255:
            original = side ^ flip if side < 2 else side
            check(ref.door(original) and not r("locks", side), "wall or locked exit", side)
    side = r("side")
    if side > 3 or kind in (FORK, REST, TREASURE, TRIAL):
        return
    if r("exits", side) == 255:
        check(not r("signs", side), "sign on wall", side)
        return
    node, sign = r("node"), r("signs", side)
    check(ref.side_needs & ~m[s["abilities"]] == 0, "early side ability", ref.side_needs)
    go(side)
    assert r("kind") in (TREASURE, TRIAL), ("wrong side room", side)
    check(sign == r("reward"), "side sign", sign, r("reward"))
    visit()
    go(r("enter"))
    assert r("node") == node, ("side return", node)
    totals["sides"] += 1


def fork():
    snap = state()
    sides = r("leave"), r("side")
    signs = [r("signs", side) for side in sides]
    check(len(set(signs)) == 2 and all(signs), "fork signs", signs)
    joined = []
    branches = []
    for i, side in enumerate(sides):
        if i:
            restore(snap)
        go(side)
        branches.append(r("node"))
        assert r("branch") == i + 1, ("fork selection", sides)
        visit()
        check(
            r("reward") == signs[i] and (r("kind") == CHANDLER) == (signs[i] == 3),
            "wrong fork prize",
            i,
            signs,
            r("reward"),
        )
        go(r("leave"))
        joined.append(r("node"))
        check(r("exits", r("enter")) == branches[-1], "wrong rejoin return", i)
    assert branches[0] != branches[1] and joined[0] == joined[1], ("no rejoin", joined)
    totals["forks"] += 1


def run():
    m[START:END] = bytes(END - START)
    m[s["run_seed"] : s["run_seed"] + 2] = seed.to_bytes(2, "little")
    m[s["run_opened"]] = m[s["lit"]] = 1
    m[s["run_found"] : s["run_found"] + 2] = b"\x01\x01"
    restore(state())
    call("wake")
    go(3)
    areas = set()
    for _ in range(5):
        area = r("area")
        assert 1 <= area <= 5 and area not in areas, ("area loop", area)
        areas.add(area)
        weapons, nodes = set(), set()
        last = None
        while True:
            if r("room") == s.get("sh_room"):
                # The hall borrows the destination number. Simulate sh_won,
                # then inspect the real node through its forward door.
                pending = r("node")
                assert area in (2, 3, 4) and last == FIGHT and r("kind") == BOSS
                assert r("locks") and r("locks", 1) and r("exits", 1) == pending
                m[s["run_sold"]] |= 128
                m[s["run_locks"] + 1] = 0
                restore(state())
                go(1)
                assert r("node") == pending and r("kind") in (FIGHT, FORK) and not r("reward")
                totals["shades"] += 1
            node, kind = r("node"), r("kind")
            assert node not in nodes, ("loop", node)
            nodes.add(node)
            visit()
            check(kind != AMBUSH or last != AMBUSH, "consecutive ambush")
            last = kind
            if kind == FORK:
                fork()
                continue
            if r("reward") in (1, 2, 3):
                weapons.update(v for v in m[s["run_offer"] : s["run_offer"] + 3] if v <= FISTS)
            if kind == SHRINE:
                assert r("reward") == 5 and call("claim") and m[s["abilities"]] & (1 << (area - 1)), (
                    "shrine"
                )
            if kind == BOSS:
                check(len(weapons) >= 2, "few weapons", sorted(weapons))
                totals["minimum weapons"] = min(totals.get("minimum weapons", FISTS + 1), len(weapons))
                check(area == 5 or m[s["abilities"]] & (1 << (area - 1)), "missing shrine")
                call("boss")
                totals["bosses"] += 1
                if area == 5:
                    assert len(areas) == 5 and m[s["lit"]] & 30 == 30, ("early ending", areas)
                    return
            if kind == REST:
                options = [i for i in range(4) if r("exits", i) != 255]
                assert options, "no area onward"
                if len(options) > 1:
                    snap = state()
                    go(options[(seed + 1) % 2])
                    restore(snap)
                go(options[seed % len(options)])
                break
            go(r("leave"))
    raise AssertionError("no ending")


if __name__ == "__main__":
    count, sample = map(int, sys.argv[1:])
    invoke = build()
    rom = Cart()
    try:
        for index in range(count):
            seed = index * 40503 & 65535  # odd stride covers the whole 16-bit range
            cart = rom if index < sample else None
            seen, failed = {}, set()
            try:
                run()
            except AssertionError as e:
                check(False, "route or ROM error", str(e))
                if "route or ROM error" not in errors:
                    print("first error", examples["route or ROM error"], flush=True)
            errors.update(failed)
    finally:
        rom.close()
    print(
        "generated room orientations", len(generated), "rooms", sorted({number for number, _ in generated})
    )
    print(count, "seeds,", sample, "in PyBoy,", dict(totals))
    for reason, n in errors.items():
        print("FAIL", reason, n, "seeds. First (seed, area, node, room, details)", examples[reason])
    sys.exit(bool(errors))
