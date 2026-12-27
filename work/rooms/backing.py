"""After blood run, compare clear_cell to a second build painted without obstacles."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
os.environ["WORK"] = str(ROOT)
sys.path[:0] = [str(ROOT / "work/engine/tools"), str(ROOT / "work/final")]
from cart import Cart
from klib import ROOT as CARTRIDGE, SYM


def reference():
    # Leave collision, room selection, packing and tile allocation alone. Only
    # change the painter's input, so it never draws the object we're removing.
    with tempfile.TemporaryDirectory() as tmp:
        for src in ROOT.glob("*.blood"):
            shutil.copy(src, tmp)
        path = Path(tmp) / "knight_rooms.blood"
        source = path.read_text()
        mark = "let r = room.deeper()"
        assert source.count(mark) == 1
        path.write_text(source.replace(mark, mark + """
    for c in ["=", "i", "%", "|", ":"] { r.grid = r.grid.replace(c, ".") }
    if r.grid.contains("B") { r.grid = r.grid.replace("^", ".").replace("v", ".") }
"""))
        subprocess.run(["blood", "run"], cwd=tmp, check=True)
        return (Path(tmp) / "build/wick-knight.gbc").read_bytes()


def room(rom, n):
    at = SYM["room_table"] + 16 * n
    bank, lo, hi, w, h, area, _, boss = rom[at:at+8]
    start = (bank - 1) * 16384 + 256 * hi + lo
    sheet = rom[SYM["boss_extras"] + (boss - 1) * 16 + 6] if boss else 255
    return start, w, h, area if sheet == 255 else sheet, boss


def picture(rom, n, x, y, flip):
    start, w, h, _, _ = room(rom, n)
    top = start + w * h + 4 * y * w + 2 * x
    return [rom[top + page * 4 * w * max(9, h) + dy * 2 * w + (dx ^ flip)] ^ (32 * page * flip)
            for page in range(2) for dy in range(2) for dx in range(2)]


def check(clean):
    rom = Path(CARTRIDGE + ".gbc").read_bytes()
    cart = Cart()
    m, reg = cart.m, cart.p.register_file
    m[0xFF70] = m[0x2000] = m[SYM["bank_now"]] = 1
    pc = SYM["clear_cell"]
    m[0xC000:0xC006] = [0xF3, 0xCD, pc & 255, pc >> 8, 0x18, 0xFE]
    total, bad = 0, []
    count = (SYM["sheet_places"] - SYM["room_table"]) // 16
    for n in range(count):
        start, w, h, sheet, boss = room(rom, n)
        for cell, kind in enumerate(rom[start:start+w*h]):
            y, x = divmod(cell, w)
            gate = kind == 0 and (x in (0, w-1) or y in (0, h-1))
            if not (gate or kind in (5, 0x81, 0x83, 0x84, 0x86) or boss and kind in (2, 3)):
                continue
            for flip in (0, 1):
                col = w-1-x if flip else x
                pos = 16*y + col
                offsets = [0xD000 + 64*y + 2*col + i for i in (0, 1, 32, 33, 1024, 1025, 1056, 1057)]
                want = picture(clean, n, x, y, flip)
                for lit in (0, 63):
                    m[SYM["room"]], m[SYM["room_w"]], m[SYM["tile_set"]] = n, w, sheet
                    m[SYM["room_flip"]], m[SYM["lit"]] = flip, lit
                    m[SYM["cells"] + pos] = 0x85 if gate else kind
                    m[SYM["q_write"]] = 0
                    for addr in offsets:
                        m[addr] = 255
                    reg.SP, reg.PC, reg.C = 0xDFFF, 0xC000, pos
                    cart.p.tick(1, False, False)
                    assert reg.PC == 0xC004 and reg.C == pos
                    assert m[SYM["cells"] + pos] == 0 and m[SYM["redraw"]] == pos and m[SYM["q_write"]] == 1
                    got = [m[addr] for addr in offsets]
                    if got != want:
                        bad.append((n, col, y, flip, lit, got, want))
                    total += 1
    cart.close()
    print(count, "rooms,", total, "clears,", len(bad), "mismatches")
    assert count >= 100 and total and not bad, bad[:3]


if __name__ == "__main__":
    check(reference())
