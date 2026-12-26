# Rooms with two full-strength jumps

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

## Recheck

Run from the repository root. The solver uses two workers. Run one area at a time. To repeat the old layout checks with the current solver, point `POOL` at a temporary copy of `git show 26055ab:knight_pool.blood`. The Needle Pit warning needs the old solver too.

```sh
export PATH="$HOME/.blood/bin:$PATH"
export WORK="$PWD" PY="$HOME/.wick-py/bin/python"
for area in hub rootwell belfry cistern mothwood hall; do
  nice -n 10 timeout -k 5 480 python3 tools/solve_rooms.py --fresh -v "$area"
done
blood check && blood test && blood run
sha256sum build/pepper-pop.gbc build/wickfall.gbc
(cd work/engine/tools && ./py banks.py "$WORK" && ./py proofs.py)
(cd work/bosses-early/tests && JOBS=1 "$PY" bossproofs.py worm avoidable beaten)
```
