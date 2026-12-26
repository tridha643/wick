# Menu pages

Designs for the pause and stall pages. `menus.py` draws each one at 160x144 from the game's own letters, palettes and icons, checks it, and writes `new/`. `old/` holds the same pages from the ROM of 26 December 2026. These are drawings: `knight_pages.blood` doesn't use them yet.

Every page keeps the eight page palettes (0 slate, 1 steel, 2 fire, 3 grey, 4 gold, 5 green, 6 violet, 7 blue). None needs a new one. The heading, brass edge, beads and side arrows stay as the ROM draws them.

New art is in `knight_ui.blood`, drawn by `../draw/ui_menus.py`. The old labels are all still there.

## Rules for every page

- Columns 1 to 18, nothing below row 16.
- At least 3 empty lines between two lines of text, and between text and a picture.
- Brackets (`ui_marks`, four flips) mark a choice. Loop: one pixel out and back, 16 frames each. No arrows in lists.
- A small flame (`ui_lit`) means "in his hand".
- Lit is yours, dark isn't yet. Pages open and close as fast as now.

## Pause map

![](new/map.png) ![](new/map_full.png) ![](new/map_crossing.png)

| What | Where | Art |
|---|---|---|
| Way through, columns 0 to 5 | x = 1 + 3c, y = 5 | `ui_rooms`, 2x2 |
| Way back, columns 6 to 11 | x = 1 + 3(11 - c), y = 10 | the same |
| The fork's two rooms | y = 3 and 7 | the same |
| Side rooms, upper floor | trial y = 4, chest y = 7 | `ui_closets`, 2x1 |
| Side rooms, lower floor | above the host, y = 9. Under the fork (column 7) below it, y = 12 | the same |
| Corridor after column c | x = 3 + 3c, or 3(11 - c) on the way back; y = 5 or 10 | `ui_pipes` 0, 2 tiles |
| Out of the fork, and joining again | y = 3 | `ui_pipes` 2, 6 tiles; flipped across to join |
| The bend after column 5 | x = 18, y = 5 | `ui_pipes` 8, 7 tiles, flipped across |

- **Colours:** not been there slate (0), been there gold (4), where he is fire (2). A corridor is gold when he's been at both ends.
- **Pictures:** a room he's been in keeps its picture only if it's a shop or a rest. The room he's in is plain, with `ui_candle` at (8x + 4, 8y - 2), two frames of 16.
- **Numbers:** row 14 health, best chain, wax. Row 16 glow, flare, points. Pictures at columns 1 and 12, right-hand numbers end at column 18. `ui_signs_small` has glow, points and bank.
- **A burning flare** is its own sprite (`ui_flares`) at (54, 124) and its seconds at column 9, row 16.
- **In the Crossing** the bank takes the place of the points, and chain and flare are left out. Don't draw rooms he can't enter yet.
- The map ends on row 11, or row 12 when a side room hangs under the fork's column.
- **Tiles:** 77 new ones in all replace the 66 of `ui_nodes` and `ui_gaps`. At most 56 on screen besides the letters. 4 palettes, at most 3 sprites.

## Weapons

![](new/weapons.png) ![](new/weapons_2.png)

| What | Where | Art |
|---|---|---|
| Slot i | x = 1 + 3(i / 4), top line 28 + 20(i mod 4) | odd rows `ui_slots`; even rows `ui_rack`, 2x3 tiles from row 3 or 8 |
| Slab | x = 13, y = 3 | `ui_board`, 6x8, in the weapon's palette |
| Big picture | x = 14, y = 5 | `ui_big`, 4x4 |
| Tempers | x = 13 and 17, y = 11 | `ui_tempers` |
| Name, level | row 14, columns 1 and 18 | gold, steel |
| What it does | row 16, column 1 | steel |

- **Order:** slot i is weapon i: down a column, then the next. Blades fill two columns, embers two. Down is the next one down, which it isn't today.
- **Not found:** the last picture of `ui_rack`, or the bare slope, in grey (3). No question marks.
- `ui_lit` sits at (8x + 9, top + 8) on the two he holds, the brackets round the choice.
- **Tiles:** 104 new ones. The rack takes 80 tiles instead of 64, because every second row sits half a tile lower. 5 palettes, 6 sprites, at most 5 a line.
