# Menu pages

Designs for the pause and stall pages. `menus.py` draws each one at 160x144 from the game's own letters, palettes and icons, checks it, and writes `new/`. `old/` holds the same pages from the ROM of 26 December 2026, and `sheet.png` and `sheet_2.png` put both side by side at 3x. These are drawings: `knight_pages.blood` doesn't use them yet.

Every page keeps the eight page palettes (0 slate, 1 steel, 2 fire, 3 grey, 4 gold, 5 green, 6 violet, 7 blue). None needs a new one. The heading, brass edge, beads and side arrows stay as the ROM draws them.

New art is in `knight_ui.blood`, drawn by `../draw/ui_menus.py`. The old labels are all still there.

## Rules for every page

- Columns 1 to 18, nothing below row 16.
- At least 3 empty lines between two lines of text, and between text and a picture.
- Brackets (`ui_marks`, four flips) mark a choice. Loop: one pixel out and back, 16 frames each. No arrows in lists.
- A small flame (`ui_lit`) means "in his hand".
- Lit is yours, dark isn't yet. Pages open and close as fast as now.
- What it's about on the left, its value or its button on the right, ending in column 18.
- A button is a small key (`ui_keys`): A orange, B blue, the pad and START steel. Never spelled out in words.
- Nothing is centred that changes length. A message such as TOO DEAR or UPGRADED takes the name's row, from column 1.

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
- **A burning flare** is its own sprite (`ui_flares`) at (54, 122) and its seconds at column 9, row 16.
- **In the Crossing** the bank takes the place of the points, and chain and flare are left out. Don't draw rooms he can't enter yet. Once he can choose a night: NORMAL NIGHT or COLDER NIGHT 2 at (1, 12) and the A key at (18, 12).
- The map ends on row 11, or row 12 when a side room hangs under the fork's column.
- **Tiles:** 78 new ones (and 4 for the candle) replace the 66 of `ui_nodes` and `ui_gaps`. At most 56 on screen besides the letters. 4 palettes, at most 3 sprites.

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
- **Tiles:** 102 new ones (and 2 for the small flame). The rack takes 80 tiles instead of 64, because every second row sits half a tile lower. 5 palettes, 6 sprites, at most 5 a line.

## Controls

![](new/controls.png) ![](new/controls_2.png)

Only the layout in use. Feet on the left, hands on the right, one move to a cell, buttons as pictures. All 13 moves fit in 7 rows with 9 empty lines between them, and the last cell explains the bar.

| What | Where |
|---|---|
| Rows | 3, 5, 7 ... 15 |
| Left words, left buttons | from column 1; ending at column 9 |
| Right words, right buttons | from column 11; ending at column 18 |
| Layout | A key at (15, 1), then 1/2 ending at column 18. A changes it, as now |

| Row | Left | Layout 1 | Layout 2 | Right | Layout 1 | Layout 2 |
|---|---|---|---|---|---|---|
| 3 | JUMP | B | up | SLASH | A | A |
| 5 | HIGHER | B B | up up | SHOOT | A, hold | B |
| 7 | BOUNCE | down A | same | HEAL | down A, hold | same |
| 9 | ROLL | down B | same | TAKE | up | SELECT |
| 11 | DASH | side side | same | LOOK | START | same |
| 13 | SLIDE | wall, side, hold | same | DROP | shelf, down, B | same |
| 15 | KICK | wall, B | wall, up | HOLD (slate) | the bar alone | same |

- `ui_keys` in tiles: 0 A, 1 B, 2 up, 3 down, 4 side, 5 hold, 6 wall, 7 shelf, 8 to 10 START, 11 to 13 SELECT.
- Palettes: A 2, B 7, wall 3, shelf 4, the rest 1.
- **Tiles:** 14. 6 palettes, no sprites. Nothing moves.

## Combos

![](new/combos.png) ![](new/combos_2.png)

Three to a leaf and 8 leaves, instead of four and 6. An entry's moves sit 5 lines under its name; 12 empty lines follow before the next one.

| What | Where | Art |
|---|---|---|
| Entry r | name at row 3 + 5r, column 1; what it pays ends at column 18 | steel, gold |
| Its moves | x = 1 + 3i, 3 rows of tiles from row 4 + 5r | `ui_moves_low`, 2x3 |
| Leaf | down key at (15, 1), then 1/8 ending at column 18 | `ui_keys` 3 |

- **Not done yet:** `???`, its first move and its pay in grey, the other moves as the empty slope (the last picture of `ui_rack`). As many slopes as it has moves.
- **Done since the last look:** the name in fire (2), instead of the NEW label.
- **Tiles:** 72 for the moves and 6 for the empty one, all loaded once. 5 palettes, no sprites.

## Compare

![](new/compare.png) ![](new/compare_2.png)

What he holds on the left, what lies there on the right, the same rows on both sides and mirrored. Always two blades or two embers, as now, so both slabs have one colour. The arrow runs from the floor to his hand.

