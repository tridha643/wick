# Rooms after the double jump

The room order, kinds, sides, ability bits and mirror flags are unchanged. Rootwell still needs no ability on the main path until the shrine, then DASH for the boss exit. The run's own pool test passes. The five opening grids still come from the engine's `knight_rooms.slice()`. The solver now stops at that function's end, leaving out the test yard.

## Verified

The six fresh batches passed for 97 rooms and all 186 allowed orientations. Hub and opening 13/18, Rootwell 18/36, Belfry 17/34, Cistern 16/32, Mothwood 18/36, Hall 15/30. After the last change to Thorn Bed I reran Rootwell fresh, then all six with the cache. Each result matched its fresh log.

`blood check`, all 61 Blood tests, `blood run`, 990 bank checks and 74 PyBoy proofs passed. The old cartridge hashes still start with `27615d001982d95a` for Pepper Pop and `1f2aa3829615f30b` for Wickfall.

All 10 worm proofs passed, including eight 3,000-frame dodging runs with no hits. Widening the arena floor caused two hits in one of those runs. I restored its original width and extended the exit shelf one cell instead. In the final ROM I also landed a dash crossing in each of the nine DASH rooms with actors cleared. The tightest optional crossings were Hollow Husk, Open Stairwell and Flooded Cellar. On those, running for eight frames from the centre of the last takeoff tile, jumping again at frame 32 and dashing 14 frames later worked.

## What broke

With the starting air jump and 6 px lift, 16 rooms failed in both directions. Nine DASH and seven WINGS barriers opened early. The lists below include every failure. There were no other failures in the layout, wave, first-contact or escape checks. The old opening exception also flagged the high Needle Pit cache. The final checks use the engine's **8 px** lift from `0fcb7c6` (merged here via `origin/main` because local `main` was behind).

* **DASH** — Mouth of the Well, Hollow Husk, Thorn Bed, Thorn Hurdles, Under the Bells, Open Stairwell, Ringer's Loft, Flooded Cellar and Dry Dock. Low roofs cut off long arcs. Wider gaps separate the high doorways from the stairs underneath. Ringer's Loft now has wax across the hole so spikes can't give the dash back by pogo.
* **WINGS** — Scaffold, Window Seat, Too High, Dry Fountain, Down the Roots, Thread Bridge and There and Back. Five-cell climbs separate the landing from the flue or next step. Slick walls block wall jumps.
* **CLING** — both air jumps can also reach the side doors in The Overflow, Drowned Stair and Hollow over Hollow, and the prizes in Dry Pipes and Inside the Trunk. All five still resist a single air jump with DASH and Flare. The solver prints these alternatives explicitly. This is physical reach. The run still checks its own door bits.

## First jumps

Waking and Small Lamp have flat routes. Broken Hall's shelves are optional over safe floor. Needle Pit is the first spike crossing, with the centre landing visible at takeoff. Great Hall has safe low shelves. At the Mouth of the Well a cache now sits three cells up and to the right of the first landing. Falling short lands on safe ground. The wax is in the opposite direction, on the optional dash route.

On the merged ROM in PyBoy, I cleared actors and started on the landing at (160, 96) in Mouth of the Well. Holding right with A for six frames, then pressing A again for 18 frames at frame 13, 17 or 21 landed on the shelf. Frame 25 missed safely. In Needle Pit I started at (16, 112) and ran right seven frames. All 16 combinations of first holds of 4, 6, 8 or 12 frames and second presses at 13, 17, 21 or 25 reached the island without damage. These are movement checks with enemies removed.

The high cache in Needle Pit doesn't require a fly. At (224, 112), press A for 16 frames, release for three, hold A for 11, then A + Up + B for four. Repeat from the ground. Three hits paid 12 wax in the ROM with every other actor removed. The solver checks for safe footing below the cache and a clear vertical path for this jump and up slash. It no longer waives failed route checks in the opening.

## What the checks mean

The careful search runs at 19/16 px per frame, jumps at −60 and −49, uses a 39 px dash and never needs the lift. The fast pass tries a smaller set of presses from every safe footing, even unreachable ones. If that fails it tries the full search from the generous player's reachable landings. The generous search keeps rising and falling paths separately so it can land on one-way shelves. It allows the kill rush, eight coyote frames, an 8 px lift, dash and pogo resets, one free air jump and a second with WINGS.

DASH is tested against the starting kit since it comes first. Other locks are tested with every other ability. Locks test reaching the shelf or passage, not firing at a cache through a wall. Moving creatures, deliberately taking damage, and combat stalls aren't exhaustively simulated. These are room checks, not a seeded playthrough. The scripted ROM inputs are spot checks. For the WINGS climbs I tried A held with one-frame releases on frames 18 and 34, moving toward the wall. All seven rooms had a working climb with WINGS. Without it, those same inputs came up short. For the first jump in Too High, jump straight up beside the step before steering across. Running straight at it from underneath hits the underside.

## Recheck

From the repository root, one area at a time. The solver runs two workers. To repeat the baseline, use the old pool with the new tools as shown below. That now includes the 8 px lift.

```sh
export PATH="$HOME/.blood/bin:$PATH"
export WORK="$PWD" PY="$HOME/.wick-py/bin/python"
# Optional baseline
# git show 52e9276:knight_pool.blood > /tmp/wick-old-pool.blood
# export POOL=/tmp/wick-old-pool.blood
for area in hub rootwell belfry cistern mothwood hall; do
  nice -n 10 timeout -k 5 240 "$PY" tools/solve_rooms.py --fresh -v "$area"
done
unset POOL
blood check && blood test && blood run
sha256sum build/pepper-pop.gbc build/wickfall.gbc
(cd work/engine/tools && ./py banks.py "$WORK" && ./py proofs.py)
(cd work/bosses-early/tests && "$PY" bossproofs.py worm)
```

## Layouts

These use the tiles and markers from `tools/draw_rooms.py`. Before is on the left.

![Rootwell](rootwell.png)
![Belfry](belfry.png)
![Cistern](cistern.png)
![Mothwood](mothwood.png)
