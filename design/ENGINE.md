# Wick: how to add things to the engine

For whoever writes a creature, a boss, a weapon or a toy. You don't need to have read `knight.blood`. FULL.md says what the game needs, FEEL.md how it must feel, MOVEMENT.md what the hero can do.

| You write | In | Worked example in it |
|---|---|---|
| creatures | `knight_beasts.blood` | all of them. Start from the hopper: walks up, crouches, arcs over you |
| worm, bell, drain | `knight_bosses.blood` | the husk: rears, slams, sends a wave each way. Only for the test yard, where the engine's proofs fight it |
| moth, Snuffer, ending | `knight_bosses_late.blood` | both, finished. The Snuffer's ending also wins the run |

`knight.blood`, `knight_rooms.blood` and `knight_art.blood` belong to the engine. Need something in them? Ask.

## The screen
SCREEN.md beats every other file on what's shown. In play there's only the game.

- **The view is 160 by 144**, 10 by 9 cells. There's no status bar. A room 8 cells tall gets one more row of its ground in the picture. It isn't in `cells`, and nobody can reach it.
- The view's top left corner in the room is (`cam_x`, `cam_y`). The furthest it goes is `cam_right`, `cam_bottom`. The hero's top rests 82 lines down the view, and stays between 44 and 94.
- Sideways the view stands still around him until he has run one way for `LOOK_WAIT` (20) frames. Then it looks up to `LOOK_AHEAD` (16) pixels ahead of him, a pixel a frame: he's at x 72 in the middle, 56 running right, 88 running left. `cam_look` keeps that, 0 to 32. It holds still in a freeze, during a shake and in short turns. So things on his other side are 16 pixels nearer the edge than those ahead: give an arena's warnings room for that.
- Creatures think of themselves as seen (`in_view`) down to 136 lines below `cam_y`. A sprite is drawn when any of it is in the 144.
- **A boss's health is lines 0 to 2 of the screen**, 160 steps wide, with a notch in the middle where `boss_low` changes. The room starts at line 3. Nothing important should happen in the top 3 lines of an arena.
- The window is only for that and for full pages. A page has it all: `page_up` is 1.
- Don't write names, numbers or bars on the screen. If a creature or boss has something to say, it says it with a pose and a sound.

## 1. Build and try it
Work in your own copy, never in the project. Someone else's half-written file can't break it then.
```
export PATH="$HOME/.blood/bin:$PATH"
repo=$(git rev-parse --show-toplevel)
export WORK=$(mktemp -d) PY="$HOME/.wick-py/bin/python"
cp "$repo"/*.blood "$WORK/" && cd "$WORK"
blood check && blood run              # writes build/wick-knight.gbc and .sym
cd "$repo/work/engine/tools"
./py banks.py "$WORK"             # finds calls that would crash. Run it after every change.
export ROM="$WORK/build/wick-knight"
./py yard.py boss 1                   # the boss of area 1 in a plain room: yard.png and its busiest frame
./py yard.py hopper                   # one creature, by its row's name, _ for spaces
./py proofs.py                        # everything, about 15 seconds
./py spots.py                         # after moving anything in a room without a `*`: some minutes
```
`yard.py` keeps the hero still and unhurt. For more, copy a proof from `proofs.py`: `boss_fight_from_door_to_door`, `boss_slam_can_be_clashed`, `hopper_arcs_over_and_lands`, `a_creature_may_refuse_a_blow`. Every attack needs one that shows its warning came first.

Areas: 0 Crossing, 1 Rootwell, 2 Belfry, 3 Cistern, 4 Mothwood, 5 Snuffer's Hall.

## 2. Writing machine code in Blood
You call functions on `p` and each adds bytes. `p.op([..])` adds raw SM83 bytes.

| Call | Does | Overwrites |
|---|---|---|
| `p.load("x")` `p.store("x")` `p.load_at("x", n)` `p.store_at("x", n)` | A from or to memory | A when loading. **Flags stay.** |
| `p.a(n)` `p.hl("x")` `p.de("x")` | register = number or address | that register. Flags stay. |
| `p.set("x", n)` `p.assign("to", "from")` | memory = number, or other memory | A |
| `p.inc("x")` `p.dec("x")` `p.tick_down("x")` | one up, one down, one down but not past 0. Z is set when it reaches 0, except `tick_down` | **HL** |
| `p.add_var` `p.sub_var` `p.cp_var` | A with memory | **HL** |
| `p.add(n)` `p.sub(n)` `p.and(n)` `p.xor(n)` `p.or(n)` `p.cp(n)` `p.test_a()` | A with a number | A, flags |
| `p.when(.Z) { p => .. }` `p.when_else(.C, { p => .. }, { p => .. })` | runs the block when the flag is so | nothing |
| `p.jump_if(.NZ, "l")` `p.ret_if(.C)` `p.call("l")` `p.jump("l")` `p.label("l")` `p.ret()` | as named | what the routine does |

Traps:
- Labels are shared by the whole game, and variables are labels too. Start yours with your creature's or boss's name. A name used twice stops the build and is printed.
- Don't put `p.ret()` inside `when` and expect code after it to run. It returns.
- Loop variables you push into another list need `.clone()`. Unused block parameters are `_`.
- Coordinates are one byte, in room pixels. (x, y) is the **top left corner of a 16x16 cell**, so something at y 144 stands on a floor whose top is at 160. Offsets up and left are 0x100 less: 0xF0 is -16.
- Direction is 0 right, 1 left, everywhere.
- The stack has 68 bytes to spare. Don't recurse, and pop what you push.

### Banks: the rule that crashes games
`p.call` reaches your own bank and bank 0. Everything listed in section 3 is in bank 0. For a routine in another bank: `pepper.knight.call_far(mut p, "name")`. BC and DE go in; A, flags, BC and DE come back; HL is lost. `banks.py` finds mistakes.

| Bank | Holds | Free |
|---|---|---|
| 0 | shared routines | 1,610 bytes, engine only |
| 27 | how the guns' shots, flashes and hits are drawn | 4,898 bytes |
| 67 | `hero_lists`, the hero's sprite lists | 8,280 bytes |
| 68 | `hero_frames`, animation steps and drawing | 3,168 bytes |
| 69 | what he holds, `arm_pose`, `draw_held`, which stroke shows when (`arm_shows`) | 7,455 bytes |
| 70 | the strokes' pictures, `weapon_arcs` and their sprite lists | 7,147 bytes |
| 71 | his moves, swings and shots | 3,788 bytes |
| 74 | who hits whom | 119 bytes |
| 75 | crawler, fly, smoke, lamps, toys | 13 KB |
| 76 | **all of `knight_beasts.blood`** | 11 KB |
| 77–80 | the husk and **`knight_bosses.blood`** | |
| 82, 83 | **`knight_bosses_late.blood`** | |

