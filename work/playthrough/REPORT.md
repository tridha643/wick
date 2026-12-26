# Three trips to dawn

**All three empty cartridges reached credits and returned to the Crossing.** No deaths, power cycles, memory edits or assists in those runs. The bot used Pin and Spark throughout. Across the three routes it visited 71 distinct room IDs. The former traps in 87, 88 and 51 all let Wick through.

Tested game commit `c03a51c` with Blood 0.0.23 and PyBoy in CGB mode, rendering and sound on. ROM SHA-256 `c38af81394b860f1763bcedddbcaec9b8d2273c7310e215e04e38d0d1806ed57`.

## Findings in player impact order

1. **A weapon can block the mandatory shrine reward.** [Replay](replays/shrine.keys) on b4cd, Hollow Tree 62. At frame 24470 Needles lands exactly on Flare at (112,96). Up swaps the Pin and Needles three times. At 24720 the ability mask is still 3 and the left exit still needs 8. Both actors have the same pickup bounds. The first consumes Up and keeps its place when swapped. See `knight.blood:3757–3765,3795–3801,7802–7806`. The tape walks right to 60 and back. The loose weapon disappears and Up works by 25019, mask 11 and lock 0. Powering off at 24720 and continuing also worked. This can look like a dead end.
2. **The Hall plays the Worm song.** [b4cd](replays/b4cd.keys) room 69 at 44597 through room 81 at 47626. The engine passes area 5 straight to song 5. See `knight.blood:9237–9243,9250–9262` and `knight_music.blood:4–11`. The four early arenas also share song 5, rest keeps the last area's music, and dawn and credits use 11. The new tracks are pending per `design/INTERFACE.md:11–17`. Arena entry was quiet, music started with the lock, and wins stopped it. In 82 on b4cd the Snuffer track stopped at 54735, the lamp cue ran from 55112 to 55125, then silence until the ending music at 55732.
3. **One three-frame pause in each final fight.** Room 82 resumes at 55112 on [b4cd](replays/b4cd.keys), 54774 on [c4cd](replays/c4cd.keys), 52049 on [94cd](replays/94cd.keys). Three intervening video frames without an `after_vblank` update, about 50 ms during the scripted relight. The room rebuild sits between waits in `knight_bosses_late.blood:2210–2253`. No other gaps measured during ambushes or active boss phases.

No crash, unrecoverable lock, wrong exit, out-of-bounds position, unwinnable fight or trapped page observed. Sampled CGB background tiles and attributes matched engine maps. I inspected 69 rendered room and boss samples on b4cd. No obvious corruption or wholly silent ordinary room. This doesn't test every sprite, audio channel or frame, every seed or hardware.

## Route timings and economy

Entries give elapsed video frames and minutes at 59.73 Hz. Areas run from first entry to the next rest room, or to credits in the Hall. Totals include title, opening and time spent in rest rooms.

| Area | [b4cd](replays/b4cd.keys) | [c4cd](replays/c4cd.keys) | [94cd](replays/94cd.keys) |
|---|---:|---:|---:|
| Rootwell | 8316 / 2.32 | 8601 / 2.40 | 7861 / 2.19 |
| Belfry | 9219 / 2.57 | 9375 / 2.62 | 11948 / 3.33 |
| Mothwood | 11858 / 3.31 | 11809 / 3.30 | 10143 / 2.83 |
| Cistern | 11118 / 3.10 | 10359 / 2.89 | 10018 / 2.80 |
| Hall | 11564 / 3.23 | 11738 / 3.28 | 9139 / 2.55 |
| First credits frame / total minutes | 56126 / 15.66 | 55789 / 15.57 | 53155 / 14.83 |
| Back in 84 | 56224 | 55887 | 53253 |
| Gross purse gains / final bank | 709 / 1032 | 765 / 1151 | 658 / 895 |

