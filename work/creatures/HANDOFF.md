# Run system and creatures: handoff

Written 2026-12-26 for a worker who knows nothing of this. I own two project files: `knight_run.blood` and `knight_beasts.blood`. Never edit anyone else's file (`knight.blood`, `sm83.blood`, `main.blood`...). Work in a scratch copy, install only your own file, don't commit unless told. No subagents.

| Part | State |
|---|---|
| `knight_run.blood` | **Finished, proven, installed in the project.** The copy here is identical. Two small additions are still to do, below |
| `knight_beasts.blood` | **Written, builds, mostly proven, NOT installed.** The project still holds the engine author's one-hopper example, and that's on purpose |

## What's in this folder
- `knight_run.blood`, `knight_beasts.blood`: complete sources. `RUN.md`: how the engine uses the run system (its home is with the design docs).
- `knight.blood.patch`: 4 small changes the engine needs for my creatures, `diff -u` against the project's version of 10:38 on 26 December. My scripts apply them to the scratch copy only.
- `setup.sh`: builds both test ROMs next to itself. `wick-run/`: the run system's tests. `wick-beasts/`: the creatures' tests. `wick-knight/`: copies of the shared tools I need (klib, banks, poolview, yard); the engine part has the newest.

## Setting up (tried from a clean copy on the Mac, 4 seconds)
```
python3 -m venv ~/emu && ~/emu/bin/pip install pyboy==2.9.1 pillow==13.0.0 numpy     # Python 3.13
export PATH="$HOME/.blood/bin:$PATH"      # Blood 0.0.23, exactly
export WICK=<the project folder>
bash setup.sh ~/emu/bin/python
```
**Paths:** I removed every path to the Mac from these copies. They use `WICK`, their own folder, and `wick-run/py.path` (the python, written by `setup.sh`). Keep the three folders side by side. Run python scripts from inside their own folder. The commands below use `PY=$(cat ../wick-run/py.path)`.

---

# 1. The run system

## Finished
Everything in RUN.md, on the real 97-room pool. Last change, today: weapon numbers are now `pepper.knight_weapons`' own (0 Pin, 1 Needles, 2 Match, 3 Scissors, 4 Hook, 5 Whip, 6 Hammer, 7 Cap, 8 Spark, 9 Scatter, 10 Gob, 11 Needle, 12 Mines, 13 Halo, 14 Jet, 15 Moths; blades below 8). The engine must pass `ready` = **0x0307** for the first five weapons, 0xFFFF for all sixteen.

## Proving it again (from `wick-run/`)
| Command | Shows | Result today, new numbering |
|---|---|---|
| `bash build.sh blood test` | unit tests | 53 passed |
| `$PY deeds.py` | 122 behaviours, incl. new game holds Pin + Spark, each boss gives its own weapon, `take` puts all 16 in the right hand | all hold |
| `$PY seeds.py pool 1000` (19 s) | 1,000 whole runs × 10 kinds of progress, checks every rule at every room, blade < 8 <= ember | 0 broken |
| `$PY seeds.py pool-all 400` | the same with 16 weapons | 0 broken |
| `$PY saves.py` | power cut before every write, wrong bits, rubbish | never a broken save. "1 bad loads" in 3,000 of pure rubbish is the 16-bit checksum's luck |
| `$PY reboot.py`, `$PY dice.py` | restarts in every doorway; the random numbers | pass |
| `$PY costs.py`, `$PY sweep.py pool 8` | time of each call; all seeds | **not rerun** since the numbering change (no code path changed) |

The full 10,000 × 10 sweep was last run on the old numbering, and passed.

`knight_run.blood` is built from `wick-run/rom/part1..8.txt`, joined by `build.sh`. Edit the parts, not the joined file, then copy `rom/knight_run.blood` to the project.

## Still to do in it (asked for by the lead agent)
1. **Combo book:** 23 saved bits, 10 wax the first time each is done.
2. **Room-grade coins:** LIT 3, BURNING 6, BLAZING 10, WICKED 15, doubled when unhurt.

On screen both are one small word over the hero, never a banner (SCREEN.md); that half is the engine's. Do them after the creatures. The `power` part (power, points, combos) may touch this too: check with the lead who writes it. The save grows, so bump `SAVE_VERSION`.

## Traps
- `FIRST_FOUND` is now 16 bits. `rx_blank` in part7 writes both bytes. Writing one loses Spark.
- `run_found` in tests is two bytes: use `g.r16` / `g.w16`.

---

# 2. The creatures

