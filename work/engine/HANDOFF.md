# Engine (part B1): handoff

You own `knight.blood`, `knight_rooms.blood` and `knight_art.blood`. Never edit, move or delete anyone else's file. Wick is a Game Boy Color game for the ModRetro Chromatic, written in Blood with the in-repo assembler `pepper.sm83`. Dead Cells is the baseline when a combat rule is unclear. Report completion only after the full game is finished. Use independent judgement to fill design gaps.

## Where it stands
| Step | State |
|---|---|
| Step A, the hooks for B2-B4, his flame as his health | done, accepted, **in the project** |
| B1a.1: weapon numbers in `knight_weapons`' order | done, proven and **installed in the project** on the Linux machine. Don't apply the patches again |
| B1a.2: wire `knight_run`, all 97 rooms, delete the stand-ins | **designed below, no code written** |
| B1b: wall cling, Flare, the great hall's right exit | not started (the exit comes free with B1a) |
| B1c: flood routine | not started |
| B1d: scripted walk through a whole run, docs, install, report | not started |
| B5: merge knight_pages, knight_power, knight_arms, knight_rig | later, as the lead hands them over |

The project's engine files are the last working install ("hooks"). Nothing half-finished of mine is in the project. **The project's `knight_run` already uses the new weapon numbers and its engine doesn't**, which is harmless because the engine there doesn't call `knight_run` yet.

## In this folder
- `source/`: my three files complete, and `knight.patch`, `knight_art.patch` against the project's versions (`knight_rooms` is unchanged, so its patch is empty). Apply the patches first; the complete files are the fallback.
- `tools/`: **the real tools**
  | File | What |
  |---|---|
  | `proofs.py` | 69 proofs on the real ROM. The gate for every change |
  | `klib.py` | PyBoy wrapper everything uses: read and write variables by name, hold buttons, `goto(room)`, `put(creature)` |
  | `banks.py` | finds calls from one switchable bank straight into another. Run it after every change |
  | `poolview.py` | draws a room as the console holds it; its `number(name)` gives a pool room's number |
  | `yard.py` | watch one boss or creature; other builders use it too |
  | `b.sh`, `snap.sh`, `py` | build, keep a snapshot, run Python |
  | `edk.py` | patch helper: replaces exact text and fails if the count is off |
  | `prof.py`, `cost.py`, `budget.py`, `gap.py` | handy: where a frame's time goes, and which gaps a plain jump crosses |
- `docs/`: every design file. SCREEN.md beats all others on what's shown. ENGINE.md and the hooks section of STEPB.md are mine; keep them true.
- `history/`: patches s46-s51b, only as examples. **Throwaway.** Everything else that was in `wick-knight/` (a1.py, b3.py, c1.py, dbg.py, eng.py, fight.py, s1-s45.py, t1.py, drain.sh, finale.sh, all PNGs, proofs_a6.py, new_proofs.txt...) was throwaway and is left behind.

## Setting up, and proving it again
Needs Blood 0.0.23 (`blood` on the PATH or in ~/.blood/bin) and Python 3.13 with `pyboy==2.9.1` and `pillow==13.0.0` (numpy 2.5.5, pysdl2-dll 2.32.10 came with them).
```
export WORK=$HOME/wk PY=/path/to/venv/bin/python     # WORK is your own copy, never the project
mkdir $WORK && cp -R <project>/*.blood <project>/emulator <project>/tools $WORK/
cd $WORK && patch knight.blood <here>/source/knight.patch && patch knight_art.blood <here>/source/knight_art.patch
cd <here>/tools && sh b.sh && ./py proofs.py && ./py banks.py $WORK
./py proofs.py speed walls_break                     # only some of them
```
I ran exactly this on the Mac with the project's newest files: **69 of 69, 866 calls checked, 0 wrong.** Also `blood test` 61/61, and no lint warnings in my files. All proofs take 7 s on 4 workers; the number is in `Pool(4, ...)` at the end of proofs.py, and 6-8 is fine on 8 cores.

Set WORK, ROM and PY for the tools. Use a separate scratch build for old scripts.

