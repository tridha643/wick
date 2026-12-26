# Run system and creatures

Updated 2026-12-26 against `d7d1e0e`. The root run file, entry points and save layout are unchanged. The full creatures file lives **here only** until the engine worker installs it with the changes in `knight.blood.patch`. The root still has the engine's example. The separate `lever.patch` fixes a missed frame in One Lever. The measurements below use both patches.

## Reproduce in scratch

From the repository root on Linux, using Blood 0.0.23 and PyBoy. Keep the three tool directories side by side. Use at most four emulators in total. Run these groups in sequence.

```sh
export WICK="$PWD" PY="$HOME/.wick-py/bin/python" PATH="$HOME/.blood/bin:$PATH"
S=$(mktemp -d)
cp -R work/creatures/. "$S"
cd "$S"
bash setup.sh "$PY"
(cd wick-run && "$PY" deeds.py)
cd wick-beasts
(cd rom && blood check && blood test && blood run &&
  "$PY" "$WICK/work/engine/tools/banks.py" "$PWD" &&
  sha256sum build/{wickfall,pepper-pop}.gbc)
cp "$WICK"/work/engine/tools/{proofs,klib,poolview}.py "$S/"
(cd "$S" && ROM="$S/wick-beasts/rom/build/wick-knight" "$PY" proofs.py)
"$PY" answer.py
"$PY" water.py
bash par.sh dodge 4
bash soak.sh
bash par.sh lift 4
bash par.sh costw 4 6
"$PY" quarters.py
ROM="$PWD/quarters/build/wick-knight" bash par.sh crowd 4
bash par.sh fight 4
bash par.sh fight 4 --gif
```

`sync.sh` expects the unpatched engine in WICK. Retire the corresponding patch calls as the engine adopts them. `quarters.py` builds a second ROM from the patched slice and asserts the old stubs are present. Retire it when testing with a wired engine. The measurements below supersede the older checked-in scratch logs.

# 1. The run system

## Installed
The run module targets the 97-room pool. Weapon numbers follow `pepper.knight_weapons` with blades 0–7 and embers 8–15. The player starts with Pin 0 and Spark 8. The engine must pass `ready` = **0x0307** for the first five weapons, 0xFFFF for all sixteen.

## Run checks from `wick-run/`
This pass reran `deeds.py` only. The other results below are from the previous handoff.

| Command | Shows | Last result with new numbering |
|---|---|---|
| `bash build.sh blood test` | unit tests | 53 passed |
| `$PY deeds.py` | 122 behaviours, incl. new game holds Pin + Spark, each boss gives its own weapon, `take` puts all 16 in the right hand | all hold |
| `$PY seeds.py pool 1000` (19 s) | 1,000 whole runs × 10 kinds of progress, checks every rule at every room, blade < 8 <= ember | 0 broken |
| `$PY seeds.py pool-all 400` | the same with 16 weapons | 0 broken |
| `$PY saves.py` | power cut before every write, wrong bits, rubbish | previously one false acceptance in 3,000 random inputs |
| `$PY reboot.py`, `$PY dice.py` | restarts in every doorway and the random numbers | pass |
| `$PY costs.py`, `$PY sweep.py pool 8` | time of each call and all seeds | **not rerun** since the numbering change (no code path changed) |

The full 10,000 × 10 sweep was last run on the old numbering, and passed.

`knight_run.blood` is built from `wick-run/rom/part1..8.txt`, joined by `build.sh`. Edit the parts, then copy `rom/knight_run.blood` to the project.

## Deferred by the lead
1. The **combo book** needs 23 saved bits and 10 wax the first time each is done.
2. **Room-grade coins** pay LIT 3, BURNING 6, BLAZING 10, WICKED 15, doubled when unhurt.

Coordinate these with the power and engine owners before changing the save version. Both should show one word over the hero per SCREEN.md.

## Traps
- `FIRST_FOUND` is now 16 bits. `rx_blank` in part7 writes both bytes. Writing one loses Spark.
- `run_found` in tests is two bytes. Use `g.r16` / `g.w16`.

---

# 2. The creatures

## How much health

