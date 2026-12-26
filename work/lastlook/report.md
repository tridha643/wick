# Wick · last look at 99268d0

I’d fix the three page exits first. New Game, death and credits all show the wrong picture **nine frames after confirmation**. They share a close routine. The next most visible issue is the first healing instruction.

Ranked by how likely a player is to notice. Each picture comes from the built ROM in PyBoy, enlarged 2–4× without smoothing. A plus sign counts display frames from a button press, with the first tick at +1. Room numbers are the build’s zero-based IDs. File references point into the reviewed revision.

## 1 · Must fix · New Game flashes solid amber

Choose New Game on a fresh boot. The title goes black at +3, fills with amber at +9 through +11, then goes black again until Waking starts to appear at +22. All 23,040 pixels had the same colour on each amber frame. The LCD stayed enabled.

I got the same sequence with Start and A on separate boots, waiting different lengths of time on the title.

Likely files · `knight_pages.blood` in `pg_film_close` around line 4215 and `knight.blood` in `new_candle`. The close routine restores and shows the previous display before the room is ready.

![The title goes black, flashes amber and goes black again](start.png)

## 2 · Must fix · Death and credits briefly put you back in the room

Die to a crawler in Mouth of the Well and press A on Light Candle. After six black frames, the hero pops back into the room at +9 and +10. Black returns at +11. I repeated the kill with a different wait before A. Setting the loss flag in Under the Bells gave the same timing.

After Dawn, advance to credits and press Start. His Room comes back at full brightness at +9, fades in steps and reaches black again at +17. I repeated this with two outfits and different waits, using the ending harness to set up the final blow. The bright arena makes this especially visible.

Likely files · `knight_pages.blood` in `pg_film_close`, `knight.blood` around line 12326 and `knight_bosses_late.blood` around line 2568. Both callers fade out after the page has restored the scene.

![The old room reappears between two black frames after death and credits](return.png)

## 3 · Should fix · Great Hall cuts off the last letter of HEAL

Enter Great Hall (96) from Needle Pit and stop at the left door. The wall reads **HOLD TO HEA**. Walk right and the L scrolls into view. I repeated this through the opening sequence on both button layouts.

Likely file · `knight_rooms.blood`, `CARVINGS` lines 104–105. The line starts at tile 9. Its final letter occupies tile 20, just outside the first 20 columns.

![The healing prompt at the door and after the camera moves](hall.png)

## 4 · Should fix · Jumping and firing together gives two directions for one shot

Use the Up-to-jump layout, stand still in Hollow Husk (13) with Scatter and press Up and B together. The first volley travels straight ahead. One frame later the gun and its bright muzzle flash point straight up while all three pellets keep going sideways. It looks like a second shot that never arrives.

I repeated this facing both ways with Scatter, Spark and Gob. Jumping first and then firing upward in the air gave a matching flash and projectile direction.

Likely files · `knight.blood` in `decode_two` and `not_cutting`, plus `knight_shots.blood` around line 300. The pose follows the current aim as the hero leaves the ground. The shot already has its direction.

![Scatter points forward on frame three and flashes upward a frame later while the pellets travel sideways](scatter.png)

## 5 · Should fix · Mothwood’s small web traps lose their centres

Walk along the bottom floor of Hollow over Hollow (55) or The Teeth (60) without rolling or dashing. The pale marks at ankle height look like scratches in the scenery. They catch the hero. Garden Gate (51) shows the full web, and The Loom (52) shows half.

I cleared enemies to isolate the traps and walked into the first one from each direction in both rooms. The hero stopped and the engine’s `held` counter reached 25 on all four approaches.

Likely files · `knight_rooms.blood` around line 750 and the `i` cells in `knight_pool.blood`. A single cell gets just the upper-left quarter of the 32-pixel picture.

![Full web, half web and two rooms where only one corner of the web survives](webs.png)

## 6 · Should fix · The Snuffer loses the top of his cap during a new combo notice

In His Room (82), roll through the first clap and slash the stuck hands to discover **Behind You**. The top of the worn cap disappears for five consecutive frames. A piece of the loop then floats above the rim. This happens before the cap attack.

I reproduced it twice in the mirrored fight using the late boss harness, starting at `SIDES[0]` with `SnufferHero`. The first hit was at loop index 243. The cap was cut flat at 244–248, with partial losses at 250 and 252. Replaying the same inputs with the combo already learned kept the cap intact.

Likely files · `knight_power.blood` in `pw_banner` and `knight_bosses_late.blood` in `snuf_body`. Check the remaining sprite slots when the two-line notice draws first.

![The upper row loses the cap when the discovery banner appears. The same hit below leaves it intact](cap.png)

## 7 · Should fix · Wax Fists leave a glove hanging behind the hero

Stand clear in Hollow Husk (13) with Wax Fists. Tap slash twice, 13 frames apart. During recovery from the first punch the front glove sits above the open hand. During the second, the rear glove stays at head height while the arm trails low behind him. The gap persists through recovery.

