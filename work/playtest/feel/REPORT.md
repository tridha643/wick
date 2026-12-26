# Wick feel check

Jumping is forgiving. Fighting can take the controls away just when you want to roll into the next group. **Fix the lost roll and repeated freezes first.** No change to jump height, wall kicks or room geometry is needed for the first five.

**70 present · 45 partly · 11 missing · 9 not suitable · 4 excluded.** All 139 accounted for.

Tested commit `1e2a8b4`, ROM SHA-256 prefix `3e79b570f58591f8`. Run `blood run` then `python work/playtest/feel/measure.py` with PyBoy and Pillow. One emulator, 60 Hz game logic, no audio playback. Tests use real inputs and the proof helpers to place actors, cells and starting states. The tests isolate cases and don't estimate their frequency in a run. Timings start on the first input sample. One frame is about 17 ms. Sources and measurements refer to this build.

**Scope.** Match spear rebuild done separately, including area blast, one freeze, one short shake and dash strike. No old spear verdict. Longer chained dash, blade dash strikes and the endless earned bow are accounted for as incoming. No findings against their absence. Audio entries describe code only.

## Ten changes in order

**Do 1–5 first.** Effort estimates include a focused ROM retest. Risk refers to room reach unless stated. All bare line numbers here are in `knight.blood`.

| Rank | What happens now | Change to try | Risk and effort |
|---|---|---|---|
| **1** | Tap Down+B during Pin's 2-frame stop, let go, and he jumps into the crowd. | Save direction with each A or B edge during stop and slow frames. Consume once on the first playable frame, latest edge per button wins. Keep live holds for jump height and shooting. Lines 1553, 4512, 4674, 11327. | Same moves. Medium input risk, test both layouts and pause. Half day. |
| **2** | Twin needles stop play on all 8 hits in a second. Flying bodies restart the freeze. | Give ordinary needles 1 frame, at most once per 8 display frames. Set secondary body contact to 0 extra frames. Keep kill priority, last-kill emphasis and all pending damage and payouts. Lines 3360, 3704, 6268, 6840, 11327. | Same distances. High frame-budget risk. Never skip owed work. Test six victims, wax and combo credit. 1 day. |
| **3** | Running left hides the route. Turning never shifts the view. | Rename camera RAM `look` to `cam_look` throughout the camera and variable list. Keep the existing 16 start, 0–32 bounds and 1 px per full-speed frame. Hero centre should travel from x80 to 64 right or 96 left. Lines 607, 6873, 9343–9401. | Same reach. Recheck enemy wake and clipping in both directions. 2 hours. |
| **4** | A second A at +6 on Pin or +16 on hammer vanishes. | Give Pin an 8-frame queue and hammer 10. Earliest accepted offsets become +5 and +13. Leave needles at 6. Keep one pending attack and let roll clear it. Lines 46, 4675, 4972, 5220, 5695. | Same attack rate. Check accidental swings and held A. 2 hours. |
| **5** | An enemy can finish a volley from outside the view. | Recheck x 0–152 and y 0–135 on each release. Skip unseen rounds without banking them. Require a new full warning for the next volley. Lines 3794 and `knight_beasts.blood:324,1247`. | Same reach. Easier kiting at edges. Half day. |
| 6 | The first pixel takes 3 frames from rest when facing forward. A reversal takes 1 in the test. | Try 8/16 px on the first moving frame from rest, then +3/16 to 21/16. Keep reversal unchanged. Lines 5123–5167. | **Changes standing jump distance and tap spacing.** Reprove rooms and gates. 1 day. |
| 7 | A 2 px ceiling clip costs 26 px of rise. | Test a 1 px shift away on ascent only when just one probe clips and the full destination clears. Skip if steering into rock. Lines 4948–4966. | **Changes vertical access.** Test both mirrors, shafts, gates and solver. 1–2 days. |
| 8 | An unavailable roll silently expires. | If the 8-frame ground request expires on cooldown, show one 4-frame foot skid. No extra delay, shake or persistent display. Lines 4664, 4972, 5214, 9611. | No reach change. Avoid masking a real move. Half day. |
| 9 | Holding a side through death leaves him sitting at the lamp. | On the first playable frame after the death page, let a held side stand him up once. Don't synthesize a dash tap. Lines 2297, 4978, 11132. | No reach change. Check ordinary rests still wait. 1 hour. |
| 10 | The same target flashes for 32 of 60 frames under needles. | Cap the ordinary fast-hit tint at 2 display frames including freeze. Leave contact immunity and stagger counters alone. Lines 3724, 6398, 6595, 7001. | No reach change. Separate drawing from contact safety. Half day. |

