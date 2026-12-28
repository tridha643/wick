# Wick: the run system, how to call it

Owner: the run author. `knight_run.blood` has every system in FULL.md and FEEL.md, plus LEARN.md's "one new thing at a time". It's proven on the real 97-room pool.

## Hooking it up
```
memory(mut p, 0xC800)            // 512 bytes reserved (C800-C9FF), 503 used
player(mut p, HOME_BANK)         // bank 0
data(mut p, places, ready, kept) // any switchable bank
places = [pepper.knight_run.Place { area: r.room.area, kind: r.kind, enter: r.enter, leave: r.leave,
  side: r.side, needs: r.needs, side_needs: r.side_needs, mirror: r.mirror } for r in pool]
```
- `ready`: one bit per weapon that works in the engine. Weapon numbers are `pepper.knight_weapons`' (0 Pin, 1 Twin needles, 2 Match spear, 3 Scissors, 4 Hook, 5 Whip, 6 Hammer, 7 Cap, 8 Spark, 9 Scatter, 10 Gob, 11 Long needle, 12 Mines, 13 Halo, 14 Jet, 15 Moths; blades below 8). The first five weapons are `0x0307`; all sixteen are `0xFFFF`.
- `kept`: the engine's own saved bytes, as `[(label, size)]` (health, glow, embers, flags). This replaces `emit_save`.
- **Delete these from `declare_memory`:** `abilities blade ember layout lit masks_max outfit smoke_blade smoke_wax wax`.
- Delete the stand-ins too: `run_memory` (`run_room run_flip run_arrive run_reward run_locks run_offer run_exits`), `emit_run` and `emit_save`.
- The cartridge header needs battery RAM: `0x147 = 0x1B`, `0x149 = 2`.

## Entry points
All are `run_…`. They take A–E, overwrite HL, and answer in A–E and carry. Treat any register not listed as lost.

| Call | In | Out |
|---|---|---|
| `tick` | – | every frame of play; skip while paused, resting or shopping |
| `load` | DE = anything varying | carry: loaded; none: new game ready but unsaved |
| `new_game` | DE = anything varying | wipes both copies, then saves |
| `save` | – | – |
| `go` | A side (0 left, 1 right, 2 up, 3 down) | carry: moved, into another area too if the door leads there; else A = missing ability bits, 0x80 dark lamp, 0 shut |
| `depart` | A area | carry: there |
| `claim` | A index in `run_offer`, B oil slot to give up | carry; for a weapon, A,B,C = dropped weapon, level, tempers |
| `take` | A weapon, B level, C tempers | A,B,C = the old one |
| `buy` | A item: 0, 1, 2 weapons, 3 health, 4 oil; B oil slot | carry, with A,B,C as in `claim` |
| `quote` / `upgrade` | A 0–7 | BC = price in BCD, carry / carry when bought; saves itself. No carry from `quote`: don't show that upgrade |
| `forge` | A hand: 0 blade, 1 ember | carry; `run_cards[3]` holds 0–7 for a temper, 8 + weapon for its move, 0xFF for none |
| `temper` | A hand, B card 0–2 | carry: temper or move added, level +1 up to VII |
| `open_prize` | A 0 time, 1 streak | carry; A weapon and B level, or A = 0xFF and 40 wax paid |
| `kill` | A bits: 1 tough, 2 by ember | A bits: 1 fill glow, 2 heal one, 4 drop one extra wax; B flare or 0xFF |
| `score` | DE base points in BCD (`POINTS_*`), B multiplier 1–18 (chain, doubled for style) | C,D,E = points made, six BCD digits |
| `hurt` | A damage, B health | A health left, Z = dead |
| `earn` | A wax | doubles for Greed and Magnet |
| `drop` | A the creature's weapon | carry: drops it, A,B = weapon, level. Never in the opening rooms |
| `drop_flare` / `take_flare` | – / A flare | A flare / carry: lit |
| `mark` | A bits | sets this node's state; the top four bits are yours |
| `clear` | – | A = wax paid for an unhurt ambush |
| `boss` / `light` | – | answers like `drop` / Great Lamp lit |
| `smoke` | – | wax returned; weapons stay readable from `smoke_blade` |
| `die` / `win` | A killer / – | does the accounts, wakes the next candle in the Crossing, saves |
| `map` | A node | carry; B column, C row, D kind, E state |
| `dress` / `set_night` | A 1 or 0xFF / A 0–3 | next or previous outfit / carry if open |
| `percent` | – | A |
| `health` / `power` | A hits / A damage, B level | A, both in quarters |

