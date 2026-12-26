# Wick power and rewards

Built against engine 234b0ef, including the creatures, all 16 weapons and the new buttons from 69db334. Cherry-pick the power commit onto that engine. The commit includes the run changes. Install the candidate and the hook patch together. An unlinked Blood file in the root would leave the bank checker looking for labels the engine never emits.

```sh
git apply --check work/power/engine.patch
cp work/power/knight_power.blood .
git apply work/power/engine.patch
```

The patch changes knight.blood and three fixtures in work/engine/tools/proofs.py. Smoke hits are spaced outside the combo window so a Juggle bonus can't hide a wrong return. The creature count checks OBJ bank zero. The VBlank allowance includes every tile of a pop. No timing limits changed.

## Rebuild from the power branch before installation

```sh
set -eu
export PATH="$HOME/.blood/bin:$HOME/.wick-py/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
H="$PWD/work/power"
export WORK=$(mktemp -d)
mkdir -p "$WORK/work/engine/tools"
cp *.blood "$H/knight_power.blood" "$WORK/"
cp work/engine/tools/*.py "$WORK/work/engine/tools/"
cd "$WORK"
git apply "$H/engine.patch"
cp work/engine/tools/*.py .
export PYTHONPATH="$PWD:$H"
blood check && blood test && blood run
python banks.py .
sha256sum build/*.gbc
python proofs.py $(python -c 'from proofs import T; print(" ".join(f.__name__ for f in T[:43]))')
python proofs.py $(python -c 'from proofs import T; print(" ".join(f.__name__ for f in T[43:]))')
python arms.py
python "$H/buttons.py" combos buttons_one windows bodies volleys quiet homing book_save modifiers
python "$H/buttons.py" grades balance
python "$H/stack.py"
python "$H/pops.py"
```

Check the two proofs.py summaries for zero failures. The stack probe writes a sentinel below SP and watches the return from far. It never invokes a hook. The tests use controlled positions, HP and loadouts. Each combo starts from an empty book. After setup the scripts only press and release buttons, checking that the last input or impact changes its bit. The first layout test bypasses klib's button translation. The remaining scripts use layout two. The sheet is nine unretouched double-size captures.

## What goes where

- The run keeps power_book before run_fresh, low bit first through bit 22. power_best belongs to the current run. run_peak is transient. Save version 3 rejects version 2. run_combo takes the row in A, pays exactly 10 on discovery and returns carry. run_clear checks CLEARED, includes the grade for fights and ambushes, doubles it if unhurt, and preserves the extra 15 for a clean ambush. The engine restores its purse before showering the returned amount. The Start book page belongs to the pages worker.
- Power takes CA00–CAFF, OBJ bank 1 tiles 0–17 and two ROM banks. The eight HOOKS entries use the STEPB registers. power_hurt calls run_hurt once and returns carry for real damage. power_kill calls run_kill and run_score. Bit 4 of C denotes smoke. power_change refreshes equipment, and run_tick owns the flare clock.
- power_shot takes cooldown in C and returns cooldown in A and a charge flag in B. Each pellet gets a trigger tag. Shot bytes 6–7 keep the same 13 target bits as arm_touch. Gob, Long needle, mines and Halo keep arm_touch. Ordinary shots with Piercing use power_touch to skip repeats and stop on the second distinct victim.
- A throw chooses its line on the first tick of flight, after the swing has killed everyone it hit. m_rest holds the first victim's slot plus F_STATE, or 255 before contact. A free body stays hittable for up to 40 play ticks. Terrain and completed impacts end flight. A body never pays twice. count_living stops at two because the callers only need zero, one or more.
- power_draw appends a single notice after effects. Gift, weapon and lamp prompts still use the engine's layout selection. Power supplies the name and comparison above a weapon. The marker expires with the name. power_vblank sends dirty tiles and power_colour sets the flare palette. At full OAM a notice may disappear.

## Measurements and limits

The joined Knight SHA-256 is `c59db4a6c8805a9b02563b3eb2b422a4e0ed9d93d5b059fb9ed1ba165cec2e25`. Blood passed 67 tests, 1,675 bank checks and both older hashes. Engine proofs passed 43 + 42. The packed room reached 140/154 lines, up from 131 before linking power. All 16 weapon suites passed and their packed fights peaked at 145 with zero dropped frames. Across 2,912 VBlank samples the latest adjusted finish was line 152.1. The engine probe left 68 bytes spare. The largest measured power entry used 24 bytes including the caller's return address, right at the limit. These are emulator samples.

The run cartridge passed 122 behaviours, 400 exact save round trips, 1,248 interrupted writes, 1,648 single-bit errors, 3,000 rubbish saves and 300 saves across counter wrap. Both slots of a real pre-change battery loaded a fresh game under v3. To repeat that check with a v2 battery, call buttons.old_save(path) in the joined test environment.

All 23 rows unlocked, including eight critical signature endings. The tests cover two further blows on a body, two separate victims of one body, one-victim rejection, 45/46 and 20/21 play ticks, five flares, eight tempers, nine oils and 20 grade cases. The two-corner pickup test paid six wax by tick 33. The six matched fights used six, eight or ten 24-quarter targets, with either zero or one brute and a known book. Alternating One two bang and Double tap banked 375 after rest, against 185 from repeated slashes. Individual ratios ran from 1.70 to 2.50. These controlled fights don't predict a whole run.

Signature rows use a 50-point base because the book gives no prices for them. Keen margins are tuning choices. The proofs check unlocks and critical endings, not every edge of each area effect, every mix of tempers, or a physical cartridge.
