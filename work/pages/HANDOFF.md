# Wick B2 pages — in progress, private copy only

The machine move interrupted implementation. I have not installed anything in the project, committed, or touched any shared source. No processes to resume. The complete working source is knight_pages.blood here. Start with STEPB.md (the updated C register hook and unified weapon order), SCREEN.md, RUN.md, plus the engine's ENGINE.md and FULL.md.

## Current result

Blood 0.0.23 built my private copy using the real new-order run (the 97-room pool, all weapons ready), the engine's new HOOKS and a local page selector. Last build passed blood check, blood run and banks.py (1,015 checked, zero wrong). No blood test yet. No formal proof suite yet. PyBoy 2.9.1, Python 3.13.18, Pillow 13.0.0. I visually inspected the map, weapons, oils, book, controls, two-hand forge and its three tempers, stall with TOO DEAR, oil choice and replacement, cabinet, prize doors, card, mirror, title, death and dawn. I also opened a real generated Cistern map with a fork and side rooms using run_depart. The screen scripts set example WRAM values for offers and equipment. The calls to run_map, run_quote, run_forge etc. really run. This does not prove live room wiring, purchase correctness or timing. My last test harness edit added an area selector and a title result handler, then rebuilt and tested the Cistern. Re-run the full set. The hold, power cut, 50 repetitions, exact restoration, all combos/states, active boss, and end-to-end death to control within 120 frames are unproven. No unfinished pictures or binaries transferred. Regenerate the sheets below.

## Reproduce in an isolated Linux directory

Set P to the source project root and H to this pages handoff directory before running. These instructions assume the shared files at transfer. bases.txt has SHA256 pairs (project source then local copy). The narrow engine patch is a **test harness only**. The three art patches rewind concurrently updated art only in the temporary directory to reproduce the exact build. I never edited those art files. knight_arms.blood.patch creates the temporary subset of the B4 author's tables and bars() used to test, from an empty file. Never apply any patch in the project. If current sources have moved too far, port just the engine harness changes to your scratch copy.

```sh
export PATH="$HOME/.blood/bin:$PATH"
export D="$H"
mkdir -p /tmp/wick-b2
cd /tmp/wick-b2
cp "$P"/*.blood .
cp "$H"/knight_pages.blood "$H"/{test,show,all}.py .
for f in knight knight_hero knight_ui knight_weapons; do
    patch --batch -p1 < "$H/$f.blood.patch" || exit 1
done
: > knight_arms.blood
patch --batch -p1 < "$H/knight_arms.blood.patch" || exit 1
export PYTHONPATH="$H" ROM="$PWD/build/wick-knight"
sh "$H/build.sh"
python3 test.py
python3 show.py
python3 all.py
```

Use the Linux interpreter with PyBoy and Pillow. test.py logs ticks, LY, SP, page, cursor and cycles via hooks. show.py gives screens.png including the refusal. test.py gives probe.png. all.py gives all.png. These write absolute /tmp/wick-b2 paths. Set ROM to the cartridge path without the extension. No other test inputs. Set g.w writes take effect only at the engine's after_vblank hook. When a page is up, use g.p.memory[SYM[name]] directly for inspection, since g.r caches C000-C7FF at that hook. g.p.tick() can end partway through logic. Use g.p._cycles() deltas, not g.t, for frame timing.

To reproduce the extra map check after the above build, in the scratch dir:

```sh
python3 - <<'PY'
from test import *
g=boot()
setg(g,test_area=3,run_area=0,run_gates=255,run_met=255,run_found=[255,255],power_best=8)
tap(g,'start',8)
g.sheet('/tmp/wick-b2/area.png',1,3)
PY
```

## Integration contract

