# Worm, bell, drain, and the boss rig

**The rig, the thorn worm and the great bell are finished and proven. The drain is designed below, with no code written yet.**

| | State | In the project? |
|---|---|---|
| `knight_rig.blood` (one player for all five bosses) | finished | yes, the same file as `ready/knight_rig.blood` |
| Thorn worm, area 1 | 9 of 9 proofs pass | no |
| Great bell, area 2 | 9 of 9 proofs pass | no |
| Drain, area 3 | design only | no |
| GIFs of the fights, final report | not started | no |

The project's `knight_bosses.blood` is still the original, with only the husk (a practice boss). Nothing half-done of mine is in the project. `ready/knight_bosses.blood` is worm + bell + husk. It builds, and could go in today.

## The job
Build three boss fights for Wick, a Game Boy Color roguelike action-metroidvania in the Blood language. Dead Cells is the benchmark. Finish all three, install them, then report once. The coordinator's standing rules:
- Own only `knight_bosses.blood`, `knight_rig.blood` and your own scratch folder. Never edit, move or delete anyone else's file. Do the work yourself, no subagents. No commits. If the engine lacks something, work around it and put it in the report.
- A great fight is learned by losing once and won by staying close. Every attack has its own pose and its own warning sound on the same frame, at least 24 frames before it hurts. Nothing hits from off screen, nothing is unavoidable, no attack comes three times running.
- One opening per boss, about 70 frames, round again within about 10 seconds. It uses the area's lesson (dash for the worm, cling for the bell, second jump for the drain), but the boss is beatable without it.
- Below half health it's faster and changes one thing. 60 to 90 seconds with the starting weapons.
- Parts lag, overshoot and settle at 60 frames a second. The last blow uses FEEL.md's five beats: coil, strike, hold, break, settle.
- The view is 160x144 with no status bar. Boss health is a 3-line strip on the top edge. No name banner. Assume no bottom bar and no window layer.
- Prove everything on the real ROM, look at the frames, and fix what looks wrong.
- The rig stays free of anything specific to one boss. The moth and Snuffer builder's needs come before polish here.
- Memory CD00 to CEFF is the rig's, in boss fights only.
- Final report: how each fight plays, proof results, timings, what's weakest, engine requests, and true-speed GIFs from the real ROM at `build/wick-art/fight_worm.gif`, `fight_bell.gif`, `fight_drain.gif`.

Docs I worked from, which belong to other parts: ENGINE.md (section 5 is bosses), FULL.md ("Bosses"), FEEL.md, and `design/SCREEN.md` in the project.

## Build and prove
Needs `blood` 0.0.23 in `~/.blood/bin`, and Python with pyboy 2.9.1, pillow 13.0.0 and numpy 2.5.5 (I ran 3.13.18).
```
export WORK=/tmp/bosswork
./build.sh "$(git rev-parse --show-toplevel)"          # copies its sources to $WORK, adds these bosses, builds, checks banks
cd tests
python bossproofs.py worm            # all nine, 8 at a time. Under 5 minutes here for both bosses run together
python bossproofs.py bell
python bossproofs.py bell sprites timing      # just some
python win.py bell                   # 8 scripted wins: time, hits taken, damage by state
python t1.py bell 600 [flip]         # /tmp/t1.png, a strip of the fight
python crop.py bell START COUNT STEP COLUMNS [flip]    # /tmp/crop.png
python death.py bell STEP [flip]     # death.png under TMPDIR (system temp by default)
```
`build.sh` never writes to the project. To install, copy `$WORK/knight_bosses.blood` over the project's.

`src/`: `head.blood` (shared top, `choose`), `worm.blood`, `bell.blood`, `rig.blood`, `husk_original.blood`, `join.py`. A boss file is its row, a line `//ROW`, then its code with `priv fn NAME(mut p)`. In the sources write `rig.`; `join.py` expands it to `pepper.knight_rig.`. It picks up `drain.blood` by itself once that exists. The husk stays because the engine's own proofs use it.

