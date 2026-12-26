# Wick on the final rooms

**Three clean wins in three recorded routes. Nine of ten slower players reached Rootwell. One reached the Worm.** All started on empty cartridges. Every recorded win replayed through credits and back into the Crossing with physical inputs alone. No health, position, timing or progression edits. These are selected winning routes and a separate ten-seed navigation test.

Game `89386f4`, Blood 0.0.23, PyBoy CGB with rendering and sound. ROM SHA-256 `e505831eb4551c610eca5f12cff9f93eba29a26825bf235f9f952e947275dc02`.

## What I'd change first

| Where | Change to try | Evidence |
|---|---|---|
| Under the Stair 1 and Low Burrow 9 | Put the first stair closer to the approach and mark the middle drop with a descending trail of wax. | Three slow runs kept jumping under the high exit. Three more ran to the far wall above the exit. |
| Needle Pit 95 | Widen the centre island by one cell. Test before changing enemy damage. | All ten crossed but lost 37 masks here, 35 to terrain. The three precise routes lost none. |
| Great Hall 96 and Quiet Hollow 14 | Mark the drop through the thin shelf and show Up directly over an unused healing lamp. | Three players paused at the same ledge in 96. The only slow player to reach 14 passed its lamp with two masks and died to the Worm. |
| Shops | Put the first stall after a paying encounter, or show its prices in the fork picture. | On c4cd the player arrived with 7 against a minimum of 27. Walking back one room after the ambush made the Hammer affordable. |
| Permanent health | Let the first purchase happen in the Crossing after a death. | The Worm death banked 82, enough for the 60 step, but the first cabinet came after beating the Worm. |

These are playtest suggestions. The slow player knows local openings and reacts to enemies. It lacks a human's ability to recognize a staircase or plan several landings ahead. Confirm the navigation changes with people before retuning combat.

## Timings, damage and wax

Each cell gives **minutes / masks lost / wax gained**. Boss fights are included. Timing starts on area entry and ends on entering rest or credits, at 59.73 Hz. Totals include title, opening and rests. Damage counts the actual loss at `knight_power.blood:700–701` before any simultaneous healing. Wax sums positive purse changes. The bank also gets point conversions.

| Route | [b4cd](replays/b4cd.keys) | [c4cd](replays/c4cd.keys) | [94cd](replays/94cd.keys) |
|---|---:|---:|---:|
| Opening to Crossing | 0.76 / 5 / 71 | 0.76 / 5 / 71 | 0.76 / 5 / 71 |
| Rootwell | 2.09 / 5 / 141 | 2.18 / 7 / 150 | 2.04 / 7 / 127 |
| Belfry | 2.95 / 10 / 137 | 2.51 / 7 / 158 | 2.54 / 11 / 161 |
| Mothwood | 3.24 / 12 / 211 | 3.15 / 3 / 268 | 3.28 / 7 / 218 |
| Cistern | 2.90 / 11 / 163 | 2.73 / 5 / 110 | 2.81 / 9 / 99 |
| Hall | 3.28 / 10 / 44 | 3.04 / 8 / 48 | 2.95 / 12 / 50 |
| Total | 15.49 / 53 / 767 | 14.68 / 35 / 805 | 14.64 / 51 / 726 |
| Credits frame | 55501 | 52609 | 52452 |
| Return frame | 55598 | 52706 | 52549 |
| Final bank | 1134 | 1170 | 1089 |

Zero deaths in every room on the three winning routes. Mask losses below are in the same seed order. A dash means the route skipped that room. Rooms without damage on any route are omitted.

