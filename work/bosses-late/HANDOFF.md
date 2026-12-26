# Moth, Snuffer, ending (`knight_bosses_late.blood`)

Updated 2026-12-26 on the Linux machine. You own only `knight_bosses_late.blood` and `work/bosses-late/`.

## The task, as given
Build the great moth (Mothwood, area 4), the Snuffer (Hall, area 5, final boss) and the ending. Do it yourself, no subagents. Never edit, move or delete anyone else's file. Work in a copy, install only your own file. Don't commit. Keep shell commands short.
- **A great fight:** learned by losing once, won by staying close. Every attack has its own pose and its own warning sound on the same frame, at least 24 frames before it hurts. Openings about 70 frames. Nothing hits from off screen, nothing is unavoidable. Roll, clash and bounce work. No attack three times running, and an opening within about 10 seconds. 60-90 s with ordinary weapons, the Snuffer up to 2 minutes. The last blow uses FEEL.md's five beats.
- **Moth:** dust that hangs and burns when shot, wind that pushes, and below half a dark room with only the hero's light and its eyes.
- **Snuffer:** his head shows only when the cap is off. Part two: he puts out lamps, finishers relight them. Last tenth: he snuffs the hero, black but for one spark, the four Great Lamps answer in their area colours, the hero returns with full glow for the last blow, and he burns once more as he dies. It must work without text and be impossible to lose by accident.
- **Ending:** dawn, the run's totals, credits. Named places for pictures still to come.
- **Prove on the real ROM:** warning before each attack's first hurting frame; every attack avoided by a scripted hero with only roll and jump; beaten through its openings, from both sides and mirrored; the hero dying mid-fight at every stage leaves nothing behind; darkness and background restored; time per frame in ENGINE.md's budget with a full fight around it; no part missing more than 2 frames running; sprite count and per-line count. Look at frames yourself.
- **Final report:** how each fight plays, proof results, timings, what's weakest, engine requests, and true-speed GIFs from the real ROM as `art/fight_moth.gif` and `art/fight_snuffer.gif`.
- View is 160x144, no status bar, boss health is 3 lines along the top (SCREEN.md).

## State
| | |
|---|---|
| Moth | done, 13 of 13 proofs pass |
| Snuffer | done, all three parts, 19 of 19 proofs pass |
| Ending | done: dawn, credits, and Start wakes the next candle in a clean room |
| GIFs | `art/fight_moth.gif`, `art/fight_snuffer.gif` |
| Project | **not installed.** Two of the engine's 69 proofs test the stub this file replaces. See Installing |

`blood check`, `blood test` (61 of 61) and `banks.py` (1061 calls, 0 wrong) pass with it installed, and both small ROMs keep their sha256.

## Installing
`a_boss_background_changes_all_at_once` and `a_boss_streams_its_pictures` look for "the shade", the worked example in the stub: its cloak at one fixed place, its cap in its own byte of `boss_ram`. No real boss in that room can pass them. `cloak_is_whole` and `pictures_are_whole` in `t/bossproofs.py` prove the same two things on the bosses themselves. `engine_proofs.patch` takes the two out of `work/engine/tools/proofs.py`, which belongs to the engine worker. With it, all 67 that are left pass.
```
git apply work/bosses-late/engine_proofs.patch
cp work/bosses-late/knight_bosses_late.blood knight_bosses_late.blood
```

## When the engine counts health in quarters and `knight_run` lands
1. **Health:** set `HIT` to 4 at the top of `parts/head.part`. If the engine multiplies a row's `hits` by itself, that's all. If it doesn't, multiply `MOTH_HITS` and `SNUFFER_HITS` by 4 too. The last tenth is worked out from `boss_most` when the fight starts, so it follows.
2. **`run_win`:** this file only finds the label if `pepper.knight_run.emit` comes **before** `pepper.knight_bosses_late.emit` in `knight.blood`. Otherwise the fallback for a run without it is built in, silently.
3. **That fallback** (`snuffer_end.part`, after `run_win`) writes `lamp_room`, `blade` and `found`, and `finale` reads `glow_most`. If those names go, the build stops there: delete the fallback, and use the new name of `glow_most`.
4. **`page_open`:** the totals (`PAGE_ENDING`) are shown only once that hook leads somewhere other than `pause_menu`. `pages_landed()` looks at build time. Until then dawn goes straight to the credits. The road through the totals has never been run.
5. **Tests:** `goto`, room 0 as the first room (`calm`), and `glow_most` in `t/bossproofs.py` follow the engine's names.
Then `sh t/b.sh` and all of `bossproofs.py` again.

## Files
- `parts/` is the source. Edit these, not the joined file. `t/join.py` joins them into `knight_bosses_late.blood` and writes `rig.` out as `pepper.knight_rig.` (Blood has no import).
  - `head.part` rows, `emit`, shared helpers. `moth.part` its rig, moves and brain. `moth_looks.part` drawing, death, the dark.
  - `snuffer_row` his row. `snuffer.part` rig, moves, brain, cues, hits, drawing. `snuffer_dusk.part` lamps and dark halves. `snuffer_end.part` the finale and the ending.
- `t/` tools. `bossproofs.py` is the proofs. `klib`, `yard`, `poolview`, `banks` and `proofs` come from `work/engine/tools`.