Purse gains sum positive changes in carried wax. The bank also includes conversions. The [shop trip](replays/shop.keys) shows the difference. On c4cd Wick enters the Loft 91 at 22380 with 496 banked and only 2 spendable. Hammer costs 44, Whip 71, health 27 and oil 89. The third weapon slot is empty. The first attempt leaves stock and wax intact. Return after clearing 60 and he has 121 at 24351. A buys Hammer for 44 at 24580, leaving 77 and the Pin on the floor. On the [prize trip](replays/prize.keys), room 88 opens page 10 at 21326 and drops Whip at 21347. Wick equips it by 21393.

Across the three winning routes the floor offered Pin, Needles, Match, Whip, Hammer, Scatter, Jet and Moths. The four pre-Hall bosses dropped Whip, Hammer, Moths and Jet in route order. Oil choices opened page 8. The bot often needed the lamp heal. On b4cd it reached one mask in Mothwood 61 and Hall 80. A separate [failed reload route](replays/hopper.keys) got killed by a hopper at 39879 in Flooded Cellar 46 after earlier hits from a tough shield bearer and hopper. The winning runs are selected routes, not a death-rate estimate.

## Death and Continue

Each branch starts with a fresh boot of the won b4cd battery, seed d8c1, then dies on purpose. Frame numbers below are local to the branch. The death page appeared 48 frames after the lethal hit. With 12 frames to read it before pressing A, the first leftward pixel in the Crossing came at **91 frames** after death, about 1.52 s. The page waits for input.

| Branch | Lethal room and creature | Death frame | New seed | Smoke room / recovery frame |
|---|---|---:|---|---:|
| [Rootwell](replays/death1.keys) | 0 crawler | 776 | ca7e | 14 / 4537 |
| [Belfry](replays/death2.keys) | 18 fly | 1016 | 306f | 31 / 8582 |
| [Cistern](replays/death3.keys) | 35 lunger | 1223 | a4b0 | 47 / 7809 |
| [Mothwood](replays/death4.keys) | 51 dropper | 1273 | 336d | 65 / 8221 |
| [Hall](replays/death5.keys) | 72 shield bearer | 861 | b709 | 81 / 4561 |

All five kept lamps, abilities and 1032 banked wax. The shelf recorded the lost room. Masks refilled, oils and glow cleared, both hands reset. A second power cycle and Continue preserved smoke and its gear record. All five reached and defeated it. These five purses were empty and the weapons were starters. Upgraded weapon restoration is unproven.

The [first-death trip](replays/first-death.keys) checks a positive purse on b4cd. Spikes in 0 killed Wick at 3476 carrying 71. He banked the minimum 60 and smoke held 36. After switching off and continuing, he beat it in 14 on 7ee8 at 7023. The purse rose from 68 to 104.

Every one of 77 saves over 58 visits on b4cd cold-booted with matching bytes and room, quiet arena entry and working controls. A [separate run](replays/cycle.keys) switched off in the Crossing 84 at 2780, Quiet Hollow 14 at 6285 and Thorn Bed 15 at 6668, then reached credits at 57947. [Layout two](replays/layout2.keys) switched via pause, beat the Worm, lit Rootwell and reached 88 at 10170.

## Reproduce from the repo root

```sh
work/playthrough/run --start 95 --deaths --saves --record "${TMPDIR:-$HOME}/wick.keys"
work/playthrough/run --start 90
work/playthrough/run --start 91
work/playthrough/run --layout2
work/playthrough/run --cycle
work/playthrough/run --replay work/playthrough/replays/shrine.keys
work/playthrough/run --replay work/playthrough/replays/b4cd.keys work/playthrough/replays/death5.keys
```

The runner builds in a temporary directory. Set `ROM="$PWD/build/wick-knight"` to use a matching .gbc and .sym pair. On a changed ROM regenerate the route and check the log. The three tested waits before Start on New are 95, 90 and 91. Use the default 95 for the optional trials. The route is tuned to those rolls.

Replays use physical buttons. `rb12` means Right and B for 12 frames, `5` releases everything, `s` is Start and `t` is Select. A slashes and B jumps on layout one. `!` and the gap between files each restart from cartridge RAM alone. Only the five death branches require a preceding b4cd tape. Replay prints the final state and stops at the last input. The live route checks outcomes as it goes.