## What was asked, in the lead's words
- Give each enemy one clear shape, one trick and one satisfying counter. Time the response precisely.
- "Tough versions change how you fight, not just their numbers: one extra move or a changed one each. Say what in a comment."
- "They must handle ledges, black water, webs, mirrored rooms, doors and being thrown, without getting stuck, leaving the room or dying out of reach. A creature that can't reach the hero for 4 seconds must do something about it."
- Prove on the real ROM: every attack's warning (>= 18 frames weak, >= 24 tough); every attack avoidable with only roll and jump, and beaten by its listed answer; nothing stuck in 60 seconds in any pool room, both ways round; `think` <= 1,100 machine cycles; the busiest fight room of each area at 60 fps; sprites per line.
- Then a scripted player fights each area's fight rooms with the starting weapons: "tune until weak creatures die in 2-3 slashes, rooms take 20-40 seconds, and a careful bot loses about one health per room in Rootwell and more later." In each area's fight rooms the mix must give a choice every second (one closes in, one threatens from afar or above, one punishes standing still).
- A creature lifted at any moment must recover cleanly (dropper off its thread, lunger out of the water, diver mid-dive). Weak ones: 24 frames in the air, no attacks, fall stunned. Tough ones only hop. Bodies can be hit for 40 more frames.
- Finish with: a table of all creatures (health, speed, warning, trick), results by area, the three weakest, engine requests, and a true-speed GIF from the real ROM of one fight in each area, in the project's `build/wick-art/` as `fight_rootwell.gif`, `fight_belfry.gif`, `fight_cistern.gif`, `fight_mothwood.gif`, `fight_hall.gif`.
- The view is 160x144 with no status bar. I checked: no creature of mine assumes 128 lines.

## Each creature
Hits / warning in frames / what's shown today. "Answer" = `answer.py` beats it with real buttons, unhurt. "Dodge" = `dodge.py` finds a roll or jump that avoids it from every distance and side tried. The number is the widest span of frames in which that one button press works, at the worst distance tried.

| Creature | Hits | Warn | Trick and answer | Dodge | Answer |
|---|---|---|---|---|---|
| hopper | 4 | 20 | arcs onto you; roll under, hit it tired | 45f | ok |
| tough hopper | 20 | 28 | hangs at the top, follows, slams; roll when it falls | 63f | ok |
| charger | 6 | 36 | long run, breaks weak walls; roll through, a wall breaks it open for 96f and one slash finishes it | 39f | ok |
| tough charger | 20 | 36, then 25 | turns at the first wall, broken by the second | 39f | ok |
| spitter | 4 | 24 | lobs, keeps its distance; roll in or slash the shot back | 57f | ok, but only 5 frames of timing return it: **widen this** |
| shield bearer | 6 | 24 | front refused, turns after 26f; behind is a critical, or a chain's last swing knocks the shield away | 27f | **one FAIL, see step 1** |
| tough shield bearer | 18 | 24, then 25 | stabs, turns, stabs behind; wait for the second | 27f | ok |
| wisp | 4 | 24 | goes through walls, slips back from the first swing; hit it after its rush | 33f | ok |
| lit wisp | 4 | 24 | what a wisp becomes by lamplight; walls stop it | 33f | same code |
| diver | 4 | 22 | drops like a stone and sticks 56f; after 3 s without a way it comes through rafters | 36f | ok |
| lunger | 4 | 24 from water, 20 on land | hides under water, bubbles, bursts out; drained by a lever it lies stunned 90f | 45f on land; **from water not run** | land ok, **water not run** |
| dropper | 4 | 22 drop, 18 on the ground | cut the thread and it lands broken open for 100f | 33f | ok |
| tough dropper | 16 | 26, 18 on the ground: **must be >= 24** | climbs back up after every drop | 39f | ok |
| acolyte | 6 | 22 | rolls through your first slash and counters; hold the second back, land it in the wind-up for double. Shots always hit | 27f | ok |
| tough acolyte | 18 | 26 | rolls twice, so it comes from the side you left | 30f | ok |
| gunner | 4 | 28 | three straight bolts on one line, then 76f of reload where every slash is double | **15f, the tightest**: a jump at 60 px | ok. The "slash the bolts" test only shows he's unhurt |
| ringer | 24 | 38 | waves both ways; jump, then punish | 21f | ok |
| crawler (`think_creeper`) | 4 | 28 | lunge | 30f | ok |
| tough crawler, "brute" (`think_brute`) | 14 | 28 | lunge, then a wave ahead; go through it, backing off isn't enough | 30f | ok |
| tough fly (`think_needle_fly`) | 8 | 24, then 25 | darts twice | 36f | ok |
| straw dummy, letter `r` | 40 | none | swings, flies up, comes back; no wax or glow | - | `dummy.py`: right |

The slice's plain fly keeps the engine's own routine. It only needs the wrap fix in the patch.