## Where the jitter comes from

| 60 display frames, one fixture each | Frames with stop set | Actual player updates | What happened |
|---|---:|---:|---|
| Needles, A every 4 frames, one durable crawler | 16 | 44 | Eight 2-frame stops. Only the chain end kicked the background, 2 px for a 6-frame timer. |
| Needles, one tap, five weak crawlers spaced 18 px | 22 | 28 | Stops began on frames 1, 7, 13 and 19. Five kills paid. The final 20 half-speed frames cost another 10 updates. |
| Hammer, six weak crawlers spaced 3 px | 10 | 40 | One shared stop, then the same half-speed tail. |

All three kept every VBlank tick. **The repeated stops are real.** One swing already shares the longest stop. Later body impacts set a fresh 3-frame minimum and deferred kills can extend it. The main loop must still resolve queued blows even at zero stop. See `knight.blood:3717,6268,6840,11327`.

First impact stop was 2 ordinary, 4 critical, 4 kill, 7 tough kill, 9 finisher and 10 room clear. Shake was absent on the first three. Tough and clear used 2 px over 8 frames, finisher 3 over 16. Scroll toggles every 2 frames. No full-screen white flash in these tests. Target tint uses flash ≥3 and its clock pauses, giving 4 eligible frames on an ordinary hit and 8 on a critical. A last kill reached 18. These timers measure tint eligibility. The single crawler's sprite palette confirmed 32 bright frames under needles. See `knight.blood:168,1216,6398,7001`.

## ROM checks

| Action | Result | Source |
|---|---|---|
| Run, brake, turn | From zero, 3/6/9/12/15/18/21 sixteenths px per frame. Release from full speed gave 12/3/0 and 1 px travel. Reversal gave 11/14/17/20/21 on ground and in air. | knight.blood:5123 |
| Jump | B held 1/6/full frames rose 22/29/36 px, airborne 27/33/41 frames. Second press near apex reached 72 px. Ground jump through airborne sample 7. Sample 8 spent the air jump. | knight.blood:5295,5486,5590 |
| Early B | Falling at 20/16, 8 px above floor queued a ground jump, 9 px spent the air jump. With it spent and speed 32/16, a tap at 24 px survived to landing, 26 px expired. The 8-frame timer refreshes within 8 px. | knight.blood:4632,5520 |
| Edges | Head overlap 1 px cleared, 2 px stopped at 10 px rise. Feet 8 px low lifted 2 px forward, 9 failed. Mid-dash even 1 px failed. Wall kick worked at 3 px or 6 frames after release, failed at 4 or 7. | knight.blood:4781,4958,5351,5501 |
| Burst | Ground and air dash 42 px in 12 frames, 6 down to 2 px/frame, no invincibility. Double tap +13 worked, +14 failed. Roll moved 58 px in 23 moving frames, exited on 24, rest 22. | knight.blood:4615,5192,5237 |
| Cancels | Roll erased slash on frame 2. Jump on frame 2 kept the slash. A left roll on frame 2, B after release on 3. A or B ended dash on frame 2. A fresh B in stop survived, its Down modifier did not. | knight.blood:4994,5220,5538,5701 |
| Injury | 10 stop, then 8 × 2 px shove, 75 invincibility ticks. Counter 1 at +84 and 0 at +85. Hurt box 8×18 at (+4,−3). Idle body ink 15×28 from (+1,−12) to (+15,+15), excluding flame and blade. Insets 3/4 left/right, 9/1 top/bottom. | knight.blood:3376,5000,5066,9574 |
| Refusal | No glow gave 16 sputter ticks at held A frame 13 or Down+A frame 17. No projectile or heal. Roll requested with 22 rest ticks counted down 8 and vanished with no such cue. | knight.blood:5986,6033,5214 |
| Camera | Hero origin x55 both ways in an unclamped view. `look` resolved to ROM bank 44 at 0x5ccf, byte 33, so 88−33=55. Horizontal dead zone 0. Vertical y44–94 held, y43/95 moved 1 px. | knight.blood:607,6873,9359,9385 |
| Death | Opening death to first changed x took 69 frames. Rootwell confirmed at +61, gameplay at +82, fresh Right moved at +83. Held Right stayed seated through the 220-frame test. | knight.blood:2297,4978,11080 |

