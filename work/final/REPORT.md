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

## Campaigns on b328e11

Blood 0.0.23, PyBoy 2.9.1 CGB. Wick SHA-256 `d60112b26636fd0741c6c70c832803fafa40d39215479ba4ee36247698d3a729`.

| Tape | Blade | Night | Wait | Seed | Tries | Frames to Crossing | First death on old tape |
| --- | --- | --- | ---: | --- | ---: | ---: | --- |
| pin | Pin alone | Normal | 90 | 84cd | 3 | 47,318 | 66, Moth |
| whip | Thorn whip | Normal | 121 | 87cd | 2 | 46,600 | 61, tough dropper |
| hammer | Bell hammer | Normal | 101 | c4cd | 3 | 43,438 | 66, terrain |
| night1 | Pin alone | Colder 1 | 192 | d4cd | 2 | 54,015 | 62, dropper |
| forge | Pin + Wave | Normal | 132 | 85cd | 1 | 43,028 | None |

Tries include the old tape. The Moth changed attacks on Pin, the air dash continued after a kill on night 1, and whip and hammer entered room 61 a frame later. Two retries stopped early. Pin swapped weapons in 44 and hammer backtracked in 45.

All five wins took 58 visits with zero deaths. The Pin made 1,343 swings and triggered 30 automatic finishers on Normal. The whip and hammer made 822 and 443 swings. A on the first Crossing map selected night 1 before any win. After victory, a cold Continue let A cycle from 1 to 2, Normal and back to 1. Wave was forged at the third rest and cast 17 times against the Snuffer.

## Checks

The five replays covered 234,399 frames without a soft lock or missed combat update. No creature, boss part, hero or held weapon disappeared for more than two successive pictures. Point 4 and both old ROM hashes were checked on b328e11. Other results below are from 784ea7e.

| Point | Evidence |
| --- | --- |
| 2. Reachability | 100 rooms in 192 orientations. The ROM reward positions passed in 96 rooms including mirrors. |
| 3. Generation | 10,000 seeds, 50,000 bosses, 40,000 forks, 60,000 side visits and at least two distinct offers per area. All 26,240 PyBoy comparison calls agreed. |
| 4. Saves and restarts | 420 cold boots over 290 visits, plus 130 boots across 25 shortcut deaths. Control returned in 91 frames each time. The separate fixture covered 56 doors, 57 boots and 712 interrupted save prefixes and boundaries across both slots and counter wrap. |
| 6. Bosses | All 20 checks passed across both orientations, covering warnings, on-screen threats, scripted wins and wins using openings alone. |
| 7. Old games | Both SHA-256 hashes matched. Wickfall matched all 73,000 frames on eight tapes. |

Every cold Continue checks state, room and map. From each won battery, five branches take shortcuts, die, restart, move left and reboot.

Accepted exceptions
- Lamp saves took one extra LCD frame and the Moth’s death took one or two. Neither interrupted a fight.
- In room 82 the two background lamp flames give way to the fight. The longest loss was 17 frames on the whip tape (43,587–43,603).

Repeated pictures during post-kill slow motion count once. Hit stop counts every frame.
