# Recovery trials

All [new tapes](replays/recovery/) start on empty cartridges. No assists. Use `work/playthrough/run --replay` with one tape and the corresponding ROM.

- **Precise** on `e3cde5a` and `96a8d4d` produced the same [c4cd win](replays/recovery/c4cd.keys). Credits at 53,539, back at the Crossing at 53,729. Point 4 passed on 96a8d4d, including 83 cold boots across 58 visits. The older fixture failure below is resolved.
- **Ordinary** on the power worker's supplies ROM `7174e5963a28340357df1a77c3ea011c80066c39cc6ae2d55e8320fbe6a514e7` won on attempts [8](replays/recovery/power90.keys), [1](replays/recovery/power91.keys) and [7](replays/recovery/power93.keys) from starts 90, 91 and 93. In the last tape Wick missed the upper exit in 87 at frame 16,766 and continued into the Cistern. He recovered gear in 31 at 105,087. The 13 restarts took 90–104 frames to regain control.
- **Slow** on `96a8d4d` missed 301 of 902 jump presses, never dashed and never went 3,600 frames without progress. Seven died to the Worm. Hoppers killed starts 93 and 110 in Bad Foundations and 95 in the Pit. All ten logged a pause in 96 during the lamp scene. Other one-second pauses outside the boss room were in 1 (93 and 95), 14 (102) and 10 (104).

A separate negative control changed one tile in VRAM in room 92. At frame 148 the bot failed on row 4, column 11, expected 0x00, actual 0x01. The first observation was frame 136. A colour mismatch failed too. A repaired tile, a different column, a different bank and ordinary door closure in 94 all passed.

## Earlier trials on 834452d

**Three controller wins from empty cartridges. On one ordinary save the fourth area lamp came on attempt 6. The player died in the Hall ten times and never reached the Snuffer.** All ten slow starts reached the Worm.

Game `834452d`, Blood 0.0.23, PyBoy CGB with sound and rendering. ROM SHA-256 `ef3a490b4efe848af0a4f90b20197d1f9cd1d2f588d254809a598d5ec5576c68`. Every recording starts blank except the five post-win death suffixes. No state loads or memory writes in the counted runs. I used room snapshots to debug the controller, then played from New and checked the physical tapes on blank batteries.

## What I'd change first

| Priority | Trial adjustment | Why |
|---|---|---|
| 1 | Try one gunner instead of two in the second wave of Checkpoint 79 and the last wave of Under the Cap 80. | The player reached these ambushes seven times and died seven times. Four final hits came from gunners. See `knight_pool.blood:1417,1433`. |
| 2 | Separately, try three starting glow on a direct Hall restart. | One heal costs three. The nine shortcut attempts started with zero. Six of seven ambush entries had four masks or fewer. Gun Line 74 alone took 22 masks in six visits. Test one change at a time. |
| 3 | Leave smoke speed and the 10-wax price alone for now. | The chase wall landed no hits on this moving player. All four shops it visited sold it a weapon. The first purchase used exactly the cache's 10 wax. |

One save and one fighting style. The player knows the jumps and boss patterns, spends most of its glow on scripted heals and heads straight back to the Hall after unlocking it. It skips the starting weapon choice and optional side rooms. People who carry a build through the earlier areas may do better.

## One save, 15 attempts

[Continuous tape](replays/ordinary.keys) from Start after 90 frames. I used the precise opening, then dropped one in eight A and B presses at random during frame-by-frame play, including rolls and jumps. Held sequences such as healing, menu input and a few planned crossings stay intact. The random stream is seeded with the title wait. The player walks to the nearest weapon on its floor after fights, tries the shop route, buys the first weapon and spends the bank at cabinets. After two losses it tries the Cistern when its smoke is in the Belfry. It takes the Hall shortcut when open.

The Worm fell at frame 13985 on attempt 1. Rootwell's lamp was lit by 14675. On attempt 6 the Belfry, Mothwood and Cistern lamps were lit by 93881, 105019 and 127284. These are the bot's checks after the victory scenes. The Hall stayed dark through attempt 15. The ordinary player missed 574 of 4,579 A presses and 134 of 1,130 B presses. It made 63 dashes and 399 rolls.