**Before any install:** `blood run && blood test && blood check && blood lint` (don't run lint at the same time as another worker's), `python3 emulator/build.py`, all proofs, banks.py. Compare the project's three files with what you started from, then copy only those three. If someone else's file breaks the build, build in your copy without it. Don't commit, publish or touch the Chromatic unless the lead says so.

## The next three steps
1. Set up as above, get 69 of 69, take a snapshot.
2. Write B1a.2 as designed below. Adapt `klib.goto`, `poolview.FIRST` and the proofs named below. Prove, snapshot.
3. B1b, B1c, then the scripted run (B1d), ENGINE.md and STEPB.md, install, report to the lead.

---

# B1a.2, the design
Read RUN.md first. All of this is decided; I had read every routine it touches.

### Memory
- Delete from `declare_memory`: `lamp_room masks_max lit abilities smoke_room smoke_x smoke_y smoke_blade blade ember layout outfit wax smoke_wax flags cleared found`, all `save_*`, `glow_most`, and the room record's `exit_*`. Delete `run_memory`, `emit_run`, `emit_save`, `forget_cleared`, `offer_weapons`, `claim_offer`, `wax_full`, `SAVED_BYTES`, `SAVE_PAGES`, `slice()` from `all_rooms`.
- `pepper.knight_run.memory(mut p, 0xC800)`; `.player(mut p, 1)` in bank 0; `.data(mut p, places, READY_WEAPONS, [("masks", 1), ("glow", 1)])` in a new bank. `places` comes from `pool()`: area, kind, enter, leave, side, needs, side_needs, mirror. Boot already clears C000-D7FF.
- Dropping `embers` from the kept bytes costs two loaded shots on reload, which is fine. `equip` should empty `embers` only when the ember really changed.

### The bank trap
**`run_*` stubs always leave bank 1 selected.** Only home-bank code may call them directly. Bank 0 code can be running for any bank, so it needs a wrapper: `run_home: call jump_hl; push af; own_bank; pop af; ret`, used as `hl = run_x; call run_home`. `run_tick` is exempt. Teach banks.py to flag direct `run_*` calls from anywhere but bank 1.
Places in bank 0 or other banks that need it: `add_actor` (health), `dies` (drop), `lose_mask` (hurt), `add_wax` (earn), `die_smoke` (smoke).

