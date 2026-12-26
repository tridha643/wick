# Art: handoff

You are the art worker for Wick, a Game Boy Color game written in Blood. You draw everything and hand it over as `knight_*.blood` files. You never touch any other project file. The lead coordinates art direction.

Every picture is drawn by a Python script in `draw/`. An exporter writes the Blood file, which holds the art as text plus the tables the engine reads.

## State

| File | What | State |
|---|---|---|
| `knight_scenery.blood` | six areas, dark and lit | finished, in the project |
| `knight_hero.blood` | hero: 153 frames, 59 animations, flames, and the kicks (dust, ring, wings, the dash's ghosts, what comes off a wall) | finished, in the project, with the air, landings, dash and wall moves redrawn |
| `knight_creatures.blood` | 13 creatures and tough versions | finished, in the project |
| `knight_weapons.blood` | 16 weapons, slashes redrawn to FEEL.md | finished, in the project |
| `knight_boss_art.blood` | five bosses and their rigs | finished, in the project; worm gaps and folded moth redrawn |
| `knight_toys.blood` | one toy an area, then the Crossing's own pieces and people | finished, in the project |
| `knight_ui.blood` | menus, icons, names, boss line, map strip, 20 block emblems, five full-screen pictures | finished, in the project |
| `knight_fx.blood` | effects, finisher, signature endings, floor cracks | finished, in the project; the engine doesn't use it yet |
| `knight_outfits.blood` | the five other outfits: all 153 frames again in each | finished, in the project |

All nine in the project are byte for byte the ones here.

The jump, dash and wall moves were filmed and proved on the real ROM. Other previews come from `draw/gb.py`, a small model of the picture chip that reads the compiled bytes and allows ten sprites a line.

## Set up and prove it

Needs Python 3.13 (3.11 or later should do, untested), numpy and Pillow, and the Blood compiler. The original toolchain used numpy 2.5.5, Pillow 13.0.0 and blood 0.0.23.

```
python3 -m venv ~/wick-venv && ~/wick-venv/bin/pip install numpy pillow
export PY=~/wick-venv/bin/python BLOOD=~/.blood/bin/blood
draw/check_all.sh            # check, test, compile to build/, compare every picture with its drawing
draw/check_all.sh rebuild    # first writes every knight_*.blood again from the drawings
```

If a rebuild differs from the committed Blood files, a different numpy or Pillow may have moved a pixel: trust the committed files and look at the diff.

Pictures compared: hero 2066, weapons 343, creatures 333, bosses 221 and 17 backgrounds, toys 101, UI 808, effects 206. Scenery has no verifier of its own; `mock.py` draws its contact sheet from compiled bytes.

**After a change:** run the exporter, then the verifier, look at the picture, copy the one Blood file into the project, and run `blood check` and `blood test` there. `hero_make.sh` and `ui_make.sh` do the first half for hero plus weapons and for the UI.

**This folder is its own Blood package.** Its `package.blood` is named `pepper`, like the game, so that `dump.blood` can use the art. Keep it out of the game's own package, or every name is defined twice.

## The jump

The picker in `knight.blood` (`pick_animation`) chooses every pose in the air by how fast he moves, so a hop and a whole jump pass through the same poses in the time they have. In a jump no pose comes back.

| When | Animations |
|---|---|
| going up | `take_off`, `drive`, `rise`, `tuck` |
| the turn, then down | `top`, `over`, `open`, `fall`, `stream` from the second frame at full speed (the legs swing in, the coat lifts and beats), and `plunge` after 14 |
| second jump | `flip` (four quarter turns of 4 frames), then `unfurl` until he falls |
| third, with the wings | `wings`, then `unfurl` |
| landing | `skim` at a run, `land` standing, `slam` after 28 frames at full speed, `steady` if he stops out of a `skim` |
| a small landing | `dip` standing, `skip` at a run: 8 frames, no dust. From 6 to 25 of falling speed, or caught at a ledge's lip on the way up (`touch_down`, `gentle`) |

- **His flame lags.** `LAG` in `fighter.py` draws it along a line (`tongue`): dragged back and down going up, catching up at the top, streaming on the way down, round with his head in the somersault. `splash` squashes it on landing and lets it spring back.
- **Kicks** (`kicks.py`) stay in the world where he left them, or ride with him (the wings). They use the slash's tiles, so a slash ends them at once. `hero_kick_of` says which animation sets off which.
- **Prove it:** `WORK="$(git rev-parse --show-toplevel)" $PY jump/proof_jump.py [ROM from before, without .gbc]`. With an older ROM it also plays random buttons on both and compares the physics after every frame.
- **Look at it:** `film.py` on each ROM, then `gif.py` for `art/jump.gif`; `sheet.py` for `art/jump_frames.png`.

## The dash

12 frames, 42 px, fastest at the start. The speed and the 12 frames are the engine's; the drawings follow them, a new one every 2 frames.

| When | Ground | In the air |
|---|---|---|
| launch | `bolt_1`, stretched behind the hips (`smear`), and `bolt_2` | `dash_1`, `dash_2` |
| travel | `bolt_3` to `bolt_6`: four steps, each more upright | `dash_3` to `dash_6` |
| end | side let go: `skid_1` to `skid_3`, 3 frames each. Side held: straight into the run | whatever his fall asks for |

- **Flame.** The `streak` mood has six drawings in step with him: longest first, then lifting. Loose pieces of it hang behind.
- **What he leaves.** The kick `bolt` is three ghosts of him and the dust of the push; `gust` is the ghosts alone. A ghost lives for 4 pictures of 2 frames. `kick_step` in `knight.blood` stops them when he hasn't gone far enough to leave one (`GHOSTS`). These two must stay the last kicks, in this order.
- **Skid.** Any button or side cuts it on the frame it's read, and it has no say in how he moves.
- **Cost.** Every drawing goes through the same sending as the rest, and sends less than a heavy slash.
- **Look at it:** `film.py OUT.npz dash dash_run dash_air` on each ROM, then `dash_gif.py` for `art/dash.gif` and `art/dash_slow.gif`, and `frame_sheet.py dash` for `art/dash_frames.png`.

## The wall

The engine decides when he holds a wall; these are only pictures. The wall's face is 5 px in front of his middle, and for the kick just behind him. A ledge starts 3 px in front.

| Animation | Drawings | What it leaves |
|---|---|---|
| `grip`, once | 3 of 3 frames: a hand slaps the wall, he squashes against it, he settles leaning out | `slap`: dust at the hand |
| `cling`, loops | 6 of 3 frames: hand flat, two feet on the wall, looking out into the room, coat lifted by the air | `scrape`: dust goes up from the hand, sparks fly from the foot |
| `kick_off`, once | coiled for 2 frames, thrown out long, a knee comes through, into the jump. The jump itself isn't delayed | `shove`: a burst that stays on the wall |
| `pull_up`, once | hands on the edge for 2 frames, a knee over, crouched, up | nothing |

- **`scrape` goes round** (`AGAIN` in `kicks.py`, bit 2 of a kick's last byte) and stops when any other animation starts.
- **Flames:** `grip` whips towards the wall and back, `slide` blows straight up, then `push` and `pull`. `hero_flames` holds at most 85 steps. The doubled flames are out of the ROM, because nothing showed them; every pose still leaves room for one.
- **Prove it:** `WORK="$(git rev-parse --show-toplevel)" $PY wall/proof_wall.py`.
- **Look at it:** `wall/film.py`, then `wall/gif.py` for `art/wall.gif` and `art/wall_slow.gif`, and `jump/frame_sheet.py wall` for `art/wall_frames.png`.

## The outfits

Order: black suit, plain wax, beeswax, bell ringer, moth cloak, burnt out (`outfit`, 0 to 5). Every pose is drawn again in each.

- **In the ROM.** An outfit has the black suit's frames, sprites and tile addresses, `FRAME_BANKS` (2) banks further on. `to_step` in `knight.blood` adds that to the bank; `hero_frames` and the sprite lists are shared. So his box, hand, flame, timing and sprites a line can't differ.
- **Drawn by** `draw/wardrobe.py`, one function an outfit. The scarf, hood and ruff hang from the links of his coat tails. Plain wax is the rig's body without the coat.
- **Room.** Nothing may be drawn outside a pose's sprites. `draw/fit.py` slides the sprites (never more of them, never more on a line) and bends the scarf and hood to fit, and writes `hero_fit.json`. Run it after changing a pose or an outfit (about three minutes), then `export_hero.py`, then `export_arms.py`, whose slashes are packed around him.
- **Colours.** `palettes(outfit)`. HEAD is the same in all six, because points and smoke wear it. Burnt out's fire is blue, and so are his slashes.
- **Changing it in play:** set `outfit` and `palette_dirty`. His picture follows with his next step, within 30 frames.
- **Prove it:** `WORK="$(git rev-parse --show-toplevel)" $PY outfits/proof_outfits.py`: every pose in the ROM against its drawing, and the same buttons in all six, comparing every sprite and the game's memory.
- **Look at it:** `outfits/film.py` for `art/outfits.gif`, `draw/outfits.py` for `art/outfits.png`, `draw/dress_view.py OUT.png all run` for any poses.

## Which script makes what

Run scripts from inside `draw/`.

| Blood file | Drawings | Exporter, with its text halves | Verifier |
|---|---|---|---|
| scenery | `crossing rootwell belfry cistern mothwood snuffer .py`, `common.py`, `kit.py` | `export.py`, `head/tail` | none |
| hero, outfits | `fighter.py` on `rig.py`, `kicks.py`, `flames.py`, `hero_round.py`, `wardrobe.py` | `export_hero.py`, `hero_head/tail` | `verify_hero.py`, `outfits/proof_outfits.py` |
| weapons | `arms.py`, `cuts.py`, `weapons.py`, packed by `arm_pack.py` | `export_arms.py`, `arm_head/tail` | `verify_arms.py` |
| creatures | `bugs.py`, `bug_moves.py` | `export_bugs.py`, `bug_head/tail` | `verify_bugs.py` |
| boss_art | `boss_worm bell drain moth snuffer .py` on `big.py` and `boss_rig.py`, packed by `boss_pack.py` | `export_boss.py`, `boss_head/tail` | `verify_boss.py` |
| toys | `toys.py`, and `hall.py` for the Crossing | `export_toys.py`, `toy_head/tail` | `verify_toys.py` |
| ui | `ui.py`, `ui_icons`, `ui_signs`, `ui_hud`, `ui_screens`, `combos`, `ui_menus`, `play`, `emblems` on `block`, `pictures` on `paint`, packed by `ui_pack.py` | `export_ui.py`, `ui_head/tail` | `verify_ui.py` |
| fx | `fx.py`, `fx_floor.py` | `export_fx.py`, `fx_head/tail` | `verify_fx.py` |

The headers of the Blood files come from the `*_head.blood.txt` files and the code and tests from `*_tail.blood.txt`. Edit those, not the exported file. Labels, layouts and sprite counts live in each header, so the engine builder can wire them without asking.

Previews: `play_view.py` (five quiet screens), `fight.py` (the fight), `gifs.py bell` (any boss), `show_bugs.py`, `show_toys.py`, `show.py` (the hero), `flame_view.py`, `cuts_view.py "n's m's"` (one slash in his hand), `view.py crossing` (an area), `fx.py` and `fx_floor.py` (sheets), `hall_view.py` (the Crossing's rooms with 0, 2 and 4 lamps), `pictures.py death` (any full-screen picture), `emblems.py`, `outfits.py`. `hud_view.py` still calls the old bar and fails: mend or drop it. Scratch pictures go to `/tmp`. The creature and boss GIFs were left out for size; these commands make them.

`hero.py`, `hero_round.py`, `beasts.py`, `bview.py`, `shape.py`, `txt.py`, `vanish.py` and `block_view.py` are older helpers. `hero_round.py` is still imported, so keep it.

## Limits

- 160x144. Sprites are 8x16 with three colours and clear, 40 on screen, **10 on a line**. Hero plus effect takes 7 a line at most, 8 in a dash; a creature takes 2.
- Background tiles are 8x8 with 4 colours from one palette, 8 palettes a screen.
- Tile numbers with bit 7 set are walls. Scenery uses 0 to 159 of the second bank; spare is 160 and up, shared with the carved letters. The UI's own base set is 93 tiles in the first bank.
- Tile data is 16-byte aligned and one picture never crosses a bank.
- Rooms are 8 cells of 16 high. The bar is gone, so a ninth row of ground shows under them.

## Style rules

**Shapes.** Original designs only, nothing copied from Hollow Knight or anyone else, and no likeness of a real person. A thing must read as a black shape first. Tough creatures differ by shape, not just colour.

**The hero.** Lean, about 28 pixels to the top of his head, in a dark suit with a white shirt, and a candle for a head. He leans into everything. His flame is his health: four sizes, `flames.py`. The roll box is 10x14.

**Outline and line weight.** Sprites have a one-pixel ink outline round every part, then a tidy pass that removes stray corners. Colour 1 is ink, 2 body, 3 light. Thin things such as thorns, whips and rings are never under one full pixel. Letters must read at real size, so judge them on a 160x144 image without scaling.

**Light.** From above. Background stone is almost all black with one lit top edge. The picture lives in the edge and the wall colour. Rooms go from a dark set to a lit set by palette only: flames, glow and leaves are drawn in colours the dark set hides.

**Dither** is for menus and light on walls only. Never in an effect, never inside an emblem's letters.

**Colour means one thing everywhere.** Red hurts, and nothing harmless has any red in it. Orange and yellow are good. A white glint says slash now. Purple is tough. Grey is shut. Slash tails are burnt orange, never red.

Palettes, as 5-bit red, green, blue:

| Slot | Use | Colours |
|---|---|---|
| 0 BODY | suit | (11,14,20) (30,31,31) (2,2,4) |
| 1 HEAD | same in every outfit; smoke, small text | ink (2,2,4), wax (31,30,24), orange (31,21,9) |
| 2 FIRE | flames, slashes, effects | (19,7,1) (31,19,3) (31,31,24) |
| 3 STEEL | the blade, tinted per blade | (2,2,5) (18,22,27) (31,31,31) |
| 4 to 7 | creatures, tough, danger, struck white | see `bug_moves.palettes`; danger is about (5,0,2) (28,4,5) (31,27,20) |

Area background palettes run BACK, PROP, ROCK, SLICK, DANGER, LAMP, GLOW, HUD. GLOW is wall, orange, ink, pale. ROCK is wall, black, stone, lit edge. UI pages are dark shade, black, body, light.

**Motion.** Simulate at 60 a second; GIFs sample that at 50, and say so. Attacks reach their longest on the first frame. The trail starts at the blade's previous tip, has one white-hot leading edge, and the tail catches up with the head. Rings break into shrinking arcs. Fire cools white, yellow, orange, dark. Smoke comes apart into smaller balls. The brightest pixel on screen is the point of contact. Ghosts are one flat colour on alternate frames. The floor does the work that sprites can't afford.

**Screen.** `docs/SCREEN.md` beats the other docs on what shows during play: only the game. No bar, card or banner. Big hits are shown by the world and the bodies, not by text.

## Done since the first handoff

- **Effects.** `fight.py` now names what loses a line: in 450 frames no row of hero, effect or creature is lost. Only sparks, numbers and ghosts are, in 49 frames. At most 35 sprites. `through` may use six sprites a line high up, three near the floor (`THROUGH_LINE`), and the exporter checks the total with hero and creature.
- **Emblems.** 20, listed in the header of `knight_ui.blood` with which screens they are for. LAMP LIT and the flares are spare, because SCREEN.md forbids banners.
- **Crossing.** Headers of `knight_toys.blood`. Only two windows on a screen can be lit in their own colours: one of rootwell or cistern (SLICK) and one of belfry or mothwood (DANGER). The seals use the same two palettes, so keep lit windows out of the door's room. `toy_warmth` has five sets of palettes, for 0 to 4 lamps.
- **Crossing's window.** `night` (6x11 tiles) takes the keyhole's place: the rule is that decoration never looks like something to use. It borrows the slick rock's colours, so it stays a cold night when the hall is lit. The cross bars keep it from reading as a door; so does the sill, a tile or more off the floor. The Crossing now uses 115 of its 116 background tiles: a new prop there has to replace one. Shown in `art/crossing_window.png`.
- **Menu pages.** `menus/menus.py` draws every page as a design and checks it; `menus/NOTES.md` says what goes where and `menus/sheet.png` and `sheet_2.png` show old and new. The tiles come from `draw/ui_menus.py`. `knight_pages.blood` belongs to the pages worker and doesn't use them until they build the pages.
- **Full-screen pictures.** title, death, dawn, credits, mirror: rows of `ui_pictures`. `ui_dawn` and `ui_credits` are rows of 16 bytes, not bare maps; the maps are `ui_dawn_map` and `ui_credits_map`. None uses the sky table yet, so a colour for every line is free to add.

- **Title sample, not installed.** `art/mood_title.gif`, from `draw/mood_title.py`: 167 tiles (today's has 185), palettes 0, 5, 6, 7, at most 26 sprites, 9 on a line. Get approval before drawing other pictures in this style. It needs 8 pictures a loop where today's title has 4, and a fifth sprite palette.

## To do

1. **See it in an emulator.** Everything here has only been judged in `gb.py`.

Weakest now: the folded moth's wings are fussy at real size, the worm still shows a gap under its head for a few frames when it bursts straight up (the pieces lag), and the title's outer candles are dim.
