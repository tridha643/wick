# Wick finish check

Run from the repo root. A full check asks the existing playthrough bot for a fresh tape with a 90-frame title wait, saves it beside the logs, then plays the physical inputs on an empty battery. To test a particular recording, pass `--replay file.keys` or `--replay revision:path`. Each repeat starts from scratch.

```sh
work/final/check --quick
work/final/check
```

The gate builds from current sources in a temporary directory, prints the log directory and returns nonzero on any failure. Full runs alone can say FINISHED. The daily sample uses 100 seeds, 8 on the cartridge, both views of Split Root, the save and death fixtures, short fights, the mirror, bank checks, two engine boss proofs, the fork and door tests and both old hashes. Add a replay explicitly to include one in a sample.

## Tested snapshot

Remote main `7f2d7df`, Blood 0.0.23, PyBoy CGB. Wick SHA-256 `6acba31904dcfa2ff2c8b111cfa0abbcdb4771412103dfd55d3f0245ce87aaf6`. To reproduce that exact build on a branch containing this checker, run the following in Bash.

```sh
scratch=$(mktemp -d)
git archive 7f2d7df | tar -x -C "$scratch"
cp -R work/final "$scratch/work/"
(cd "$scratch" && work/final/check)
```

The full run took 449 seconds on the shared host. The daily sample took 61.8 seconds and caught repeats and sprite loss. It skips the bot unless you pass a recording. Blood check, 68 Blood tests, 1,985 bank checks and 108 engine proofs passed. The full run flagged an extra save on the final door. The corrected fixture below was rerun separately and in the daily sample.

| Point | Result | Evidence |
| --- | --- | --- |
| 1. Contents | Fail | The bot stops in room 1 before the first boss. All 16 weapon suites, nine oils and six coats passed their separate checks. |
| 2. Reachability | Pass | 97 rooms in 186 orientations, plus 96 orientations with the ROM's reward spots |
| 3. Generation | Fail | 10,000 of 10,000 seeds repeated a room. All reached the Hall. 50,000 bosses, 40,000 forks, 60,000 side trips, at least two distinct weapons per area. |
| 4. Saves and restart | Fail | No current winning tape. 56 fixture doors, 57 cold boots, 704 save boundaries, five deaths. Control in 89 frames each. |
| 5. Speed and sprites | Fail | 234 dropped LCD frames out of 30,000. Longest disappearance was six frames. |
| 6. Bosses | Pass | 15 proof groups, 28 scripted wins including 20 using openings alone. Shortest measured warning was 26 frames. |
| 7. Old games | Pass | Both full SHA-256 hashes matched. |

### The missing win affects points 1 and 4

Repeat with `work/final/check --points 4`. The bot reaches Under the Stair on frame 3051, then asks for a landing in the floor. The new room is only 11 cells wide and nine high. The old route even asks for column 11. The solver checks the geometry independently of the bot. Retarget these landings in the playthrough worker, regenerate the tape and run the full gate with it. No bot or game files were changed.

| Playthrough command | Stale target in `work/playthrough/route.py` | Current geometry in `knight_pool.blood` |
| --- | --- | --- |
| `work/playthrough/run --start 90` | Line 21, room 1, mirrored target (112, 128) | Lines 122–132. Aim one cell higher, then use the new right step. |
| `work/playthrough/run --start 91` | Line 18, room 4, target (160, 96) | Lines 168–183. The centre now drops straight down. Route through the middle. |
| `work/playthrough/run --start 95` | Lines 355–356, room 9, target (120, 160) | Lines 255–266. The floor is now at row 9. Aim at y=128. |

The bot's landing check at `work/playthrough/route.py:81–106` requires a real grounded landing. All three attempts reached its timeout. The full-run save proof remains open on this build.

### Repeat

Repeat with `work/final/check --points 3 --quick`. Seed 0 picks The Long Sill, room 88, in Rootwell node 10 and Belfry node 11. The run shares the rest and shop pools across areas at `knight_run.blood:405–410` and clears used rooms at each area build on lines 1059–1062. There are four rests and only two rooms for them at `knight_pool.blood:1530–1556`. Add two distinct rest layouts and assign one per area. Reserve distinct shop layouts by area too, adding one for a fourth shop if needed. The exception in RUN.md doesn't pass the requested rule.

The host executes the actual linked run bank, including the search and fallback, through a small Blood interpreter for the generator's instructions. The first 320 seeds also execute the routines in PyBoy. Carry and every byte from run_saved to run_memory_end agreed after 26,240 calls. The walk starts at the Crossing with starter gear. It explores both fork branches through rejoin, follows visible side trips back, alternates the Belfry and Cistern order, claims each shrine and calls the boss victory routine. The minimum weapon count uses only guaranteed offers on the common path. The engine's fork proof read 48 boards from video memory. The door proof also checked 300 side openings.

### Saves