### Rooms
- `all_rooms()` = pool first (0-96, **the opening is 92-96**), then the yard: boss yard 97, stand yard 98, boss yards for areas 1-5 are 99-103.
- `run_area` is 6 in the opening, but its rooms have area 0. Shared rooms (rest, chandler, Crossing) have area 0 too. So palettes use `area`, and **the song uses `run_area` with 6 as 0** (`song_area` remembers what's playing; `area_is_lit` needs a version that takes the area in A).
- `turn_room` must stop swapping exits: `run_exits` is already turned round. `set_doors` and `door_shut` work as they are.
- Flags are per node: `bake` gives each remembered thing (`L`, `$`, `!`) in a room its own bit, 0x10 << n, at most 4. `flag_at` answers HL = `run_state` + `run_node`, A = the bit. `cleared_at` is bit 2 of the same byte.
- Smoke: when `run_smoke_here`, put it 48 px above the room's lamp. I checked every LAMP room's map: that's open air.

### Doors (`change_room`)
`door_shut`? then stop. `height_above`, `fade_out`, leftover `rain` into wax, then `run_go` in the dark (it can take 1.6 frames). Full health on arriving at REST or in the Crossing (`run_area` 0). `load_room`, place him by `run_arrive`, `area_song` if it changed, `run_save`. `run_arrive` 0xFF or a fresh candle: beside the room's lamp, else at (64, 80), which is right for "waking"; "burnt candles" and both rest rooms have a lamp. Give `leave` a bit 7 meaning "room already chosen, skip run_go" for the tests.

### Boot
DE = something varying, `run_load`. No carry: remember it's new. `page_open` PAGE_TITLE. If new, or the title page asked to erase (a variable `fresh_save`): `run_new_game` with DE from the divider and `frame`, set the kept bytes, `run_save`. Carry: resume at the doorway; `masks` 0 or above `masks_max` becomes full. `power_reset` C = 1 either way.

### Rewards
A new creature row **gift** (after "stand", `think_gift`, `look_gift`). Its own bytes: 0 what, 1 icon, 2 page or 0xFF, 3 item, 4 picture sent. Loose weapons get own 0 = 0, 2 level, 3 tempers; offered ones own 0 = offer + 1.

`lay_out` runs after loading a room with nothing to win, when a fight is won, and after every claim or page. It walks the actor slots; each stand, gift or offered weapon is a place, counted in order. Same thing as before: leave it. Otherwise refill it; if it empties, a puff (`add_fx` kind 3).

| Room | Places |
|---|---|
| Rest | 0, 1 prize doors (0 is time, bit 2 of `run_prize`; 1 is streak, bit 1; opened is that bit x4), 2-4 oils, 5 forge if `run_forge_open`, else cabinet once MET_CABINET |
| Chandler | 0-2 weapons, 3 health, 4 oil (`run_offer[3]`), minus `run_sold` |
| Others | weapons for codes 1, 2, 8; oils for 4, 7; one thing for 5, 6, 9, 10 |
| No stands but a reward (fork rooms, ambushes) | make one, or two for a choice, on the floor near the middle: cell and the one above exactly AIR, solid or a ledge below. **Check these spots with `tools/solve_rooms.py`, both ways round** |

In rest rooms, open the `:` cells on the side of each earned prize door (swap sides when flipped).

Pictures: `knight_ui.art` goes into the ROM (say so to the pages worker). An icon is 4 tiles of `ui_slots`; sent with `send_soon` into the actor's own 8 tiles. **The tiles are probably row by row, and an 8x16 sprite needs them column by column: check on a picture.** The send queue holds 16 entries, so send one gift's picture a frame. `fresh_actor` must give gifts tiles too (now only kinds below smoke get them).

Taking: `think_weapon` and `think_gift` only set `taking` = `m_i | 1`; the main loop calls `take_it` afterwards, like `lost` and `burned`. Doing it inside `think` would be overwritten when `m_` is copied back.
- Loose weapon: `run_take`. Offer: `run_claim(n)`. The answer A, B, C (weapon, level, tempers) goes back in the same actor as a loose one.
- Ability, shard, wax: `run_claim(0)` directly.
- Stall, oils, forge, cabinet, prize: `page_open` with `page_item`. Copy the 8 bytes from `blade` first; if a hand changed, lay the old weapon at his feet. A page that leaves something behind sets `left_weapon`, `left_level`.
- Then: equip both hands, `size_vessels`, `lay_out`, `set_doors`, `run_save`.

Until the pages land, `page_open` goes to a stand-in in the home bank: pages 0 and 1 open `pause_menu`; STALL `run_buy` (item 3 also heals one); OILS `run_claim(item, 0)`; FORGE `run_forge(0)` and `run_temper(0, 0)`; CABINET `run_upgrade` on the first it can afford; PRIZE `run_open_prize`; the rest just return.

### Fight numbers are in quarters
- `add_actor` already asks `run_health`. `equip` uses `run_power(damage, level)` with `run_blade_level` and `run_ember_level`.
- `BODY_DAMAGE` 4 becomes 16, a burn 1 becomes 4, a boss's hits x `run_hits` (16 bits). Nothing in the creature or boss files reads hits directly (I checked).
- `lose_mask`: `run_hurt(A = run_pain, B = masks)`; A = what's left, Z = dead. Only smoulder if something was lost. `power_hurt` gets C = `run_pain`. Remember the `killer` (the creature's kind, or 0x40 + boss).
- Healing costs `run_heal` glow (3 to 5): spend the extra at the first of the three drips. `gain_glow` and `size_vessels` use `run_glow_max`; smoke no longer cracks a vessel.
- `dies`: `run_drop(k_drops)`, carry gives A, B. Not in ambushes.
- `may_attack`: while `run_novice` and in the opening or Rootwell, refuse if either turn is running.