`hits` is the **plain** row value. Pass it to run_health once. At night zero, multiply by 4 in the Crossing and Rootwell, 6 in Belfry and Cistern, 8 in Mothwood and 10 in Hall, capped at 255 quarters. Weapon damage goes through run_power once, multiplying by level + 3. At level I the Pin does **8 / 8 / 16 quarters** and Spark does 8. An ordinary 1-damage hit is 4 quarters. A critical doubles the result.

The scratch fight ROM reads the normal-night multipliers from the built run ROM. It scales 4 body damage to 16 quarters and takes one mask per hurt, two in Hall. It starts with five masks and zero glow, as for a returning player without upgrades. It doesn't emulate the first-run grace rules, run rewards, passives, upgrades, later nights, smoke wall, or a whole connected run. No engine integration is claimed.

## What to read and how to answer

Speed is pixels per frame, using the attack's main axis or the stated projectile. Warnings are frames from wind-up to attack state. A shared pursuit hop after 180 frames without a chance warns for 20 weak or 26 tough. The diver's and droppers' listed downward speeds are the initial velocity settings before gravity. A second number with + means another warning before a second attack.

| Creature | Plain hits | Speed | Warning | Trick and answer |
|---|---:|---|---|---|
| Crawler | 6 | 2 | 28 | Short lunge. Roll through and slash. |
| Brute | 20 | 2, wave 1.625 | 28 | Its lunge ends in a forward wave. Go through it. |
| Fly | 4 | 2 per axis | 24 | Dives from above. Roll through and turn. |
| Needle fly | 14 | 2 per axis | 24 + 24 | Darts back. Wait for the return. |
| Hopper | 5 | 0.375–2.5 across | 20 | Arcs to your position. Roll underneath. |
| Tough hopper | 20 | same, slam 3.75 | 28 | Tracks at the apex. Roll on the drop. |
| Charger | 6 | 2.5 | 36 | Breaks weak rock. Roll through and finish it against solid rock. |
| Tough charger | 20 | 2.5 | 36 + 24 | Turns at the first wall. Finish at the second. |
| Spitter | 4 | 0.5 retreat | 24 | Lobs and backs up. Return the lob with the blade. |
| Shield bearer | 3 | 2 | 24 | Takes 26 frames to turn. Roll through for a critical backstab. |
| Tough shield bearer | 16 | 2 | 24 + 24 | Stabs behind too. Wait out the second thrust. |
| Wisp | 4 | 2.25 | 24 | Slips backwards through rock. Strike after its rush. |
| Lit wisp | 4 | 2.25 | 24 | Rock now stops it. Catch the recovery. |
| Diver | 5 | 2.5 → 4.5 down | 22 | Follows you down stairs. Sidestep and punish the 56-frame landing. |
| Lunger | 5 | 0.5 swim, 0.375–2.5 across | 24 wet, 20 dry | Bubbles before surfacing. Roll through, or drain and strike. |
| Dropper | 4 | 2 → 4.5 down | 22 drop, 18 ground | Cut its thread with blade or Spark for a 100-frame opening. |
| Tough dropper | 12 | 2 → 4.5 down | 26 both | Climbs again where there's room. Cut it down before it can reset. |
| Acolyte | 3 | 3 roll, 2 stab | 22 | Rolls through the first swing. Delay the second to double damage. |
| Tough acolyte | 10 | 3 roll, 2 stab | 26 | Rolls twice. Turn back for the counter. |
| Gunner | 3 | 2.5 bolt | 28 | Three bolts on one line. Jump in for double damage during reload. |
| Ringer | 16 | 1.625 wave | 38 | Stamps both ways. Jump the wave and hit it on landing. |
| Straw dummy | 40 | stationary | — | Practice target, outside the combat suite. |

## Area results

The player makes decisions every six frames, with a short-hop exception for a breakable floor and route hints for specific obstacles. It reads positions, attack states and collision cells. The entry fixture opens the declared door before placement and disables backtracking because the slice lacks a run graph. After entry only button input drives the fight. Clear requires one kill notification for each starting slot, including executions. Time ends at the last kill, before loot collection.