| What | Left | Middle | Right | Art |
|---|---|---|---|---|
| Slab | (1, 1) | | (13, 1) | `ui_small_board`, 6x6, in the weapon's palette |
| Big picture | (2, 2) | | (14, 2) | `ui_big` |
| Button | | up (9, 2), or SELECT (8, 2) | | `ui_compare_words` tiles 4 and 18 |
| TAKE | | (8, 4) | | steel |
| Arrow | | (8, 6) | | `ui_compare_words` tile 0, 4 of them, gold |
| Tempers | (1, 7) and (5, 7) | | (17, 7) and (13, 7) | `ui_tempers_low`, 2x3 |
| Name, a word a row | rows 10 and 12, column 1 | | ending at column 18 | gold |
| Level | (1, 14) | LEVEL (7, 14), tiles 6 to 11 | ending at column 18 | steel, slate |
| Power | (1, 16) | POWER (7, 16), tiles 12 to 17 | (13, 16), flipped | `ui_power`, 6x1 |

- The better power is green (5), the other steel (1). Equal: both steel.
- `ui_lit` at (48, 46), on the slab of the one he holds.
- **Tiles:** at most 80 beside the letters. 6 palettes, 1 sprite.
- The numbers are today's: level, tempers and the one power bar of eight. FLOOR and HELD became the arrow and the small flame. The rows of totals at the bottom go: they're on the map.

## Shop

![](new/shop.png)

| What | Where | Art |
|---|---|---|
| Awning | rows 2 and 3, all 20 columns | rows 3 and 4 of today's page |
| Goods | x = 1 + 4i, y = 6 | the icon on black, 2x2 |
| Shelf | row 8, columns 1 to 18 | `ui_plank`, gold |
| Prices | row 10, two places from x = 1 + 4i | gold |
| Name, what it does | rows 12 and 14, column 1 | gold, steel |
| Wax | drop at (14, 16), four digits to column 18 | |

- **Sold:** a bare spot on the shelf and no price. **Too dear:** icon, price and name in grey (3).
- Brackets stand on the shelf round the choice. No `><`.
- **Goods on black:** the shade of `ui_slots` taken out while copying, so that they stand free: `low = low | ~high` on each line of a tile. Nothing new in the cartridge.
- **Tiles:** 1 new. 4 palettes, 4 sprites.

## Cabinet

![](new/cabinet.png)

| What | Where | Art |
|---|---|---|
| Cupboard | (1, 3), 18x9 | `ui_cupboard` by `ui_cupboard_map`, gold |
| Upgrade i | x = 3 + 4(i mod 4), y = 4 or 8 | `ui_slots` |
| Its steps | under it, y = 6 or 10 | `ui_steps_low`, gold |
| Name, cost | row 13: column 1, ending at column 18 | gold |
| What it does | row 15, column 1 | steel |
| Bank | purse at (14, 1), four digits to column 18 | `ui_signs_small` 2 |
| Shards | (1, 1) to (4, 1) | `ui_shards` |

- Show affordable and fully bought upgrades in colour. Grey (3) means he cannot buy it now. Filled steps show what he owns. Repaint every slot after a purchase. Hide the cost at the last step.
- Shards only once he has found one.
- **Tiles:** 18 for the cupboard, 30 for the steps. 4 palettes, 4 sprites.

## Death

![](new/death.png) ![](new/death_2.png)

The picture stays as it is, rows 0 to 10. The rows under it:

| Row | Left, from column 1 | Right, ending at column 18 |
|---|---|---|
| 12 | FELL TO (grey) | the killer (steel) |
| 14 | BANKED (grey) | purse at column 14 and four digits (gold) |
| 16 | LIGHT CANDLE 15 (fire) | A key |

- A killer longer than 10 letters stands alone from column 1, without FELL TO.
- The number is the next candle's, so "how many so far" and "go on" are one line.
- An unseen coat takes row 14 instead of BANKED, not the button's row.
- **Tiles:** the A key and the purse. No sprites.

## Title

![](new/title.png) ![](new/title_2.png) ![](new/title_3.png)

- The painting stays, down to pixel line 100. Below it is black.
- **CONTINUE** chosen: tall letters at (6, 13), gold, a flame each side at (40, 107) and (112, 107).
- **NEW** at (3, 16) and **ERASE** at (12, 16), small and grey. Chosen: steel, with a flame at (14, 127) and (50, 127), or (86, 127) and (138, 127). CONTINUE is then small and grey at (6, 14).
- Up and down go through all three, as now. Left and right may do the same.
- **Hold A** on NEW or ERASE: the word burns letter by letter in palette 5. No plus signs.
- **No game saved:** NEW GAME in the big place, nothing under it.
- The flames are `ui_lit`: one pixel up and back, 16 frames each.
- **Tiles:** none new. 5 palettes, 2 sprites more than the painting's own.

## Oils, choosing, giving one up, forge, temper

![](new/oils.png) ![](new/choose.png) ![](new/replace.png) ![](new/forge.png) ![](new/temper.png)

One page for all five: big things on the shop's shelf, the name and one line under it. No frames, no wall, no counter.

