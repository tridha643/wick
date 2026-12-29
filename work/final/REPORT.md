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

## Campaigns

Blood 0.0.23, PyBoy 2.9.1 CGB. Wick SHA-256 `8cdbdf8c5b5e0feca14bf781f3850b5115fc2b3dc8166836371cd6c5c932c3b7`. The tapes were recorded two builds before it (`fb1e3dc1…`) and all five replay to the end on this one.

| Tape | Blade | Night | Wait | Seed | Tries | Frames to Crossing |
| --- | --- | --- | ---: | --- | ---: | ---: |
| pin | Pin alone | Normal | 90 | 84cd | 1 | 57,659 |
| whip | Thorn whip | Normal | 156 | 83cd | 8 | 57,329 |
| hammer | Rocket hammer | Normal | 121 | 87cd | 5 | 59,531 |
| night1 | Pin alone | Colder 1 | 217 | 37cd | 6 | 71,979 |
| forge | Pin + Wave | Normal | 142 | 84cd | 3 | 57,327 |

All five were recorded from scratch after normal enemies lost some health and the Match spear got its new moves, on a build that differs from this one only in whose turn it is to be drawn first beside the Dawn bow. All five replay on this one. Lost tries ended in rooms 28, 42, 46, 62, 63, 75, 77 and 80, missed a landing, or picked up another weapon.

All five wins took 60 visits with zero deaths, including two fights with the Shade. On the pin tape, the Pin made 1,752 swings and triggered 43 automatic finishers. The whip and hammer made 1,016 and 607 swings. A on the first Crossing map selected night 1 before any win. After victory, a cold Continue let A cycle from 1 to 2, Normal and back to 1. Wave was cast 31 times against the Snuffer.

## Checks

The five replays covered 303,825 frames without a soft lock or missed combat update. No creature, boss part, hero or held weapon disappeared for more than two successive pictures in a fight, and no goods in any room, apart from the exceptions below. Points 2, 3, 5, 6 and 7 and the weapon checks were rerun on this build. The separate save fixture in point 4 is from 784ea7e.

| Point | Evidence |
| --- | --- |
| 2. Reachability | 100 rooms in 192 orientations. The ROM reward positions passed in 96 rooms including mirrors. |
| 3. Generation | 10,000 seeds, 50,000 bosses, 40,000 forks, 60,000 side visits and at least two distinct offers per area. All 26,880 PyBoy comparison calls agreed. |
| 4. Saves and restarts | 442 cold boots over 300 visits, plus 130 boots across 25 shortcut deaths. Control returned in 91 frames each time. The separate fixture covered 56 doors, 57 boots and 712 interrupted save prefixes and boundaries across both slots and counter wrap. |
| 6. Bosses | All 20 checks passed across both orientations, covering warnings, on-screen threats, scripted wins and wins using openings alone. |
| 7. Old games | Both SHA-256 hashes matched. Wickfall matched all 73,000 frames on eight tapes. |

Every cold Continue checks state, room and map. From each won battery, five branches take shortcuts, die, restart, move left and reboot.

Accepted exceptions
- Lamp saves took one extra LCD frame and the Moth’s death took one or two. Neither interrupted a fight.
- The fire of the Rocket hammer gives way to goods, creatures and bosses on purpose. It was gone for 26 pictures at the longest.
- Beside the Snuffer the hammer needs more sprites than the console has. No part of him is gone for more than two pictures, but they shimmer.
- One part of the Thorn worm can be gone for three pictures while the worm is dying. The fight is over by then.
- In the Shade's hall a cold Continue clears the last room's other exits and signs. The hall has one way on and doesn't use them.

Video memory
- PyBoy lets writes to video memory through after the blank. The console drops them, and so do SameBoy and Gambatte, so a picture that's whole in PyBoy can flicker everywhere else. The Match spear's did, from level III up. Anything new that paints in the blank should be looked at in one of those two as well.
- On SameBoy, all 18 weapons at levels I, III, V and VII lose no write in 1,040 frames each. The Match spear beside each gun loses one in 16,200 frames, and the next frame puts it right.

Repeated pictures during post-kill slow motion count once. A sprite with one or two columns on the screen doesn't count. Hit stop counts every frame.
