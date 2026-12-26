# Fresh playtest follow-up

The wall, light and room changes are in the game files. The patches described in the older notes below are historical. Do not apply them again.

[Before and after on the ROM](entrances.png) · [All 35 changed layouts, each old room beside the new one](arrival-maps.png)

* The Crossing now has continuous rock on every unused edge. Active ways onward get a dithered beam in the area's rock palette. It stays below a floor lip. The entrance stays dark. Combat bars replace the light until the fight ends. The room baker stores both versions of each lit cell and the rock tiles that differ when an edge closes. The engine uses its existing drawing queue. Carved signs must stay free of digits because the beams use those ten tiles and two spare tiles.
* Waking keeps three crawlers on a higher shelf. Broken Hall sends two crawlers, then three opponents. Needle Pit has six safe cells before the first gap, one fly, and a lantern clear of the sign. The spike, pogo and death proofs start at the new gap.
* The landing in Mouth of the Well is clear. The crawler lives on the opposite shelf. Other creatures moved away from entrances, with the same species and counts outside Broken Hall and Needle Pit. Shortened empty side passages in Rootwell, Two Holes, Bark Chimney, Gnawed Trunk and Inside the Trunk. Reward alcoves still hold their prizes.
* The older Sinkhole pinch had already gone. Four more rooms needed an easier way back. Cracked Gallery has headroom by the upper shelf, a gap beside the lower one and a taller tunnel. Dry Pipes has a two-cell passage. There and Back has room to walk off the high ledge. The Board lost the shelf that caught the player under the blocks.
* Room IDs, door directions and the run graph are unchanged. Input recordings that assume the earlier fights or spike positions can diverge.

## Checks for this pass

After building as below, run these from the repository root.

```sh
nice -n 10 timeout 180 "$PY" work/rooms/arrivals.py
nice -n 10 timeout 180 "$PY" work/rooms/glance.py
timeout 1080 work/final/check --points 23
timeout 480 work/final/check --points 5
```

The solver checks level approaches for five steps and checks every drop to first support, including two columns either side. It also checks every standing or crouched position for a route to a main door after brittle walls break. The player can finish a roll, but cannot start another or request a drop through a thin floor. The existing solver still checks the intact and partly broken states with normal controls.

The ROM checks use the allowed room orientations. All 422 arrivals went 60 player updates without input or a damage attempt. The test zeros invulnerability before each player update. It closes the floor behind upward arrivals to prevent an immediate return through that opening. This test covers stationary arrivals from the fixture's starting state. It does not exhaust every speed, weapon or enemy timing.

The unused wall check compared 6,760 tiles and palettes against continuous rock at 422 openings. The light check entered by each of those openings with all ways available and inspected the highlights in video RAM. The Pit also showed bars in both orientations and relit the way out. Forcing the gates open during an ambush tripped the engine proof.

The final checks passed all 100 rooms in 192 playable orientations, 96 reward placements, 10,000 seeds including 320 in PyBoy, and 30,000 combat frames with no drops. The longest sprite loss was two frames. The engine reported 113 passes, though PyBoy ignored two empty video-memory reads in the unrelated hero picture callback. The only edit after those checks removed the Needle Pit window from behind the chain. The rebuild passed Blood's 68 tests, all 2,034 bank calls and the wall and light checks. Both legacy ROM hashes stayed the same.

The same seven CLING routes allow both air jumps instead. They are the cache in Heart of the Tower, the doors in The Overflow, Drowned Stair, Hollow over Hollow and Bark Chimney, and the prizes in Dry Pipes and Inside the Trunk.

# One glance and the wall grip

See [the room list and ROM pictures](ONE_GLANCE.md) for the current layouts. The sections below this one describe earlier movement passes.

## Integration

The combined build started from main at `c60d5f8` with this branch's pool and run. The lead already integrated the equivalent of `engine.patch`. **Apply the other two patches once** in the integration checkout before testing. The worker tested them on a copy outside its checkout because those engine files have another owner.

```sh
git apply --check work/rooms/cistern.patch work/rooms/doorways.patch
git apply work/rooms/cistern.patch work/rooms/doorways.patch
```

* `cistern.patch` updates the projectile's waterline and replaces the lever proof with a check for shallow water, no lever actors and open shelves.
* `doorways.patch` changes collision during the room bake. It is necessary for the dash timing results and for agreement with the solver.
* The Crossing hides the right passage until the far end has a usable destination. This also delays the old candle in the middle room until the Cistern or Mothwood shortcut exists. The first way out is the Rootwell drop beside the lamp.
* Room 39 is now Two Banks. The fork layouts, shrine positions and Crossing geometry have changed. Any input recordings tied to old coordinates need another run.