- Opening **92** (1/1/1) · **94** (1/1/1) · **96** (3/3/3)
- Rootwell **0** (1/1/1) · **1** (0/1/–) · **2** (–/1/–) · **3** (0/–/1) · **6** (–/–/2) · **9** (1/0/–) · **10** (–/3/–) · **11** (1/–/2) · **13** (1/1/1) · **15** (1/0/0)
- Belfry **19** (1/1/1) · **20** (1/1/1) · **24** (1/–/2) · **26** (1/0/–) · **27** (–/–/1) · **28** (1/2/2) · **29** (1/0/–) · **32** (4/3/4)
- Mothwood **51** (1/0/0) · **53** (1/–/–) · **54** (–/–/1) · **60** (2/0/3) · **61** (5/1/2) · **62** (2/2/1) · **64** (1/0/0)
- Cistern **35** (1/0/1) · **36** (1/0/2) · **37** (1/0/0) · **39** (1/0/–) · **42** (–/–/3) · **43** (3/3/–) · **44** (2/1/2) · **46** (2/1/1)
- Hall **70** (–/0/2) · **72** (–/0/4) · **73** (2/–/–) · **74** (–/2/–) · **76** (–/–/2) · **78** (2/–/–) · **79** (–/–/4) · **80** (6/6/–)

## Spending and progression

All three clean runs spent **0** at shops and bought **0 permanent upgrades at each of the five bosses**. They used Pin and Spark, took free oils and gained shrine abilities. The cabinet requires a previous death. Only c4cd saw a shop on the direct path.

- [The Loft 91](replays/shop.keys) on c4cd at 21024 had 497 banked and 7 spendable. Prices were Hammer 44, Whip 71, health 27 and oil 89. The third weapon slot was empty. The first purchase failed cleanly. After clearing 60 the bot returned at 23090 carrying 62, bought Hammer at 23319 and had 18 left.
- [A death followed by a win](replays/retry.keys) starts with the full slow 97cd attempt. The Worm killed Wick at 6102 with 165 wax. I switched to the precise player on the reroll, 4f88. He banked 82 and recovered 83 in 14. His permanent upgrade counts on reaching the Worm, Bell, Moth, Drain and Snuffer were **0, 2, 2, 2, 2**. He bought two health steps in 87 at the first opportunity, 60 then 240. The bank fell from 324 to 24 by 14099. In 90 at 36398 he carried 4 against prices 59, 95, 36 and 119. He bought nothing else. Credits at 57085. This is a measured purchase path, not an estimate of what most humans buy.
- The first death unlocks the cabinet flag in `knight_run.blood:3994–4001`. The Crossing offers the mirror at `knight.blood:7931–7947`. The cabinet shares the last rest stand with the forge at `knight.blood:8057–8070`. This delays the first health purchase beyond the wake-up described in `design/LEARN.md:42`.

## Ten slow attempts

Ten distinct title waits and seeds. The player updates its aim every 12 frames (201 ms), drops one random press from each group of three planned jumps, and never dashes. **231 of 697** jump presses missed, with incomplete groups at the ends. The dash timer stayed off in all ten replays. It tries the first open non-entry passage, drops through shelves or backs up when blocked, and stops on death, four seconds stationary or about 40 seconds in one room. It uses a few opening landmarks and gets no room-by-room route for Rootwell.

I counted one second standing still outside combat as a navigation fault, even if the player recovered. The last column lists each affected room and the frame of its first such pause. Eight routes also looped or stalled until the room timeout. These are faults in the navigation test, not proven game softlocks.

| Start / replay | Seed | Furthest room and outcome | First pause per room |
|---|---|---|---|
| [90](replays/slow90.keys) | c4cd | 1 Under the Stair, stalled 4890 | 96 at 2238 |
| [91](replays/slow91.keys) | 94cd | 4 Sinkhole, stalled 4759 | — |
| [93](replays/slow93.keys) | 04cd | 96 Great Hall, crawler killed him 2255 | — |
| [94](replays/slow94.keys) | b7cd | 1 Under the Stair, stalled 5158 | 1 at 4078 |
| [95](replays/slow95.keys) | b4cd | 9 Low Burrow, stalled 5147 | 96 at 2471, 9 at 4055 |
| [102](replays/slow102.keys) | b5cd | 9 Low Burrow, stalled 4950 | 9 at 2778 |
| [104](replays/slow104.keys) | d4cd | 9 Low Burrow, stalled 4700 | 9 at 2696 |
| [110](replays/slow110.keys) | 03cd | 7 Round the Trunk, stalled 4898 | — |
| [118](replays/slow118.keys) | d5cd | 1 Under the Stair, stalled 4990 | 1 at 4498 |
| [126](replays/slow126.keys) | 97cd | 15 Thorn Bed, Worm killed him 6102 | 96 at 2490, 6 at 3798 |