- In knight.blood emit_shared, call pepper.knight_pages.player(mut p) in bank 0 alongside the real run player. HOOKS entry ("page_open","pg_enter"). In program, after the engine's graphics, UI art once, then pepper.knight_pages.data(mut p, next_bank(mut p), [pepper.knight_arms.bars(i.to_u8()) for i in 0..16u64]). Actual bars from B4. B3 owns power_book[3] and power_best, saved with the run. Do not keep the test aliases there.
- Use the hook in main_loop for Start, with C = PAGE_START or PAGE_WEAPON. For a card near_weapon is the ID plus one, D level and E temper bits must be added by B1. Set both explicitly. The old hook left D/E arbitrary. From room Up interactions pass C = PAGE_STALL, PAGE_FORGE, PAGE_OILS, PAGE_CABINET, PAGE_PRIZE or PAGE_MIRROR. B1 must gate each by proximity, run_met and the room, and call only on an edge. PAGE_OILS also works for PAYS_START. At boot after run_load C = PAGE_TITLE and B = 1 for a valid save, 0 otherwise. After run_die use PAGE_DEATH and after run_win PAGE_ENDING. The shelf and run_last_time survive the reset. B1 owns music starts, backdrop timing and re-entering play.
- Returns A=0 cancel, 1 success/continue, 2 new game, 3 held erase, 4 drop weapon with B/C/D weapon, level, temper bits. Engine must initialize kept bytes and invoke run_new_game and run_save for 2/3. Decide whether erase should return to a blank title instead of starting play. The harness simply starts a fresh save. On 4, B1 must put the old weapon or prize in the room. Refresh loadout and power after purchases, also restore the outfit's sprite palette after mirror confirm. Mirror B cancels. Title holds A for 60 ticks for erase or overwriting a save. Recheck actual elapsed time (drawing progress also consumes ticks). Controls change on Up/Down/A, left/right flip tabs, Start/B close. Up/down scroll equipment or the five book spreads. The first-run oils tab is hidden until MET_OILS.
- Calls through bank 0 wrappers since run_far returns to bank 1. WRAM switches back for run calls. pg_copy moves blocks from art banks. State occupies CF80-CFFF only during a page, including 64 captured BG palette bytes. **Additional video staging** uses the CGB's otherwise unused switchable WRAM bank 2, D000-DF7F, preserving bank 1. This is outside the literal CF80 allocation. Confirm reservation with the engine owner. SVBK restored on exit. No play-frame hook added. The code uses signed window tiles. It patches the first 51 glyphs of hud_data at ROM build time. The top 41 tiles take VRAM 9340-95CF. Main pictures use bank 0 8800-8C7F (common sprites) and weapons borrow the first 32 area tiles at bank 1 8800-89FF. Check those assumptions against B3/B4 and any boss tileset with fewer than 32 kept tiles. Restore uses the ROM copies, window reset to 0/87, C5C0 boss row when split, and actual saved BG colors. No LCD off.
- The compositor first prepares WRAM and samples input, then races behind the beam to overwrite already-displayed window rows and top-only tiles using 32-byte HBlank GDMA. The final row and common tiles flip at VBlank. Originally the raster loop began at LY145 and tore the top rows. pg_visible fixes that. A second fix uses the existing FF8B VBlank marker when drawing ran past a frame. In one PyBoy trace the opening map went from pg_enter 17555592 to pg_flip 17831816 (276224 clocks vs 280896 for two double-speed frames), controls and weapons similarly followed presses. On a generated area pg_draw began at LY21 and pg_show was at LY36 of the next frame. If the slowest path passes LY62 in that second frame the raster may miss its deadlines. Profile it. PyBoy doesn't appear to charge all GDMA time. Check hardware budgets separately, especially a close from weapons with palette restoration. I saw SP FFF8 at hook entry and FFF2 at draw entry. Maximum nested stack not measured. STEPB limits page code to 24 bytes, hooks already use 8, and run calls use their own stack. The test build used banks 45–49 for pages. pg_end_code was at 2F:707A. No assumption about fixed ROM bank numbers in calls.

## Exact next three steps

1. Reproduce the private build, then switch to the **new art** in a clean copy and adapt. The new knight_ui changed while I worked (BASE 93 vs 112, map places and tiles changed). Recompute STARTS and the top-only tile count in skin() from the actual maps. The current compile-time assertion protects the frame. Use places() instead of the remaining hand-entered coordinates, especially for the new totals strip. Keep CGB base tiles that B1 needs intact. The hand-authored dithered hall, candle, ash and suit in backdrop() are temporary and have named pg_title_picture, pg_death_picture, pg_ending_picture, pg_mirror_picture hooks. Replace them when art lands. Mirror currently recolors a suit, not the final outfit previews. Refine death text (currently generic kind IDs, no boss/hazard names), polish map, plate and level spacing, verify long weapon names, centered choices and scroll direction. The card currently repeats a compact card for each hand for comparison. It copies the top card tile layer to the bottom, but still needs matching attributes. Check reused top-only tiles for tearing on the bottom card. Keep rules in the run.
2. Finish the interaction and validation pass with B1. Harness test_page overrides the real page choice for Up or Start. test_ground is the actual near_weapon override (set to 3 to see Match spear). test_area exercises run_depart from a forced Crossing. Set run_time and run_points **before** entering ending, not afterwards as in the smoke script. test.py successfully reaches temper selection with a free hand. all.py intentionally has two tempers, so it shows FULL instead. Ensure a single oil doesn't leave an empty selectable slot, skip missing/gone choices and resolve full-oil refusal/retry, verify title branch handling and controls persistence. When an upgrade is bought the 48-tick follow-up sound presently stops if you leave early. Test saving during dialogue and closing under a live boss split. Test room data, VRAM and pixels for exact equality at hook entry and testReturn (before the player moves or any new animation). Use the reusable scripts as a starting point for real @proof functions as in proofs.py. Check all press-to-flip deadlines and off-by-one holds with the latest ROM. Capture individual named screenshots, run all transitions including locked/too dear, repeat open and close 50 times and verify death-to-control.
3. Finish the interrupted-purchase proof and final handoff. The private harness test_start=1 forces run_save on return, so prime an old valid save that way then reset test_start to 0. For a real upgrade set run_met and run_bank, select PAGE_CABINET 5, hook rx_poke halfway through the purchase's rx_save (every battery byte passes there), snapshot bytes of cartridge RAM with access enabled, and cold boot G(ram=...) on the interrupted and completed copies. Confirm the old vs new run_up and run_bank, never mixed. Measure stack with a canary. Run blood check, blood run, banks.py, PyBoy proofs and blood test on the integrated copy. Only once green install knight_pages.blood alone in the shared project, run blood check and blood test there, remove the new file if they fail. No commit, no packages, no edits to others' files. Report labels, registers, budget, timing, screenshot paths and unproven work to the lead.