## Running it
```
export WORK=$(mktemp -d)          # your own scratch copy, never the repo. PY, ROM and OUT have defaults: see t/env.sh
sh t/sync.sh                      # fresh copies of everyone's files, not mine
sh t/b.sh                         # join, check, build, bank check
cd t
JOBS=4 ./py bossproofs.py moth|snuffer [proof...]   # JOBS emulators at once, 4 at most on this machine
sh six.sh moth|snuffer            # six scripted fights in parallel
./py hits.py snuffer 0 100 0      # a dodging hero, and the frames before each hit: boss flip x half
./py look.py snuffer 640 13 100   # contact sheet: boss, frames, every, x, half health 0/1, skip
./py fin.py 0 0 1700 24           # finale and ending: flip, first frame, frames to run, every
./py credits.py 0                 # the last blow to the next candle
./py gif.py moth out.gif
```

## Measured
**Moth**, 125 hits:
- Won in 65-85 s from the openings only, 50-61 s clashing dives too, 0 or 1 hit taken.
- Dodging only, 8 runs of 50 s, both halves and both ways round: never hit.
- Warnings: dive 27, dust 31, wind 35 frames. Openings 72 frames, at most 8.6 s apart above half and 10.2 s below.
- think + draw: mean 12.7 lines above half and 10.6 below, worst 31. Whole frame at most 99 of 154.
- With shots all over the room: at most 118 lines, no frame missed. With shots and eight throws heaped up where he swings: 1 frame missed in 1,837. With three creatures as well, which her room never has: 3 to 7 missed. Each thing that bursts costs the engine about 8 lines, and six on one frame is what does it. In 24,000 frames of real fights no frame had more than 3 bursts.

**Snuffer**, 260 hits:
- Won in 110-126 s, at his last tenth after 98-115 s, 0 or 1 hit taken.
- Dodging only, 8 runs of 50 s: never hit. An echo that starts right on top of him can be rolled either way, 24 of 24.
- Warnings: cap 28-52, clap 28-32, echo 26-28 frames. Openings 60 and 72 frames, at most 5.5 s apart above half and 8.0 s below.
- think + draw: mean **17.1 to 17.3 lines, over ENGINE.md's 15**, worst 25. Whole frame at most 109. With six shots and eight throws heaped up 138, no frame missed.
- The far hand of a clap can have been in view for only 6 frames when it reaches a hero who rolls towards it. The rest of him, his pose and the sound are in view all through the warning.

**Both:** at most 40 sprites and 24 of the boss's own. More than ten on a line in a third to a half of all frames, but no part gone for more than 2 frames running and never the body or the head.

## What was wrong, and is now fixed
- An echo flew as fast as a roll, so a roll the wrong way ended inside it: 40 to 62. The other hits on the dodging hero were the bot's.
- The Snuffer's head was dropped on two frames of three while both hands and the cap were out: more than 24 sprites. It's now drawn first, always (`ahead`).
- Up at a lamp in his room rested there, mid-fight, and filled the hero's health. Those lamps are now only for show.
- Wrong room for a few frames after the four lights: every palette is white until the whole room has been sent, then the colours come at once.
- Any blow changed after his answer could have skipped the finale. It can't now: see Last tenth.
- The moth's wind and dive began with the same pose, and dives warned 23 frames. The wind has its own pose.
- The clap's hands started so wide that the far one was often outside the view.
- The old frame of wind with no body never came back: 1,505 frames of wind, 0 without one. Never explained.

## Known loose ends
- Snuffer's think + draw is 2 lines over its budget. The rig and the lamps' halves share it.
- The hand that reaches for a lamp is over the hero's head: only a slash upwards or in a jump meets it.
- The cap lies in front of the right-hand lamp through the dawn. Fine, I think.
- `ui_dawn` and `ui_credits` are only named in a comment; nothing looks for them yet.

## Decisions
- **Moth:** a round is two dives, dust or wind among them, and a third dive that lands: that's the opening. It attacks from the middle's side, so rolling at it never ends in thorns. In flight blows count half.
- **Moth's dark:** squares point at darker palettes, and bit 4 of a square's look remembers rock or wall. The light moves a tile at a time, upper half one frame and lower the next.
- **Snuffer:** three places (x 80, 128, 176), three attacks, then he sinks and rises elsewhere. The cloak only rings. Bare head takes double. A slashed-back echo does 10. The echo uses the tiles of the hero's own blade in cold blue: sprite palette PALE (1), not 0 as ENGINE.md says, because 0 is the hero's body.
- **Lamps:** the hand that reaches can be struck, and that saves the lamp. Dark halves drain a glow every 64 frames. A finisher relights the half the hero stands in, and gives two glow.
- **Palettes in his room:** the decorations' 1 moves to 0 and the doorway's 3 to 2, so 1 is free for the dark and 3 for the unlit Great Lamp. `snuf_table` (0xDE20, 76 bytes) holds each tile's palette, which works because no tile there wears two.
- **Last tenth:** 3/32 of `boss_most`, 24 of 260. Three guards: `snuf_hit` never answers with more than he has above it; `snuf_holds` puts him back there if his health runs out between frames; and `snuf_over` refuses his death until the lights have answered. The blackout is one blocking routine, so the hero can't move, pause or be hurt. Afterwards any blow ends it, and `blind` loops for as long as it takes.
- **Ending:** his last spark lights the Great Lamp behind him, the only one still dark, and then it's morning.

## Traps
- No closures that capture, in `let`. Labels are global, and a rig move called "dust" makes labels of its own, so a brain's routine can't reuse the name.
- `p.inc` and `p.set` overwrite HL. Anything in bank 1 or 24 needs `call_far`; `banks.py` finds the mistakes.
- Nobody calls `bg_work` in a blocking loop: do it yourself. `bg_place` fails while `bg_busy` or `send_rows` is set.
- The font has no comma in `glyph_index`: the build traps with an integer overflow.
- To set his health from a test, write both bytes: 260 is two.
- Engine requests: `engine_proofs.patch`, and ENGINE.md's `8 | 0` for the echo should read `8 | 1`.