| Area | Cleared | Mean seconds | Range | Masks lost before recovery | Net lost | Longest frame in room (scanlines after VBlank starts) | Most requested sprites on a line |
|---|---:|---:|---:|---:|---:|---|---|
| Rootwell | 9/9 | 7.8 | 3.7–15.1 | 1.33 | 0.56 | Middle of the Nest 100 | Cracked Gallery 25 |
| Belfry | 8/8 | 7.4 | 5.4–12.1 | 1.125 | 0.125 | Two Holes 117 | Scaffold 30 |
| Cistern | 7/7 | 8.7 | 4.8–16.8 | 1.57 | 0.86 | One Lever 121 | One Lever 29 |
| Mothwood | 9/9 | 10.0 | 7.1–19.4 | 1.44 | 0.44 | Fallen Log 116 | Thread Bridge 26 |
| Hall | 5/5 | 7.4 | 5.8–9.5 | 3.20 | 2.00 | The Plank 117 | The Audience 25 |

- All 196 enemies reached the kill notification exactly once. The stub build cannot verify actual run payouts. The fighter checked both weapon IDs every frame. Every starting health in these 38 rooms fits 2–3 weak or 8–10 tough **connected Pin chain swings** by arithmetic. Blocks, criticals, throws, clashes and finishers change actual kill counts. Repeating just the first swing can take four contacts on a 30–32 quarter weak enemy.
- **The 20–40 second target failed in all 38 rooms.** Raising health enough to double the times would miss the swing targets. Test another wave in the shortest rooms with the room owner. Rootwell damage was close to one mask. Damage rose overall to Hall, but dipped in Belfry and Mothwood.
- The first hit took over 180 frames in Low Burrow (211) and Down the Roots (187). In 18 rooms at least one 60-frame stretch had no enemy within 36 px across and 32 vertically, no warning or rush and no active throw. This proxy cannot establish a choice every second. Hanging Stair's worst gap fell from 1,405 to 144 frames after teaching the diver to follow the player down.
- **Crowd test** ran a separate 600 frames per fight room with sound emulated, unlimited glow and protection, moving, jumping and swinging. No missed updates in 22,800 stress frames or 18,954 fighter frames. Both audio tick hooks totalled 1,200 calls per stress room. One logic tick per VBlank is nominal 60 fps, about 59.73 Hz.
- Hardware selects the first ten sprites on each line. Peak requests exceed ten in every area. In area order, 726 / 949 / 1,070 / 1,453 / 1,026 stress frames had an overloaded line. Longest complete rejection of a candidate creature tile slot was 0 / 0 / 1 / 2 / 1 consecutive frames. The test examines OAM candidates and line priority. It cannot detect missing submissions, occlusion or whether every pose reads clearly on hardware.
- `art/fight_*.gif` shows The Woodpile, Two Holes, The Spillway, Fallen Log and The Audience. One complete clear each, 160×144, every second VBlank with cumulative GIF delays rounded to centiseconds, then 42 game frames of aftermath. Verified decoded sizes and durations, all under 800 KB.

## ROM proofs and limits

The patched slice keeps the engine's original run stubs for the existing proofs. The quarter-scaled build is used for the fighter, crowds and GIFs. Both passed Blood check, test (61) and run, then bank checks (1,133 and 1,134 calls respectively, zero wrong). Engine proofs passed 69/69. Scratch SHA-256 remained `27615d001982d95a878a96c6059644bd4c92b0dd75cf349e974f57176baae18f` for Pepper Pop and `1f2aa3829615f30b24c818f9a04020903ecf97c6b0c3b9d593155a3b4eabc686` for Wickfall.

