# Wick B3 power, rewards and the combo book

Safe checkpoint for the Linux move. No file installed into the project, no commits, no packages. The complete unfinished source is knight_power.blood in this folder. I worked in /tmp/wick-b3. Read STEPB.md (updated hooks), SCREEN.md, ENGINE.md, FEEL.md, COMBOS.md, WEAPONS.md, RUN.md and the end of FULL.md in the Wick docs. The B3 task is to finish this one new file, prove on the real ROM and deliver it to the engine worker. Keep the shared engine untouched. Run blood check and blood test in a copy first, then in the project with that one file, removing it if either fails. I stopped before installation or blood test for the move.

## Reproduce the Mac test build

Use a scratch copy. The two patches are for that copy only. knight.patch is a unified diff against the project knight.blood at transfer time, including the test harness. baseline.patch reverts four moving dependencies to the exact versions present at the beginning of my tests. It is only needed for reproducing that baseline, never apply it to the shared project. The hero, run, UI and weapon files had changed upstream. The supplied helpers are snapshots from the shared proofs folder that the tests import. Use a Python with PyBoy and Pillow already available. From the folder containing this HANDOFF.md set ROOT to the directory containing the game’s main.blood. The examples assume the project files are at repo root.

```sh
export ROOT="$(git rev-parse --show-toplevel)"
export H="$PWD"
export PATH="$HOME/.blood/bin:$PATH"
WORK="$(mktemp -d)"
cp "$ROOT"/*.blood "$WORK"/
cd "$WORK"
patch -p1 < "$H/baseline.patch"
export ROM="$WORK/build/wick-knight"
export PYTHONPATH="$H:$H/helpers"
blood check && blood run
python3 "$H/helpers/proofs.py" speed
cp "$H/knight_power.blood" .
patch -p1 < "$H/knight.patch"
blood check && blood run
python3 "$H/helpers/banks.py" .
python3 - <<'PY'
from proof_power import Cart, combos_test, near, effects, sums, chain, balance
from more import keen, sig, pops, fired, upgrades
s=Cart()
for test in (combos_test, near, effects, sums, chain, balance, keen, sig, pops, fired, upgrades):
    test(s)
PY
python3 "$H/stack.py"
python3 "$H/profile3.py"
python3 "$H/helpers/proofs.py" speed swing_hits_each_creature_once slash_straight_out_of_roll_is_critical kill_pays_and_body_hurts clash_then_execute
```

If the engine was integrated before transfer and a patch does not apply, read the hunks and port the mailbox to the new test copy. Do not force either patch over new work. Only the reproduction ROM has the DF00 mailbox after wait_frame. Command 1 runs the bank-zero entry in DF05-06 once, copies C B E D from DF01-04 with A=C, records A/carry/B/D at DF08-0B and sets DF0C. Command 2 holds the rest of play. Clearing DF00 plays normally. test_enter and test_exit are stack measurement points. This is genuine Blood-built SM83 code in the Knight ROM. Cart.seq supplies scripted landed moves and target conditions directly at the hooks. It does not simulate all combos via buttons. The speed proof runs actual buttons with the mailbox off. all.py and more.py run individual tests and print exceptions without a nonzero status, so use the fail-fast command above. see.py optionally writes pops.png beside helpers/klib.py.

Override ROM for the helpers. Use the project virtual environment for PyBoy.

## What passed

- Last local build passed blood check, blood run and banks.py with 960 calls and zero errors. Code/data bank ended at 7040 hex, word art bank at 7880, each starting at 4000. All variable RAM is CA00-CAFF plus the engine’s existing actor, damage, FX, bead and sprite bytes. The only reserved video space is bank 1 OBJ tiles 0-17. This overlaps the old arc_side graphics. B4 replaces the arcs. Confirm tile ownership with the new engine before landing.
- PyBoy triggered 15 common and 8 signature rows, 23 near misses, exact 45/46 and 20/21 boundaries, first-time payment and book bits, repeat payments, interruption by hurt, all 8 signature effects on test actors, hang and launch. Room grades paid once with and without damage, chain reached 9, extended and expired. Full-distance wax arrived in 38 play ticks. The one-pop OAM tests passed for hurt, heal, kill, wax, weapon, combo and break, including full OAM and a 60-draw ceiling. I also inspected a screenshot of a normal kill, wax and health.
- Five flare effects and pickup/expiry, eight tempers including positive Keen cases for all 16 weapon IDs, nine oils at their effect boundaries, 360 score cases including style, 256 incoming weapon damage values, 255 Greed damage values, wax capped at 9999, points and merged total capped at 999999. Piercing was tested as an extra-pierce return value. The ordinary shot collision code in the patch still needs a controller test. All eight upgrade transactions returned success and incremented the correct flags. The last assertion in more.upgrades expected 12 glow and got 11. Source says GLOW_FIRST 9 and GLOW_STEP 2. I corrected the test expectation in the handoff to 11, but did not rerun that corrected test before the stop. Verify the rest of that assertion and the actual choice/shop/death/forge benefits through B1. The permanent rules live in knight_run.
- Packed ambush via proofs.py speed was 115 lines with the updated empty hooks and 123 with B3, zero dropped frames, exactly +8. Step A before those hooks was 114. Same proof and PyBoy timing adjustment for both. This is a difference of maxima. Repeat after integrating, especially if the baseline required is the older 114. profile3.py shows individual call timing using LY without the adjustment. Stack sentinel from before the call showed 24 bytes at peak in sampled kills, 22 for hits, 20 for moves. No margin for more nested calls. These are samples, not a bound on every possible state.
- Scripted six-kill fight with five weak, one tough, no hurt, book already known, same number of blows and 13 ticks between kills. Slash-only earned 25 wax and 535 points, peak x6. Cycling UPPERCUT, ONE TWO BANG and DOUBLE TAP earned 46 wax and 1370 points, peak x9. 1.84x before rest conversion or 59/30 = 1.97x if each 100 points adds one wax. The rest conversion arithmetic is a projection. No whole-run balance claim.

