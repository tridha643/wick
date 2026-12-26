# Weapons

## The Match spear and the dash strikes

The Match was rebuilt after play on a console found it weak. The rest of this file is the first join, and its Match numbers are history.

- **Art:** `work/art/draw/giant_match.py` draws every picture and, with `--write`, puts them into `knight_weapons.blood`. A picture may mix wood (STEEL, tinted) and fire (FIRE): `lit(n, ...)` makes its first n sprites fire. `weapon_arcs` has 120 strokes, then ten pictures only the Match uses, then four for each dash strike. `weapon_held` row 120 is the match's second picture at rest.
- **Rules**, all in `blaze()` and `match_*` of `knight_arms.blood`: thrust 3 starts a fire that runs up to seven flames along the floor and stops at walls and edges. What it touches catches, burns three bites, and passes it on: 14 frames later, at each bite, and when it dies. Heat never kills by itself. A creature can't catch twice within 200 frames, so fire doesn't go round for ever.
- **What's drawn is what hurts.** The box of each stroke is measured from its ink, and the floor counts the flames that are up. The one exception: side thrusts and the dash strike start at his middle. Before, nothing nearer than 12 pixels was ever hit.
- **One strike is one event.** `ladder` asks `arm_feels` first. A strike of the Match stops the world once, by `STOPS`, however many it hits. Only the blast shakes the screen, once, one pixel less halfway. Bodies it throws and burns neither stop nor shake. Shots, clashes and finishers feel as ever. When more die at once than a frame has time for, the engine still holds single frames for the rest.
- **Creatures before fire.** `arm_gives` marks where the part of a stroke begins that gives way: all but its first two sprites, which the art script puts at the head or the blast's middle. Next to one or two creatures `arm_lines` counts that part last, from either end in turn. Among three or more `match_yields` moves it behind them in the list. The floor fire comes last of all. `turns` counts drawings, not frames: slow motion only draws one frame in two.
- **Memory:** CF1C-1F is the floor fire, CF2C-2E the jump, CF2F `arm_gives`. `jump_far` shares CF09 with `arm_dy`, which only Gob uses. `arm_drag` is the Hook's, or the Match's count since each creature caught. Bank 1 OBJ tiles 118-127 are the flames.
- **Dash strikes:** add a row to `LUNGES`: the blade, its first of four pictures (two while driven, two for the stop) and a routine for its start. `test_dash` is the only place in the file that reads the engine's `dash_time`, and any value but 0 means he's dashing. `lunge.py` proves distance, length, cancel and chain.
- **Held angles:** `arms_look` stepped by 14 rows a blade where there are 15, so every blade but the Pin was held at the wrong angle. Fixed for all.

Numbers from `group4.py`, damage a second against a brute that stands still:

| Blade | One | Four, 14 pixels apart | Four, 18 apart |
|---|---|---|---|
| Pin | 9.6 | 24 | 19.2 |
| Twin needles | 11.9 | 58.1 | 48.3 |
| Match spear | 12.75 | 73.95 | 62.5 |
| Scissors | 9.8 | 29.4 | 23.8 |
| Fishhook | 9.8 | 32.4 | 22.8 |
| Thorn whip | 10 | 46.8 | 54.6 |
| Bell hammer | 9.9 | 29.7 | 26.5 |
| Snuffer's cap | 10 | 30 | 20 |

Against one creature the Match has 1.29 times the middle of the other seven. The other seven stay within 1.24 of each other. `bosses.py` plays the five bosses with any blade.

## Blades with looks of their own

The Pin, the Twin needles, the Scissors, the Fishhook, the Bell hammer and the Cap have pictures, poses and marks of their own; the Thorn whip follows. Only the needles play differently too.