## Verification

```sh
export PATH="$HOME/.blood/bin:$PATH"
export WORK="$PWD" PY="$HOME/.wick-py/bin/python"
blood check && blood test && blood run
sha256sum build/pepper-pop.gbc build/wickfall.gbc
for area in hub rootwell belfry cistern mothwood hall; do
    nice -n 10 timeout -k 5 480 python3 tools/solve_rooms.py --fresh -v "$area" || break
done
(cd work/engine/tools && ./py banks.py "$WORK" && ./py proofs.py)
nice -n 10 timeout -k 5 120 "$PY" work/rooms/glance.py
nice -n 10 timeout -k 5 320 "$PY" work/rooms/timings.py
```

The fresh solver passed 97 rooms in 186 playable orientations. Hub and opening 13/18, Rootwell 18/36, Belfry 17/34, Cistern 16/32, Mothwood 18/36, Hall 15/30. Blood passed 67 tests, the bank checker found zero wrong calls in 1,921, and all 98 engine proofs passed with two workers. The old ROMs retained SHA-256 prefixes `27615d001982d95a` and `1f2aa3829615f30b`. The extra ROM script checks all 16 boss combinations, the five areas' side routes and fork rewards on a generated run, and the rock above every side doorway. Pass it an output PNG path to capture the forks.

# Forgiving dash crossings

The five dash locks share a short jump over hot wax beneath a low ceiling. Two clear rows over the wax leave room to dash. Without the dash, the ceiling cuts the double jump short. The far side is solid so you can stand there and jump back. Falling short drops you back into the room. Touching wax costs one mask and returns you to the last safe ground.

* Thorn Bed keeps the worm's floor and the Great Lamp. From the floor, double jump onto the new centre shelf for a running start.
* Under the Bells puts a broad landing by the left door. Jump up through the right end of the platform above the bell.
* Open Stairwell crosses from the entry to the opposite balcony. A new intermediate step lets you climb back up from below without DASH.
* Flooded Cellar has a solid middle platform above the lever and a stepped wax spill. The top door still opens onto a safe shelf.
* Dry Dock starts the crossing beside the lamp. Two extra steps lead up from the inlet.
* Window Seat, Thread Bridge and There and Back give WINGS more room to land. Holding a direction through a double tap used to carry the hero through a doorway or into the next pool of wax.

The room order, kinds, door sides, abilities, mirror flags and creature counts are unchanged. The playthrough bot's hardcoded Thorn Bed shelf must move from row 3 to row 5. The room and run code still use the same door bits.

## ROM timings

Each pair gives the original and mirrored landing counts, in that order. Each count is out of 40. Success means landing on the intended shelf on the first try without taking damage. For DASH, standard means Down plus direction and jump. For WINGS it means three jumps. Tap adds an air dash to the climb or replaces the dash chord on a crossing. Each tap result requires the ROM to register the air dash.

| Room | Direction | Standard before | Standard now | Tap before | Tap now |
| --- | --- | ---: | ---: | ---: | ---: |
| Thorn bed | R/L | 0, 0 | 34, 34 | 0, 0 | 34, 34 |
| Under the bells | L/R | 0, 0 | 34, 34 | 0, 0 | 34, 34 |
| Open stairwell | R/L | 0, 0 | 34, 34 | 0, 0 | 34, 34 |
| Flooded cellar | R/L | 0, 0 | 34, 34 | 0, 0 | 34, 34 |
| Dry dock | L/R | 0, 0 | 34, 34 | 0, 0 | 34, 34 |
| Scaffold | R/L | 40, 40 | 40, 40 | 39, 39 | 39, 39 |
| Window seat | L/R | 40, 40 | 40, 40 | 10, 10 | 39, 39 |
| Too high | R/L | 40, 40 | 40, 40 | 39, 39 | 39, 39 |
| Dry fountain | R/L | 40, 40 | 40, 40 | 39, 39 | 39, 39 |
| Down the roots | R/L | 40, 40 | 40, 40 | 39, 39 | 39, 39 |
| Thread bridge | R/L | 40, 40 | 40, 40 | 10, 10 | 39, 39 |
| There and back | L/R | 35, 35 | 40, 40 | 0, 0 | 40, 40 |

Both builds use the burst dash from `f7ac1b9`. The earlier 10/40 result sampled second jumps up to frame 40. These samples use frames 16 to 30 in steps of two. Each second press is paired with five delays. Releases last two frames. The sampler uses the actual room in PyBoy, clears actors, sets the starting position and restores the same state for each attempt.

