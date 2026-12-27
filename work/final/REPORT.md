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

## Final run on b4673b8

Blood 0.0.23, PyBoy 2.9.1 CGB. Wick SHA-256 `086aab15f8af800825cd668219f6e935bf7ae5b529241b81a876adf27d484fcb`.

The full gate passed all seven points in 574 seconds with five emulator workers, including the build, recording and independent replays.

| Point | Evidence |
| --- | --- |
| 1. Contents | Three wins, all areas and abilities, nine blades, nine guns including Moth swarm and Dawn Bow, nine oils, six mirror choices and 18 pages. Passed 137 engine and 30 bow proofs, the fists and throw proofs, 72 Blood tests and 2,557 bank calls. |
| 2. Reachability | 100 rooms, 192 orientations, plus the reward positions read from the ROM for 96 rooms and their mirrors. |
| 3. Generation | 10,000 seeds, 50,000 bosses, 40,000 forks, 60,000 side visits and at least two distinct offers per area. All 26,240 PyBoy comparison calls agreed. |
| 4. Saves and restarts | 252 cold boots over 174 campaign visits. Another 26 boots on the five death routes. Control returned within 91 frames in each area. The separate fixture covered 56 doors, 57 boots and 712 interrupted save prefixes and boundaries. |
| 5. Speed | Zero dropped updates over 653,400 measured frames, covering 4,225 moments in every room with a fight. Longest sprite loss was two frames. No combat gaps in the winning tapes. |
| 6. Bosses | Every boss beaten, and beaten again using openings alone. No missing warnings. |
| 7. Old games | Both expected SHA-256 hashes matched. Wickfall matched all 73,000 frames on eight tapes. |

| Blade | Title wait | Seed | Attempts | Frames through return to Crossing | Visits |
| --- | ---: | --- | ---: | ---: | ---: |
| Pin alone | 93 | 84cd | 2 | 45,096 | 58 |
| Thorn whip | 97 | 85cd | 3 | 45,943 | 58 |
| Bell hammer | 116 | 15cd | 7 | 43,810 | 58 |

All three started with the Pin. The whip and hammer came from their bosses. The Pin tape used the Pin for all 1,253 swings and never fired a gun by input. The game fires by itself on a finisher, which happened 26 times. The other tapes logged 771 whip swings and 449 hammer swings.

None of the winning routes died. Discarded attempts died five times in room 80 and twice in room 20. The controller reads game state, so these results say little about human difficulty.

## What the checks cover

- At each save the replay captures battery bytes, the saved state and the map. The saved rooms must match the route. Each copy cold-boots, presses Continue and checks the loaded state and the playable room. Five branches of the won battery take the shortcuts, die, restart, move left and reboot again. The separate death fixtures also check lost wax and equipment. Power cuts cover both save slots and the counter wrap.
- The seed walk executes the linked run bank, comparing carry and state against PyBoy on the first 320 seeds. It takes both forks and visible side trips and counts distinct guaranteed weapons on the common path. The old filter dropped Wax fists (17), reporting 8,374 false failures.
- The speed test uses the actual species from the most crowded rooms. It groups them together, sustains health and glow, and varies timing, gear, flares and shots in flight. It reads OAM and sprite pixels on every measured LCD frame. This is a pressure test. The independent campaigns use normal combat.
- Boss tests cover both orientations, warning times, visible threats, openings and scripted wins. These are controlled fights. The campaign recordings separately verify that physical controls suffice.