| What | Where | Art |
|---|---|---|
| Heading | tall letters, as on the other pages | OILS, CHOOSE OIL, OLD FRIEND, GIVE UP ONE, FORGE, TEMPER |
| Three things | x = 2, 8, 14; y = 5 | `ui_big` on black, 4x4 |
| Two things | x = 4, 12; y = 5 | the same. A single one: x = 8 |
| Shelf | row 9, columns 1 to 18 | `ui_plank`, gold |
| Name | row 12, column 1 | gold |
| What it does | row 14, column 1 | steel |

- **Choice:** brackets round the 32x32 picture. No `><`, no lit bar.
- **On black:** take the shade out while copying. For each line of a tile, `low = low | ~high` turns colour 0 into 1 and leaves the rest. The same goes for the shop.
- **Empty slot** (oils): the last picture of `ui_big` in grey (3). With no oil at all the name is EMPTY SLOT in grey.
- **Giving one up:** the three are his own; the name and line are those of the one he'd lose. Row 16 says what he gets: TAKE (grey) and the new oil, ending at column 18.
- **Forge:** row 14 is LEVEL and what the forge makes of it, ending at column 18: II, `>`, III. At V only V.
- **Tiles:** none new. At most 5 palettes, 4 sprites.

## Prize doors

![](new/prizes.png)

| What | Where | Art |
|---|---|---|
| Doors | x = 3 and 11, y = 3, 6x8 | today's doors without the wall behind them |
| Shelf | row 11, columns 1 to 18 | `ui_plank`, gold |
| Name, what for | rows 13 and 15, column 1 | gold, steel |

- Earned: door and name in gold. Not earned, or already taken: both grey (3).
- Brackets round the door at y = 26, 48x62, so that they stay clear of the heading.
- **Tiles:** none new. 3 palettes, 4 sprites.

## Mirror

![](new/mirror.png) ![](new/mirror_2.png)

- The painting stays down to pixel line 103. The stand under it goes, so the glass hangs on the wall and the name gets air.
- `<` at (1, 6) and `>` at (18, 6), gold: beside the glass, where the coats change.
- Name at (1, 14). At (18, 14) the A key if he could wear it; nothing if he already does.
- **New:** the name in fire (2) until he's seen it. **Locked:** the name in grey, how to earn it at (1, 16), no key. The glass goes dim as now.
- `A WEAR` and `B BACK` go: the key says the first, and B goes back on every page.
- **Tiles:** the A key. No sprites besides the painting's own.

## Dawn

![](new/dawn.png) ![](new/dawn_2.png)

| Row | Left, from column 1 | Right, ending at column 18 |
|---|---|---|
| 12 | crown and points | time |
| 14 | COMPLETE (grey) | 31% |
| 16 | CREDITS (fire) | A key |

- A new coat takes row 14: NEW (grey) and its name in steel.
- The painting stays down to pixel line 91.
- **Tiles:** the A key and the crown.

## Where the ideas come from

Seen in pictures of the real games. Only the ideas are used; no picture, letter or icon was copied, and none is in this repo.

| Game and page | Why it works | Used for |
|---|---|---|
| [Metroid: Zero Mission, maps](https://pixelguides.org/metroid-zero-mission/maps/) | Every room is a walled box; colour alone says been there or not | Pause map |
| [Minish Cap, items](https://zeldawiki.wiki/wiki/File:TMC_Items_Screen.png) | Four across, brackets round the choice, one bar with one name | Weapons |
| [Minish Cap, quest status](https://zeldawiki.wiki/wiki/File:TMC_Quest_Status_Screen.png) | What you own is bright in a place that never moves | Weapons, cabinet |
| [Aria of Sorrow, equipment and settings](https://www.rpgfan.com/gallery/castlevania-aria-of-sorrow-screenshots/) | Old and new value in line, only the better one coloured. Move on the left, button on the right | Compare, controls |
| [Aria of Sorrow, more pages](https://lospec.com/screenshots/Game%20Boy%20Advance/Castlevania%20-%20Aria%20of%20Sorrow) | A count such as 01/12 says how much there is to find | Combos |
| [Fire Emblem, battle forecast](https://www.rpgfan.com/gallery/fire-emblem-screenshots/) | Two mirrored halves with the same rows, the labels in the middle | Compare |
| [Golden Sun, items and shops](https://www.rpgfan.com/gallery/golden-sun-screenshots/) | Prices in line, one sentence in a fixed place | Shop, cabinet |
| [Lunar Legend, buying](https://www.rpgfan.com/gallery/lunar-legend-screenshots/) | The purse is always in sight next to the prices | Shop, cabinet |
| [Wario Land 4, choosing a level](https://lospec.com/screenshots/Game%20Boy%20Advance/Warioland%204) | One picture, one name, the counters in the corners | Cabinet |
| [Boktai, result](https://www.rpgfan.com/gallery/boktai-the-sun-is-in-your-hand-screenshots/) | Label left, value right, few rows | Death |
| [WarioWare](https://www.nintendolife.com/games/gba/warioware_inc_mega_microgameusd/screenshots) | One picture and one verb | Death, title |

Not found as pictures: a menu of Mega Man Zero, Kirby & The Amazing Mirror or Harmony of Dissonance, and Metroid Fusion's status page. How these pages move wasn't visible in still pictures, so the loops above are Wick's own.