A failed `claim`, `buy`, `upgrade`, `forge` or `temper` gives A = 1 too dear, 2 gone, 3 hands full.

## One new thing at a time
`run_met` is saved, and survives death. **Show a thing only if its bit is set.** The run already refuses the calls, prices and rewards behind a clear bit, so the engine only has to hide pictures.

| Bit | Constant | Set by | Until then |
|---|---|---|---|
| 1 | `MET_OILS` | first rest room | no oils anywhere; Rootwell's fork is weapon or wax |
| 2 | `MET_CABINET` | first death | `quote` and `upgrade` say no. Hide the cabinet and the candle shelf |
| 4 | `MET_FLARES` | second area | `kill` and `drop_flare` answer 0xFF |
| 8 | `MET_FORGE` | second area | no forge at forks; `run_forge_open` is 0 in rest rooms |
| 16 | `MET_PRIZES` | second area | `open_prize` says gone. Hide both prize doors |
| 32 | `MET_CHANDLER` | third area | no chandler at forks |
| 64 | `MET_TRIALS` | third area | the trial's door is shut and it isn't on the map; no shards |
| 128 | `TOOK_FLARE` | first flare taken | see below |

- "Second" and "third" count **different** areas ever entered, in any run. Dying in Rootwell and going back isn't a second area.
- **First flare:** in the second area, the first kill in every room drops White heat until one is taken. Place it over solid ground, away from spikes.
- **Cabinet:** an upgrade is only on sale once what it improves has been met (longer flares, third card, third shop item, first oil).
- **A win sets every bit.**
- **Health** starts at 6 on every run. Three Taller candle steps bring `masks_max` to 9. On the first run only, `run_novice` is 1 so Rootwell’s weak creatures attack one at a time.

## The Crossing's doors
`run_exits` and `run_locks` now follow the pool's three rooms, so walking into a doorway with `go` is enough. A gate that isn't open has lock 0x80.

| Room | Ways out |
|---|---|
| 0 burnt candles | right to room 1, down to Rootwell, up to the Belfry |
| 1 the sealed door | left, right, up to Snuffer's Hall |
| 2 far end | left, right to Mothwood, down to the Cistern |

## Reward stands
Offers don't match stands one to one everywhere.

| Room | Stands | Offers |
|---|---|---|
| Shrine | 1 | the ability; once owned, one weapon, for whichever hand holds the lower level |
| Rest | 6: two in the niches, then four | prize doors, three oils, one spare for the forge or cabinet |
| Chandler | 5 | two weapons, a third (if bought), health, oil |
| Crossing room 0 | 2 | first oil (a choice of **two**), then the starting weapon on the same stands |
| Fork's two rooms, ambush | 0 | the engine places the reward |