**Weapons.** First grounded side attack, crawler initially 24 px ahead before settling. Active frames count from the press as 1. Follow-up offsets count elapsed updates from 0, without a target. See `knight_arms.blood:19–58,481` and `knight.blood:5677,5758,6516`.

| Blade | Active | Contact | Stop | Outward push px | Earliest tested follow-up → start |
|---|---:|---:|---:|---:|---|
| Pin | 1–5 | 1 | 2 | 4 | +7 → +12 |
| Twin needles | 1–3 | 1 | 2 | 0 | +2 → +5 |
| Scissors | 1–4 | 1 | 2 | 2 | |
| Fishhook | 6–11 | 9 | 2 | 0 | |
| Thorn whip | 1–6 | 1 | 2 | 4 | |
| Bell hammer | 8–13 | 8 | 2 | 12 | +17 → +22 |
| Snuffer's cap | 1–5 | 1 | 2 | 6 | |

Holding A launched on frame 13. Initial horizontal px/frame for Spark, Scatter, Gob, Long needle, mines, Halo, jet and swarm were **5, 4, 3, 7, 0, 3, 3, 2**. Ordinary contacts had zero stop. The falling Gob crit had 4. Spark ink was 5×6. Sweeping a stationary shot past a 14×10 crawler gave 21×23 overlapping positions, hence an 8×14 hit box. See `knight_arms.blood:64–71` and `knight.blood:154,3704,6052,6621`.

**Threats.** Measured warning pose to attack state, excluding travel and passive touch. Hopper and dry lunger 20, acolyte 22, fly, spitter and shield 24, tough acolyte 26, crawler, brute, tough hopper and gunner 28, both chargers 36, ringer 38 frames. Six foes over 600 frames started 26 attacks, up to two in 30 frames and two rushing together. The closest starts were 1 frame apart. First-run rules gave 20 starts, one per 30, peak one rushing. See `knight.blood:3091` and `knight_beasts.blood:195,246,311,353,444,672,1107,1206,1405`.

A gunner entering from the left waited until x0 to start. One beginning at screen x21 fired at x21 three times if stationary. Running right after the warning produced launches at **−10, −23, −34**. A spitter launched at −14. These are actor origins at the throw call. The latter two gunner shots came from fully outside a 16 px cell. See `knight_beasts.blood:324,1247`.

## Pattern index

