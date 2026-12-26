# Wick cartridge playthrough

**Three seeds beat the Thorn Worm and lit Rootwell by controller alone. All three got stuck in the first rest room.** With five doorway assists per run, all three beat all five bosses, saw credits and returned to the Crossing. Each assist moved Wick 15 pixels inward from a solid doorway. No health, inventory, RNG or progression edits.

Tested game commit `69db334` with Blood 0.0.23 and PyBoy in CGB mode, rendering and sound on. ROM SHA-256 `1ccc7646279df1ec8f30366a511cd68c27fbbd102380b45897b86a6f9bb8101c`.

## Run from the repo root

```sh
work/playthrough/run
work/playthrough/run --cycle --saves
work/playthrough/run --assist --saves --deaths --record /tmp/wick.keys
work/playthrough/run --replay work/playthrough/replays/stuck-88.keys
work/playthrough/run --assist --replay work/playthrough/replays/ending.keys --deaths --saves
```

The runner builds in a temporary directory. Set `ROM="$PWD/build/wick-knight"` to reuse a matching .gbc and .sym pair. Use a fresh run on changed builds. The first two commands exit nonzero at the trap on this build. A replay stops at its last frame. Input tokens give physical buttons and a frame count (`rb12` holds Right and B for 12 frames, `5` releases everything). A is slash, B is jump, s is Start, t is Select. `!` power cycles through battery RAM only. Position edits start with `@` and require `--assist`.

| Route from blank SRAM | First stuck frame and room | Controller replay | Assisted return frame |
|---|---|---|---|
| b4cd | 11105 in 88 at (1,128) | [stuck-88](replays/stuck-88.keys) | 64613 |
| df08 via `--retry 40` | 12379 in 87 at (1,160) | [stuck-87](replays/stuck-87.keys) | 69358 |
| 2609 via `--retry 48` | 13217 in 88 at (239,128) | [mirror-88](replays/mirror-88.keys) | 72021 |

Retry waits in room 0 before a real death. The first death banked 60 wax and left 31 in smoke from a purse of 62. The [ending tape](replays/ending.keys) uses b4cd. Its five edits are in rooms 88, 87, 51, 88 and 87, in that order. Adding `--deaths` reboots the won battery independently for each area. Only Mothwood needs additional assists, once entering room 51 each way.

## Findings in player impact order

1. **Progress and reload blocked.** Use any controller replay above. After 227 frames of running, jumping, rolling and attacking, Wick is still in the same cell. Rest has no back edge and neither does the first node of an area. The engine shuts that cell, spawns him inside it and rejects his first step. Garden Gate 51 does the same at frame 22572 on the ending tape. See `knight_run.blood:1927–1931,2674` and `knight.blood:2017–2021,7330,4212–4215`. The 77 cold boots on b4cd matched saved bytes and rooms across 58 visits, including silent boss entries. Eight boots in 87, 88 and 51 failed the movement check. Switching off and continuing in 84, 14 and 15 worked without assistance.
2. **Empty ambushes and free rewards, pending creatures.** On the ending tape, b4cd rooms 60, 61 and 80 clear without an enemy at frames 23934, 24739 and 47596. The first two pay 15 wax each. Room 79 also clears empty on a9c1 in the Hall death test. Unmatched wave letters become zero in `knight_rooms.blood:500–502`. See `knight_pool.blood:1118,1134,1427,1443`. Shrines 13, 44 and 62 also had no defenders.
3. **Boss weapons missing, pending weapons.** On b4cd the first four bosses in 15, 32, 66 and 48 pay wax but leave no signature weapon. Replay through frame 10563 for the Worm. The weapon set in `knight.blood:383` excludes the boss IDs in `knight_run.blood:245–249`. The drop check rejects them at `knight_run.blood:3749–3751,3798–3799`.
4. **Restart exceeds two seconds.** The [first death](replays/first-death.keys) on b4cd in room 0 loses its last mask at frame 3305. The first rightward pixel in 84 is at 3448, 143 frames later. All five boss trials took 131 frames from zero masks to first movement, about 2.19 seconds. The fixed waits alone take 36 and 80 frames before loading and fading back in. See `knight.blood:9096,9125,9129`.
5. **Shared boss music and Hall music.** The ending tape plays song 5 for rooms 15, 32, 66 and 48 and for ordinary Hall rooms starting in 69 at frame 46546. See `knight.blood:433,9053`, `knight_music.blood:5` and the Snuffer override in `knight_bosses_late.blood:26`. Waiting and victory were quiet. The Snuffer used 6, silence, 8 and the ending cues.

## Recovery and limits

Each boss trial started on a9c1. Lamps, abilities and bank persisted. The shelf recorded the death, the seed changed, masks refilled and carried wax, oils, glow and equipment reset. The smoke held the old equipment bytes and returned the full wax amount.

| Death room | Return seed | Lamp room | Wax returned |
|---|---|---|---|
| 15 | ed08 | 14 | 44 |
| 32 | 9527 | 31 | 30 |
| 48 | 74eb | 47 | 3 |
| 66 | f2aa | 65 | 30 |
| 82 | 6f94 | 81 | 15 |

On ed08 the bot doubled back from 10 to shop 90, bought a Match spear for 25, checked the slot and balance and picked its Pin back up. On f2aa it recovered the level III Match spear from smoke.

No wrong destination or out-of-bounds movement was observed. The 69 sampled backgrounds matched VRAM tile and attribute banks with no obvious visual corruption. Each ending had one three-frame gap between updates in 82 during the blackout transition (b4cd frame 63429, `knight_bosses_late.blood:2114–2145`). No sustained combat slowdown was observed.

These routes do not establish an unaided ending, every room or mirror, every save location, wall cling or Flare paths, final menus, all rewards, hardware sprite limits or audio quality. Combat and routes will need retesting when the remaining creatures, weapons and rooms land.