`tests/`: `bl.py` has class `B`, which starts a fight. `hero.py` has the log and the scripted hero. `worm_hero.py` and `bell_hero.py` are the players. The drain needs `drain_hero.py` with class `DrainHero`.

**Paths:** I made these copies portable and tested them from this folder. The build and three proofs a boss passed. The only fixed paths left are the `/tmp/bosswork` default (set `WORK`) and pictures written to `/tmp`. `gif.py` only has a `save` function; I never ran it on a full fight.

## Measured, on the project's sources of 26 December, 10:48
All nine proofs for both bosses, rerun just before this move. Full output is in `results/`.

| | Worm | Bell |
|---|---|---|
| Warning before it hurts | 26 to 46 frames | 40 to 50 frames |
| Hits taken using only roll and jump, 8 runs of 3000 frames | 0 | 0 (flies removed, see below) |
| Scripted wins, 4 runs | 58 to 83 s | 52 to 94 s |
| Opening | 70 frames, at most 9.3 s apart | 70 frames, at most 8.3 s apart |
| Boss sprites, of 24 | 20 | 24 |
| Longest a part is gone | 2 frames | 2 frames |
| Think and draw, mean and worst | 16 and 32 lines (46 once, in the quiet entrance) | 19 and 35 lines |
| Busiest crammed frame, of 154 lines | 137, none missed | 151, none missed |

- **Worm:** 110 hits. Bursts up where you stood, ploughs the room at head height, or rains thorns. After the plough its head lies at the wall and takes double.
- **Bell:** 100 hits. Swings, slams and sends waves, or calls flies. Bronze rings, only the clapper is soft. After a slam it tips over, clapper out, and takes double. Below half it swings lower and the waves come in pairs, 38 frames apart so you can land and jump again (24 was unfair).
- `avoidable` removes the bell's flies: they need swatting, not dodging. Say so in the report.
- One scripted bell win, at 52 s, is under the 60 s goal, and two bell or worm times sit near 90. Health may want tuning when the real weapons land.
- 151 of 154 lines is tight. Rerun `timing` whenever the engine changes.
- Not proven yet, for any boss: that a clash stops the plough or the swing, and that a downward slash bounces. I planned one more proof, `answers`.
- The engine's own `proofs.py` hasn't been run against my latest build.

## The drain: next three steps
1. **Write `src/drain.blood`** to the design below. Get the mouth on screen first: `bg_place` until it answers `.C`, then the entrance move.
2. **Write `tests/drain_hero.py` and fix the drain's test settings:** in `bl.py`, `START['drain']` from (60,80) to about (60,144). In `bossproofs.py`, `AT` and `PART` assume three creatures; with `crowd: 0` a tile below 56 is itself, and tile n from 56 up is drawn as n + 22. The `mine` test in `sprites` and `own` in `hero_dies_midfight` use the same ranges. Add a background proof, copied from `a_boss_background_changes_all_at_once` in the engine's `proofs.py`.
3. **Pass all nine proofs, then finish the job:** write `answers`, run the engine's proofs, install, record the GIFs, report.

### Its room, "the last drain" (room 60)
`results/drain_arena.png` shows it, `results/drain_art_film.png` the look to aim for. 256x176 pixels, camera y goes up to 32.
- Shelves at y 80, columns 3-5 and 10-12. Low ledges at y 112, columns 1-2 and 13-14. Doors in rows 7-8 at both ends.
- Island (columns 7-8) and banks (0-2, 13-15) have their top at y 144. Black water pools in columns 3-6 and 9-12, floor at y 160.
- Black water only slows running, from 21 to 9 sixteenths of a pixel a frame, and stops shots. Rolls and jumps aren't slowed.
- In my early test the fight never started. I think that's only because area 3 has no boss row yet: `boss` read 0, and px 120 passes the engine's start rule (36 to 168). Unconfirmed.