| Attempt | Seed | Last room | Killer | Tape frame | Purchases in order |
|---|---|---|---|---:|---|
| 1 | c4cd | 21 Hanging Stair | Diver | 17331 | Health I, deeper glow I, keep half |
| 2 | be44 | 21 Hanging Stair | Shield bearer | 31447 | Starting choice in 85, deeper glow II |
| 3 | df65 | 42 Tank | Hopper | 45749 | Health II, Spark in 90 |
| 4 | fb77 | 24 Scaffold | Ringer | 59359 | Third shop item |
| 5 | aecd | 43 Pump Block | Hopper | 75138 | Scatter in 89, third card |
| 6 | 3b01 | 75 Board | Tough acolyte | 128523 | Deeper glow III, Needles in 91, health III, first oil, Scatter in 90 |
| 7 | 0b4c | 80 Under the Cap | Acolyte | 132807 | Longer flares in 85 |
| 8 | f06f | 80 | Gunner | 137548 | — |
| 9 | 987e | 80 | Tough acolyte | 141842 | — |
| 10 | 3640 | 77 Plank | Thorns | 145095 | — |
| 11 | 02d3 | 79 Checkpoint | Gunner | 149282 | — |
| 12 | 80ad | 74 Gun Line | Tough acolyte | 152308 | — |
| 13 | 9139 | 79 | Acolyte | 155904 | — |
| 14 | c387 | 79 | Gunner | 159552 | — |
| 15 | 7956 | 80 | Gunner | 164003 | — |

I measured 92–93 frames from the lethal hit to moving right in the Crossing on 13 attempts. The others took 104 and 120 frames, including the player's delay on the death page. The 120-frame case includes the end of a held heal. The bot spent over 340 frames retrying the climb in 85 on every Hall shortcut (first retry at 130185). It recovered by aiming for an intermediate shelf. It also retried Scaffold 24 twice and Board 75 once. These delays reflect the controller's route.

The cabinet took 1,550 wax for 12 steps. The four shops took 40. There were 12 floor pickups, including Whip, Match spear, Halo, Scatter and Needles. Attempt 6 beat the previous candle's smoke in Dry Dock 47 at 110349 with one mask left. It returned three wax and the Match spear. **The pursuing smoke and a dead candle's smoke are separate.** The chase wall is charged to the Snuffer by the game at `knight.blood:7842`. The bot distinguishes it by room kind.

## Precise runs

Each cell gives minutes / masks lost. Area time runs from entry through the boss to rest or credits. Total time includes opening and rests at 59.73 Hz.

| Route | [90 · c4cd](replays/c4cd.keys) | [91 · 94cd](replays/94cd.keys) | [93 · 04cd](replays/04cd.keys) |
|---|---:|---:|---:|
| Rootwell | 2.31 / 7 | 2.19 / 7 | 2.25 / 10 |
| Belfry | 2.31 / 7 | 2.76 / 11 | 2.16 / 1 |
| Mothwood | 3.07 / 0 | 2.93 / 10 | 3.10 / 1 |
| Cistern | 2.75 / 3 | 2.49 / 12 | 2.58 / 4 |
| Hall | 3.14 / 9 | 3.18 / 9 | 3.15 / 4 |
| Total | 14.57 / 31 | 14.54 / 54 | 14.22 / 25 |
| Credits frame | 52224 | 52115 | 50973 |
| Return frame | 52433 | 52324 | 51182 |
| Wax gained / spent in shops | 837 / 0 | 714 / 0 | 852 / 10 |

The three winning tapes covered 74 distinct rooms. All five bosses, all four abilities, dawn, credits and the return to the Crossing on each tape. No deaths, observed combat update gaps, unexpected exits or sampled background discrepancies. Boss music waited for the doors, stopped on victory and gave way to the brief lamp cue. The observer excludes the chase overlay from tile comparisons. It does not prove correct sprites, audible mixing, timing in every frame or hardware behavior. I also built `e44fa78` separately and made a fresh c4cd win at frame 53972 on its changed timing.

A fourth precise start [95 · b4cd](replays/b4cd.keys) passed Low Burrow, beat three bosses and died to a hopper in Pump Block 43 at frame 33104. This is the first attempt with no automatic retry. The table above covers wins only.

## Slow starts

All ten reached the Worm. Two one-second pauses before the Worm, in Quiet Hollow 14 at frame 4670 on [110](replays/slow110.keys) and the Pit 10 at frame 3954 on [126](replays/slow126.keys). Both recovered. Needle Pit 95 cost 11 masks in total, nine to terrain. There were no dashes and 219 missed jumps out of 659. The controller updates its aim every 12 frames and drops one press per group of three.