## Proving it again (from `wick-beasts/`)
| Command | What | Last result |
|---|---|---|
| `bash build.sh` | check, build, and no call into the wrong bank | ok, 1,125 calls, 0 wrong |
| `$PY answer.py [names]` (3 s) | the answers | 21 ok, 1 FAIL (shield bearer) |
| `bash par.sh dodge 5 [names]` (60 s for all) | warnings, and every single roll or jump at every moment. `1st`/`2nd` = first and second attack | every attack avoidable. Runs for chargers, acolytes, gunner, both droppers, tough shield bearer and needle fly are after the last edit; the others before it, their code unchanged |
| `bash soak.sh [rooms]` (42 s for all) | 61 pool rooms, both ways round, 60 s each | 0 left the room, 0 crashes. Two stuck: `one lever` (a tough shield bearer locked behind the lever's gate, by design) and `dry fountain~` (fixed since; that room rerun: clean) |
| `bash par.sh costw 5 6 \| grep OVER` | every think over 1,100 cycles | worst 1,117, once. Besides that only frames that break a wall or tear a web, up to 1,760, and that's the engine's own `smash` and `tear` |
| `$PY look.py NAME x y [frames] [herox]`, `$PY trace.py 'room[~]' hx hy secs [name]` | a picture strip; where everybody walks | |

**The full soak has not been rerun since the last edits** (gunner's aim, landing check a frame later, dropper timing, longer charges, shield bearer's detour). Do that first. The "slow" list it prints (6 s or more to reach a hero teleported across the room) had about 50 cases in roughly 600 teleports. Most are routes over several floors. It's a list to look at, not a failure.

## Next three steps
1. **Shield bearer:** a slash from behind takes 2, not 4, once it's attacking, because `struck_shield` answers "open or attacking" before it looks at the side. Test the side first: D equal to `m_dir` with E = 0 sets `cut_crit`. In the same go make the tough dropper's ground spring warn >= 24 (`spring(mut p, 18, "dropper")` in `think_dropper`: B = 26 when HEAVY). Rebuild, then `answer.py`, `dodge.py` for both, and the full `soak.sh`.
2. **Remaining proofs:** the lunger from real water (use a flooded room: `the sump`, `the spillway`); lifting every creature at every moment of its behaviour (the launch isn't in the engine yet, so put it 40 px up with `m_state` 0, `m_open` 44, own byte 13 = 0, and check it lands, attacks again within 6 s and never vanishes); frames per second and sprites per line in each area's busiest fight room (`speed` and `a_crowd_is_drawn_once...` in proofs.py show how).
3. **The fighter, tuning, installing.** Write the scripted player and tune. Fetch the newest engine with `sync.sh`, run everything again, copy `rom/knight_beasts.blood` to the project, `blood check` and `blood test` there, record the five GIFs, write the report.

Before installing, make sure the engine has taken `knight.blood.patch`, and that the names in `drops:` exist there (Twin needles, Scatter, Match spear).

## Engine requests, not sent yet
1. Point three rows at new routines: crawler → `think_creeper`, brute → `think_brute`, needle fly → `think_needle_fly` (in the patch).
2. `think_fly` works out its target as `px + m_i/2 - 32`, which wraps at the room's edges and sends flies to the far side (fix in the patch).
3. Draw the straw dummy from `ui_dummy`, picture number in its own byte 2. Letter `r` goes in the Crossing two cells above the floor; (m_x, m_y) is the knot of its rope.
4. A shot slashed back could aim at the nearest creature.
5. A creature knocked into a doorway in the floor vanishes without paying.
6. Combos must count hits where `struck` answers 2 (thread cut, shield knocked open) and hits on the dummy.
7. `ready` in the new weapon order, 0x0307.

## Decisions, and why
- **CALM is always a safe place to start from.** Each routine works out from where it stands whether it hangs, swims or walks, so any blow, throw or lift can drop it there.
- **Impatience:** after 180 frames without a chance it leaps at the hero (`beast_spring`), over pits if there's floor to land on, down through ledges, through weak walls. If that got it nowhere it walks the other way for 80 steps (`O_DETOUR`).
- **Ask for a turn only when it can be used** (clear drop, clear sight). The engine gives two turns in half a second, and wasted ones left the others standing.
- Own bytes 0 to 3 are each creature's, 4 to 12 the shared routines', 13 to 15 the engine's `leap`.
- The tough shield bearer's and tough fly's second attack is meant for a hero who rushes in. One who rolled and waits is safe.
- Longer charges (90 and 100 frames) so they really reach the wall, and 96 frames open, because the hero needs about 70 to run back.
- The gunner aims one frame after raising its gun: aiming costs 720 cycles.

## Traps
- Any `m_state` from 4 up ignores flinching. BROKEN plus a slash is an instant finisher. `m_flash = 2` makes a creature harmless without turning it white.
- FALLS is off while own byte 13 is not 0.
- A creature whose m_y reaches the room's bottom is deleted.
- `own()` and `put()` overwrite A. `inc`, `dec`, `cp_var` overwrite HL. Labels are global. No `call_if`: use `when`.
- An unseen creature only paces. That isn't being stuck (own page `more` + 8 = 0).
- Room 4 has a platform. `dodge.py` flattens the floor through 0xC700, or half the attacks miss for no reason.
- In tests, `put` with rest 0 attacks at once. To test a calm creature give it rest AND state 0 (7 for droppers).
- `answer.py` borrows its set-up from the top of `dodge.py`, so run it from its own folder.
- `sync.sh` stops with an assertion once the engine has taken my patch. Remove its python part then.
- The scripts never touch the project folder. They only read from it.