### The design I'd settled on (nothing here is tested)
- **Mouth:** 12x10 tiles. Centre it at (128, 88), so `bg_place` takes tile corner (10, 6). It hides the inner ends of the two shelves, so set cells 0x55 and 0x5A to 0 in the fight and back to 1 in `drain_over`. The engine puts the picture back by itself. Set `rig_x_2`, `rig_y_2` to the centre and leave them, apart from the shift below.
- **Row:** `name: "drain", area: 3, art: pepper.knight_boss_art.DRAIN, crowd: 0`. A picture can't straddle the gap in its tiles, which is at 56 with `crowd: 0`. A layout that fits: eyes 0, left 6, right 20, right rope 34, left rope 40, head 56, with splashes in `stay` from 46 and from 72. The art's own layout puts the head at 46, which straddles it.
- **Poses and moves** are in the art already (`art_move(2, "sweep")` and so on). Start from those, then adjust.
- **Uneven floor:** the art assumes a flat one. Its slamming hand ends about 64 below the centre, 8 into the island but short of the pool floor. Moving `rig_y_2` down about 12 while the hand is over a pool fixes it, and the eyes and head follow. The sweep needs the same, or a hero in a pool stands safely under it.
- **Sweep** (sound `arm_sweep`): one arm along the floor. Jump or roll. A clash knocks it back and leaves it limp and soft for a while, without double damage. `rig_face` mirrors it, so it can start from either side.
- **Slam** (`arm_slam`): aims at the hero, then the arm sticks and is soft. Hurt it enough and it goes to `stunned`: the head hangs out, soft, taking double. This is the opener.
- **Inhale** (`inhale`): drags the hero in with `call_far` `step_left` or `step_right`. About half a pixel a frame, since wading is only 9/16. A hero standing under the mouth is safe at that height, so lift him towards the head once he's within about 20 pixels of its middle. Making the head soft then is a fair risk.
- **Picking moves:** `choose(mut p, "drain", SWEEP, SLAM, INHALE)`, with `SINCE` set to 0 in the slam's branch, as the bell does.
- **Below half, the water rises:** FULL.md says it leaves two ledges. Fill cell row 8, columns 1-14, with 4 (black water). For the picture, copy the pool's tiles c4-c7 (colour byte 8a) from map rows 18-19 into rows 16-17 of the copy at D000 and D400, then set `send_row` 16 and `send_rows` 2, only while `send_rows`, `bg_busy` and `bgq_n` are 0. That's how the engine sends backgrounds. Keep the old rows somewhere first: `rig_path`, 256 bytes at CD00, is only used by a boss with a TRAIL. Put rows and cells back in `drain_over`, or `room_restored` will fail. This leaves the two low ledges and the two shelves dry, four in all. Decide whether that's close enough to "two".
- **Death:** the art has it, ending with the plug. `think` stops while it dies, so run the rig from `drain_draw`, as the bell does.
- Leave `drop` out until the Drain jet exists. The worm (Thorn whip) and bell (Bell hammer) wait the same way.

## Traps
- **Same bank only.** Boss code may call its own bank or bank 0, otherwise `call_far`. `banks.py` catches mistakes; the console just crashes.
- Lists that grow need `let x: Vec<T> = [...]`, and `clone` what you push. There's no `use` or `import`.
- In `choose`, `first` can't be the opener.
- Aim big attacks from the camera's side, or they start off screen. `worm_away` shows how.
- A line shows ten sprites. The hero and his flame fill much of it, and creatures are drawn before bosses. Use the rig's `ahead` for a part that vanishes.
- Freeze frames show the same picture again, so proofs mustn't count them as gaps.
- Test writes to memory wait until the game's frame is over. The fight only starts in `boss_phase` 2, and `B` waits for it.
- In zsh, quote globs such as `--include='*.py'`.

## Engine requests for the final report
- Weapons for the three `drop`s.
- The hero's upward slash is six sprites, and with his flame it fills a line.
- Creatures are drawn before bosses, so they hide boss parts first.
- Freeze frames don't rotate the sprite order.