The fixture supplies fight results and requests real door transitions. The independent tape uses physical inputs only. Each branch cold-boots from 8 KiB of battery, compares saved bytes before title, presses Continue and checks the room, gear, health, wax and map. The win also saves the next candle while the previous arena is still displayed. Its destination is the Crossing. For power loss, record each write at `rx_poke`, replay every prefix over the prior battery, poison volatile state and invoke the ROM loader. Four saves cover both slots and the 255-to-0 wrap with an existing good save. Death fixtures start with nonstarter gear, tempers, oil, flare and positive wax.

The Snuffer doorway awards a coat at `knight_run.blood:2643–2651`, so `knight.blood:8114–8123` saves twice there. The fixture expects both copies and cold-boots each. The pages worker's grant and wear tests rebooted 351 times each, covering every write in both double saves. I initially expected one save per door. After checking the new award path I required both copies there and reran the fixture. All 57 matched.

The replay checker was verified on earlier main `895e178` using the same command. The worker recorded seed c4cd. It reached credits on frame 53,331 with no combat gaps. All 79 cold boots across 60 visits matched. That tape has SHA-256 `8d50573224ca9128cf05f164ae9da8a33e6063a7b675aed57e241ec03a255334`. Those results do not count toward the current build.

### Slow and missing frames

Repeat with `work/final/check --points 5`. The table uses 3,000 consecutive LCD frames per orientation. Load the room through the engine, keep its actual species and count, group them on a floor, sustain health and glow and allow regular kills for body throws. These are controlled pressure tests. They don't estimate how often the player sees the problem. Music, effects, combo, melee, gun and body-throw hooks must all fire. The checker measures eight corresponding blade and ember pairs for 3,000 frames each in the same six-creature fight. It ranks both orientations of each area's maximum crowds by drops, then peak scanlines.

Bell hammer and Drain jet had the most drops in the weapon test. In weapon order (blade 0–7 paired with ember 8–15), the counts were 1, 5, 8, 23, 15, 32, 38, 31. These measurements in room 78 and the 360-frame room selection trials are separate from the 30,000 frames below. The gate also fails on any overrun or disappearance beyond two frames during selection. The speed log includes the longest violation per creature slot, its ending frame and species.

| Room | Drops normal / mirrored | Peak lines at frame normal / mirrored | Longest loss ending at frame normal / mirrored |
| --- | --- | --- | --- |
| 4 Sinkhole | 0 / 0 | 127 at 128 / 128 at 61 | crawler 2 at 39 / crawler 2 at 19 |
| 21 Hanging Stair | 25 / 25 | 198 at 2465 / 199 at 1385 | diver 5 at 1387 / diver 5 at 907 |
| 37 The Spillway | 57 / 52 | 181 at 1364 / 180 at 1604 | lunger 6 at 781 / hopper 6 at 729 |
| 53 Fallen Log | 3 / 5 | 168 at 10 / 174 at 10 | dropper 3 at 65 / spitter 4 at 1717 |
| 78 The Galleries | 38 / 29 | 175 at 767 / 178 at 560 | acolyte 6 at 1637 / acolyte 6 at 2603 |

Five more rooms failed during selection. In 360 frames each way, room 22 dropped 2/2 and room 30 dropped 3/2. Both lost shield bearers for three frames. Room 52 dropped 2/3 and room 63 dropped 1/1. Room 57 dropped no updates but a dropper disappeared for three frames ending at 70/72. The loss can happen even when the update finishes in time.

For the longest single frame and the room with the most drops, run these from a built snapshot. Arguments are room, mirror, frame count, blade and ember. Use 360 frames for the room selection trials or room 78, mirror 0 and 3,000 frames for the weapon comparisons.

```sh
export WORK="$PWD" PYTHONPATH=work/engine/tools:tools
nice -n 10 ~/.wick-py/bin/python work/final/speed.py 21 1 3000 6 14
nice -n 10 ~/.wick-py/bin/python work/final/speed.py 37 0 3000 6 14
```

Mirrored Hanging Stair frame 1385 enters actor processing at line 12 and leaves at 165. Drawing starts at 168 and the wait comes at 199, against 154 available. The actor loop alone took 153 lines. Four strikes, two executions, two shots, a combo, three kills and three body launches landed on that update. The actor loop at `knight.blood:5824–5879` runs the finisher for each broken enemy at lines 6598–6599 and 6860–6874. Every execution fires the ember. Each kill also recounts the living at lines 6706–6716. First try sharing the finisher shot across one swing, preserving each kill and reward. Cache the living count for that update if it still overruns. In the Spillway, normal frame 1364 had six strikes and six feedback calls. Move repeated feedback work out of the per-target path at lines 3425–3464.

Sprite loss is independent of the average frame rate. The PPU selects the first ten Y matches per line, even horizontally clipped sprites. The checker reads hardware OAM and both bit planes in VRAM every LCD frame. A creature counts as lost only if no nontransparent on-screen row survives selection. The weapon and hero go first at `knight.blood:9557–9567`. Lines 9602–9636 rotate by two occupied slots per update, even if the second creature has no visible pixels. A late update repeats the previous priority order. Reserve enough space on crowded lines for two creatures with visible pixels, and advance by the number actually shown. Recheck after fixing overruns.