## How to join

- Call pepper.knight_power.memory(mut p) before assembly. Add ("power_book",3) and ("power_best",1) to the run kept list, zero on erase. Book at CA10 is LSB first. CA13 holds run best. B2 uses these labels. Call player(mut p) in bank 0, data(mut p) and pictures(mut p) each at the start of a fresh bank. The test copy uses knight_run.stand_in for graph data, the real run payment and clock code, and the old engine for room traversal. Resolve duplicated run and engine symbols per RUN.md when B1 arrives. Never ship the test mailbox or duplicate run stubs.
- HOOKS maps power_reset/tick/hit/kill/move/hurt/wax/draw to pw_ plus the same suffix. C is primary, B secondary, DE actor. pw_hit returns A before doubling and carry for critical, including incoming B bit 7. The engine doubles with saturation. E=C0 for bosses. power_move uses the revised MOVE_ numbers, converted into book codes. Test-only C=7 denotes a hammer floor slam, also detected via landed/cut_aim. BODY hits need separate victims. The installed engine originally destroyed a thrown body after its first hit. BOWLING needs a second contact from the same body to be reachable in actual play. The 40-frame post-kill body window needs engine work too.
- pw_reset C=1 resets the run best and counters, C=0 clears room state. The book persists. power_change is a fixed-bank call for equipment/temper/oil changes. The 16-byte block is CA00-0F. pw_tick sees flare changes after run_tick and handles timers, healing detection, field flare pickup and the eight beads. power_flare C=flare at m_x/m_y for last-wave drops, power_grade at a completed encounter if not already graded. The power_active byte is deliberately named differently from power_flare. A collision with a ROM label caused recomputation every tick in an earlier draft.
- pw_kill owns run_kill, score, drops and extra effects. Keep the engine's normal glow on kill. Remove old chain/wax addition in dies, use power_rush for haste. Engine should use power_chain minus 1 for kill sounds. Smoke takes C bit 16. Boss C bit 8 has its own wax rain. power_drop takes C amount at m_x/m_y. power_flush on departure. Drop records use byte 5 for excess over one. Skip the old beads_update and old increment after power_wax. Avoid double payments. The run stubs always return to bank 1, so pw_run_* in bank zero restore bank_now.
- lose_mask calls pw_hurt via hook with C damage. It already calls run_hurt, stores masks, smoulder and hurt sound. The copy checks carry for actual damage and skips old subtraction. pw_lost also signals actual damage if the engine only allows memory results. Prevent repeated contact when shielding. power_heal can be called on a heal, otherwise tick picks it up.
- In actor before gravity, when pw_pending is nonzero, power_actor handles Echo, launches and thorns. Carry suspends gravity. Restrict to living targets and handle zero HP after secondary damage. In gun, power_shot C normal cooldown returns A adjusted cooldown, B paid-shot flag, D extra pierce. Apply before paying. In add_shot clear shot byte 6. In B4 arm_touch ordinary shot path use fixed power_touch with HL at shot life. Carry skips a duplicate, HL/BCDE preserved. Existing B4 masks for inherent multi-target shots need coordination.
- power_draw last before hide_rest, power_vblank before vblank, power_colour after palette upload. Both latter calls are fixed. power_weapon C ground ID and B 0 up, 1 down or 2 NEW replaces look_weapon arrow, using m_x/m_y. The test patch always passes up. Real level comparison and held bits need B1. The existing health-size flame stays. WICKED calls sfx_reward 16 for drums but still needs the engine to hold its tall flame without changing movement.

## Next three steps

1. Reproduce in a scratch copy with the commands above, recheck upgrade assertions and speed. The initial graph and save are stand-ins. Use updated B1 for save round trips, the full eight permanent effects and dropped weapons. Work with the engine owner on hook call sites. This is not a file that can be installed with just HOOKS while the old direct health, wax, shot and bead code is active.
2. Finish real-input gaps. Exercise controller scripts for every combo and its near miss, especially the thrown-body lifetime and BOWLING, real hammer landing, roll then turn for BEHIND YOU, down-shot direction at impact and a flying enemy's JUGGLE. Check that no automatic THROW breaks desired strings. Hook tests use selected conditions and do not prove reachability. Confirm signature geometry, burning and echo kill attribution, boss handling, oil piercing, shot Heavy after flinch, one glow per swing for Bright, and no empty-shot advance for Bright. Keen rules and +50 signature bonuses are tuning assumptions because the book gives no signature price. The queue holds two pending echoes per actor. Current weak payout uses a single bead, and grade coins may be credited immediately when all eight slots fill. Verify clock behavior through freeze and slow motion. Some chained style and crack notices can immediately lose to a newer pop. Do a final visual pass on those, the field flare, WICKED and comparison arrows.
3. Run the real integrated ROM proofs, packed timing and stack checks after B4, banks.py, blood check and blood test. Keep all changes to shared files in your own copy. Hand back only knight_power.blood after passing checks, with actual integration sites, proofs and remaining gaps. No commits or installs requested.
