# Wick pages

The module is at the repository root. The labelled sheet in [pages.png](pages.png) uses one image pixel per console pixel. [pages.py](pages.py) runs against the game ROM with its symbol file.

## Run

The pages and the original engine patch are already in main. The six outfits use the palettes from `f2220bb`. Run these commands from the repository root.

```sh
export PATH="$HOME/.blood/bin:$PATH"
export WORK="$PWD" PY="$HOME/.wick-py/bin/python"
blood check && blood test && blood run
sha256sum build/*.gbc
"$PY" work/engine/tools/banks.py "$WORK"
for group in play rooms fight power; do
    "$PY" work/pages/pages.py "$group" || exit 1
done
for group in feats mirror grant wear; do
    "$PY" work/pages/coats.py "$group" || exit 1
done
# Build e271272 in a scratch directory to check a real pre-outfit save.
old=$(mktemp -d)
git archive e271272 ':(top,glob)*.blood' | tar -x -C "$old"
(cd "$old" && blood run)
"$PY" work/pages/coats.py old "$old/build/wick-knight"
```

## Mirror

[mirror.png](mirror.png) shows the six coats, a locked coat, the new-coat mark and the two notices. Up opens the mirror in either layout. Left and Right preview every coat. A wears an earned coat and B keeps the previous one. Both acknowledge only the coats actually shown.

The saved `outfit` and `run_outfits` still mean the selected coat and the set earned. Bit zero of `run_opened` keeps its old meaning. Bits one through five now record which coats he has seen. The version and size of each save are unchanged. `grant` and `wear` reboot before every write of both copies. `feats` also damages each copy in turn.

## Checks and limits

- `play` regenerates the sheet. It checks raw buttons, both layouts and their five rooms of wall signs, the sixteen weapon cards, book spreads, both forge hands, refusals, swaps, saved choices, the title hold, a lethal hit, the final blow, elapsed time, completion and credits. The book depicts actions independent of layout.
- `rooms` repeats each ordinary page and the mirror 50 times from reproducible room states. `fight` loops the five tabs during 50 live Snuffer pauses and repeats the title, death and dawn through credits. The tests prepare encounters, items and funds in WRAM. They never replace the run or the page hook.
- At entry and return the tests compare both VRAM banks, OAM, both hardware palettes, room WRAM, cells, actors, the window split and the WRAM bank. They compare rendered frames during ordinary turns and the first restored room frame. The stack canary starts at page entry. The VBlank estimate adds 64 double-speed clocks per 16-byte DMA block to the measured flip code. The portraits deliberately change under black over several VBlanks. Physical hardware timing remains unverified.
- `power` cold boots snapshots before every battery write of a cabinet upgrade and its closing save, plus the final state. It compares the whole saved run and kept health and glow.
- The compositor reserves CF80–CFFF, switchable WRAM bank 2 for staging and bank 3 for the paintings' tile backup. The run always sees bank 1. The book reads the run’s three saved power_book bytes when available. The proof seeds all 23 discoveries for the sheet.
- A confirms and B backs out of menus. Erase and overwriting an existing game require 60 consecutive A samples. Both start a fresh game through the engine.