- **Art:** `blade_art.py` in `work/art/draw` has the shapes, poses and strokes, `strokes.py` the brushes, `blade_moves.py` draws a sheet of a blade, and with `--write` puts named blades into the game. `slash_size.py` measures each slash beside the one it replaces: every stroke has at least the old one's lit and white pixels, and the last at least 1.4 times the first two.
- **What hurts is in numbers now.** `BOXES` in `knight_arms.blood` was read off main's build. The solid part of a stroke has to fill its box to within two pixels, or `--write` refuses. Faint silver and fire may trail past it.
- **Timeline:** `strokes()` in `knight_weapons.blood` says which picture shows on which frame after the press, and `arm_shows` is that as a table. His own animations (`FIRST_LOOK` and all after it) run along with it, so pose and picture never part. A wind-up a stroke leaves out in the air is skipped by `arm_skip`. A freeze shows the frame of the blow, so that picture has to be the biggest.
- **Full lines:** each picture lists its firm sprites first and what gives way last, his flame's at the very end. `strokes.pack` picks the cut into sprites that loses least beside two creatures. `arm_lines` counts body, creatures, the firm part, the pips over his head, the rest of the stroke, marks, effects, always in that order, so nothing blinks.
- **How a slash ends:** its big pictures stay as long as it hurts, then one frame shows a thin edge along the whole cut and one the last hair of it (`fading`, `ringing`). Anything longer hangs over the creature like a rag. The hammer's bell keeps a dark outline and a dotted shadow in front of its own brass.
- **Words** over his head sit 52 pixels up, above every arc.
- **Marks:** a plain hit leaves the blade's own cut instead of the star. `MARKS` says which way it slants for each stroke, `weapon_marks` has the tiles, 160 bytes a blade in the place of the Match's flames.
- **Proof that play is the same:** `same_play.py OLD NEW` plays the same tapes on two builds and compares more than a thousand named bytes and the sound chip on every frame. `BEND=0`, `1` or `2` flips one bit first, which it has to catch.

## The Twin needles: needle and thread

These were rebuilt, play and all. Everything is in `needles()` of `knight_arms.blood`, in the bank with `combat`; the fight's bank only has the calls.

- **String:** four stabs, each with a row and a pose of its own, then both needles cross. He creeps on while he stabs, unless someone is within 24 pixels.
- **Threads:** a hit sews a creature on for 120 frames, four at most. `arm_drag` counts for each. A thread is four sprites from his hands to the farthest one on it, above the creatures' rows, which are full at ten sprites already. Slack or tight, it gives way to the stroke.
- **The pull:** the cross, the stab upwards and the dash strike hold on their last frame while `pull` counts down. Light creatures go six pixels a frame to the middle by `go_step`, so walls and edges stop them. Heavy ones and bosses only jerk. Then `burst_age` runs: one blow for everyone on a thread and whoever is near, five quarter hits more for each thread after the first. The threads are counted when it begins, so it's as strong for the last one it hits.
- **Critical:** only the burst, when the threads are gold: after 8 hits in a row, or 6 with Keen. Then the count starts again.
- **Freezes:** stabs none, the first kill of a stroke 3 frames, the burst 4 and one short shake. The last kill in a room keeps its own.
- **Where the burst opens:** where the threads meet, but on the ground at least 22 pixels ahead of him (`AHEAD`), so it never hides him. Its biggest picture comes as the freeze ends, then it thins out, nine frames in all.
- **Crowds:** two sprites of a slim stab are only a loose slab, so among three or more `arm_yields` keeps up to four of theirs in front. `three_abreast` in `blade_write.py` lists them so that no more than three share a line.
- **Too full a line**, for every blade: a sprite `arm_lines` has no room for goes to the end of the list (`arm_moves`) instead of vanishing, so its rows still show wherever a line has room. Outside boss rooms the guard may start until line 92.
- **Late frames:** from line 108 on (`YIELDS_BY`) the threads aren't drawn, and what would move behind a crowd is left out. Sparks wait from line 118 on (`SPARKS_BY`). While the cross still hits, nobody is dragged (`watching`), so one frame never pays for both. For every blade, whoever comes after line 60 of a frame gets no stars and no flame (`CROWNS_BY`), and a picture that gets to its effects after scanline 130 ends there (`EFFECTS_BY`).
- **Memory:** their variables are at `C0DA` to `C0EC`, right after the fists'.

## B4 weapons ready to join

Both files belong together. The candidate stays here until the engine worker joins it. The patch applies cleanly to knight.blood at SHA-256 `6839b21dc8bd8746cdafa016774c111abf24c419df7fc2804b221e4c4823a826` (commit `d7d1e0e`). It only changes knight.blood. Every hunk names its label or table.

The unpatched root with the new file passed Blood check and all 61 Blood tests. The unchanged engine ROM passed 69 proofs at 115 lines. Its bank checker still sees references in the file but the engine never emits their labels. It reported 32 missing labels on the final candidate. Removing the unlinked file restored 866 checks with zero wrong. Do not install the file on its own.

## Joining

Start in the repo root. For a disposable rehearsal copy the root Blood files to a fresh directory and run the same steps in that directory, keeping W and D pointed to this checkout.