* DASH starts at running speed, with the centre 2, 7, 12, 17 or 22 px before the edge. Rotate those offsets across the grid. Dash 4, 8, 12, 16 or 20 frames after the second jump. Hold the direction throughout except for the two releases needed to tap. The taps are 6 to 13 frames apart.
* WINGS starts at rest beside the wall. Press a third time 14, 18, 22, 26 or 30 frames after the second press. Steer into the wall, except in Too High where the hero rises straight until the third press. For double taps start one tile farther from the wall and tap over the rim, with the last tap 16 frames after the third jump. These tests measure the lock itself, excluding the approach and the rest of the room.

## Before and after

The left images show the previous layouts. Both columns use the tiles and markers from `tools/draw_rooms.py`.

![Thorn Bed](dash-rootwell.png)
![Under the Bells, Open Stairwell and Window Seat](dash-belfry.png)
![Flooded Cellar and Dry Dock](dash-cistern.png)
![Thread Bridge and There and Back](dash-mothwood.png)

## Verification

All 97 rooms passed in all 186 allowed orientations with a fresh search. Hub and opening 13/18, Rootwell 18/36, Belfry 17/34, Cistern 16/32, Mothwood 18/36 and Hall 15/30. All five DASH locks still reject the starter kit. The same seven CLING alternatives listed below still require both air jumps to bypass the wall kick.

Blood check, all 67 tests, the build and 1,268 bank checks passed. Both protected ROM hashes match the values in AGENTS.md.

All 81 engine proofs passed. On the ROM, the 40 running starts with just a double jump landed zero times on every DASH crossing in each orientation. The first vertical rise through the ledge in There and Back also landed 40/40 in both orientations. For all ten return trips across the wax, jump straight up, release after 18 frames for two, jump again and dash back. All seven tested dash delays from 4 through 16 frames in steps of two worked, with a two-frame release before dashing.

The playthrough bot can start from rest at (8, 5) on the Thorn Bed shelf. Run right for 14 frames. Keep holding right and jump for 18, release for two, jump for ten, release for two, then Down plus jump for three. Hold right until landing. The mirrored sequence works too.

The worm bot beat the boss in all four fights. The separate `avoidable` check failed once in eight attempts on each layout. It took a hit at frame 459 on the old layout and 539 on the new one. In both cases the dodge bot triggered the new ground dash one frame before the hit. On the new layout it pressed right, neutral, right. A temporary test outside the checkout withheld a fresh side press in `WormHero.dodge` if `tap_wait` was active and `tap_side` matched. All eight 3,000-frame attempts then finished unhurt. The stock bot still needs that adjustment.

The careful solver uses the new 12-frame burst with the existing three-pixel safety margin. The generous lock search keeps its longer dash. Wall kicks now launch independently of the stronger air jump, at −49/16 px per frame for careful play and −50/16 for the generous search. CLING timing awaits the wall kick in the engine. Movement samples don't measure combat, moving enemies, damage boosts or whole runs.

Run in the repository root, one area at a time. The engine proof runner normally uses four workers. This invocation caps it at two.

```sh
export PATH="$HOME/.blood/bin:$PATH" WORK="$PWD" PY="$HOME/.wick-py/bin/python"
for area in hub rootwell belfry cistern mothwood hall; do
  nice -n 10 timeout -k 5 480 python3 tools/solve_rooms.py --fresh -v "$area" || break
done
blood check && blood test && blood run
sha256sum build/pepper-pop.gbc build/wickfall.gbc
nice -n 10 timeout -k 5 320 "$PY" work/rooms/timings.py
(cd work/engine/tools && ./py banks.py "$WORK" && ./py - <<'PY'
import multiprocessing, runpy
pool = multiprocessing.Pool
multiprocessing.Pool = lambda n, *args: pool(min(n, 2), *args)
runpy.run_path("proofs.py", run_name="__main__")
PY
)
(cd work/bosses-early/tests && JOBS=2 "$PY" bossproofs.py worm avoidable beaten)
```

For the baseline, build the previous pool outside the checkout.

```sh
old=$(mktemp -d)
git archive f7ac1b9 | tar -x -C "$old"
(cd "$old" && blood run)
ROM="$old/build/wick-knight" nice -n 10 timeout -k 5 320 "$PY" work/rooms/timings.py --before
```

---

# Previous pass at `593ec5d`

The starting kit now rises 72 px. With the 8 px ledge lift it can climb five tiles of solid wall. WINGS adds another jump in the air. These rooms keep the old order, kinds, door sides, ability bits, mirror flags and waves. Main routes still need at most DASH, first required at Rootwell's boss exit after the shrine. The five opening grids are unchanged.