- The Worm killed [91](replays/slow91.keys), [93](replays/slow93.keys), [95](replays/slow95.keys), [102](replays/slow102.keys), [104](replays/slow104.keys) and [110](replays/slow110.keys).
- [90](replays/slow90.keys), [94](replays/slow94.keys), [118](replays/slow118.keys) and [126](replays/slow126.keys) were alive at the 2,400-frame room limit. That limit is shorter than the precise Worm fights. Six tapes also logged pauses during combat in 15 (93, 94, 102, 110, 118, 126). Those are poor boss targeting by this controller. No navigation softlock was demonstrated.

## Finish checks

`work/final/check --points 1` passed. Both point 1 and point 4 independently made the same new tape (SHA-256 `1d5554c4c0d7ab672904fec75597bfec100ecc336d4abf607850300493f3e805`). Both replay checks passed all 83 cold boots across 58 visits.

**Point 4 fails in an independent fixture on this revision.** Reproduce with `work/final/check --points 4`. All five synthetic deaths return to room 84 with purse / bank / smoke of 0 / 60 / 43. The fixture sets the bank to 7 at `work/final/battery.py:147` and expects it to stay 7 at line 174. The cabinet now covers the 53-wax gap at `knight_run.blood:4090,4125–4167`. In scratch, changing only the expected 7 to 60 made the complete point 4 command pass, including another fresh tape and all five death fixtures at 89 frames each. The shared fixture is unchanged. It uses synthetic game state and has no controller seed or tape.

## Deaths and power cycles

The save monitor captured 84 battery states on the c4cd run. All booted with the expected bytes, room, boss silence and movement. The finish checker has its own filter for the first battery write. [Three power cycles](replays/cycle.keys) in the Crossing, Quiet Hollow and Thorn Bed still led to credits at 53835. [Layout two](replays/layout2.keys) cleared Rootwell and entered rest 87 at 9645.

The five independent branches below all start from the won c4cd battery, seed 501e, and use the next night. Wick regained control in 91 frames each, including a 12-frame pause before accepting the death page. All kept lamps, abilities and bank, cleared the purse and oils, restarted with Pin and Spark, and saved the old gear in smoke. Continue after power-off kept that state. These five purses were empty. Attempt 6 above tests a nonempty return. In the Hall branch the chase smoke took two masks at frame 760. After death the bot spent 740 banked wax for all four steps of health at the cabinet before trying the Hall again.

| Suffix | Death room / frame | Next seed | Smoke room / frame |
|---|---|---|---|
| [Rootwell](replays/death1.keys) | 0 / 685 | 9428 | 14 / 3808 |
| [Belfry](replays/death2.keys) | 18 / 920 | 7945 | 31 / 8559 |
| [Cistern](replays/death3.keys) | 35 / 1168 | 6549 | 47 / 5963 |
| [Mothwood](replays/death4.keys) | 51 / 1134 | 8d97 | 65 / 7951 |
| [Hall](replays/death5.keys) | 73 / 851 | 948a | 81 / 4369 |

## Run from the repo root

```sh
work/playthrough/run --start 90 --record /tmp/wick.keys
work/playthrough/run --ordinary 15 --start 90 --record /tmp/ordinary.keys
work/playthrough/run --start 90 --saves --deaths --record /tmp/wick.keys
work/playthrough/run --cycle
work/playthrough/run --layout2
for n in 90 91 93 94 95 102 104 110 118 126; do
    work/playthrough/run --slow --start "$n" --record "/tmp/slow$n.keys"
done
work/playthrough/run --replay work/playthrough/replays/ordinary.keys
work/playthrough/run --replay work/playthrough/replays/c4cd.keys work/playthrough/replays/death5.keys
```

The runner builds in scratch. To reuse a matching .gbc and .sym pair, set `ROM` to their common path without the extension. Tapes contain physical inputs and durations. For example, `rb12` holds Right and B for 12 frames and `5` releases everything. A `!` or file boundary restarts on battery alone. To make a new tape after timing changes, the precise recorder can retry a failed landing or fight from a blank cartridge up to six times, adding five frames of waiting in the failed room each time. It prints every restart. The three recorded routes needed none. Ordinary and slow play never retry from blank. The routes still use room-specific tactics and the opening uses fixed timing. New seeds and future builds may need changes.