Numbers follow [Second Nature](https://github.com/threepointone/second-nature) in file order. **P** present, **~** partly, **M** missing, **N** not suitable for Wick. Excluded 30, 33, 61 and 82 for stick, mouse, lens and race mechanics. Missing means no implementation found in the cited path. It doesn't imply a recommendation.

### Forgiveness, movement and response

| # | Pattern | State | Evidence | File and line |
|---|---|---|---|---|
| 1 | Coyote time | P | 8 loaded, 7 airborne opportunities | knight.blood:5302 |
| 2 | Jump queue | P | 8 frames refreshed within 8 px | knight.blood:5524 |
| 3 | Action queue | ~ | Slash 6, dash 8, landing roll 12. Direction lost in freeze | knight.blood:46,4623,4661 |
| 4 | Ceiling corners | ~ | 1 px inset, no lateral nudge | knight.blood:4958 |
| 5 | Dash ledge catch | M | 8 px lift disabled during dash | knight.blood:4787 |
| 6 | Wall reach | P | 3 px and 6 frames | knight.blood:80 |
| 7 | Platform momentum | N | Static 16 px cells | knight_rooms.blood:9 |
| 8 | Forgiving boxes | P | 8×18 vulnerable, shrine probes 14 across and 64 vertically | knight.blood:5004,4196 |
| 9 | Mercy | P | 75 live ticks | knight.blood:3403 |
| 10 | Special move tolerance | P | Double tap window 14, shelf drop grace 6 | knight.blood:4629,4505 |
| 11 | Grid turns | N | Free movement in sixteenths | knight.blood:5162 |
| 12 | Piece lock delay | N | No falling pieces | knight_rooms.blood:3 |
| 13 | Tune by arc | ~ | Verified 36 px, 41 frames. Raw launch and gravity constants | knight.blood:31 |
| 14 | Variable jump | P | 22–36 px | knight.blood:5590 |
| 15 | Faster descent | M | Both legs use 3/16 acceleration when held, fall capped at 40/16 | knight.blood:5596,5610 |
| 16 | Apex pause | ~ | 4 frames at full height from rounding. No apex gravity change | knight.blood:5615 |
| 17 | Start and brake | ~ | 7 frames to full from rest, 3 to zero, first pixel on 3 | knight.blood:5123 |
| 18 | Air steering | P | Reverses on first sample, full speed in 5 | knight.blood:5132 |
| 19 | Carry speed | P | Jump preserves run. Rush cap 25/16 for 45 frames | knight.blood:29,5546 |
| 20 | Burst | P | 12-frame dash, 24-frame roll | knight.blood:5192,5219 |
| 21 | Early exits | P | Next distinct A or B ends dash or open-space roll | knight.blood:5538,5701 |
| 22 | Slope snap | N | Flat one-way or solid cells | knight_rooms.blood:21 |
| 23 | Chain moves | P | Roll to Pin crit for 30 frames, pogo resets air resources | knight.blood:93,3321 |
| 24 | Surface feel | P | Water caps at 9/16, web timer 26 | knight.blood:24,5054 |
| 25 | Next-frame response | ~ | Pin active on sample 1, forward movement first visible on 3 | knight.blood:5152,5765 |
| 26 | Fixed step | P | One loop per VBlank outside deliberate holds | knight.blood:1536,11304 |
| 27 | Steady frames | P | 0 missed ticks in all three 60-frame stress cases | knight.blood:6268 |
| 28 | Enemy anticipation | P | 20–38 frame warnings tested, Pin 1 and hammer 8 | knight_beasts.blood:195,672 |
| 29 | Every input answered | ~ | Empty glow cues for 16, roll can expire silently | knight_power.blood:1693, knight.blood:5214 |
| 31 | Newest direction | M | Left wins both opposite-button orders in emulator | knight.blood:5132 |
| 32 | Hold repeat | ~ | Spark repeats every 8, page movement needs edges | knight_arms.blood:64, knight_pages.blood:2021 |
| 34 | Few core verbs | P | Two face buttons cover jump, roll, slash, shoot, heal | knight.blood:4511 |

### Impact, animation and camera

| # | Pattern | State | Evidence | File and line |
|---|---|---|---|---|
| 35 | Hit stop | P | 2–10, excessive on repeated contact | knight.blood:168 |
| 36 | Decaying shake | ~ | 2 or 3 px square pulse, stops abruptly | knight.blood:1216 |
| 37 | Hit flash | P | Ordinary tint eligible 4 displayed frames, crit 8 | knight.blood:7001 |
| 38 | Knockback and recoil | ~ | Tested blade push 0–12 px, no shooter kickback in movement | knight.blood:6516,6052 |
| 39 | Directional particles | ~ | Four sparks, fixed pattern in both directions | knight.blood:3602,11616 |
| 40 | Muzzle and bullets | ~ | Spark 5×6 visible at 5 px/frame, larger 8×14 contact | knight_arms.blood:329,1043 |
| 41 | Decisive slow motion | P | Room 20 at half speed, boss 60 at one third | knight.blood:174,8045 |
| 42 | Lasting marks | M | Transient stars and puffs. Floor art exists outside this draw path | knight.blood:10582, knight_fx.blood:3808 |
| 43 | Death exceeds hit | P | 4 vs 2 frames plus a thrown body | knight.blood:169,7314 |
| 44 | Layered response | P | Stop, tint, star and reward calls on impact, later victims can wait | knight.blood:3695,3758 |
| 45 | Squash and stretch | P | Head at −28 px for takeoff, −17 on landing. 5 and 14 frames | knight_hero.blood:7722,7734,8381,8385 |
| 46 | Follow-through | P | Separate flame clock, three skid poses over 9 frames | knight.blood:9873, knight_hero.blood:8405 |
| 47 | Easing | ~ | Dash slows 6→2 px/frame, camera follows x exactly | knight.blood:5203,9385 |
| 48 | Lean | P | Dash head and body offsets, 2-frame poses | knight_hero.blood:7824,8403 |
| 49 | Key poses | P | Pin 3/9/5 frames, quick stroke 5/6 | knight_hero.blood:8387,8395 |
| 50 | Idle life | P | 52-frame idle, fidget after 180 | knight_hero.blood:8375, knight.blood:10224 |
| 51 | Eyes follow interest | M | Facing follows input or swing, no target gaze | knight.blood:5157 |
| 52 | Foot dust | P | Light/heavy landing timers 8/14, skid and takeoff effects | knight.blood:10240, knight_hero.blood:8261 |
| 53 | Ambient motion | ~ | Flame cycles even at rest. Most scenery baked | knight.blood:9873, knight_rooms.blood:9 |
| 54 | Look ahead | M | Fixed 17 px right bias from duplicate symbol | knight.blood:607,6873,9385 |
| 55 | Dead zone | ~ | Vertical 44–94, horizontal 0 | knight.blood:9356 |
| 56 | Landing settle | P | Ground recentres toward y82 every other frame | knight.blood:9363 |
| 57 | Smooth following | ~ | Fixed 1 px every 2 on ground vertically, direct horizontal | knight.blood:9366,9385 |
| 58 | Threat framing | ~ | 153×136 start gate, firing can continue outside | knight.blood:3794 |
| 59 | Room framing | ~ | Bounds per room, common offset | knight.blood:9375,9397 |
| 60 | Reveal goal | P | Entrance layouts lead to next landing within 10×9 cells | work/rooms/ONE_GLANCE.md:3 |

### Sound and fair fights

| # | Pattern | State | Evidence | File and line |
|---|---|---|---|---|
| 62 | Action cues | P | Jump, land, dash, hit, empty, refuse and menu events | knight.blood:11206 |
| 63 | Variation | P | 3 rotating hit variants | knight_sfx.blood:122,444 |
| 64 | Rising streak | P | Wax steps 0–7, 40-frame reset | knight_sfx.blood:239 |
| 65 | Adaptive score | P | Four heat levels, chain thresholds 4 and 9 | knight.blood:11022, knight_music.blood:319 |
| 66 | Ducking | ~ | Effects take drum space. 5-frame lead duck routine unused | knight_sfx.blood:382, work/engine/HANDOFF.md:21 |
| 67 | Play by ear | ~ | Attack cues on wind-up, unseen springs can be silent | knight.blood:2500, knight_beasts.blood:1753 |
| 68 | Pre-boss silence | P | Room song stops until fighting starts | knight.blood:10971,7793 |
| 69 | Musical timing | ~ | Scale follows song, no sixteenth queue in live reward path | knight_sfx.blood:451, work/engine/HANDOFF.md:21 |
| 70 | Vibration | N | Battery MBC5 cartridge without rumble | knight.blood:11813 |
| 71 | Telegraphs | P | Warning poses, glint below 14 remaining, red rush | knight.blood:6978 |
| 72 | Opening miss | M | First gunner round aimed after 1 frame | knight_beasts.blood:1227 |
| 73 | Last sliver | ~ | Last Spark oil saves 1 fatal hit | knight_run.blood:96,3778 |
| 74 | Attack turns | P | Two 30-frame slots, one in novice opening | knight.blood:3091 |
| 75 | Off-screen safety | ~ | Visible start only, two fully unseen rounds measured | knight_beasts.blood:1247 |
| 76 | Aim help | ~ | Swarm steers after fan opens. Spark travels straight | knight_arms.blood:632, knight.blood:6060 |
| 77 | Melee magnetism | P | Two 2 px steps with floor guard | knight.blood:5086,5272,5883 |
| 78 | Drop protection | P | First flare guaranteed, every 12 unhurt or 1 in 4 tough | knight_run.blood:3635 |
| 79 | Adaptive pressure | ~ | First-run limit and first-death help, no continuous scaling by misses | knight.blood:3095, knight_run.blood:4087 |
| 80 | Risk pays | P | 3 hits within 120 ticks can restore health | knight.blood:97,7353 |
| 81 | Varied threats | P | Rush, lob, shield, drop, three-shot volley | knight_beasts.blood:246,311,444,552,1242 |

### Teaching, mastery and reward

| # | Pattern | State | Evidence | File and line |
|---|---|---|---|---|
| 83 | Teach by placement | P | High cache, 3 crawlers beyond the step | knight_rooms.blood:52 |
| 84 | Safe to mixed | ~ | Quiet lamp before waves. Pogo first taught over spikes | knight_rooms.blood:53–55 |
| 85 | Demonstration | ~ | 17 sign rows and targets, no moving example for pogo | knight_rooms.blood:88 |
| 86 | Breadcrumbs | P | Ledges, enemies, lit exits and optional caches | knight.blood:2796, knight_rooms.blood:52 |
| 87 | Landmarks | ~ | Six scenery sets, room-local landmarks | knight_scenery.blood:811,1398,2031, knight.blood:11525 |
| 88 | Consistency | P | Shared tile ranges for ledges, spikes, wax and rock | knight_scenery.blood:16 |
| 89 | Late hints | ~ | 22 first-use tips wait for space, no escalating retry hints | knight_pages.blood:792,804 |
| 90 | Key and return | N | Undiscovered routes are wall. No search puzzles | knight_run.blood:1885, design/DIRECTION.md:29 |
| 91 | Shortcuts | P | Boss victories open hub routes, 4 lamps unlock Hall | knight_run.blood:2201,3917 |
| 92 | Practice space | P | Quiet second room for roll and dash | knight_rooms.blood:53,92 |
| 93 | Repeatable moves | P | Integer motion and explicit state, fixed 42 px dash | knight.blood:5162,5203 |
| 94 | Retry | ~ | 69 frames opening, 83 after prompt with fresh input | knight.blood:11080 |
| 95 | Checkpoints | ~ | First 5 rooms retry locally, later deaths reset run | knight.blood:11083 |
| 96 | Layout rhythm | ~ | Measured takeoff/landing pairs, no uniform input cadence | work/rooms/timings.py:16 |
| 97 | Design in moves | P | 16 px grid, ability-specific route proofs | tools/solve_rooms.py:382 |
| 98 | Skill ceiling | P | Basic slash plus 30-frame post-roll crit and 23 combo entries | knight.blood:93, knight_run.blood:3506 |
| 99 | Optional challenge | P | Trials in 3 area graphs | knight_run.blood:244–246 |
| 100 | Tension and release | P | Ambush, lamp, boss and rest in first 4 areas | knight_run.blood:243 |
| 101 | Personal best | P | Chain to ×9 and eight-run shelf | knight_power.blood:546, knight_run.blood:4347 |
| 102 | Reclaim loss | P | Smoke in area's lamp room holds wax and weapon | knight_run.blood:1871,3933 |
| 103 | Cause of death | P | Killer stored, named on death page | knight.blood:3398, knight_pages.blood:3385 |
| 104 | Nested goals | P | 120-frame chain, room grade, area prizes and permanent lights | knight_power.blood:546,578, knight_run.blood:3439,3917 |
| 105 | Magnetic pickups | P | 8 bead slots, home at age 15, force collect at 40 | knight_power.blood:1210,1247 |
| 106 | Count up | ~ | Flying wax and merged points. Rest exchange pays 1 per 100 in one sum | knight_power.blood:599, knight_run.blood:2762 |
| 107 | Scaled celebration | P | Six impact tiers and 24-frame boss hold | knight.blood:168,8045 |
| 108 | Bonus surprise | P | Weak/tough wax 1/8 plus flare rolls | knight_run.blood:193,3642 |
| 109 | Curiosity rewards | P | Optional cache behind start, 8 treasure draws | knight_rooms.blood:52, knight_run.blood:200 |
| 110 | New powers | P | Four ability bits change airborne and obstacle rules | knight_run.blood:39, knight.blood:5182,5555 |
| 111 | Excess power | P | Five flares for 600 or 840 frames, shield lasts at most 3 hits | knight_run.blood:110–123 |
| 112 | Tradeoffs | P | Nine oils, two tempers per weapon, Greed doubles incoming damage | knight_run.blood:87,125,3764 |
| 113 | Visible growth | P | Hub warms with 4 lights, 5 outfits | knight.blood:11535, design/DIRECTION.md:31 |
| 114 | Peak ending | P | Blackout, returning lights, last blow and dawn | knight_bosses_late.blood:2034,2109,2249 |

### Interface, access and craft

| # | Pattern | State | Evidence | File and line |
|---|---|---|---|---|
| 115 | Quick start | P | Save checked before title, one confirmation to continue | knight.blood:10898 |
| 116 | Delayed damage bar | N | Health on hero with 60-frame pop. Only boss gets a line | knight_power.blood:1787, knight.blood:8121 |
| 117 | State on character | P | Three flame sizes, sputter and crit flash | knight.blood:9592,10684 |
| 118 | Silhouettes | P | Separate walk, wind-up, rush and tired outlines | knight_creatures.blood:7852 |
| 119 | Contrast hierarchy | ~ | Danger palette and glint, 10 sprites per scanline can hide foes | knight.blood:6978,10349 |
| 120 | Show intent | ~ | Two-weapon comparison and enemy tells. No drop odds on card | knight_pages.blood:2969, knight.blood:6978 |
| 121 | Undo | N | Real-time run, erase protected by 60-frame hold | knight_pages.blood:1932 |
| 122 | Menu response | ~ | Edges saved during redraw, cursor resets on entry | knight_pages.blood:1467,1568,2021 |
| 123 | Safe exit | ~ | Pause and two alternating saves, resume at doorway | knight_run.blood:4467, knight.blood:10898 |
| 124 | Skip | ~ | Advance ending and credits, fixed 36+12 death beats | knight_pages.blood:1572, knight.blood:11101,11130 |
| 125 | Rebinding | ~ | Two layouts with matching hints | knight_pages.blood:139,1759 |
| 126 | Hold or toggle | M | Sustained A required to keep firing, no toggle | knight.blood:4528 |
| 127 | Beyond colour | ~ | Warning poses and glint. Five flare tints rely on tips and menu for identity | knight.blood:6978, knight_power.blood:1561 |
| 128 | Reduce motion | M | No setting for 2–3 px shake or tint | knight.blood:1216, knight_pages.blood:2053 |
| 129 | Assist options | M | Novice rule automatic, no selectable assists | knight.blood:3095, knight_pages.blood:2053 |
| 130 | Sound captions | M | Visible warnings, no directional sound captions | knight.blood:6978,11206 |
| 131 | Text size | ~ | Fixed 8 px tiles, large titles, no size control | knight_pages.blood:211,3290 |
| 132 | Plain prototype | ~ | Test yard and bare collision fixtures, no evidence of art-free play preference | knight_rooms.blood:63, work/engine/tools/ledge.py:5 |
| 133 | Live tuning | N | Compiled constants and ROM proofs suit this target | knight.blood:17, work/engine/tools/ledge.py:5 |
| 134 | Observe beginners | P | Two documented blind passes | work/playtest/fresh/REPORT.md:1, work/playtest/fresh2/REPORT.md:1 |
| 135 | Frame inspection | P | Frame stepping, state reads and film strips | work/engine/tools/klib.py:47, work/engine/tools/wall_film.py:4 |
| 136 | Switch comparisons | ~ | Before/after ROM timings and separate trials, no live switch | work/rooms/timings.py:3, design/DIRECTION.md:32 |
| 137 | Polish by frequency | ~ | Dedicated attacks, jumps and dash poses. No action-frequency ranking found | design/DIRECTION.md:21–26 |
| 138 | Guiding feeling | P | Fast close combat and forward motion | design/DIRECTION.md:5–7 |
| 139 | Preserve discoveries | ~ | Blind play found clashes by accident. Origin as an unintended mechanic unverified | work/playtest/fresh/REPORT.md:119, design/LEARN.md:22 |
