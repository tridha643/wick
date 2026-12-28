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

The recorder writes all five tapes. Pass an output directory and optional tape names to select runs. Use matching symbols and sources. Each retry adds five frames to the title wait, up to 16 attempts per tape. The full gate records the three original blades. Supply other routes with repeated `--replay` flags.

To check all five against an existing build with two workers, run

```sh
export WORK="$PWD" PYTHONPATH=work/playthrough:work/engine/tools:tools
printf '%s\n' work/final/replays/*.keys.gz | xargs -n1 -P2 ~/.wick-py/bin/python work/final/replay.py --deaths
```

The controller reads state and presses buttons. No rewinds, RAM edits or calls into game routines. Replay checks the title, all five bosses, four abilities, dawn, credits and return to the Crossing. The named blade must swing against the Snuffer. Pin tapes reject other blades and manual gunfire, including mid-frame equips. Automatic finishers are allowed.

## Beginner boss trials

Run `~/.wick-py/bin/python work/final/beginner.py` after building. Append one or more of `worm bell drain moth snuffer` to select fights. This separate measurement has no pass threshold.

Each boss gets 20 attempts, ten per orientation. The fixture sets up a boss arena with six masks, the level-one Pin and no oils. From there the controller only presses buttons. It tracks boss drawings and warning sounds 20–25 frames late. It sometimes slashes a tile too early. It attempts a roll on half the cues, jumps on a quarter and ignores the rest. Each fight ends on victory, death or a 9,000-frame timeout.

Hits per attempt count damaging events across wins and losses, before healing. Relighting masks can bring the count above six. Unanswered swings cross a visible boss part's bounds without damage or a parry. These are controller results. Human difficulty may differ.

## Campaigns on 18f27f3

Blood 0.0.23, PyBoy 2.9.1 CGB. Wick SHA-256 `7bda0bf0ccaa76ab1a6b73693919993c8424fdb0dbb0bdf61000b125e0a37151`.

| Tape | Blade | Night | Wait | Seed | Tries | Frames to Crossing |
| --- | --- | --- | ---: | --- | ---: | ---: |
| pin | Pin alone | Normal | 110 | d4cd | 5 | 60,289 |
| whip | Thorn whip | Normal | 146 | 84cd | 6 | 57,203 |
| hammer | Rocket hammer | Normal | 111 | 84cd | 3 | 60,472 |
| night1 | Pin alone | Colder 1 | 192 | d4cd | 1 | 66,806 |
| forge | Pin + Wave | Normal | 132 | 85cd | 1 | 57,057 |

All five were recorded from scratch on the build with bigger health pools. A win takes about a quarter longer than on a740bfa. Lost tries ended in rooms 20, 26, 28, 61 and 80, or picked up another weapon.

All five wins took 60 visits with zero deaths, including two fights with the Shade. On the pin tape, the Pin made 1,839 swings and triggered 36 automatic finishers. The whip and hammer made 1,043 and 600 swings. A on the first Crossing map selected night 1 before any win. After victory, a cold Continue let A cycle from 1 to 2, Normal and back to 1. Wave was cast 29 times against the Snuffer.

## Checks

The five replays covered 301,827 frames without a soft lock or missed combat update. No creature, boss part, hero or held weapon disappeared for more than two successive pictures in a fight, apart from the exceptions below. Points 2, 3, 5, 6 and 7 and the weapon checks were rerun on 18f27f3. The separate save fixture in point 4 is from 784ea7e.

| Point | Evidence |
| --- | --- |
| 2. Reachability | 100 rooms in 192 orientations. The ROM reward positions passed in 96 rooms including mirrors. |
| 3. Generation | 10,000 seeds, 50,000 bosses, 40,000 forks, 60,000 side visits and at least two distinct offers per area. All 26,880 PyBoy comparison calls agreed. |
| 4. Saves and restarts | 441 cold boots over 300 visits, plus 130 boots across 25 shortcut deaths. Control returned in 91 frames each time. The separate fixture covered 56 doors, 57 boots and 712 interrupted save prefixes and boundaries across both slots and counter wrap. |
| 6. Bosses | All 20 checks passed across both orientations, covering warnings, on-screen threats, scripted wins and wins using openings alone. |
| 7. Old games | Both SHA-256 hashes matched. Wickfall matched all 73,000 frames on eight tapes. |

Every cold Continue checks state, room and map. From each won battery, five branches take shortcuts, die, restart, move left and reboot.

Accepted exceptions
- Lamp saves took one extra LCD frame and the Moth’s death took one or two. Neither interrupted a fight.
- In room 82 the two background lamp flames give way to the fight. The longest loss was 75 frames on the hammer tape (ending at 52,558).
- The Rocket hammer fills most of a line. The haft and the gun in his other hand waited up to 16 frames, and goods in a room without enemies up to 18.
- The hammer tape misses the two-picture limit once. A creature in room 62 was hidden for three pictures at frame 33,471, so `replay.py` still fails on that tape after every other check passes.
- One joint of the beaten Thorn worm misses the frozen picture of the last hit and the two after it, behind the slash.
- In the Shade's hall a cold Continue clears the last room's other exits and signs. The hall has one way on and doesn't use them.

Repeated pictures during post-kill slow motion count once. Hit stop counts every frame.
