# Wick pages

The module is at the repository root. The labelled sheet in [pages.png](pages.png) uses one image pixel per console pixel. [pages.py](pages.py) runs against the game ROM with its symbol file.

## Join

Merge the engine through `936e030` into main first. The pages patch also applies after installing Power. Cherry-pick the single pages commit. From the repository root run these commands before building. The module only enters the ROM once the engine calls it.

```sh
git apply --check work/pages/engine.patch
git apply work/pages/engine.patch
export PATH="$HOME/.blood/bin:$PATH"
export WORK="$PWD" PY="$HOME/.wick-py/bin/python"
blood check && blood test && blood run
sha256sum build/*.gbc
(cd work/engine/tools && ./py banks.py "$WORK" && ./py proofs.py)
for group in play rooms fight power; do
    "$PY" work/pages/pages.py "$group" || exit 1
done
```

Every patch hunk names its label or function. Keep the engine's existing UI art call. The patch installs the page hook, the layout-dependent carvings and dash signs, the Crossing mirror after the starting gifts, the title song, cancellation handling, and a shorter death wait. It skips the Snuffer's second credits screen. It also updates the engine and weapon proofs for a real title, confirmations, the new pause graphics, mirrored doors, and frame-boundary reads. Menu tests use physical buttons because klib translates gameplay inputs.

## Checks and limits

- `play` regenerates the sheet. It checks raw buttons, both layouts and their five rooms of wall signs, the sixteen weapon cards, book spreads, both forge hands, refusals, swaps, saved choices, the title hold, a lethal hit, the final blow, elapsed time, completion and credits. The book depicts actions independent of layout.
- `rooms` repeats each ordinary page and the mirror 50 times from reproducible room states. `fight` loops the five tabs during 50 live Snuffer pauses and repeats the title, death and dawn through credits. The tests prepare encounters, items and funds in WRAM. They never replace the run or the page hook.
- At entry and return the tests compare both VRAM banks, OAM, both hardware palettes, room WRAM, cells, actors, the window split and the WRAM bank. They compare rendered frames during ordinary turns and the first restored room frame. The stack canary starts at page entry. The VBlank estimate adds 64 double-speed clocks per 16-byte DMA block to the measured flip code. The portraits deliberately change under black over several VBlanks. Physical hardware timing remains unverified.
- `power` cold boots snapshots before every battery write of a cabinet upgrade and its closing save, plus the final state. It compares the whole saved run and kept health and glow.
- The compositor reserves CF80–CFFF, switchable WRAM bank 2 for staging and bank 3 for the paintings' tile backup. The run always sees bank 1. The book reads the run’s three saved power_book bytes when available. The proof seeds all 23 discoveries for the sheet.
- A confirms and B backs out of menus. Erase and overwriting an existing game require 60 consecutive A samples. Both start a fresh game through the engine. The mirror offers only the approved black suit.