Numbers move as the game grows. See the `_end` labels in the symbol file. The build stops when what he holds or his strokes no longer fit.

A stroke is drawn from bank 0: `p.jump("arm_placed")` with a row of `weapon_arcs` in A, or `match_stroke` for the Match. Both leave the strokes' bank selected, so go there last. `stroke_burst` comes back.

### Adding a pose

There are 244 poses and room for at least 150 more like them. In `work/art/draw`, add blade poses to `blade_art.py` and run `python blade_moves.py --write` for all the finished blades together. It updates `blade_fit.json` and writes the new rows for all six outfits into the root files.

For other poses, edit `fighter.py`, run `fit.py` to update `hero_fit.json`, then run `export_hero.py`. Merge the changed poses and animations from `work/art/knight_hero.blood` and `work/art/knight_outfits.blood` into the root files. Keep the root files’ extra animations.

Each step holds a two-byte pose number (low first, as in `anim_shown`) and a one-byte duration. Its 16-byte row points into `hero_lists`. Each outfit has six banks of tiles, with each pose at the same address across outfits. Keep the lists, rows and tiles within their banks. The build names the part that overflows.

## 3. Routines anyone may call
All in bank 0. Treat A, B, C, D, E, H, L as lost unless a row says otherwise. "Its" means the creature in `m_`.

### Moving a creature
| Routine | Before | After |
|---|---|---|
| `walk` | | Call every calm frame. Paces at its `pace`; once it has seen you it comes after you, stops 20 px short and at drops |
| `go_step` | `go` = direction | one pixel that way. `.NC` = a wall or the room's edge is in the way |
| `floor_ahead` | `go` | `.NC` = there's floor to walk on just ahead |
| `glide` | `m_dir` | one pixel, through walls |
| `leap` | A = speed up, 1/16 px a frame (76 rises 34 px) | it's in the air and `actor_fall` leaves it alone |
| `arc` | call every frame after `leap` | `.NC` = landed, or was in no leap |
| `unleap` | | ends a leap |
| `drift` | A = signed 1/16 px, HL = a byte that keeps the fraction | moves it down by that |
| `actor_fall` | | done for you every frame when it has the FALLS trait |
| `face_hero` | | `m_dir` towards the hero |
| `gap` | | A = pixels between it and the hero, sideways |
| `notice` | `rows`, `wide` = reach up and down, and sideways | `.C` = the hero is that near, and it now faces him |
| `in_view` | | `.C` = on screen |
| `probe` | `qx`, `qy` = a point in the room | A = the cell there, L = its number, row * 16 + column. 0x80 and up is solid, 1 a ledge |

### Attacking
| Routine | Before | After |
|---|---|---|
| `wants` | `rows`, `wide` | `.C` = start a wind-up now. Covers rest, reach and turns, and sends the nearest one if nobody has attacked for 90 frames. Call it every calm frame |
| `may_attack` | | `.C` = it has a turn. Only for an attack that isn't started by `wants` |
| `pepper.knight.wind_up(mut p, frames, "sound")` | a Blood function | sets REAR for that long, plays the warning, and returns from your routine |
| `next_state` | | counts `m_wait` down, then REAR → RUSH → TIRED → CALM, with the row's `rush`, `tired`, `rest` |
| `throw` | A = kind, B, C = corner, D, E = speed across and down, signed 1/16 px a frame | Z = thrown, HL = its bytes |
| `wave_both` | B, C = a cell corner on the floor | a floor wave each way |
| `add_actor` | `new_kind`, `new_x`, `new_y`, `new_flag` = 0 | Z = it's there. At most 12 actors |
| `flinch` | B = frames of stagger, C = frames of knock | done for you by every blow; call it for a stun of your own |

Kinds to throw: `pepper.knight.GLOB` falls in an arc and can be slashed back. `BOLT` flies straight and can be slashed back. `WAVE` runs along the floor until it meets a wall or a drop. `DUST` hangs and goes through walls. Waves and dust can't be slashed. There are 8 at once. Each lives 120 frames; for another life write to HL. Its bytes: life, x, fraction, y, fraction, speed x, speed y, what it does, tile, colours.

### Showing and sounding
| Routine | Before | After |
|---|---|---|
| `ladder` | A = event, `fx_x`, `fx_y` = corner | freeze, flash, picture, sparks, shake and sound, all on this frame. Section 6 |
| `burst` | `qx`, `qy` | four sparks |
| `add_fx` | `fx_kind` 1 hit, 2 clash, 3 puff, 4 big star; `fx_x`, `fx_y` | that flash |
| `vanish` | `fx_x`, `fx_y` | a puff, and the creature is gone |
| `drop_wax` | `count` | wax from where it is |
| `say_world` | A = `pepper.knight.sound_id("name")` | that sound |
| `random` | | A = a random byte |
| `add_front`, `add_back` | B, C = corner in the room, D = tile, E = colours | one more sprite this frame, over or under the hero. `| PAIR` makes it two wide, with tiles D and D + 2 |
| `boss_front`, `boss_back` | the same | the same, and white while the boss is struck |

Set `shake` to a number of frames to shake the screen. Never touch video memory: it's only safe in the vertical blank.

### Moving the hero
`call_far(mut p, "step_left")` or `"step_right"` moves him one pixel, stopping at walls. For wind, or something that breathes in. `call "hurt"` costs him one health, unless he's rolling or safe; it pushes him away from `m_x`.
Read `px`, `py` (his cell corner), `face`, `ground`, `vy`, `roll_time`, `masks` (health), `glow`, `room_right`, `room_bottom`.

### His buttons
`decode` turns buttons into moves. `press` gathers what goes down during a freeze or slow frames, and is empty again after the first frame he can act, a page, a death or a door. `a_with` and `b_with` are what was held as A and B last went down. They only count while `press` has that button, so ask `a_keys`, `b_keys` or `sides` about a press, and `keys` about what's held now.

A slash that comes too early waits in `cut_wait`, by blade as `CUT_BUFFER` says: 8 frames for the Pin, 10 for the hammer, 6 for the rest. There's only ever one. A roll, a jump or a dash asked for after it takes its place (`drop_cut`).

