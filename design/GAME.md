# Wick: the full game

> **SCREEN.md beats this file on what is shown during play:** no status bar, no pick-up card, no banners. The systems stay; their readouts live behind Start.

ROGUE.md is newer and wins over this file. Target: the best metroidvania a Game Boy Color can hold. SPEC.md in this folder covers the first slice; where they disagree, this file wins. PRINCIPLES.md wins over both.

## The idea that makes it ours
**You are the last lit candle in a dead world, and you relight it.** Rooms start cold and dim. Each area has one Great Lamp. Lighting it turns that area's palettes warm for good, changes which creatures live there and opens new paths. The player can see their progress in the colour of the world. On this hardware that costs one palette swap and one flag.

Our own words, not Hollow Knight's: glow (soul), rekindle (Focus), wax (geo), your smoke (shade), lamp (bench), pin (nail), trinkets (charms).

## Rooms scroll
A room is 10 to 16 cells wide and 8 to 16 cells tall (16 px cells). The whole room fits the 32x32 tile map, so the camera scrolls freely both ways with no streaming, and every position stays one byte. View is 160x128 above a 16 px HUD. The camera follows with a small look-ahead and clamps to the room. Exits fade to the next room.

## Room source format (world designer writes it, engine bakes it)
File knight_world.blood, namespace pepper.knight_world:
```
pub struct Room { pub name: str, pub area: u8, pub map_x: u8, pub map_y: u8, pub left: str, pub right: str, pub up: str, pub down: str, pub grid: str }
```
`grid` is rows split by one space, like wick_level.blood. Exits name rooms; "" means none. An open edge cell is a doorway, and both rooms must have matching openings: same height above the floor for left/right, same distance from the left for up/down.
`#` rock  `.` air  `-` one-way ledge  `^` spikes  `=` breakable  `~` slick rock (no wall cling)  `%` web (needs Flare)  `|` lamp gate (opens when the area is lit)  `L` lamp/bench  `G` Great Lamp  `$` wax cache  `*` pickup (what it is comes from a table keyed by room name)  `!` lever  `:` lever gate  `N` old candle who says one line  `B` boss  `v` hot wax (hurts, can't be pogoed)  `o` hanging lantern (pogo target, gives glow)
Creatures: `c` crawler  `f` fly  `h` hopper  `x` charger  `s` spitter  `k` shield bearer  `w` wisp (only while the area is dark)

## Moves
| Move | Input | From |
|---|---|---|
| Run, jump, pin slash 3 ways, pogo | D-pad, A, B | start |
| Three-slash chain | tap B | start |
| Ember gun | hold B, aim with Up or Down; uses glow | start |
| Rekindle (heal) | hold Down+B, still, on the ground | start |
| Dash | A while holding Down and Left or Right, ground or air, once per air trip; pogo refreshes it | mid area 1 |
| Cling and wall jump | push into a wall | mid area 2 |
| Wings (second jump) | A in the air | mid area 3 |
| Flare: gun shots burn webs and light dark rooms | upgrades the gun | mid area 4 |
The dash costs no button and adds no delay to jump. Start: pause and map. Select: map.

## Shape
About 60 rooms: a hub plus four areas, each with its own tiles, palette pair (dark/lit), song, creature mix and boss, then a final boss. Two ways to do the middle areas. Six trinkets, wear two. Five mask upgrades hidden as shards. Pin upgrades bought with wax. Aim for about 2 hours for a first run. End screen shows time and percent, because people will race it.

## Rules for a gripping loop
1. Hitting heals. Three hits buy one mask.
2. No more than 3 rooms between a lamp and the next hard thing. Every area loops back to its lamp by a shortcut.
3. Show the lock before the key. Every ability opens at least 3 places the player has already seen.
4. Pack the rooms, but keep them readable: many weak creatures, one dangerous one with a long wind-up, instant control.
5. Never waste a trip: every dead end pays with wax, a shard, a trinket or a view.
6. The player must never get stuck for good. This is proven by a solver, not by eye.

## Engine
- ROM is banked (MBC5, 4 MB cartridge; aim for 256 KiB). sm83.blood gets `p.bank(n)` to start bank n, `p.bank_of("label")` to load a label's bank number into A, and `p.select_bank("label")` to switch to it. Bank 0 is always visible: main loop, physics, combat, drawing. Rooms, tiles, songs, boss code and text live in banks 1 and up.
- Keep feel code data-light and tables data-driven: creatures, rooms, pickups and songs should be tables other people can extend without touching the engine.
- 60 fps always.

## Areas
| # | Area | Place | Feel, dark then lit | Ability found there |
|---|---|---|---|---|
| 0 | Crossing | hub, a great hall of dead candelabra | cold teal, then honey | - |
| 1 | Rootwell | below; roots, mud, husks | black-green, then moss and amber | Dash |
| 2 | Belfry | above; bells, ropes, wind | night blue, then dawn rose | Cling |
| 3 | Cistern | the drowned works; pipes, black water | grey-violet, then clear turquoise | Wings |
| 4 | Mothwood | a dead garden wrapped in webs | ash and plum, then gold leaf | Flare |
| 5 | Snuffer's Hall | behind the sealed door in the Crossing | black and white, one red | the end |
The final boss is the Snuffer, who puts out candles.

## Banking, as built in sm83.blood
`p.bank(2)` pads to bank 2; labels after it resolve to 0x4000-0x7FFF. `p.select_bank("label")` overwrites A and may only run from bank 0. No interrupt handler touches banks. A bank that overflows into the next `p.bank(n)` fails the build. .sym files list real bank numbers.

## Placing scenery
- At least one big prop in every screen's worth of room; bare back walls look empty.
- Keep props and lamps apart. They cut square corners out of whatever they overlap.
- Never put Mothwood's decorative web in the same room as a burnable web (`%`).
