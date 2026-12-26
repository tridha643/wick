# Moth, Snuffer, ending (`knight_bosses_late.blood`)

Written 2026-12-26 10:55, stopped mid-work for the move. You own only `knight_bosses_late.blood` and a scratch folder.

## The task, as given
Build the great moth (Mothwood, area 4), the Snuffer (Hall, area 5, final boss) and the ending. Do it yourself, no subagents. Never edit, move or delete anyone else's file. Work in a copy, install only your own file. Don't commit. Keep shell commands short.
- **A great fight:** learned by losing once, won by staying close. Every attack has its own pose and its own warning sound on the same frame, at least 24 frames before it hurts. Openings about 70 frames. Nothing hits from off screen, nothing is unavoidable. Roll, clash and bounce work. No attack three times running, and an opening within about 10 seconds. 60-90 s with ordinary weapons, the Snuffer up to 2 minutes. The last blow uses FEEL.md's five beats.
- **Moth:** dust that hangs and burns when shot, wind that pushes, and below half a dark room with only the hero's light and its eyes.
- **Snuffer:** his head shows only when the cap is off. Part two: he puts out lamps, finishers relight them. Last tenth: he snuffs the hero, black but for one spark, the four Great Lamps answer in their area colours, the hero returns with full glow for the last blow, and he burns once more as he dies. It must work without text and be impossible to lose by accident.
- **Ending:** dawn, the run's totals, credits. Named places for pictures still to come.
- **Prove on the real ROM:** warning before each attack's first hurting frame; every attack avoided by a scripted hero with only roll and jump; beaten through its openings, from both sides and mirrored; the hero dying mid-fight at every stage leaves nothing behind; darkness and background restored; time per frame in ENGINE.md's budget with a full fight around it; no part missing more than 2 frames running; sprite count and per-line count. Look at frames yourself.
- **Final report:** how each fight plays, proof results, timings, what's weakest, engine requests, and true-speed GIFs from the real ROM as `build/wick-art/fight_moth.gif` and `fight_snuffer.gif`.
- View is 160x144, no status bar, boss health is 3 lines along the top (SCREEN.md).

## State
| | |
|---|---|
| Moth | complete, both halves, playable, tuned. Formal proofs not written |
| Snuffer | complete, all three parts, playable. First tuning only. Formal proofs not written |
| Ending | plays from the last blow through dawn to the credits page. **What happens after pressing Start there has never been run** |
| GIFs | not made |
| Project | **nothing of mine is installed.** The project's `knight_bosses_late.blood` is still the engine builder's stub ("the shade"), untouched. Mine replaces it whole |

The file here builds: `blood check` ok, `blood run` ok, `banks.py` 1053 calls, 0 wrong. Built against the project as it was at about 10:48, with the updated `knight_rig.blood`.

## Files
- `parts/` is the source. Edit these, not the joined file. `t/join.py` joins them into `knight_bosses_late.blood` and writes `rig.` out as `pepper.knight_rig.` (Blood has no import).
  - `head.part` rows, `emit`, shared helpers. `moth.part` its rig, moves and brain. `moth_looks.part` drawing, death, the dark.
  - `snuffer_row` his row. `snuffer.part` rig, moves, brain, cues, hits, drawing. `snuffer_dusk.part` lamps and dark halves. `snuffer_end.part` the finale and the ending.
- `t/` tools. `bossproofs_early_model.py` is a copy of the first-three-bosses builder's proofs, the shape to follow.

## Running it
```
sh t/sync.sh                      # fresh copies of everyone's files, not mine
sh t/b.sh                         # join, check, build, bank check: about 2 s
cd t
sh six.sh moth|snuffer            # six scripted fights in parallel
./py look.py snuffer 640 13 100   # contact sheet at t/look.png: boss, frames, every, x, half health 0/1, skip
./py fin.py 0 0 1700 24           # finale and ending: flip, first frame, frames to run, every
./py cost.py BOSS LOW N           # lines for think + draw
./py shotrun.py moth 1 160 3300 3700 8 2   # sheet of a scripted fight: boss flip x from to every mode
```
`try.py BOSS FLIP X MODE FRAMES [LOW]`: mode 0 dodges only, 1 strikes openings, 2 also clashes.

Use a scratch build for the late bosses. Set ROM to the build path without its extension and PY to an interpreter with PyBoy and Pillow.

## Measured
**Moth**, 125 hits, double damage while it lies landed, after the last change:
- Only openings struck: won in 72 s, 2 hits taken. Clashing dives too: won in 51 s, 2 hits.
- 50 s of dodging only, four starts: 3, 1, 1, 0 hits. What's left was thorns and dust, partly the bot's limits. Not a zero-hit proof.
- Openings 72 frames, 9-11 s apart, or 45 frames after a clash (the spec says about 70; I left it as an extra).
- think + draw: mean 14-16 lines, worst 21-23, against 15 allowed (measured before the last rig update). Whole frame at most 101 of 154.
- Seen and right: entrance, dust, dives, landing, wind, the dark, its eyes, the death, the room lit again. One frame of a wind attack once showed no body: never explained, the parts-missing proof should catch it.