## What broke

Against the original pool at `26055ab`, the fresh solver reported 15 early unlocks in both directions plus two cache warnings. Neither warning needed a new jump model.

* **Needle Pit** had a false alarm with DASH. Some starting points could now reach the shelf. That prevented the solver from considering an up slash from below for everyone else. It now checks both ways to hit the cache. In PyBoy at (224, 112), hold jump for 16 frames, release for three, jump for nine more, then hold jump, up and slash for four. Land and repeat. Three hits opened the cache and paid 12 wax.
* **Dry Fountain** had a real WINGS bypass. The generous player could get onto the five-tile shelf. The careful player could get down but couldn't get back up without the lift. In PyBoy, starting at (192, 128) and holding right and jump with a one-frame release on frame 19 reached the old shelf with no abilities. The new shelf is one tile higher.

## Layouts

The pictures show the old pool on the left and the revised pool on the right. They use the real tiles and the markers from `tools/draw_rooms.py`.

* **DASH** — Thorn Bed, Under the Bells, Open Stairwell, Flooded Cellar and Dry Dock now have seven empty tiles between takeoff and a one-way lip. You can land on it from above, but it gives no ledge lift. The stairs below no longer let you skip the crossing. Thorn Bed keeps the worm's floor and both breathing shelves. The exit is one tile up from the lip.
* **WINGS** — Scaffold, Window Seat, Dry Fountain, Down the Roots and Thread Bridge have six-tile climbs. The first step in Too High is six tiles tall too.
* **CLING** — The Overflow and Drowned Stair have taller pipes. Hollow over Hollow has a deeper shaft with room to step back out. Inside the Trunk has a higher first knothole.
* **Headroom** — Under the Stair, Valley of Shields, Clock Teeth, The Spillway, Garden Gate, Fallen Log, Hollow Tree, Gallery of Plinths, Falling Steps, The Hurdles and The Chandler have one or two extra rows clear above a central step or shelf. Six empty rows leave 96 px for the 22 px body and 72 px jump. Low passages under floors and roofs that keep DASH crossings locked are still low.

![Hub](hub.png)
![Rootwell](rootwell.png)
![Belfry](belfry.png)
![Cistern](cistern.png)
![Mothwood](mothwood.png)
![Hall](hall.png)

## Checks and limits

The six fresh batches passed for 97 rooms and all 186 allowed orientations. Hub and opening 13/18, Rootwell 18/36, Belfry 17/34, Cistern 16/32, Mothwood 18/36 and Hall 15/30. I reran Mothwood fresh after lowering Garden Gate's pedestal instead of moving its webs, because two engine proofs depend on their positions. Every room kept the same spawn types and counts. The final cached results matched all six fresh logs.

`blood check`, all 67 Blood tests, `blood run`, 1,263 bank checks and all 78 engine proofs passed. The complete SHA-256 hashes stayed unchanged for Pepper Pop and Wickfall (`27615d001982d95a…` and `1f2aa3829615f30b…`).

The solver reports seven places where WINGS and both air jumps can substitute for CLING. They are the doors in The Overflow, Drowned Stair, Hollow over Hollow and Bark Chimney, the prizes in Dry Pipes and Inside the Trunk, and the cache in Heart of the Tower. Bark Chimney and Heart of the Tower are new alternatives with the stronger jump. None of the seven opens with only one air jump plus DASH and Flare. The run still checks its own door bits.

On the ROM built with the new controls and animation from `9a39600`, all eleven checked takeoff spots allowed a 72 px rise. Each revised WINGS barrier stopped a full double jump and allowed a third jump. At Dry Fountain, hold right after the climb to stay on the shelf while slashing. Three slashes paid 12 wax.

All five revised dash crossings worked with the same timing. Run eight frames from the centre of the last tile. Hold jump for 34 frames, release for two and jump again. Dash 18 frames after the second press, releasing jump for one frame first. Keep holding the direction of travel throughout. Ten of 40 sampled timing pairs landed on each crossing. These are late second presses, so the jump can still be tight. Missing drops you back into the room.

The PyBoy movement checks used the original orientation and removed other actors. The Thorn Bed fight tests used the run itself. Eight 3,000-frame runs avoided every hit and four runs beat the worm across both orientations. The solver checks escape and access in the layout, including gates and levers. It samples careful inputs and grants extra reach when trying to bypass locks. It doesn't prove combat, routes using moving enemies or damage boosts, attacks through walls, or a complete run from every seed.