The pauses in Great Hall were all at (163,144), on the shelf above the exit floor. The Woodpile 6 pause was at (147,48). In Sinkhole the bot tried to descend through the central block. In Round the Trunk it jumped repeatedly beside the column.

- Opening, one death. Masks lost across the ten runs were Waking 4, Broken Hall 4, Needle Pit 37 and Great Hall 10.
- Rootwell, one death. Under the Stair 1, Rotten Floor 1, The Woodpile 2, Low Burrow 7, The Pit 3 and Thorn Bed 2. No later area reached.

## Other checks

- **Flare passed the exact overlap test.** [Hollow Tree 62](replays/shrine.keys) on c4cd. At 23550 Needles landed at (16,144), exactly on the gift. At 23564 Wick touched it at (17,144), the ability mask changed from 3 to 11 and Needles stayed put. He kept Pin and exited to 64 at 23618. See `knight.blood:3846–3856,3897–3898`.
- [Layout two](replays/layout2.keys) reached rest 88 after the Worm. [Three power cycles](replays/cycle.keys) in 84, 14 and 15 still led to credits at 54701. All 77 b4cd saves across 58 visits booted with matching bytes, rooms, quiet boss entries and movement. [Prize page](replays/prize.keys) on c4cd gave Whip in 88.
- Deliberate deaths on separate branches of the won b4cd battery returned control after 91 frames including a 12-frame pause on the death page. Each continued after power-off and recovered smoke. The deaths were [0 crawler](replays/death1.keys) at 685, [18 fly](replays/death2.keys) at 910, [35 lunger](replays/death3.keys) at 1046, [51 dropper](replays/death4.keys) at 1067 and [70 acolyte](replays/death5.keys) at 1074. Frames here start at each branch's boot.
- The three clean routes visited 71 distinct rooms. No crash, irrecoverable lock, wrong exit or sampled background mismatch. The Hall still played song 5 on this build, including b4cd room 69 at 43771 (`knight.blood:9704–9716`). The only gaps in monitored combat updates were three video frames each in 82 during relight, resuming at 54486, 51593 and 51437 in table order (`knight_bosses_late.blood:2210–2253`). Other seeds, every orientation, all frame timings and hardware remain unproven.

## Run from the repo root

```sh
work/playthrough/run --start 95 --record /tmp/wick.keys --saves --deaths
work/playthrough/run --start 90
work/playthrough/run --start 91
work/playthrough/run --cycle
work/playthrough/run --layout2
for n in 90 91 93 94 95 102 104 110 118 126; do
    work/playthrough/run --slow --start "$n" --record "/tmp/slow$n.keys"
done
work/playthrough/run --replay work/playthrough/replays/shrine.keys
work/playthrough/run --replay work/playthrough/replays/b4cd.keys work/playthrough/replays/death5.keys
```

The runner builds in a scratch directory. Set `ROM="$PWD/build/wick-knight"` for a matching .gbc and .sym pair. Regenerate on changed builds. The three campaign routes are tuned to the listed waits. Each tape holds physical buttons and durations, so `rb12` means Right and B for 12 frames, `5` releases everything, `s` means Start and `t` Select. On layout one, A slashes and B jumps. A `!` or a file boundary restarts from the cartridge battery. Only the five death suffixes need a preceding b4cd tape.