## RAM to read
- **What the player has met:** `run_met run_novice`
- **Room:** `run_area run_node run_kind run_room run_flip run_arrive run_exits[4] run_locks[4] run_signs[4]`
- **Rewards:** `run_reward run_offer[4]` (a shop's oil is `[3]`) `run_prices[10]` (BCD) `run_sold run_prize run_options[2] run_gates`
- **Reward codes:** 1 weapon, 2 choice of two, 3 shop, 4 oil, 5 ability, 6 shard, 7 three oils, 8 starting weapon choice, 9 forge, 10 wax cache
- **In hand:** `blade run_blade_level run_blade_temper`, `ember run_ember_level run_ember_temper`, `run_oils[3] run_oil_mask[2]`
- **Weapon level:** bits 0–6 hold I–VII, bit 7 marks a forge move. Pass the whole byte through swaps, drops, smoke and saves.
- **Flare:** `run_flare` (0xFF = none), `run_flare_time` out of `run_flare_full`, in steps of 4 frames
- **Tempers:** bits 0–7 are Burning, Greedy, Hungry, Heavy, Bright, Keen, Echo, Brittle
- **Points (BCD, highest first):** `run_points[3] run_area_points[3] run_points_wax[2] run_best_points[3] run_shelf_points[24]`; `run_shelf_best` is the slot to mark, or 0xFF
- **Difficulty:** `run_hits run_pain run_level run_heal` (glow per heal) `masks_max run_glow_max`
- **Records:** `wax[4] run_bank[4] run_up[8] run_shelf[16]` (area×16+node, then killer; 0xFE = won) `run_time[2] run_best[2] run_new_outfit run_smoke_here run_forge_open`

## Calling it, step by step
1. **Boot:** call `load`. If there's no carry, set your `kept` bytes, then `save`. For erase, call `new_game`, set your `kept` bytes, then `save`.
2. **Show a room:** draw `run_room` with `run_flip`, and put the hero at side `run_arrive`.
3. **Door:** call `go`. On carry, show the new room and `save`. Otherwise show what the lock needs. The last opening room has no way out of its own, so call `depart` with A = 0 when its lamp is lit.
4. **Crossing gate:** `go` through it like any door, then `save`. `depart` still works. You give full health here.
5. **Kill:** call `kill`, `score` and `earn`; for a tough creature also `drop`. Pick a dropped weapon up with `take`, C = 0.
6. **Ambush's last wave:** call `drop_flare`. You count its 480 frames on the floor.
7. **Room won:** call `clear`, or `boss` and then `light` in an arena.
8. **Reward:** read `run_reward`. A reward can be followed by another: in the Crossing, claiming the free oil brings up the weapon choice. Use `buy` for 3, `forge` then `temper` for 9, and `claim` for the rest. Then `save`.
9. **Rest room:** `go` has already turned points into wax and banked the purse. Count up from `run_points_wax`, give full health, then offer oils, and whatever of forge, cabinet and prize doors has been met.
10. **Death or win:** call `die` or `win` at that moment, before the animation. It wakes the next candle, so copy anything the death or ending screen needs from this run first.

## Sizes and speed
| | |
|---|---|
| Bank 0 | 271 bytes |
| Switchable bank | 9,537 bytes, 3,438 of them tables |
| RAM | 503 bytes, 165 of them saved |
| Each save copy | 168 bytes plus yours, at 0xA000 and 0xA200. Save version 2 |
| Stack | 24 bytes at most |

| Call | Worst M-cycles (a frame is 35,112) |
|---|---|
| Building an area | 47,559 |
| `load` | 55,344 |
| `die` / `win` | about 25,000 |
| `save` | 8,261 |
| `go` between rooms | under 4,800 |
| `kill` | 1,446 |
| `score` | 438 |

Building an area and `load` take up to 1.6 frames, so hide them in the fade.

## Tests, on the real machine code and the real 97 rooms
- **Whole runs:** 10,000 seeds × 10 progress profiles, all reaching the Snuffer, 0 broken rules. Two profiles start as a first run and a second run, and check the order above. Another ROM with all 16 weapons ready: 1,000 seeds a profile, 0 broken rules.
- **Area builds:** all 65,536 seeds in every area, 0 bad, and the fallback chain was never needed.
- **Doors:** `problems()` is empty, and every door faces the one it leads to.
- **Saves:** 400 round trips exact; 1,224 power cuts, one before every write, always left the old or the new save; 1,616 single-bit errors fell back to the older copy; 3,000 rubbish trials gave 0 bad loads.
- **Cold restarts:** correct at 57 doorways.
- **Behaviour checks:** all 120 hold, including a whole first run step by step.
- **`blood test`:** 54/54 in the project.

## Rules changed or filled in
- **Shared rooms:** rest rooms and chandlers repeat within a run.
- **Fork branches** for a weapon, oil, forge or wax are ordinary fight rooms.
- **First forks:** only weapons have been met in the first Rootwell, so the other door is a wax cache (30). It needs a door picture.
- **Treasure odds:** weapon 3/8, oil 2/8, wax 2/8, shard 1/8. Anything not met yet becomes wax. The cache pays 30, not FULL.md's 10, because 10 felt poor for a side room.
- **Weapons:** the first pool is Pin, Match spear, Twin needles, Lightning fork and Scatter, so two you don't hold are always on offer. Bosses give the Thorn whip (Rootwell), Rocket hammer (Belfry), Fire gatling (Cistern), Moth Queen (Mothwood) and Snuffer's cap (the Hall).
- **Prices of mine:** the third shop weapon costs 55 wax. A shard's fourth step pays 40 wax once the candle is full height.
- **Exits:** a shrine stays locked until its ability is claimed, and an arena until its lamp is lit.
- **Hall points:** the Hall has no rest room, so `win` turns its points into wax.
- **Full weapon at a forge:** one with two tempers can still take its move if offered. Otherwise let the player pick the other hand.
- **The first death ever** banks half the carried wax, and at least 60. What isn't half stays with the smoke. That covers Keep half or the first Deeper glow step. Taller candle costs 140, 220 and 320.