- **Answers** passed 25/25 in isolated encounters. These use controlled starting hits, often enough to survive a counter. The shield checks side before the open or attack state. Rear horizontal slashes crit, front strikes ring, and the third Pin strike can open it. Ground dropper warnings are 18 and 26. At 60 px on level ground the spitter returned damage on 20 consecutive right-facing timings (8–27 after rush) and 23 left-facing (7–29), up from five. Two gunner bolts actually entered throw_back and the gunner took damage.
- **Dodges** passed 128/128 configurations across both sides and several distances, including repeat attacks. Tested one roll or jump at three-frame intervals, with a separate save point for the second attack. Every case met its warning minimum and had a safe input. In 22 cases even standing still was safe. This measures states, not every animation or sound cue.
- **Water** used real flooded tiles in The Sump and The Spillway, isolated one lunger at a flooded spawn, both orientations. In all four trials a stationary hero got hit after a 24-frame warning. Of 48 start times per direction, all 48 roll timings allowed unhurt counters. Jumping away and countering worked at 7 and 7 in The Sump, 18 and 17 in The Spillway.
- **Soak** tested 65 occupied rooms both ways for 3,600 frames each. The hero is protected and repositioned every ten seconds. Ambush slots are cleared periodically to advance waves. An idle flag needs 260 frames without moving more than six pixels while seen, far, unstunned and outside a warning or rush. The slice's closed door can affect initial placement here. No idle or lost flags. In 38 of 130 orientations at least one creature took six seconds or more to attack nearby or close the gap. Count those with `grep -c "slow {" soak.txt`.
- **Lift** interrupts each frame of one attack cycle per combat form, plus submerged, roll and slip cases. Inject y − 40 clamped to 16, CALM, open 44 and own byte 13 cleared. Check the same kind stays in bounds, remains calm during stun, lands where appropriate and attacks within six seconds. Hoverers resume flight. All 3,096 interruptions passed. The longest recovery was 206 frames during the tough acolyte roll. The diver improved from 261 to 83. This does not exercise the actual launcher, 24-frame suspension, reduced tough hop, or 40-frame body juggling. The engine still needs those paths.
- **Cost** samples six seconds per orientation across the pool. It hooks the creatures module's think routines, including the three redirected slice rows. The original plain fly routine is outside this count. **14 of 182,933 calls exceeded 1,100 machine cycles**, 12 during engine smash and two during tear. The worst was a charger in Round the Trunk at 1,457 cycles.

## Three weakest

1. **Gunner** has the tightest dodge at 60 px on the right. The best jump-in covered five sampled starts from frame 27 to 39. Test with players before shortening the warning.
2. **Spitter** has a generous return on level ground. Nine orientations had slow approaches. The uphill arc and low targets still need a return-window sweep on real terrain.
3. **Tough dropper** had slow routes in 11 orientations, the most of any form. Its climb buys another attack on the same floor. Check whether it should give up earlier when the player changes floors.

## Engine handoff

1. Install the full `knight_beasts.blood` with `knight.blood.patch`. Port the first four creature rows, including redirects to think_creeper, think_brute and think_needle_fly. Keep the fly edge clamp. Drops refer to Twin needles, Match spear and Scatter.
2. The same patch keeps falling and arcing actors on the floor exit lip, skips paid bodies in body collisions, counts SPECIAL as alive and draws actors and throws before flashes. Earlier fights lost actors through exits and paid for bursting bodies repeatedly. Preserve these cases when porting to the integrated engine.
3. Apply `lever.patch` after that for the tested frame budget. It adds one transient byte, immediately opens collision cells and drains the picture a page at a time during the existing six-frame stop. Room load still drains in full. One Lever dropped a frame on the immediate redraw. The lever persistence proof passes with the change.
4. Recheck performance with the real run hooks. Profile smash and tear before changing the lunges. Keep the new weapon order and use actual run_health, run_power and run_pain. Coordinate another wave with the pool owner if the room length target stands.
5. Draw the Crossing dummy with ui_dummy using own byte 2. Place its knot two cells above the floor and keep it outside fights. Count dummy hits and struck result 2 (thread cuts and shield breaks) when wiring combos. The dummy has no ALIVE trait but the slice counts slots by kind, so check it separately before using count_living in the Crossing.

## Maintenance

CALM is a safe reset after a hit or a lift. Own bytes 0–3 belong to each form, 4–12 to the shared routines, and 13–15 to leap. A nonzero byte 13 suspends gravity. After an unsuccessful pursuit hop the creature can try the opposite direction for 80 steps. Check sight or a clear drop before consuming one of the two attack turns.