### On a wall
Falling, or rising slower than a pixel a frame, and holding towards rock at his chest and his feet, he grips it. `wall` runs before `jump`:
- `grip` is 0 off the wall and counts his sliding frames up to 56. His fall is 5 + 3/16 of it, in sixteenths of a pixel: a third of a pixel a frame at first, one at most.
- `wall_grace` is set while a jump still counts as a kick, six frames after he lets go. `wall_dir` is the wall's side.
- `kick_time` runs for the kick's eight frames, 2 px each, when no side counts. A kick spends the jump in the air. With the Belfry's gift (`CAN_CLING`) each new grip gives the jump and the dash back.
- `pulled` is set by the ledge lift until its picture has played or he does anything else.
- Holding towards a ledge that one jump reaches, he goes straight up instead of kicking: `ledge_above`.
- `GRIP_LOOK`, `KICK_LOOK` and `PULL_LOOK` name the animations.

### Darkness
Shades go from 3 (normal) to 0 (black). For a dark room with everything alive still lit, set `shade_bg` and `shade_to` to the same number and `palette_dirty` to 1. Put both back to 3 afterwards, in `over` too.

## 4. A creature
Add a row to `creatures()` and its routine to `emit()`. The name is what everyone else finds it by. FULL.md has the letters.
```
pepper.knight.Creature {
    letter: 'h', name: "hopper", hits: 10, wax: 1, think: "think_hopper", art: 'h',
    body: pepper.knight.Body { x: 1, w: 14, y: 4, h: 11 },
    traits: pepper.knight.HURTS | pepper.knight.SOFT | pepper.knight.FALLS | pepper.knight.ALIVE,
    rush: 60, tired: 30, rest: 60,
},
```
| Field | Means |
|---|---|
| `art` | its letter in `knight_creatures.blood`. Pictures, animation and streaming then happen by themselves: you only set `m_state` |
| `body` | the box that hurts and is hurt, from its cell's corner. A tall one starts at y 0xFA (-6) with h 21 |
| `colour` | `PALE` by default, `GRAND` for tough ones, `COLD` for the wisp. Never `DANGER`: the engine uses that while it attacks |
| `pace` | it walks on frames where its clock has none of these bits: 1 is every other frame, 3 every fourth |
| `rush`, `tired`, `rest` | frames its attack lasts, how long it's worn out, how long until it may want another |
| `drops` | a tough one's weapon, by name. The weapon must exist already |
| `when_lit` | what it becomes once the area's Great Lamp burns |

Traits: `HURTS` touching it hurts. `SOFT` it can be hit. `FALLS` it drops when nothing is under it. `ALIVE` it counts in a fight and gives glow. `HEAVY` only every fourth blow staggers it, and with `ALIVE` its kill is a tough kill. `STURDY` it rings and takes nothing. Weak creatures want the first four. Tough ones add `HEAVY`.

### Its routines
All optional except `think`. An empty name means the engine does the usual thing.

| Routine | Runs | Given | Gives back |
|---|---|---|---|
| `spawn` | once, before the first `think` | `m_` | |
| `think` | every frame it isn't stunned, knocked or falling | `m_` | |
| `struck` | when a blow or shot meets it, before anything happens | D = the way the blow goes, E = 0 slash, 1 shot | A = 0 refuse: it rings and the hero bounces off. 1 take it as usual. 2 it's all dealt with |
| `look` | every frame, instead of the animation | | end with `show`: B, C = corner, D = tile, E = colours, plus 0x20 facing left, plus `TALL` for a second row above |
| `dies` | when its hits are gone, after the ladder | | pays wax itself, then `vanish`. Leave it empty and it drops wax, gives glow and flies |

A front shield is a `struck` that compares D with `m_dir`: blows from the front go the other way to where it faces.

### What it may keep
- `m_kind m_x m_y m_dir m_hits m_timer m_state m_flash m_knock m_knock_dir m_cut m_flag m_vy m_wait m_rest m_open`. These are its own, in place while its routines run. `m_timer` counts up every frame. `m_wait` is the frames left in a state. `m_open` is the frames it's stunned. Leave `m_cut` and `m_flag` alone.
- `pepper.knight.own(mut p, n)` puts the address of byte n of its own scratch in HL (overwrites A). **0 to 12 are yours**; 13 to 15 belong to `leap`. They start at 0. (A thing with no `art` may use them all.)
- `k_...` is its row, to read.

### States
`m_state` picks the picture and the rules. CALM 0. REAR 1: winding up; the last 14 frames tremble with a glint. RUSH 2: attacking, in red, and **a slash now is a clash**. TIRED 3. BROKEN 4: open after a clash, and the next slash is a finisher. FLUNG 5 and BURST 6 are the engine's. SPECIAL 7 is the extra pose: the acolyte's roll, the lunger under water, the dropper on its thread; `next_state` takes it back to CALM.

### The whole hopper
```
p.label("think_hopper")
p.load("m_state")
p.cp(pepper.knight.CALM)
p.when(.Z) { p =>
    p.set("rows", 40)
    p.set("wide", 64)
    p.call("wants")                                              // may I?
    p.when(.C) { p => pepper.knight.wind_up(mut p, 20, "hopper") }  // picture, colour and sound together
    p.jump("walk")
}
p.cp(pepper.knight.RUSH)
p.jump_if(.NZ, "next_state")                                     // REAR and TIRED only wait
p.load("m_wait")
p.cp_var("k_rush")
p.when(.Z) { p =>                                                // first frame of the attack
    p.a(76)
    p.call("leap")
}
p.assign("go", "m_dir")
p.call("go_step")
p.call("go_step")
p.call("arc")
p.when(.NC) { p =>                                               // down
    p.set("m_wait", 1)
    p.set("shake", 4)
}
p.jump("next_state")
```

### Free with every creature
Noticing you with a jolt, two attackers at most in half a second and never two on a frame, someone attacking after 90 quiet frames, stagger, knock-back, bodies that fly at the next creature and break weak walls, critical hits, burning, wax, glow, wave puffs, health for the area. Don't write these again.

### Rules
- **Every wind-up starts its own warning sound on its first frame.** `wind_up` does it.
- At least 18 frames of warning, 24 for a tough one.
- Don't attack from off screen: `wants` and `may_attack` see to it.
- Don't shoot from off screen either: `unseen_skips` in `knight_beasts.blood`, right before each `throw`, leaves out a shot he couldn't see coming. It's gone, not kept. Bosses don't ask.
- One creature's `think` may take 5 lines of time: 1,100 machine cycles. Roughly 40 for a `probe` and 120 for a `go_step`.
- Sprites: a screen line holds 10 and the hero with a slash takes up to 7. A creature is 2 wide, never more. Threads and bubbles go through `add_back`, one or two at most.