I repeated the combo in both directions and in the engine test arena. The clearest frames are +20 and +26. The rear glove can also be suppressed to fit the sprite budget. The visible gap is the issue here.

Likely files · `work/art/draw/wax_fists.py` in `MOVES` around line 171 and the generated poses in `knight_fists.blood`.

![The raised glove and the empty hand are separated on both rightward and leftward punches](fists.png)

## 8 · Should fix · Ringer’s Loft merges a bell, wax and a platform

Cross the hot wax in Ringer’s Loft (33) and look at the upper reward before collecting it. The ledge cuts all the way through the golden bell. The wax pile covers its crown, so the lip and clapper look like a separate pickup under the shelf.

I checked both orientations with the hero clear of the bell. Hanging Stair (21) and Broken Stair (27) have smaller overlaps at the end of a platform.

Likely file · `knight_pool.blood` around line 640. The bell and cache are adjacent directly above the ledge.

![The two halves of the reward bell and two smaller platform overlaps](bells.png)

## 9 · Should fix · A dropper’s thread ends in empty air

Enter Bark Chimney (56) and wait by the lower door. Watch the white line above the first dropper. There’s a strip of clear wall between the thread and the underside of the ledge. It looks cut while the creature is still hanging.

I saw the gap 82 display frames after requesting entry in both orientations. It also appeared in Hollow over Hollow (55).

Likely file · `knight_beasts.blood` in `dropper_thread` around line 1014. It limits the length to 32 pixels and draws two pieces at most.

![Both orientations show the hanging thread ending below the ledge](thread.png)

## 10 · Taste · Gob slips out of the hand during recoil

Stand still on clear ground in Hollow Husk (13), face sideways and hold fire. Around +6, a thin strip of background opens between the hand and the gun. The two meet again as the gun settles. It’s brief, but repeats with every shot.

I checked both directions, then held through a second shot and saw the same gap. It’s easiest to see against an empty wall.

Likely file · `knight_shots.blood`, the `GOB_HELD_RIGHT` offsets in `holds` around line 1812.

![The middle frame in each row shows a gap between the wrist and Gob](gob.png)

## 11 · Taste · Far End leaves pieces of a candelabra on the steps

Enter Far End (86) from the left in the Crossing. Look just above the lower doorway. The stair treads cut through the candelabra and leave isolated orange shapes on the walking surface. They caught my eye as possible wax.

I revisited the room in two runs with different lamp states (`lit` 8 and 24). The pieces stay in place as the room colour and right exit change.

Likely file · `knight_pool.blood` around line 1803, the Far End candelabra at tile (9, 10).

![Orange fragments show between and below the steps on two visits](far.png)

## What held up

- **Rooms.** The build exposes 100 entries, IDs 0–99. I read enlarged sheets of all 100 in both orientations, including forced mirrors and Thorn Hurdles. I found no other repeatable tile seams, false holes, blocked doorway art or clipped instructions. Rootwell’s green rims separate floors from dark earth. Belfry’s hot wax and Cistern’s water are distinct from land. Mothwood’s red hazards stand out, with the small webs the exception. In Snuffer’s Hall, the pale floor edges and bright rewards stayed legible against the stone.
- **Creatures.** I inspected all 13 pose IDs and a hit flash for each of 21 live enemy types in both directions, including variants. I also watched their wind-ups, glints, attacks, hits and deaths, including the dropper’s cut thread and the acolyte’s dodge. Starting from a seeded dizzy state, all 42 direction and creature combinations reached carry and throw. I checked the returning smoke separately. No other convincing palette swap, floating foot or abrupt pose jump stood out.
- **Bosses.** I watched victories in both orientations for Thorn Worm, Great Bell, the Drain, Great Moth and the Snuffer. The sheets cover entrances, all three attack families on both sides of half health, hits, phase changes, deaths and the rooms afterwards. I checked clash staggers separately. The attack warnings and the return of the room after each fight read clearly.
- **Hero and weapons.** I checked idle, run and turn, both jumps, landing, short, long and air dashes, grip, slide, wall kick, ledge pull-up, roll, heal, hurt and death. I compared all nine blades and nine ranged weapons at the same scale facing each way, including upward attacks and aerial downward attacks. The other grips and bright slash shapes held up at playing size.
- **Pages.** I read 64 captures from the page suite and stepped through title, doorway fade, pause, map, shop, forge, death, Dawn and credits transitions. The page suite and repeated room and fight restoration checks passed. I found no misaligned payment columns, chopped menu letters or extra black frame in the Waking to Small Lamp fade.

## Limits

This was a visual review of the Blood build in PyBoy’s colour mode, with sound off. I didn’t test a physical console or run a new-player study. The room survey panned the camera, joined views of large rooms and supplied exits. Some mirrored layouts don’t occur in play. All evidence above uses individual emulator frames. I used controlled positions, combat bots, pose selection and seeded encounters to exercise states. I sampled animation sequences and checked suspicious passages frame by frame. I didn’t measure every frame displacement, exercise every loadout or play every route end to end. The straw dummy has no live creature pose table and wasn’t part of the 21. Previously assigned issues are omitted.
