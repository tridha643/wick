# Wick, step B: from engine to whole game

Step A is in the project, and so is the run: `knight_run` and all 97 rooms are wired, with abilities, wax, health and saves from it. Step B joins on everything else. It is split so nobody waits and nobody edits another's file.

| Part | File (new) | Who |
|---|---|---|
| **B1. The run**: wire knight_run and all 97 rooms, abilities, wax and health from the run, and the hooks below | knight.blood, knight_rooms.blood, knight_art.blood | engine builder |
| **B2. Pages**: Start, stall, forge, oils, cabinet, prize doors, outfits, title, death, ending totals | knight_pages.blood | pages worker |
| **B3. Power and score**: modifiers, flares, tempers, oils, points, chain, homing wax, combos, and the little pops of SCREEN.md | knight_power.blood | power worker |
| **B4. Weapons**: all 16 in the hand and in the fight | knight_arms.blood | weapons worker |
| **B5. Joining**: merge each part as it arrives, then balance, sounds, speed | knight.blood | engine builder |

## How to work
- Read SCREEN.md (it beats everything on what's shown), ENGINE.md (how to write code here), then your own part's docs: FULL, FEEL, COMBOS, WEAPONS, ROGUE, RUN, LEARN. The headers of knight_ui, knight_hero, knight_weapons and knight_run say what they offer.
- Work in your own copy, created with `mktemp -d`. In your copy you may add the hook calls to knight.blood so you can run your part for real. **Never write to the project's shared files.**
- Hand over: your one new file, a list of the exact places in knight.blood that call it (label, what's in the registers, what comes back), what memory it uses, what it costs a frame, and your proofs as functions in the style of proofs.py.
- The run is wired. ENGINE.md section 9 says how to call it and who calls what.
- Buttons and moves never change. No system is cut. If two docs disagree, SCREEN.md, then the newer one (COMBOS, FEEL), then FULL.

## The hooks
**Installed and tested (proofs `other_files_hear_every_blow`, `other_files_may_change_a_blow`).** Bank 0 labels that jump to your bank. The engine calls them; you own what happens.

**To join:** put your routine's label in the `HOOKS` table in `knight.blood`, for example `("power_hit", "my_hit")`. Nothing else changes. `""` means nobody yet.

**Registers changed from the first plan.** Going to another bank loses A and HL, so:
- **C = the value, B = the second value, DE = the creature** (its 16 bytes at 0xC4n0, so E is its number times 16).
- **You may overwrite every register.** Only `power_hit` and `arm_shot` give an answer, in A and carry.
- **While a creature runs, `m_` is the real one** and its bytes at DE are written over afterwards. So when E equals `m_i`, read and write `m_x`, `m_hits` and so on. When it doesn't (a thrown body hit somebody else), use DE.
- **E = 0xC0 is the boss.** `part_i` is the part, and its bytes are at DE plus 8 times that. `fx_x`, `fx_y` is where the blow landed, for creatures too.

| Hook | When | Gives | Answer |
|---|---|---|---|
| `power_reset` | a new run starts, then again for every room | C = 1 for a new run, 0 for a room | |
| `power_tick` | every frame of play, not in a freeze, slow motion's skipped frames or a page. After everyone has moved | | |
| `power_hit` | any blow of the hero's lands, before it counts | C = damage, B = kind of blow, **plus 0x80 when the weapon's rule makes it critical**, DE | **A = damage before doubling, carry = critical. The engine doubles.** |
| `power_kill` | on the killing frame, right after its freeze and sound | C = bits: 1 tough, 2 by shot, 4 last in the room or wave, 8 a boss. B = kind of blow, DE. `kills`, the chain, goes up just after | |
| `power_move` | a move starts to count | C = the move | |
| `power_hurt` | the hero is hurt, before he loses anything, so `kills` is still there | C = damage, `run_pain`. In B3's own routine call nothing that changes `masks`: the engine asks `run_hurt` right after | |
| `power_wax` | a drop reaches him, just before it's counted. At a doorway, the drops still flying all arrive at once | C = 1 | |
| `power_banner` | first of all sprites, for the `NEW …` name, which shows once and must be whole. Freezes too | | |
| `power_draw` | last of all sprites, so the first to be dropped. Freezes too. `call "sprite"` with `s_x` `s_y` `s_tile` `s_attr` draws one 8x16 | | |
| `page_open` | a press that opens a page | C = the page. Return when it closes, with room, picture and colours back. **Today it goes to the engine's stand-in, `plain_pages`**, which buys or takes the thing without showing anything | A, see below |
| `arm_look` | a weapon was taken in hand, and at every start | C = weapon | |
| `arm_start` | a swing begins, on the press frame, after its sound | C = blade, B = step in the chain. `cut_aim`, `heavy`, `cut_crit` are set | |
| `arm_active` | **every** frame the swing can hit, just after its box is set. Change `hit_x hit_w hit_y hit_h` to reshape it | C = blade, B = step | |
| `arm_shot` | the ember goes off, glow already paid. The finisher's free shot comes here too | C = ember. `gun_aim`, `face` | **carry = you sent your own shots.** No carry: the engine fires its row |

| Kind of blow (`BLOW_`) | | Move (`MOVE_`) | | Page (`PAGE_`) | |
|---|---|---|---|---|---|
| 0 SLASH, 1 UP, 2 DOWN | the blade | 0 THROUGH | rolled through something that would have hurt, once a roll | 0 START | |
| 3 SHOT | | 1 BOUNCE | off anything | 1 WEAPON | Start beside a weapon |
| 4 BODY, "FLUNG" on the screen | a thrown body hit it | 2 THROW | a kill sent a body flying | 2 STALL, 3 FORGE, 4 OILS | |
| 5 BELL | a bell was rung: damage 0, DE = the bell | 3 TURN | | 5 CABINET, 6 PRIZE, 7 MIRROR | |
| 6 WALL | only in `power_kill` | 4 JUMP | wings too | 8 TITLE, 9 DEATH, 10 ENDING | |
| 7 FINISH | damage = what it had left; the answer is ignored | 5 RETURN | a throw slashed back | | |
| 8 BURN | soft, from fire | | | | |
| 9 BACK | their own shot, sent back | | | | |
| 10 CLASH | damage 0; the answer is ignored | | | | |

**In `power_kill`, B says why the kill has style:** a slash or shot that kills something stunned by a bell gives 5, and something knocked against a wall gives 6. So BODY, CLASH, BELL, WALL and BACK are 4, 7, 5, 6, 9.

**Damage is in quarters**, the unit of `m_hits` and `boss_hp`: a plain slash is 8. Write "half again", never "+4".

**Weapon numbers** follow `knight_weapons`' order everywhere, in the engine and `knight_run` alike.

## Who calls the rest of `knight_run`
The engine calls what's in ENGINE.md section 9. These are left. From your own bank use `pepper.knight.ask_run(mut p, "kill")`: HL is lost on the way in, everything else passes both ways, and your bank is back afterwards.

| Part | Entry | Where |
|---|---|---|
| B3 | `kill` | in `power_kill`, A = C's bits 1 and 2 (tough, by shot). Do what it answers: fill glow, heal one, drop one more wax, light flare B. **Until somebody calls it, `run_kills` stands still, and `run_drop`'s one in four gives the same answer each time in one place** |
| B3 | `score` | after `kill`, and wherever else points are given |
| B3 | `drop_flare`, `take_flare` | as an ambush starts its last wave (`waves` has become 1), and on the first kill in a room when `run_flare_due` is 1. You draw it, count its 480 frames, and light it when he touches it |
| B3 | what tempers do | `run_blade_temper`, `run_ember_temper`. The engine only carries them about |
| B2 | `buy` | the stall. Items 0-2 weapons, 3 health, 4 the oil. For health, add one to `masks` yourself, and sell none to whoever holds the Snuffer's cap: it can't heal |
| B2 | `quote`, `upgrade` | the cabinet |
| B2 | `forge`, then `temper` | the forge |
| B2 | `claim` | the oils, which don't heal the Cap either: A = `page_item`, B = the slot to give up |
| B2 | `open_prize` | a prize door: A = `page_item` |
| B2 | `map`, `percent`, `dress`, `set_night` | Start, the mirror |
| B2 | `new_game` | **don't call it.** Answer 2 or 3 from the title and the engine does |

## What a page gets and gives
`page_open` runs in the main loop, never inside a creature's turn, with the picture steady.
| Page | On the way in |
|---|---|
| 0 START, 1 WEAPON | `near_weapon` = the weapon he stands at plus 1, or 0. `near_level` includes the forge move in bit 7. `near_temper` holds the tempers |
| 2 STALL, 3 FORGE, 4 OILS, 5 CABINET, 6 PRIZE | `page_item` = which one he stood at: the shop's item 0-4, the offer 0-2, the prize 0-1 |
| 8 TITLE | B = 1 when there's a good save |
| 9 DEATH, 10 ENDING | `run_die` or `run_win` has already run. `area` and `room` are still where he fell |

| Answer in A | |
|---|---|
| 0 | nothing changed |
| 1 | done. From the title: go on with the save, or start if there's none |
| 2, 3 | from the title: a new game |
| 4 | done, and put weapon B down at his feet, with level C and tempers D |

Afterwards the engine takes both weapons in hand again, lays the room out, sets the doors and saves, so a page never does. A gift's icon is one of `ui_slots`; its colour 1 is a chequered shadow meant for a page's slot, and out in a room it shows round the picture.

## Memory
| Where | Whose |
|---|---|
| CA00-CA0F | modifiers (B3) |
| CA10-CAFF | the rest of B3 |
| CF00-CF7F | B4 |
| CF80-CFFF | B2, only while a page is up |
At most 24 bytes of stack. There are 68 spare. Going through a hook has already used 8 of them.

## Time
The packed ambush uses 114 of 154 lines. B3 and B4 together may add 12 at worst. Pages may take as long as they like, but every press answers within 2 frames.

## Sound
The sound redesign uses the existing interface. Call the entry points that exist (PLUS-SOUNDS.md, SOUNDS.md), at one place per event, so new sounds drop in behind the same calls.

## The one weapon order
Use the names in `knight_weapons.blood`, never bare numbers. Everything ends up on this order:
| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PIN | NEEDLES | MATCH | SCISSORS | HOOK | WHIP | HAMMER | CAP | SPARK | SCATTER | GOB | NEEDLE | MINES | HALO | JET | MOTHS |

16 is the Dawn Bow, earned in the Crossing and never found. 17 is the Wax Fists, a blade. From 16 up the list is `knight_rack.blood`, and a set of weapons is three bytes.

Below 8 is a blade, 8 to 15 an ember, and `is_blade` knows the rest. `knight_run` moves to it first, then the engine. The old `knight_sfx` has its own order (Pin, Match, Needles, Spark, Scatter, Scissors, Hook, Whip, Hammer, Cap, Gob, Needle, Mines, Halo, Jet, Moths), so the engine turns numbers into it with a 16-byte table at its one weapon-sound call, until the new sounds land.