**Snuffer**, 260 hits, first run ever:
- Both fighting heroes were at his last tenth after about 105-108 s, with 9 and 4 hits taken by then. The finale adds about 12 s.
- 50 s of dodging only, four starts: 3, 6, 7, 3 hits. **So avoidability isn't shown.** The hits come from echoes, claps and slams at x near 60 and 200. I hadn't looked into whether it's the bot or the fight.
- Openings 72 frames after a slam, 60 marked (66 in effect) after a clap, 3-7 s apart. Whole frame at most 115 of 154. think + draw not measured.
- Seen and right, unflipped only: entrance, lamps catching, slam, clap, echo, blackout, four lights, blind, death, spark to the Great Lamp, dawn. Credits seen before I changed their layout. `seen_finale_and_dawn.png` is the last sheet.

## Next three steps
1. Run `fin.py` with Start pressed on the credits page: does `wake` bring the next candle back cleanly, with the boss's phase, palettes, window and doors all as they should be?
2. Find out why the dodging hero gets hit by the Snuffer (`try.py snuffer 0 100 0 3000` prints each hit), then tune or fix the bot. Same for the moth's last few.
3. Look at the Snuffer mirrored and below half: dark halves, a lamp pinched out, the hand struck, a finisher relighting. I've only seen a dark half in passing.

Then: the proofs, both GIFs, install the file, re-run the project's own `proofs.py`, final report.

## Known loose ends
- After the four lights, the white flash ends before the cloak is back, so the room may show a few wrong frames. `white` can't simply be renewed: while it lasts the palettes go out every frame and **no map row is ever sent**, which hung the game when I tried. Better: fill `worn` with white once, set `worn_bg` 0x7F, and put the real colours in when `bg_busy` and `send_rows` are 0.
- The cap lies in front of the right-hand lamp through the dawn. Fine, I think.
- Totals: `PAGE_ENDING` is shown through `page_open` once that hook no longer leads to `pause_menu` (`pages_landed()` checks at build time). There's no totals page of my own, so today the dawn goes straight to the credits. `ui_dawn` and `ui_credits` are only named in a comment; nothing looks for them yet.
- `run_win` is called if the label exists when this file is emitted. If `knight_run` is emitted later it won't be found, and the fallback (as after a death) runs: check the order once B1 is in.
- `power_hit` (B3) could change damage after my `hit` has capped it at the last tenth. It mustn't, or the finale can be skipped.

## Decisions
- **Moth:** a round is two dives, dust or wind among them, and a third dive that lands: that's the opening. It attacks from the middle's side, so rolling at it never ends in thorns. In flight blows count half.
- **Moth's dark:** squares point at darker palettes, and bit 4 of a square's look remembers rock or wall. The light moves a tile at a time, upper half one frame and lower the next.
- **Snuffer:** three places (x 80, 128, 176), three attacks, then he sinks and rises elsewhere. The cloak only rings. Bare head takes double. A slashed-back echo does 10. The echo uses the tiles of the hero's own blade in cold blue: sprite palette PALE (1), not 0 as ENGINE.md says, because 0 is the hero's body.
- **Lamps:** the hand that reaches can be struck, and that saves the lamp. Dark halves drain a glow every 64 frames. A finisher relights the half the hero stands in, and gives two glow.
- **Palettes in his room:** the decorations' 1 moves to 0 and the doorway's 3 to 2, so 1 is free for the dark and 3 for the unlit Great Lamp. `snuf_table` (0xDE20, 76 bytes) holds each tile's palette, which works because no tile there wears two.
- **Last tenth:** my hit routine never lets health under 26. From then on nothing has a part. The blackout is one blocking routine, so the hero can't move, pause or be hurt. Afterwards any blow returns 255, and `blind` loops for as long as it takes.
- **Ending:** his last spark lights the Great Lamp behind him, the only one still dark, and then it's morning.

## Traps
- No closures that capture, in `let`. Labels are global, and a rig move called "dust" makes labels of its own, so a brain's routine can't reuse the name.
- `p.inc` and `p.set` overwrite HL. Anything in bank 1 or 24 needs `call_far`; `banks.py` finds the mistakes.
- Nobody calls `bg_work` in a blocking loop: do it yourself. `bg_place` fails while `bg_busy` or `send_rows` is set.
- The font has no comma in `glyph_index`: the build traps with an integer overflow.
- zsh doesn't split `$a` into words.
- Engine requests: none needed so far. ENGINE.md's `8 | 0` for the echo should read `8 | 1`.
