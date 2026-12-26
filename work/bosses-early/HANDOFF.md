# Worm, bell, drain, and the boss rig

**All three fights are finished, proven and installed** in the root `knight_bosses.blood` (worm, bell, drain, and the husk, which the engine's own proofs use). `knight_rig.blood` is unchanged. GIFs from the real ROM: `art/fight_worm.gif`, `fight_bell.gif`, `fight_drain.gif`.

You own `knight_bosses.blood`, `knight_rig.blood` and this folder. The late bosses use the rig too, so don't change what it does without a strong reason.

## The standing rules
- A great fight is learned by losing once and won by staying close. Every attack has its own pose and warning sound on the same frame, at least 24 frames before it hurts. Nothing hits from off screen, nothing is unavoidable, no attack comes three times running.
- One opening per boss, about 70 frames, round again within about 10 seconds. It uses the area's lesson, but the boss can be beaten without it.
- Below half health it's faster and changes one thing. 60 to 90 seconds with the starting weapons.
- The view is 160x144. Boss health is 3 lines on the top edge. No banner, no window layer.
- Memory CD00 to CEFF is the rig's, in boss fights only.

## Build and prove
```
export WORK=$(mktemp -d)            # private scratch build
./build.sh "$(git rev-parse --show-toplevel)"          # copies its sources to $WORK, adds these bosses, builds, checks banks. Never writes to the project
cd tests; PY=~/.wick-py/bin/python
$PY bossproofs.py worm               # all of them, 3 emulators by default, about 30 s a boss
$PY bossproofs.py drain sprites timing     # just some
$PY win.py bell                      # 12 scripted wins: time, hits taken, damage by state
HITS=150 $PY win.py bell             # the same with another health, without building
$PY look.py drain 512 8 OUT.png [flip] [low] [state]    # a strip of the fight, from where a state begins
$PY gif.py drain OUT.gif [flip] [x] [seed]              # true speed: every third frame for 50 ms
$PY death.py drain 6                 # death.png under TMPDIR (system temp by default)
```
To install, copy `$WORK/knight_bosses.blood` over the project's. Then the engine's `proofs.py` and `banks.py`.

`src/`: `head.blood` (health, `choose`), `worm.blood`, `bell.blood`, `drain.blood`, `rig.blood`, `husk_original.blood`, `join.py`. A boss file is its row, a line `//ROW`, then its code. Write `rig.`; `join.py` expands it.

## Measured on 26 December, on the Linux machine, with the new weapon order
Full output in `results/`. Worm 10 of 10, bell 10 of 10, drain 12 of 12. The engine's 69 of 69, 971 calls checked and 0 wrong, `blood test` 61 of 61. The two old games build byte for byte.

| | Worm | Bell | Drain |
|---|---|---|---|
| Health, in plain hits | 118 | 165 | 330 |
| Warning before it hurts | 26 to 46 frames | 40 to 50 | 32 to 49 |
| Hits taken with only roll and jump, 8 runs of 3000 frames | 0 | 0 (flies removed) | 0 |
| Scripted wins, 12 runs | 68 to 73 s | 70 to 87 s | 63 to 80 s |
| Opening | 70 frames, at most 9.3 s apart | 70, at most 8.3 s | 70, then 66 more with the head out, at most 6.6 s |
| Boss sprites, of 24 | 20 | 24 | 24 |
| Think and draw, mean and worst | 16 and 32 lines (46 once, in the entrance) | 19 and 35 | 17 and 32 |
| Busiest crammed frame, of 154 lines | 137, none missed | 150, none missed | 149, none missed |

- `answers`, new, for all three: a slash into the plough, the swing or the arm stops it, costs him nothing and leaves it soft; a slash downwards bounces. The boss's soft and bronze parts were tried once they had settled, 6 drops each way round.
- `room_restored` now also runs below half health, so it covers the flood.
- Drain only: `background` (the mouth changes whole, in its own colours, on every frame) and `ways_past_the_arm`.
- **Bell, changed:** below half it lies tipped for 86 frames, not 56. Its second waves were still running through the opening, so a slam only paid 4 damage and wins ran from 51 to 96 s. Health went from 100 to 165 to match.

## How the drain works
- **The arm** (`arm_sweep`) starts at the edge of the picture farther from him and scrapes to the far wall at 4 pixels a frame, 5 below half. It follows the floor: `drain_reach` swaps the pose over the pools. Jump it, roll through it, or slash it. Ledges and shelves are above it. Hard against the island in a pool a plain jump isn't enough, so roll.
- **The fist** (`arm_slam`) follows him, makes up its mind 12 or 13 frames ahead, and sticks for 70 frames. `YIELDS` damage to that hand drags the head out towards him, soft and taking double.
- **The breath** (`inhale`) pulls half a pixel a frame for 84 frames, and lifts him to the head once he's within 18 of the middle. The head is soft then, a fair risk.
- **The hands on the rim are always soft**, so there's always something to hit.
- **The water** rises in two steps once it's below half. Dry: two low ledges and two shelves. FULL.md says two ledges; I kept the four, as the shelves are where the breath and the fist reach.
- **Where the engine's flood routine goes:** everything under "The water" in `drain.blood` (`tides`, `tide_rows`, `tide_row`) and the two calls to it, `drain_tide` in `drain_think` and `drain_ebb` in `drain_draw`, plus `drain_fill` in `drain_over`. It has to fill cells 0x81 to 0x8E, draw tile rows 16 to 18, put water behind him over the pools and in front of him on the banks, and take it all back.

## When damage goes to quarters
All in `head.blood`, under "how much they take":
1. `WHOLE` from 1 to 4. The drain's `YIELDS` follows it.
2. `WORM_HITS`, `BELL_HITS`, `DRAIN_HITS` times 4, **only if** the engine doesn't multiply a row's `hits` itself. B1's design says it does (`run_hits`).
3. Openings double B with one shift. A single blow of 128 or more before that wraps. The Pin's heaviest critical would be 32, so there's room, but cap it if weapon levels get there.
4. Run `win.py` for all three again.

## Traps
- **The rig's labels share the boss's name.** `N_send`, `N_draws`, `N_box`, `N_whole`, `N_path` and so on are taken, and a second label of the same name silently wins. A `drain_send` of mine once stopped every picture.
- A boss with more than 8 parts needs `rank`, and then `part_hit` is the place in `rank`, not the part.
- **Tile numbers change when a room gets a boss.** Read them from the room, as `D_WATER` does.
- **Same bank only.** `banks.py` catches mistakes; the console just crashes.
- Lists that grow need `let x: Vec<T> = [...]`, and `clone` what you push.
- In `choose`, `first` can't be the opener.
- Aim big attacks from the camera's side, or they start off screen.
- A line shows ten sprites, and creatures are drawn before bosses. With 0 parts in front, `order` is three groups and each goes first once in three frames, as the worm's do. Use the rig's `ahead` for a part that vanishes.
- Freeze frames show the same picture and the same boxes again, so proofs mustn't count them.
- Test writes to memory wait until the game's frame is over.

## Not proven
- Any of it with weapons other than the starting two, or on the Chromatic itself.
- That people find it fair and fun: a script won these fights.
- The mix: nobody has listened to the drain's sounds.
- `avoidable` takes the bell's flies away, as they need swatting, not dodging.

## Engine requests
- Weapons for the three `drop`s (Thorn whip, Bell hammer, Drain jet), then a `drop:` in each row.
- The flood routine, above.
- `boss_over` gives the area its colours back at once, but the background takes a few frames to go, so it flashes in the wrong ones. The drain takes its mouth away 14 frames early instead. The Snuffer may need the same.
- The hero's upward slash is six sprites, and with his flame it fills a line.
- Creatures are drawn before bosses, so they hide boss parts first. Freeze frames don't rotate the sprite order.
