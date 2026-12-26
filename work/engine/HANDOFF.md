# Engine (part B1): handoff

You own `knight.blood`, `knight_rooms.blood`, `knight_art.blood`, `design/ENGINE.md`, `design/STEPB.md` and this folder. Never edit, move or delete anyone else's file unless the lead says so. Dead Cells is the baseline when a combat rule is unclear.

## Where it stands
| Step | State |
|---|---|
| Step A, hooks, weapon order, easier jumping | done, on main |
| B1a.2: `knight_run`, all 97 rooms, no stand-ins | **done and proven** |
| Boss rooms play only their boss's song, each its own | done and proven |
| All five bosses and the ending in the run's own rooms | done and proven |
| Playtest bugs 2, 3 (the prompt), 4, 6, 7, 12, 13, 15 of `work/playtest/BUGS.md` | done, a proof each |
| Creatures | joined. Every test of theirs that ran in scratch runs on the joined ROM too, see `beasts_joined.patch` |
| Weapons | joined, all 16. `arms.py` proves each one's rule, reach, picture, damage and time |
| Power, pages, map and shops | joined |
| The wall: grip, slide and kick | done, seven proofs. ENGINE.md, On a wall |
| Select opens the map; a fork's two pictures (`forks.png`) | done, a proof each |
| The smoke in the Hall's chase rooms | done, seven proofs. ENGINE.md, Rooms and the run |
| The old candle's line in the Crossing | done, three proofs. ENGINE.md, Rooms and the run |
| No late frame and no creature gone for more than 2 frames in a full room | done, two proofs, and `work/final/check --points 5`. ENGINE.md, sections 6 and 11. The fight tester of `beasts_joined.patch` stops on the frame the last one falls, and `tell_kill` comes a frame later, so now and then it calls a won fight "lost" |
| Music | joined: 19 songs by `work/music/HANDOFF.md`. Not used: `music_duck`, `music_ping` and the hooks. They were for new effects, and the current ones stay |
| B1b Flare, B1c flood, B1d a scripted run | not started |

ENGINE.md section 9 says how the run, rewards and music work. STEPB.md says who calls the rest of `knight_run`, and what a page gets and answers.

## Tools
```
export PATH=$HOME/.blood/bin:$PATH WORK="$(git rev-parse --show-toplevel)" PY=~/.wick-py/bin/python
blood check && blood run && blood test && cd work/engine/tools && ./py proofs.py && ./py banks.py $WORK
./py proofs.py speed walls_break       # only some
./py spots.py                          # some minutes. After moving anything in a fight or ambush room without a `*`
```
| File | What |
|---|---|
| `proofs.py` | the gate for every change. A proof may work for 25 seconds, not counting what others do on the machine, and take 3 minutes in all. Leaves `lit.png`, which git ignores |
| `klib.py` | PyBoy wrapper: variables by name, buttons, `put(creature)`, and three ways to a room. A hook that throws stops the game at the end of that frame with a `HookError`, which names the hook and its line. PyBoy alone only logs it, so take `PyBoy` from here |
| `arms.py` | the gate for weapons: 25 seconds. `./py arms.py speed` only times them. A weapon you put on the floor needs level 1 in 0xDD02, or it does three quarters of its damage |
| `banks.py` | calls from one bank straight into another, and `run_` calls from outside bank 1 |
| `spots.py` | gives the two reward spots of each room without a stand to the room solver |
| `beasts_joined.patch` | makes `work/creatures/wick-beasts` test the joined ROM: `cp -R work/creatures S; cp klib.py S/wick-knight` (with sound on when `WICK_AUDIO` is 1), `patch -d S -p1`, build `wick-run`, and put the .blood files and `build/` in `S/wick-beasts/rom`. `PAIR=n bash par.sh crowd 4` times all 38 crowds with blade n and ember 8 + n. **The fight bot is chancy**: `WAIT=n` moves its start by n frames, and on the creatures' own build too it then loses 0 to 4 fights of 38 |
| `ledge.py` `poolview.py` `yard.py` | jumps in numbers; a room as the console holds it; one boss or creature |
| `wall_film.py` `wall_reach.py` | the wall moves at play size; how high and far a kick takes him, against slick rock he can't grip |
| `edk.py` `prof.py` `cost.py` `budget.py` `gap.py` | patch helper; where a frame goes; which gaps a jump crosses |

**Getting to a room in `klib`:**
- `goto(room, x, y, flip=, side=, kind=, reward=, offer=, exits=, state=, area=)`: any room by number, made up on the spot. `door()` is the same without waiting.
- `walk(node)`, `crossing(area)`, `nodes()`: the run's own rooms, through its own doors. `node_of(g, BOSS)` in `proofs.py` finds one of a kind. The layout follows the seed, and that follows the ROM's timing, so never count on a room or a node number.
- Room numbers: 92-96 the opening, 97 the husk's yard, 98 stands, 99-103 boss yards for areas 1 to 5, 104 where `arena()` stands. A few proofs still name the small lamp (`LAMP_ROOM`).