## 5. A boss
Its room is the one with a `B` in its area. While the hero is still at the door it waits. Once he's well inside, the engine shuts the doors, copies the boss's row, shows its health, starts its song and calls `start`.
```
pepper.knight.Boss {
    name: "husk", area: 0, hits: 60, start: "husk_start", think: "husk_think", draw: "husk_draw", hit: "husk_hit",
    drop: "Match spear", wax: 60, song: pepper.knight_music.BOSS, tiles: straw(),
    art: pepper.knight_boss_art.WORM, crowd: 2,       // the husk has neither
}
```
`art` is which of the five drawn bosses it is. It brings that boss's colours and backgrounds. `crowd` is how many small creatures it may have about at once, 3 unless you say. Each costs the boss 8 tiles. One boss for each area, and both files share one list, so names and labels must differ.

`hits` may go past 255. The Pin does 2 a slash and 4 on the third, about 11 a second when nothing stops it. `song` is the worm's, `BOSS`, unless you name another of `pepper.knight_music`: `BELL`, `DRAIN`, `MOTH`, `FINAL`. `drop` must be a weapon that exists; leave it out until it does.

| Routine | Runs | Given | Gives back |
|---|---|---|---|
| `start` | once, doors shut | `boss_ram` and `parts` all 0, `boss_state` 0, (`boss_x`, `boss_y`) = corner of its `B` cell | |
| `think` | every frame of the fight | | |
| `draw` | every frame after `think`, and through its death | | |
| `hit` | when a soft part is hit, or a clashing part is clashed | `part_hit` = the part, B = damage, C = 1 critical, 2 clash, D = direction, E = 1 for a shot | B = damage to take. 0 rings |
| `over` | once, on the last blow. Optional | | put darkness and cells back here |

None of the registers need keeping, except B as `hit`'s answer.

### What it may keep
**`boss_ram`: 128 bytes, all yours**, 0 at the start of a fight. `boss_state`, `boss_dir`, `boss_x`, `boss_y` are yours too. Read `boss_low`: 1 from half health on (the engine freezes 10 frames, shakes and plays the phase sound when it changes). `boss_hp` is two bytes, low one first, and `boss_most` the full amount.

### Parts
Eight, 8 bytes each at `parts`: what it does, x, y, width, height, and three spare for you. Fill them in every frame in `think`. A 0 first byte means no part.

| Bit | Name | |
|---|---|---|
| 1 | `PART_HURTS` | touching it hurts |
| 2 | `PART_SOFT` | it can be hurt. Without this it rings |
| 4 | `PART_CLASHES` | a slash stops it: freeze, shake, glow and your `hit` with C = 2 |
| 8 | `PART_BOUNCES` | a slash downwards bounces off it |

One swing counts once, for the lowest part number it meets. **Put the weak spot first.** Shots are used up by the first part they meet.

### Drawing with sprites
In `draw`, call `boss_back` or `boss_front` for each piece. Sprites are 8x16 and use an even tile and the next one. There's room for 24 behind the hero and 8 in front, and with `PAIR` each is 16 wide.

