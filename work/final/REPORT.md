# Wick finish check

Run from the repo root with Blood and PyBoy installed as in AGENTS.md.

```sh
work/final/check
```

The gate builds in a temporary directory, prints the ROM hashes and log directory, and exits nonzero on failure. Only a full run with fresh recordings can print FINISHED. Use `--points 14` to rehearse the campaign and saves, or `--quick` for a sample. Three emulator workers run by default. Use `--jobs N` to set the limit from 1 to 6, respecting the current machine's shared budget. The room solver and Blood tests run separately.

## Record or replay

```sh
~/.blood/bin/blood run
work/final/record build/wick-knight.gbc
work/final/check --points 14 --replay work/final/replays/pin.keys.gz
```

The recorder needs the matching symbols and source checkout. It prints the output directory, or takes one as a second argument. The gate runs the same recorder independently for each blade, then replays the results from blank batteries.

Each attempt starts at the title. Pin, whip and hammer start at waits of 90, 91 and 98 frames respectively. A death, missed manoeuvre, wrong loadout or already claimed seed advances the wait by three frames. Each role gets up to 16 attempts. The recorder prints and saves each winning seed, wait, attempt count and deaths alongside its tape. A failure exits nonzero.

The player reads game state and sends physical buttons. No rewinds, RAM edits or calls into game routines. The gate checks actual swings and gun use, boss visits, all four abilities, dawn and credits. The Pin run also checks the held blade on every frame and at every equip. Holding any other blade or firing a gun manually disqualifies it. Automatic finishers are allowed. Combat gaps on the replays fail point 5.

A supplied replay can be plain or gzipped, a path or `revision:path`. Repeat the flag for multiple tapes. Frame timing can change across builds, so use the bundled tapes only for the revision below.

## Beginner boss trials

Run `~/.wick-py/bin/python work/final/beginner.py` after building. Append one or more of `worm bell drain moth snuffer` to select fights. This separate measurement has no pass threshold.

Each boss gets 20 attempts, ten per orientation. The fixture sets up a boss arena with six masks, the level-one Pin and no oils. From there the controller only presses buttons. It tracks boss drawings and warning sounds 20–25 frames late. It sometimes slashes a tile too early. It attempts a roll on half the cues, jumps on a quarter and ignores the rest. Each fight ends on victory, death or a 9,000-frame timeout.

Hits per attempt count damaging events across wins and losses, before healing. Relighting masks can bring the count above six. Unanswered swings cross a visible boss part's bounds without damage or a parry. These are controller results. Human difficulty may differ.

## Rehearsal on 99268d0

Blood 0.0.23, PyBoy 2.9.1 CGB. Wick SHA-256 `b351d15271b5d413ac3b272733dcf6df0dc834806ffe5910c56c7a11c5e6fbee`.

The full gate passed all seven points in 952 seconds with three emulator workers, including the build, recording and independent replays. No reproducible game fault surfaced. The initial bank-fit test timed out at 30 seconds on the shared host. It now has a 180-second limit. All 72 Blood tests passed.

| Point | Evidence |
| --- | --- |
| 1. Contents | Three wins, all areas and abilities, nine blades, nine guns including Moth swarm and Dawn Bow, nine oils, six mirror choices and 18 pages. Passed 137 engine, 30 bow, 16 fists and 42 throw proofs. |
| 2. Reachability | 100 rooms, 192 orientations, plus 96 orientations with the reward positions read from the ROM. |
| 3. Generation | 10,000 seeds, 50,000 bosses, 40,000 forks, 60,000 side visits and at least two distinct offers per area. All 26,240 PyBoy comparison calls agreed. |
| 4. Saves and restarts | 253 cold boots over 176 campaign visits. Another 26 boots on the five death routes. Control returned in 91 frames in each area. The separate fixture covered 56 doors, 57 boots and 712 interrupted save prefixes and boundaries. |
| 5. Speed | Zero dropped updates over 155,592 measured frames. Longest sprite loss was two frames. The busiest rooms selected were 4, 22, 37, 53 and 78. No combat gaps in the winning tapes. |
| 6. Bosses | 28 scripted wins, 20 using openings alone. No missing warnings. The shortest warning was 26 frames. The Worm's openings lasted 90 frames, up to nine seconds apart. |
| 7. Old games | Both expected SHA-256 hashes matched. Wickfall matched all 73,000 frames on eight tapes. |

| Blade | Title wait | Seed | Attempts | Frames through return to Crossing | Visits | Worm fight | Worm hits taken |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Pin alone | 90 | 85cd | 1 | 46,757 | 58 | 1,903 frames | 0 |
| Thorn whip | 91 | 34cd | 1 | 45,968 | 60 | 2,244 frames | 0 |
| Bell hammer | 98 | 33cd | 1 | 45,581 | 58 | 2,660 frames | 0 |

All three started with the Pin. The whip and hammer came from their bosses. The Pin tape used the Pin for all 1,317 swings and never fired a gun by input. The game automatically fires on a finisher, which happened 41 times. The other tapes logged 719 whip swings and 393 hammer swings.

None of these three routes died. While choosing routes, start 92 died on spikes in Clock Teeth (20) and start 95 died to a hopper in Drowned Stair (45). Start 93 won with the hammer but repeated the Pin seed. The earlier player missed the wings in Dry Fountain (44) by walking into the stone above them. The player now drops through the nearby shelf first. The controller reads game state, so these results say little about human difficulty.

## What the checks cover

- At each save the replay captures battery bytes, the saved state and the map. The saved rooms must match the route. Each copy cold-boots, presses Continue and checks the loaded state and the playable room. Five branches of the won battery take the shortcuts, die, restart, move left and reboot again. The separate death fixtures also check lost wax and equipment. Power cuts cover both save slots and the counter wrap.
- The seed walk executes the linked run bank, comparing carry and state against PyBoy on the first 320 seeds. It takes both forks and visible side trips and counts distinct guaranteed weapons on the common path. The old filter dropped Wax fists (17), reporting 8,374 false failures.
- The speed test uses the actual species from the most crowded rooms. It groups them together, sustains health and glow, and varies timing, gear, flares and shots in flight. It reads OAM and sprite pixels on every measured LCD frame. This is a pressure test. The independent campaigns use normal combat.
- Boss tests cover both orientations, warning times, visible threats, openings and scripted wins. These are controlled fights. The campaign recordings separately verify that physical controls suffice.