```sh
set -eu
export PATH="$HOME/.blood/bin:$PATH" PY="$HOME/.wick-py/bin/python"
export W="$PWD/work/weapons" D="$PWD/work/engine/tools"
export PYTHONPATH="$W:$D" PYTHONDONTWRITEBYTECODE=1
scratch=$(mktemp -d)
cp ./*.blood "$scratch/"
cd "$scratch"
export WORK="$PWD" ROM="$PWD/build/wick-knight"
git apply --check "$W/engine.patch"
cp "$W/knight_arms.blood" .
git apply "$W/engine.patch"
blood check && blood test && blood run
"$D/py" "$D/banks.py" "$WORK"
sha256sum build/*.gbc
# The engine suite writes lit.png beside itself. Run unchanged copies in scratch.
cp "$D/proofs.py" "$D/klib.py" .
"$D/py" proofs.py >engine.log 2>&1
grep -Fx 'failed: 0 of 69' engine.log
! grep -E 'FAIL|Traceback|ignored in' engine.log
"$D/py" "$W/arms_proofs.py"
"$D/py" "$W/speeds.py"
"$D/py" "$W/group.py"
"$D/py" "$W/trace.py"
"$D/py" "$W/sheet.py"
```

For the actual join, copy knight_arms.blood to the root and apply engine.patch there together. If B1 has moved, port the named hunks in the engine worker's copy. Keep B1's canonical order, existing weapon_voices and reward tests. The stand-in ambush still picks from its original subset. B1 owns the live offers. Recheck the tests and banks on that joined ROM before committing.

- **Rows and banks.** blades() and embers() forward to the module. READY_WEAPONS is 0xFFFF. bars(id) supplies the three 1–7 card lengths. Emit fixed in bank 0, knight_weapons.art in fresh banks, tables with hero_frames, combat with player in the next bank, and fight with strike. The four HOOKS entries map arm_look, arm_start, arm_active and arm_shot to arms_look, arms_start, arms_active and arms_shot. All may clobber registers. C is the weapon ID, B the blade step for start/active. Only arm_shot returns carry, set for its own launch (side Gob or mines).
- **Contact.** spawn caches m_hits per slot. arm_watch tracks target-specific readiness, arm_contact tests the actual victim before shove or boss damage, arm_shove handles Hook and Hammer. Reuse B1's crit_after_roll, crit_streak, crit_last_step and crit_slashed. arm_active writes hit_x/w/y/h from the stroke's ink. The Pin's leading art is fitted to its original boxes so the husk guard still works. The Cap blocks holding to heal, smoulder recovery and lamp healing. A rest still saves.
- **Shots.** Preserve all six eight-byte slots and clear the last two bytes on every add_shot. Byte 5 remains the engine return flag. Bytes 6–7 hold the victim mask, with bit 12 for a boss, 14 for descent and 15 for a blast. arm_fly and arm_ground handle motion and terrain. arm_wave widens blast contact. arm_touch gets HL at shot Y, keeps BCDE and sets carry for a repeat. shot_lands returns Z to stop testing a dead target. The ordinary miss path is unrolled. All eight embers use the engine's 14-frame weak stagger from FEEL. Their knock varies. Coordinate B3's extra pierce with arm_touch before allowing it to use the mask.
- **Display.** CF00–0F holds offsets, flags, timers and OAM boundaries, CF10–1B initial HP, CF20–2B drag marks and CF30–7F two-line counts. Bank 0 OBJ tiles 200–211 are the hands, 218–239 the stroke. Bank 1 reserves 0–17 for B3, uses 18–81 for floor icons and 82–117 for compact shots. The temporary pause_icons transfer and status strip can go when B2 replaces the page. Keep arm_tint, arm_pose, hand, shot_picture and the draw_cut alias for instrumentation.
- **Crowds.** Draw the hero and rotating creature list ahead of shots and effects. Keep the engine's stride of five slots, starting the next frame at the third occupied entry. For one or two neighbours, arm_lines budgets the body and neighbours first, then the blade and extras, preserving overlap order. It skips empty scenes, larger crowds and late frames (LY ≥ 76). The PPU then selects the first ten sprites per line. The ordinary FX path uses pair, and full OAM skips invisible work. A busy critical uses a compact star.

## Final proof run

A clean scratch rebuild from the patch produced wick-knight SHA-256 `f08e2bb39ad3637d4e6fd26605b9b5361a8cca6edd552e3f01e90905e906c41a`. Blood check, 61/61 tests, run and 907 bank checks passed. Both older games retained the required hashes. All 69 unchanged engine proofs passed, including Pin, Spark, hooks, rewards and the husk guard. The stack probe saw 68 bytes spare.