`source/` and `history/` are old and only for reading.

**`begun`:** nothing alive moves until a button has been pressed since he woke. `goto`, `door` and `walk` set it. A test that does neither presses something first.

**Buttons:** in the first layout `hold('a')` still means jump, and `klib` presses B for it. `g.held` keeps the real buttons, so a bot that asks what it's holding asks for `'b'` when it means jump.

# B1b and B1c
- **Flare**: bit 8. Webs `%` and `i` already burn on touch and slash.
- **Flood**: the reverse of `pull_lever` (`drain_cells`, `drain_tiles` in `emit_rooms`): turn rows of cells into water and back, rising until two ledges are left. For the Cistern's boss. Its arena uses its own tile set (`tile_set`, not `area`), and `drain_tiles` reads `wall_tiles` by `area`, so mind that.

# The wall's pictures
`GRIP_LOOK`, `KICK_LOOK` and `PULL_LOOK` at the top of `knight.blood` are stand-ins. When `knight_hero` has "grip", "kick_off" and "pull_up", change the three names. `proof_jump.py` then has to accept "pull_up" after a lift, where it expects "dip" or "skip" now.

# Traps
- `far` and `call_far` lose A and HL on the way in. Pass values in BC and DE.
- `*_var`, `inc`, `dec`, `tick_down` overwrite HL, and `inc a` sets Z: don't put one between a compare and its `when`. `load` keeps flags. `zero` leaves A = 0.
- Closures in a `let` can't capture. Struct arguments may need `.clone()`. Every .blood file in the folder compiles.
- **`run_` stubs leave bank 1 in place.** Outside it use `ask_run`.
- Taking something is a main-loop event (`taking`, `take_it`). Doing it inside `think` would be overwritten when `m_` is copied back.
- An area's first door has shut behind him, so its cells are rock: `is_doorway` lets him in all the same.
- `run_arrive` is `NO_SIDE` for the run's very first room. `change_room` works out the side when he walks back into it.
- `knight_sfx` still numbers weapons the old way; `weapon_voices` in `emit_sounds` translates. Delete it when the new sounds land.
- `pause_icons` and the strip on the pause card stand in for the weapons page. They go with `plain_pages`.
- The blank's work ends at line 152 of 153. Anything more to send there has to take something else's place, or `video_memory_only_in_vblank` fails.
- `plain_pages` stands in for the pages. It goes when `page_open` in `HOOKS` names theirs. Theirs must not add `knight_ui.art` again: it's in the ROM for the gift icons.
- `bk_wax` and `bk_drop`, a boss row's `wax` and `drop`, are no longer read. The run decides.

# Which proofs changed with the run, and why
| Proof | Change |
|---|---|
| every one that counts damage | hits are in quarters: `Q` = 4. A new game has 6 flames, so "full" is 6 |
| `turns_and_nobody_waits` and others in `arena()` | the first run lets one attack at a time, so `run_novice` is 0 there. `the_first_run_sends_them_one_at_a_time` proves the rule itself |
| `every_exit_leads_back` | walks the run's own doors, and checks every door of a whole area leads back |
| `death_leaves_wax_and_weapon_with_the_smoke` | in Rootwell. The smoke waits over the lamp, not where he fell, and keeps level and tempers. It no longer cracks a vessel (RUN.md) |
| `dying_twice_loses_it` | the first death ever banks half, so amounts are compared, not fixed |
| `lamp_rests_saves_and_lights` | the save is the run's: copies 0x200 apart. **After a restart he stands at the doorway he came by, not at the lamp** |
| `cleared_room_stays_clear_for_the_run` | was "until rest". The run keeps a room clear until it ends, and a rest brings nobody back. New: half a fight is none, and the power switch changes nothing |
| `ambush_runs_and_pays` | the opening's pays wax only. The choice of two is proven in Rootwell, and that it waits for him |
| `tough_ones_drop_weapons_once` | the first of its kind always, then about one in four, never in the opening or one he holds |
| `boss_fight_from_door_to_door` | in area 1 with every weapon ready, since the run picks the drop. Exactly 60 wax |
| `doors_go_where_the_run_says` | holes and the shrine's lock in the run's own rooms |
| `the_opening_has_a_way_on` | out into the Crossing, by lighting the lamp for real |
| `down_and_b_waits_only_when_it_could_heal` | full health is 6 |
| `doors_go_where_the_run_says` | the shrine has a guard now, so its gift comes once he is dead |
| `boss_fight_from_door_to_door`, `fight_it_out` | wax beyond the eight beads in the air joins `rain` and falls later, so a boss's 60 take a little longer, and `rain` may be set during a fight |
| `a_boss_background_changes_all_at_once`, `a_boss_streams_its_pictures` | gone: the late bosses' own proofs cover both |

# Nobody owns these yet
The old candles in the shops (`N`, and `puddle` in `knight_toys`) have no picture or line.