- **Count your own tiles from 0.** You have 106 less 8 for each of your `crowd`: 82 with three creatures, 90 with two (the Snuffer's 84 fit), 98 with one. D = your tile, `call own_tile`, D = the number to draw with. There's a gap in the middle of them, so don't add it up yourself, and call it for every sprite.
- The console has 40 sprites, 10 a line. The hero, his slash and his flame take up to 13 of them, and 7 on one line. So: **24 at most for the boss, and 4 on a line.** Anything bigger should be background, or parts that don't line up.
- 0x20 flips left to right, 0x40 top to bottom.

### More pictures than tiles
`tiles` in the row is what's there from the start. Leave it out and send pictures as you need them:

| Routine | Before | After |
|---|---|---|
| `boss_send` | A = bank, HL = its first byte, B = tiles, 16 at most, E = your own tile number | `.C` they're there next frame. `.NC` no room this frame: keep drawing the old picture and ask again |
| `fetch` | A = bank, HL = from, DE = to, C = bytes | copied. The only way to read a table in another bank |

Creatures and bosses share 24 tiles a frame. A part of 8 tiles or fewer nearly always goes at once.

- **Two pictures of one part must not mix.** Send to tiles that aren't showing, then draw from those. With one set of tiles, change what you draw on the frame that `boss_send` says `.C`, as the Snuffer does.
- Bodies made of several parts: send them all to the spare tiles first, over several frames, then swap together.

### Its colours
The engine puts the art's main colours in `GRAND` and its second in `COLD` when the room loads, dims them with the room, turns them white for you while it's struck, and gives the area's own back when it's over. For the rest:

| Routine | Before | After |
|---|---|---|
| `wear` | A = row of the art's `colours`, or 255 for black; C = `8 \| pepper.knight.GRAND` and so on, or 0 to 7 for a background palette | that palette wears it from the next frame |
| `unwear` | C, the same | the area's colours again |

The Snuffer's echo: A = 3, C = `8 | 1`. `DANGER` is only for what's about to hurt. The hero's steel wears `COLD` too, so in a boss fight it takes the second colour.

### Backgrounds
The drain's mouth and the Snuffer's cloak are too big for sprites. They're background, changed whole.

| Routine | Before | After |
|---|---|---|
| `bg_place` | A = `background_id(boss, "calm")`, for its size; B, C = its top left corner in **tiles** of the room | `.C` it has its place, and the room under it is kept. `.NC` another is still up: ask again next frame |
| `bg_show` | A = `background_id(..)`, or `BG_NONE` to take it away, or `BG_KEEP` for no change | it changes in one go, up to 6 frames later |
| `bg_stamp` | B, C = corner in tiles, E = palette 0 to 7 | one more copy of what's up. It stays until the room is drawn again |
| `bg_wipe` | | the whole room is black and empty until it's loaded again. You still bump into it |

- Call `bg_place` once, then `bg_show` as often as you like. The pose tables' bytes 14 and 15 go straight in. If you ask for another before the last has arrived, the newest one comes next.
- To move it: `bg_show` with `BG_NONE`, `bg_place` at the new corner until `.C`, `bg_show`.
- Where the picture is empty the room shows through, a whole tile at a time. In a tile with some picture in it, the empty dots take the wall's plain colour.
- They wear background palettes 4 and 6, first and second. Your arena never uses those two. When the boss dies the engine takes the picture away.
- **The last picture of the game:** `bg_wipe`, then `wear` 255 in background palettes 4, 1, 2 and 3, so nothing shows yet. `bg_place` and `bg_show` the `answer`, wait 8 frames, and `bg_stamp` it in the other three quarters with palettes 1, 2 and 3. Then `wear` rows 6 to 9 there, one light at a time. It's 10 by 8 tiles, so two by two fill the view. Count the corners from the top left of the view: that's `cam_x` and `cam_y` divided by 8.
- A change costs 4 to 8 lines of the frame while it arrives.
- Only the drain and the Snuffer have any. In another boss's room these four do harm: don't call them.

### Reading the art
`boss_N` and everything it points to is laid out at the top of `knight_boss_art.blood`, and N is the boss's number. It's in another bank, so copy what you need to `boss_ram` with `fetch`: `p.bank_of("boss_pictures_4")` gives A, `p.hl("boss_pictures_4")` HL. The shade in `knight_bosses_late.blood` does it for one part: its row, its tiles, its sprites.

**The rig player lands as `knight_rig.blood`**, one for all five bosses. The builder of the first three has it working. It plays the art's poses and moves, joins the parts, fills in `parts`, sends the pictures and changes the background. **Don't write your own.** Its file says what to call. Until it's there, write your brain against this shape, which may still change:

| | |
|---|---|
| `rig_play`, A = `pepper.knight_boss_art.move_id(boss, "slam")` | starts a move |
| `rig_step`, called once a frame in `think` | one frame of it. `.C` = the move has ended |
| `rig_draw`, your row's `draw` | every part that shows |
| `rig_cue` | this frame's cue, or 0: `cue_id(boss, "clang")`. Start the sound, the shot or the wave on it |
| `boss_x`, `boss_y`, `boss_dir` | where it stands (y is the floor), and which way it faces |
| `part_hit` | the rig's part number: `part_id(boss, "head")` |

### What the engine does
Three lines of health along the top edge, white flash when hit, the half-way moment, and the end: a 24-frame freeze, a white flash, 60 frames at a third of the speed, puffs for 150 frames, its throws and creatures gone, then doors, wax and weapon. It never comes back in that run.

**Songs elsewhere:** `song_here` picks the region's, `new_song` runs at every doorway, and `area_song` starts it over. The Crossing's grows with each lit lamp. `cue` plays a short tune (a rest room, the shrine's gift) and the region's song comes back when it ends or at the next doorway. `song_tick` sets `mu_heat` every 16 frames: 0 calm, 1 while anything lives, 2 from a chain of four, 3 at WICKED. The tunes for the Great Lamp, the gift and a run's death replace the old long effects there, so the two never sound together. The effects play over the songs as before. Drums and plucks take the pulse and noise voices only while no effect has them (`mu_borrow`).

**What waits for the picture:** `run_tick`, `power_tick` and `song_tick` run after `draw_sprites`. The weapons thin overfull lines only when drawing is done by line 76, and their busiest frame only just makes it, so put nothing before it that can wait.

**Music:** a room with a boss never plays the area's song. It's quiet from the moment he comes in, the row's `song` starts as the doors shut, after the win comes the Great Lamp's short tune, and then it's quiet until he leaves the room. That holds after dying, loading and coming back too. `area_song` sees to it, so call that and never `music_start` with an area's number.

### The whole husk's `think`, cut short
```
part(mut p, 0, PART_SOFT | PART_HURTS | PART_BOUNCES, 0, 0xE0, 16, 14)      // the head, first
part(mut p, 1, PART_HURTS, 2, 0xEE, 12, 34)                                  // the body only rings
.. part 2, PART_HURTS | PART_CLASHES, only while boss_state is SLAMS
p.dec("boss_ram")                       // frames left in this state
p.ret_if(.NZ)
.. STANDS: boss_state = REARS, boss_ram = 32 (24 once boss_low), say_world with "arm_slam"
.. REARS:  boss_state = SLAMS, boss_ram = 10, shake, B, C = its corner, jump wave_both
.. SLAMS:  RESTS for 50 frames. RESTS: STANDS for 30
```
`part`, `block` and `become` are small functions in that file. Copy them.

### Rules
- Every attack: its own pose and its own sound, both on the same frame, **24 frames before it hurts**. The sounds are there already: `worm_burst worm_sweep thorn_rain bell_swing bell_slam call_flies arm_sweep arm_slam inhale moth_dive dust wings_push cap_slam clap mimic snuff blackout`.
- Time: `think` and `draw` together may take 15 lines, 3,400 machine cycles. The husk takes 2. With six shots, eight throws and three creatures on top the bell's fight reaches 151 of 154 lines, so there is nothing to spare. Backgrounds and streaming come out of your 15.
- Test with `./py yard.py boss AREA`, then in the real arena. For backgrounds copy the proof `a_boss_background_changes_all_at_once`: it compares every dot on every frame.

## 6. The feedback ladder
One routine, one table, for every creature, boss and weapon. You rarely call it: hits and kills do. Same frame for all of it.

| Event | A | Freeze | Flash | Sparks | Shake | |
|---|---|---|---|---|---|---|
| `HIT` | 0 | 2 | 4 | 1 | | set `soft` to 1 first for burns and shots: no freeze |
| `CRITICAL` | 1 | 4 | 6 | 1 | | big star |
| `KILL` | 2 | 4 | 5 | 2 | | |
| `TOUGH_KILL` | 3 | 7 | 6 | 3 | 8 | |
| `FINISH` | 4 | 9 | 6 | 3 | 16, 3 px | after a clash |
| `LAST_KILL` | 5 | 10 | 6 | 3 | 8 | then 20 frames at half speed |
| `CLINK` | 6 | 2 | | 1 | | refused |

Several on one frame share the longest freeze. A swing freezes once, whatever it hits. **The Twin needles have a rule of their own, `blow_stop`:** a stab that kills nobody freezes one frame, critical or not, and at most once in 8 shown frames (`QUICK_WAIT`). The last stab of their string (`heavy`) keeps its row's freeze. A weapon that sets `stop` itself in `arm_feels` and leaves `l_stop` at 0, as the Match does, goes past it. A thrown body freezes nothing where it lands. What it kills there still does. The same event twice on one frame makes its sound and its sparks once, but everything hit flashes and has its picture. Sparks and stars go on through a freeze, and buttons pressed in it are kept. Points and the number that pops up come in Step B; the last byte of each row is kept for them.

**A frame with many blows** hurts the first creature at once, with its sound, sparks and freeze on that frame. After that they wait when the frame is getting long: a swing's next victim or a thrown body once 40 lines are gone (`STRIKE_BY`), a shot's next hit from line 34 on, 8 later for each slot (`SHOT_BY`). `owe_for` puts them on a list, and `settle` takes them in the next frame or two, in the freeze: the blows first, in the order they'd have had, then the deaths. The freeze is no longer for it, and nothing moves before the list is empty, so damage, hits, score and combo are what they'd be with time for everyone. Two things differ: a hit without a freeze (a burn or shot) holds the world for a frame when others had to wait, and whoever a waiting body strikes reacts a turn later, just as when the body has the higher slot. A shot that waits stays inside whom it met. Code that accepts a shot's hit must call `shot_waits` first (`arm_touch` and `power_touch` do) and refuse the hit on `.C`.

A kill is seen and heard on its own frame too, but its bookkeeping (wax, combo, glow, its weapon) is done in the freeze by `pay_kill`. So `tell_kill` comes a frame after the body flies. A creature with its own `dies` still does everything at once. Something that runs out of hits without a blow, like the one a body is thrown at, dies in a freeze of its own a frame later. Burns hurt every 32 frames, each slot four frames after the one before.

## 7. A weapon
The first 16 are in `knight_arms.blood`, with their art in the hand, their shots and their rules. `work/engine/tools/arms.py` proves every one. A weapon is:
- A `Blade` row in `blades()`, or an `Ember` in `embers()`: damage, last-swing damage, steps in the chain, frames between swings, active frames, a near and a far box for a hero facing right, knock, stun, animation names. All data, no code. Write damage in plain hits.
- One routine, `crit`, that leaves **NZ when the next hit is critical**. For a blade it's asked when a swing starts. For an ember it's asked about the creature in `m_`. It may overwrite everything.

Example, Twin needles, critical from the eighth hit in a row:
```
p.label("crit_streak")
p.load("streak")
p.cp(8)
p.when_else(.C, { p => p.op([0xAF]) }, { p => p.op([0x3E, 1, 0xB7]) })
p.ret()
```
- **Shots:** six of 8 bytes at `shots`. Byte 5 is the engine's. Bytes 6 and 7 say whom it has hit, with bit 12 for a boss, 14 for on its way down and 15 for a blast. Clear them in any shot you add. `arm_touch` reads them, so a shot that goes through things has to go through it.
- **A place wraps at 256.** Before you add a shot, `call "past_edge"` with `shot_x` and `shot_y` set: `.C` means it would start past the edge of a whole room and come out on the far side. Don't add it.
- **The Cap can't heal.** `call "make_whole"` fills his flames unless he holds it. Anything else that heals has to ask first.
- **Sprite tiles:** in bank 0, 200-211 are the hands and 218-239 the stroke. In bank 1, 0-17 are power's, 18-81 the icons on the floor, 82-117 the shots.

**The Dawn Bow** (weapon 16, `knight_bow.blood`) is a ninth gun that keeps to its own rules. `work/engine/tools/bow.py` proves them.
- **Earning:** its cups in the Crossing are bits 1 to 4 of `lit`, the area bosses' lamps, so old saves have theirs. Bit 7 says he has seen it wake. It's in no pool, shop or drop, and `run_found` never gets its bit.
- **Shots:** `bow_shoot` fires in place of the engine and takes no glow. Arrows are shots 0 to 4 and the burst is shot 5. Each frame checks the whole step an arrow makes, so nothing thin is jumped over.
- **The sun arrow** is no shot. `bow_ray` hits what's in its row, and its picture is painted on the wall with map tiles 74 to 81 of bank 1. It borrows background colours 6 while it lasts, then sets `palette_dirty` to get them back.
- **Feel:** `bow_calm` keeps every freeze and shake out of its hits. Only a sun arrow stops and shakes, once, as it leaves.
- **Bosses:** `bow_tames` halves it until the boss is at half, so the first patterns still play.
- **Ten sprites a line:** he takes three, the bow one, an arrow five and a ring one. Successive arrows fly in two rows that share no line. Creatures come before all of it. `bow_words` shows a word whole, a row or two higher if it must, or not at all.
- **Sprite tiles:** its sheet takes 82-117 of bank 1 while he holds it. In the Crossing's first room, 32-53 of bank 0 are the bow on the wall and its cups.

**The Wax Fists** (weapon 17, `knight_fists.blood`) are a ninth blade with moves, art and rules of their own. `work/weapons/fists.py` proves them.
- **Art:** `work/art/draw/wax_fists.py --write` draws every pose, the crescents, the icon and the slab into the end of the file.
- **The ring** of the big punch is no sprite. It borrows background colours 6 and tiles 82 on of bank 1, and puts back what it covered.
- **Feel:** one freeze a punch. Only the big one shakes, and creatures are never cut for more than two frames.
- **The rocket punch** goes as far as the dash it came out of and no further.
- **Video blank:** its tiles, the bow's sheet and the bow's painting share one test in `knight.blood`. Three tests in a row run past the blank.
- **Catching:** they don't punch while they hold somebody. `HOLDS` in the drawing file has a place for both fists in every pose of the catch and the throw. On the move one holds and the other stays down, because the flame needs the lines behind him.

### Adding one after the sixteenth
`knight_rack.blood` is the only list of weapons by number. Loops, sets, the save, the prizes, the names that pop up and the Weapons page all read it. `call "is_blade"` (A = weapon, carry = blade) tells the hands apart. Never compare with 8 or 16.
1. **`knight_rack.blood`:** raise `WEAPONS`, set its bit in `BLADES` if it's a blade and in `APART` if nothing may give it, and add an `Extra` with its name in two words and the labels of its two pictures. Its test names what doesn't agree.
2. **`knight_arms.blood`:** a row in `blades()` or `embers()`. The order doesn't matter.
3. **A file of its own** for moves, art and rules, in a bank of its own like `knight_bow.data`. `knight_weapons` and `knight_arms` have pictures for the first sixteen only, so branch away before their tables: `arm_look`, `arm_start`, `arm_active` and `arm_pose`, `weapon_held`, `weapon_arcs`, `arm_tints`. `arm_watch`, `arm_contact` and `arm_condition` treat every blade from 3 up as one with a mark on its creature.
4. **Pictures:** 32x32 on a slab (`big`) and off it (`shelf`), 256 bytes each. The icon is 64 bytes at `pepper.knight_rack.icon(id)`, written into `arc_data` as `knight_bow.data` does. On the Weapons page those tiles are the icon. In play they are the blade's marks or the Match's flames, so on the floor an extra borrows the tiles of the weapon in the hand it's for, which can't lie there too: `loan_tile`. That one's icon comes back as soon as it's needed. `pw_icon`, on the banner of supplies, has pictures for the first 16 and one for 17.
5. **Sounds:** a swing or shot and a hit in `knight_sfx`, at the end of its `weapons`. The engine expects them in the order of the numbers, after `sun`.
6. **The Weapons page** has room for two, and both are taken. In `work/pages/pages.py`, one more press to the right leads past each.
7. **Its signature combo:** a row at the end of `BOOK` in `knight_power.blood`, and a leaf of the Combos page once a leaf is full.

What has run out: the run's memory (all 512 bytes), icon tiles on the Weapons page, places on it and bits for combos. An eighteenth needs room in each first. The save has room up to 22: the last bit of `run_found` is a combo's. The percent on the title counts the first sixteen, and first-time tips exist only for them.

**Saves:** a set of weapons is three bytes. The third came with version 4, and is written after everything else, so a version 3 save loads as one cut short there. Whatever is saved next goes after it, the same way.

**Modifiers.** Flares, tempers and oils all change the same few numbers. They'll live in one block of 16 bytes at 0xCA00, worked out again only when something changes. Never test for an oil or a flare in combat code.

## 8. A toy
Something in a room to hit or use. It's a creature row without `ALIVE`, so it doesn't count in a fight. Example: the **bell**, in `emit_behaviours` in `knight.blood`. Slash or shoot it, and everything within three cells is stunned for a second.
```
Creature { letter: 'b', name: "bell", think: "think_bell", struck: "struck_bell",
    body: Body { x: 0xFA, w: 28, y: 0, h: 36 }, traits: SOFT | HEAVY },
```
- `struck_bell` answers 2, "all dealt with". On the way: `pogo` when `cut_aim` is 2 and E is 0, its own byte 0 = 40 so it can't ring twice, the loop over the actors, `add_fx`, `burst`, `shake`, `say_bell`.
- `think_bell` counts byte 0 down.
- To stun an actor: state (byte 6) = 0 if it's below 4, open (byte 15) = frames, and its `own` byte 13 = 0 so it drops out of a leap. Actors are 12 of 16 bytes at `actors`; byte 0 is the kind. Kinds from 1 up to, but not including, `kind_of("smoke")` are creatures that fight.
- Its picture is painted into the background by `knight_rooms.blood`, so it costs no sprites. Something that moves needs a `look`.
- Knocked, falling or leaping creatures stop at the lip of a way down. Only the hero leaves by it.
- `remembered: true` gives it a bit of the room's `run_state`, in `m_flag`, at most four of them a room. `call "flag_at"` with A = `m_flag` gives HL = the byte, A = the bit. It lasts until the run ends. The **lever**, right after the bell, is the example of one that works once.
- Still pictures come from `knight_toys.blood`: name one in `toys()` in `knight_rooms.blood` and it's a piece every area can stamp. There's room for the ones that don't move, not for their animations: those need streaming, which isn't written yet.

Cells: 0 air, 1 ledge, 2 spikes, 3 hot wax, 4 black water, 5 web that holds, 0x80 rock, 0x81 breakable, 0x82 slick, 0x83 lamp gate, 0x84 web that needs Flare, 0x85 shut door, 0x86 lever gate. From 0x80 up they're solid. `call "clear_cell"` with C = the cell's number empties it and redraws the wall. At most 15 a frame. `call "tear"` does it for a whole patch of web.

- **Black water** slows the hero's run from 21 to 9 sixteenths of a pixel a frame. Shots and throws burst in it, and a shot can't be fired in it. Rolling, jumping and creatures aren't slowed.
- **A web that holds** keeps the hero still for 25 frames, then tears. A slash frees them sooner, and a roll, a dash or a blow goes straight through. A calm creature turns round at one. **A creature that rushes or is knocked into one is caught and open for 60 frames.** `go_step` does all of that, and clears `m_state`, so read the state again after a `.NC`.
- **Flare**, bit 8 of `abilities`, burns both kinds of web on touch.

## 9. Rooms and the run
- Room letters are in the headers of `knight_rooms.blood` and `knight_pool.blood`. The old candle `N` stands and talks only in the Crossing. In the shops he's still unseen.
- **What the old candle says** is in `ELDER_LINES`: by the area the last candle went out in, by the boss that beat it, or for one that came home. Two rows of at most 14 letters go up on the wall while someone is within `HEARS` pixels, and come off again after. They take the spare background tiles, 93 to 122, and his drawing takes sprite tiles 0 to 11, so nothing else in that room may have tiles of its own.
- **A wax cache is on the wall**, so no crowd takes sprites from it. `hang_cache` keeps the tiles it covers in its `own` bytes and `die_cache` puts them back. Its sprites only flash when it's hit. It has the tiles of the letters V, X, Y and Z, and the plus sign has Q's, so no sign in First Light may use those five. A doorway's light leaves its cell out.
- A creature's letter works in every room once `creatures()` has a row with it. Until then the rooms and waves leave it out.
- **The smoke in a `CHASE` room** (`emit_smoke`) is background, so it costs no sprites. It stands at the door he came by for `SMOKE_BEAT` frames, harmless, then creeps after him at `SMOKE_PACE`. Touching it costs a flame and shoves him on, and that or a kill sends it back `SMOKE_RECOIL` pixels. Creatures it covers stand still inside. It draws off for good once nobody is left, he has gone through, or it's `SMOKE_SHORT` from the far wall, and never blocks a door. Going back the way he came brings it back. A chase room is 16 cells wide and at most 13 high, goes from side to side, and has nothing in it that changes the map or is `remembered`: the smoke keeps its bit, `SMOKED`, in the same byte.
- **A fork's ways out show what they pay**: `hang_signs` draws `run_signs` into the map while the room loads. The build finds the place for each board (`Room.sign_cells`): over the doorway, or on the nearest four cells of air. The five pictures are in `SIGN_PICTURES` and take tiles 236 to 255 of every area, so a sixth needs room there.
- Room numbers: 0-96 are `pool()` in its own order, and the last five of those, 92-96, are the opening. Then the test yard: 97 the husk's, 98 stands and holes, 99-103 a boss yard for areas 1 to 5, 104 the proving ground where `arena()` stands. `poolview.py OUT.png 'the sump' 'the sump~'` draws rooms as the console holds them, `~` turned round.
- **Dying:** in the opening the room starts again at the door, with everything kept. Anywhere else `run_die` ends the run at once, and the next candle wakes where `run_arrive` says.
- Rooms turn round when `run_flip` is 1: cells, picture, creatures, waves and the boss. A boss must work from both sides, so use `boss_x` and `room_right`, not fixed numbers.
- Doors: a doorway is open when `run_exits` for its side leads somewhere and `run_locks` for it is 0. Sides are 0 left, 1 right, 2 up, 3 down. Call `call_far "set_doors"` after changing either. A fight shuts all of them. An area's first door has shut behind him, so its cells are rock again and he still comes in through it.
- **Health and damage count in quarters** of a flame, or of a plain hit. Rows are written in plain hits, and the engine turns them into quarters as a creature or a boss appears (`run_hits`, more in later areas) and as a weapon is taken in hand (`run_power`, more for its level). `m_hits`, `boss_hp`, `w_damage` and `e_damage` hold quarters. So does any number you compare with those in code: a plain hit is 8, a thrown body 16, a burn 4. `run_pain` is what a touch costs him. Creature health caps at 255 quarters. On Normal even the Hall's tough acolyte fits at 240. For `ALIVE | HEAVY`, `wound` subtracts `run_night * floor(damage / 8)` from the blow after criticals. A burn still takes 4. Direct writes to `m_hits` skip that reduction. To guarantee an execute, set `m_hits` to 1 before a damaging hit, as the Cap does.

### The run
`knight_run` is wired in. RUN.md has every entry point, its registers and its variables. How to call one:
- **Every `run_` routine leaves bank 1 in place.** Code in bank 1 may `p.call("run_x")`. Anywhere else use `pepper.knight.ask_run(mut p, "x")`, which puts your bank back: HL is lost on the way in, and A, B, C, D, E and the flags pass both ways. `banks.py` finds mistakes. `run_tick` is safe from anywhere.
- Reading its variables needs no call.

| The engine calls | When |
|---|---|
| `load`, `new_game`, `save` | power on; a new game; after every door, rest, gift and lamp |
| `go` | at every doorway, in the dark |
| `tick` | every frame, but not while he rests |
| `health` `power` | a creature appears; a weapon is taken in hand |
| `hurt`, `earn` | he's hit; a drop of wax arrives |
| `drop` | a tough one dies outside an ambush |
| `clear` `boss` `light` | nobody is left; a boss is gone; a Great Lamp catches |
| `claim` `take` | he takes what's on a stand; a weapon that lies about |
| `smoke` `die` `win` | the smoke is beaten; he dies outside the opening; the Hall's lamp catches |

`kill score drop_flare take_flare` are the power file's to call and `buy quote upgrade forge temper map dress set_night percent open_prize` the pages'. See STEPB.md.

### Rewards
`lay_out` fills a room's stands from `run_reward` and `run_offer`: after loading a room with nothing to win, when a fight is won, and after every claim or page. What hasn't changed stays as it was, and what has gone leaves a puff. **Call it whenever you change an offer.** Weapons lie there themselves. Everything else is a `gift`, which wears an icon from `ui_slots`. Up takes a weapon, ability, shard or wax there and then, and opens a page for the rest. A fight or ambush room without a `*` pays on two spots that `Room.spots` picks, and `spots.py` proves he can get to them.

## Hooks for other files
`HOOKS` in `knight.blood` sends 14 moments (a blow, a kill, a move, a page, a swing...) to a routine in your own bank. What each gives is in STEPB.md. `BLOW_`, `MOVE_` and `PAGE_` numbers sit just above it. `why`, a byte a slot, says what stunned a creature: `BLOW_BELL` or `BLOW_WALL`. It lasts until the creature recovers or its slot is used again, so a kill in the meantime counts as a bell or wall kill.

## 10. Memory
| Where | What |
|---|---|
| C0B0-C0DB | the Wax Fists. C0A0-C0FF is otherwise free |
| C100-C3A3 | variables. Room up to C3BE |
| C3BF | `fi_tiles`, the Wax Fists' share of the bow's test |
| C3C0-C3FD | the Dawn Bow |
| C400 | actors, 12 of 16 bytes. C4C0 parts, 8 of 8 |
| C500-C7FF | redraw queue, the pause page's top rows, boss health, sparks, wax, shots, picture queue, cells |
| **C800-C9FF** | `knight_run`. C800-C8AA is what the battery keeps, with `masks` and `glow` |
| **CA00-CA0F** | kept for the modifiers |
| CA10-CAFF, CF80-CFFF | free. Ask before you use it |
| CF00-CF7F | weapons. CF30 on is where the sprite list is put in order |
| **CD00-CEFF** | the boss rig, boss fights only |
| CB00-CBFF | colours a boss wears, full and dimmed |
| CC00-CCFF | the room under a boss's background. In a chase room, the three columns the smoke is changing. In the Crossing, the old candle's words and the wall behind them |
| D000-D7FF | the room's tiles and colours |
| DA80 | throws, 8 of 16 bytes |
| DB00 | `m_`. DB20 `k_`. DB40 the boss's row |
| DC00, DD00 | the engine's and your bytes for each actor |
| **DE00-DE7F** | `boss_ram` |
| DE80-DEFF | extra sprites. DF00 up: free |

## 11. Time
A frame is 154 lines, 228 machine cycles each. The picture has to be ready before it ends. The packed ambush (hero, six creatures, four shots, eight wax) takes 132 in `proofs.py speed`, and up to 138 with another weapon in hand (`arms.py speed`). The proof fails at 150.

`work/final/speed.py` looks for the longest frame, in about 45 seconds. It allows no late one. Every fullest room, both ways round, is fought from twelve moments, with other seeds, weapons, flares and oils, once plain and once with the most a frame can hold, no more than play can make:
- **Six creatures and weapons together.** Only creatures with a `drops` leave a weapon, when they die, never in an ambush. So each weapon on the floor takes a creature's place. The smoke's two lie in lamp rooms, where nobody else is.
- **As many shots as the gun can have in the air**, all inside them at once: 3, 4 for ember 12, 1 for 13. With the fast flare twice that, up to the 6 slots, and 5 for ember 10.
- **Everybody burning.** Nothing sets `m_timer` back, so creatures that came in together burn on frames of their own, unless the smoke of a chase held one up.
- A cut on that frame too, and from none to all of them on their last hit.

The longest is 132 lines. What keeps it there:
- the freeze takes what a big swing, shots through several creatures or thrown bodies would add (section 6).
- a creature whose blow waits gets its picture once, in the freeze.
- a weapon lying more than 14 px from him is only looked at every other frame, and not at all once 80 lines are gone (`IDLE_BY`).

**Ten sprites a line:** `draw_actors` draws two creatures first and the next two on the frame after, so none of six is gone for more than 2 frames, whatever he swings. Weapons on the floor, lamps and the rest come after them. A creature that's off the screen doesn't use up a turn. The `NEW …` name comes before everything else, through the `power_banner` hook, because it shows only once. A long one stands on two rows. The other pops still come last. When one changes after the picture is drawn, `pw_tick` hides the old one's sprites for that frame, or its last letters would show beside the new ones.
