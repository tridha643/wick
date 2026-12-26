# Wick pages

The module is at the repository root. The labelled sheet in [pages.png](pages.png) uses one image pixel per console pixel. [pages.py](pages.py) runs against the game ROM with its symbol file.

## Run

The floor pickup hook and the matching power proof are already in main. The old [engine.patch](engine.patch) is for reference only.

[Before](before.png) and [after](after.png) show the second playtest changes at console resolution. Left and Right move along a weapon row until the cursor reaches an edge. The next press turns the page. A switches Standard and Classic on Controls. Combos 9 and 10 explain chain ranks and style kills. From the first spread, Up goes straight to the last.

Run the checks on the joined tree.

```sh
export PATH="$HOME/.blood/bin:$PATH"
export WORK="$PWD" PY="$HOME/.wick-py/bin/python"
blood check && blood test && blood run
sha256sum build/*.gbc
"$PY" work/engine/tools/banks.py "$WORK"
export PYTHONPATH="$WORK/tools:$WORK/work/engine/tools"
"$PY" work/power/buttons.py
"$PY" work/final/speed.py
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

## Opening and pickups

The five rooms share one set of wall lines in `knight_rooms.CARVINGS`. Changing controls repaints the differing letters. At a floor weapon, Start opens Compare, Right shows health and totals on the map and Left returns to Compare. Up takes the weapon in layout one, Select in layout two. B and Start close the page.

The first floor name is followed by START TO COMPARE if he stays beside the weapon. Taking a floor weapon or walking through a flare can show one line about its effect. The existing popup timer gives the room grade priority. A newer pickup can supersede an earlier one. Busy frames postpone the upload, and an overlapping sprite row can hide the line. Only a complete row counts as seen. Opening Compare also acknowledges the START hint.

Twenty-two independent hint flags use battery bank zero at A400–A415, after both run copies. A byte of 5A means seen. Continue keeps them. New and Erase clear them. They change no checked run data. Interrupting the hint write or the reset can affect which tips appear again.

`play` checks the tile and palette bytes of all 17 wall lines in both layouts. It checks the prompt transfers against ROM, counts sprites across every line of the hints, measures the VBlank work including DMA and checks for lost updates. The pixel checks use the original drawings with the revised labels, spacing and arrow masks in `pages.py`. They check the map readout separately from the generated rooms and skip the animated portrait and rolled damage where those differ from the drawing.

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