- The initial port failed only the six-crawler proof at 35/48. All 12 halves are now listed 48/48, with the least selected half visible on 31 of 48 frames at line 108. Attacking for 96 frames with six crawlers in sparse and dense slots gave at most two consecutive missed frames per creature for blades and one for embers. A separate 70-frame two-brute proof checks both are present and no shadow OAM line exceeds ten. The stronger check caught the old filter removing a whole brute even when the line count passed.
- All 16 suites passed. Each direction checks press response, blade roll cancel, real damage to a crawler, brute and repositioned yard boss, positive and negative power_hit critical bits, and either 39 blade poses across the eight blades (ink within two pixels) or shot paths and weak stagger. The idle blade uses steel palette 4 and pulses with struck palette 2 when eligible. The Hook follow-up uses a real drag. Pause icons match the equipped art. The Cap tests both layouts, three real relight hits and a lamp.
- Hook errors accumulate and raise outside PyBoy. Injecting three exceptions at after_vblank produced three tracebacks and exit 1. This also caught a Whip tip clipped in empty rooms during the two-neighbour change. Skipping the filter when there are no actors restored the ink proof.
- The engine speed fixture peaked at 110/154. The loadout variant equips through a pickup before entering room 4. It runs the same six rounds of 40 frames, including the engine's DMA allowance, and asserts unrounded cost ≤119 and zero drops. Peaks below are rounded as in the engine. The two setups have different starting state. group.py profiles each loadout and trace.py profiles the engine setup.
- DPS uses a still brute for 600 ticks per direction with glow refilled and attacks tapped or held. Distance is 24 pixels, except Gob at 51 and mines 13 behind. Natural criticals and burns count. Both directions agreed. Max/min was 1.2083 for blades and 1.1667 for embers. Compare within each class only. Pin and Spark keep their original damage, timings and critical rules.

| ID | Weapon | Damage | Steps | Every / recovery | Critical | DPS | Peak lines |
|---|---|---|---|---|---|---|---|
| 0 | Pin | 2/4 | 3 | 12/20 | After roll | 9.6 | 111 |
| 1 | Twin needles | 1/1 | 5 | 5/10 | Eight-hit streak | 11.6 | 113 |
| 2 | Match spear | 3/3 | 3 | 20/26 | Third ignites | 11.4 | 103 |
| 3 | Scissors | 2/3 | 3 | 10/17 | Behind | 9.8 | 112 |
| 4 | Fishhook | 2/4 | 2 | 15/18 | After drag | 9.8 | 107 |
| 5 | Thorn whip | 3/4 | 3 | 16/22 | Tip | 10 | 117 |
| 6 | Bell hammer | 4/5 | 3 | 22/28 | Stunned | 9.9 | 113 |
| 7 | Snuffer's cap | 3/4 | 3 | 17/21 | Below half, bosses exempt | 10 | 118 |
| 8 | Spark | 2 | 1 | 8 | Recently slashed | 15 | 111 |
| 9 | Scatter | 2 × 3 | 1 | 24 | Point blank | 15 | 110 |
| 10 | Gob | 3 | 1 | 21 | Descending | 16.8 | 113 |
| 11 | Long needle | 6 | 1 | 26 | Second target onward | 14.4 | 111 |
| 12 | Wax mines | 6 | 1 | 26 | Chasing | 14.4 | 111 |
| 13 | Halo | 4 | 1 | 17 | Swatted a shot | 14.4 | 118 |
| 14 | Drain jet | 1 | 1 | 4 | Against wall | 15 | 111 |
| 15 | Moth swarm | 1 × 3 | 1 | 12 | Kill rush | 15 | 112 |

## Still to prove after joining

This branch has plain hit units and stand-ins. Keep the rows in plain hits and let B1 scale them once. Recheck Cap thresholds against scaled spawn health, Match burn, the DPS harness's HP and divisor, boss HP and fixture IDs after B1 moves to quarters. Gate any new run or B3 heals under the Cap, including rest rooms, oils and Hungry. Verify Keen readiness, B3 pierce and tile use with real pages, effects and bosses. The controlled tests use injected enemy positions and some critical conditions. They sample side-shot trajectories and sprite selection on a shared line. They do not establish every angle, mixed crowd, boss overlay, hardware timing or a complete run. Reprofile the joined binary.