### Endings
- Fight won: `run_clear` (A = 15 for an unhurt ambush, already in the purse: keep a copy of `wax` from before, put it back, and set `rain` to A so it falls instead). In the opening keep today's rain of 14.
- Boss over: `run_boss` answers like `run_drop` and has paid 60: same trick with `rain`. `bk_wax` and `bk_drop` are then unused.
- Great Lamp: `run_light` in place of setting `lit`, then `open_gates`, `set_doors`, `lay_out`, `run_save`. In the Hall (area 5): `run_win`, PAGE_ENDING, new candle.
- Death: in the opening, the room starts again as now. Elsewhere `bank_beads`, glow 0, `run_dust` = divider and `frame`, `run_die(killer)` **at that moment**, then the animation, PAGE_DEATH and `wake`. `area` and `room` still hold the old room meanwhile.
- `die_smoke`: `run_smoke`, then drop `smoke_blade` and `run_smoke_ember` with level and tempers, unless they're the plain Pin or Spark at level 1.
- `run_tick` in the main loop, not while resting.

### Who calls the rest of knight_run
B3: `kill score drop_flare take_flare` and what tempers do. B2: `quote upgrade forge temper map dress set_night percent new_game`. Write that split into STEPB.md and ENGINE.md.

### Proofs that must change
- `goto(room)`: write `run_room`, `run_flip`, `run_arrive`, `leave` = 0x80 | side + 1, `run_state[node]` = 0, `run_kind`, `run_reward`, `run_smoke_here` = 0, `run_exits` = 0 (open). Room numbers 0-4 become 92-96, `YARD` 97, `STANDS` 98, `FIRST` 0; bare 5-11 in proofs, yard.py and `boss_background` too.
- A new game has 6 health, not 4, and creatures' hits are x4. Proofs that count hits need scaling.
- Rewrite the ones tied to stand-ins: every_exit_leads_back, death_leaves_wax, dying_twice, lamp_rests, layout_is_saved, ambush_runs_and_pays, tough_ones_drop, cleared_room, great_lamp, doors_go_where, rewards_stand, the_opening_has_a_way_on, dying_in_the_opening, and any using `flip_next` or `exit_left`.

# B1b and B1c
- **Wall cling**: ability bit 2. `~` is slick, no cling. Numbers in MOVEMENT.md, and the room solver assumes them. Hero animation and the "cling" sound exist.
- **Flare**: bit 8. Webs `%` and `i` already burn on touch and slash.
- **Great hall's right exit**: `run_go` right answers area 0 by itself; its lock is 0x80 until the lamp is lit.
- **Flood**: the reverse of `pull_lever` (`drain_cells`, `drain_tiles` in `emit_rooms`): turn rows of cells into water and back, rising until two ledges are left. For the Cistern's boss. Its arena uses its own tile set (`tile_set`, not `area`), and `drain_tiles` reads `wall_tiles` by `area`, so mind that.

# Traps
- `far` and `call_far` lose A and HL on the way in. Pass values in BC and DE.
- `*_var`, `inc`, `dec`, `tick_down` overwrite HL. `load` keeps flags. `zero` leaves A = 0.
- Closures in a `let` can't capture. Struct arguments may need `.clone()`. Every .blood file in the folder compiles.
- `knight_weapons.SCATTER` is a pose, `SCATTER_EMBER` the weapon.
- `knight_sfx` still numbers weapons the old way; `weapon_voices` in `emit_sounds` translates. Delete it when the new sounds land.
- Weapon pictures: only five exist in `knight_art`; `weapon_picture` maps numbers to them. Weapons without a row borrow Pin's or Spark's, and `READY_WEAPONS` (0x0307) keeps them from being offered. It becomes 0xFFFF once B4 is merged.
- `offer_weapons` has a small patch for the new numbers. It's a stand-in, delete it with the rest.
- RAM: variables run from C100 and must stop before C3FB. Map in ENGINE.md section 10. Stack: 68 bytes spare, hooks may use 24.

# Measured
| | |
|---|---|
| Bank 0 ends | 0x1D84 of 0x4000 |
| Home bank ends | 0x6211 of 0x8000 |
| Packed ambush | about 114 of 154 lines, measured at the hooks install |
| Latest picture copy | line 151.7 of 153, same install |
| `run_load`, building an area | up to 1.6 frames; `run_save` a quarter of one |

# Mention in the final report
Nobody owns these yet: the wall of smoke in the Hall's chase rooms (`smoke_wall` in knight_toys), the signs over doors (`ui_signs`), and the old candle's line.
