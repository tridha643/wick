# Fresh Blind Playtest Notes — Wick

Starting from title screen with empty save (`f00001`).

## Session Log

- **00:01.5–00:03.0 (`f00091`–`f00180`) — Title Screen**
  - Visuals look great (warm candle aesthetic, clear hero sprite).
  - `CONTINUE` and `ERASE` are both shown greyed-out on a fresh empty save. `ERASE` sits flush against the very bottom pixel edge (0px bottom margin), and `CONTINUE` sits right against the candle floor.
  - Pressing `A` on `NEW` starts the game immediately.

- **00:03.5–00:06.0 (`f00210`–`f00360`) — Room 1 (First Screen)**
  - Clean screen with no HUD! Hero's head flame looks bright/tall (presumably life/fuel?).
  - Wall text: `B JUMP`, `B B HIGHER`, `A SLASH`. Background brick pattern intersects the letters (`B-JUMP`, `B B-HIGHER`, `A SLASH`), slightly muddying legibility.
  - `B = JUMP, A = SLASH` is reversed from standard Game Boy platformer convention (A=jump, B=attack).
  - `B B HIGHER` is slightly ambiguous (double jump vs press twice to jump higher).
  - Orange crystalline piles (left behind cracked blocks, and on upper ledge) look visually ambiguous at first glance — could be fire hazard or collectible until you hit one.

- **00:06.2–00:08.1 (`f00375`–`f00486`) — Cracked Blocks & First Crystal**
  - Slashing breaks both cracked blocks cleanly in one swing (feels snappy!).
  - Second slash hit the orange crystal and popped up `NEW JUGGLE` above hero's head. Very confusing! I was standing on the ground hitting a stationary rock — why did it say "NEW JUGGLE"? No explanation in-world of what a combo/juggle is.
  - Walking into the orange crystal did nothing; took a 2nd slash (`f00621`) to break it and spawn glowing orbs.
  - Purple enemy on the right turned red (`f00405`, `f00606`) from across the room and hopped onto the block (`f00450`).

- **00:08.3–00:13.6 (`f00501`–`f00783`) — Pause Menu (`Start` / `Select`)**
  - Both Start and Select open the same 4-tab menu (`FIRST LIGHT`, `WEAPONS`, `COMBOS`, `CONTROLS`).
  - `FIRST LIGHT` shows 6 dots under the header bar, whereas the other 3 tabs show 4 dots (inconsistent tab indicator).
  - `WEAPONS` shows `PIN LV I` with `RIGHT AFTER A ROLL` flush against the bottom screen edge (0px margin). Also shows an unlocked orange 4-point star icon (slot 3).
  - `COMBOS` finally explains `NEW JUGGLE` (`+30`, forward+slash+slash combo).
  - `CONTROLS` (`f00738`) is confusing: lists TWO different control schemes (orange `A SLASH B JUMP / HOLD A:FIRE UP:GET` and blue `UP JUMP A SLASH / B:FIRE SELECT:GET`) with NO labels ("Scheme 1 / Scheme 2"), NO cursor, and NO hint on how to switch or which one is active!
  - Important moves (`HOLD A:FIRE`, `UP:GET`, `DOWN+B:ROLL`, `HOLD DOWN+A:HEAL`, `DASH TAP SIDE TWICE`) are tucked on page 4 of the pause menu.

- **00:13.9–00:19.8 (`f00836`–`f01189`) — Room 1 Combat, Double Jump, Room 2**
  - Double-jump (`B B`) has an awesome flame-ring somersault animation (`f00956`). Feels great!
  - Taking damage shows a temporary row of tiny flames above the hero's head (`f00856`), plus the hero's head flame shrinks. Cool diegetic HP design.
  - Room 2 wall text `RIGHT RIGHT DASH` touches/clips the cyan vertical wall borders on both left and right (`f01169`).
  - Lighting the pedestal candle with `UP` (`f01229`–`f01249`) heals to full 6/6 HP and creates a warm dithered glow. Feels great!

- **00:21.8–00:30.4 (`f01309`–`f01821`) — Room 3 (Combat Spike & Blinking Invisible)**
  - Sudden difficulty/density jump: 6 enemies simultaneously (2 small flies, 1 big winged bug, 1 tall purple wizard, 2 hoppers) right after a room with 1 enemy.
  - Wall says `HOLD A SHOOT` (vs `HOLD A: FIRE` in Controls menu).
  - During i-frames after taking damage, the hero blinks completely invisible for stretches (`f01485`–`f01530`, later `f02245`–`f02299`, `f03129`–`f03174`, `f06906`–`f07037`), making it very hard to track position over spikes or in crowds.
  - `NEW DOU...` popup (`f01721`) partially occluded by enemy sprites.

- **00:30.7–00:44.0 (`f01841`–`f02643`) — Room 4 (Spike Pit Entrance & Pogo)**
  - Walking right out of Room 3 drops you onto a tiny 3-tile entrance ledge right before a spike pit (`f01841`); holding Right through the transition dumps you straight into spikes before you can read `IN AIR DOWN A`.
  - Wall text `IN AIR DOWN A` (`f01841`) doesn't explain what it does (pogo bounce) and the `A` touches the hanging chain. Also two aggressive mosquitoes attack you right over the tutorial lantern!
  - Once discovered, pogo-bouncing off the lantern with `DOWN+A` (`f02468`–`f02498`) feels awesome!

- **00:44.3–01:27.4 (`f02658`–`f05244`) — Room 5 (Locked Arena & Heal Confusion)**
  - Wall says `DOWN A HEALS` (omits `HOLD`; initially `S` is offscreen).
  - Holding `DOWN+A` for 70–90 frames (`f02738`–`f02798`, `f02938`–`f03018`) did NOTHING at all — zero feedback, no fizzle, no meter showing why it failed! Later (`f04861`–`f04921`, `f05104`–`f05144`), AFTER killing enemies, `DOWN+A` worked and healed +1 HP without spending wax (`0084` -> `0089`), implying a hidden charge/energy requirement with NO HUD indicator and NO failure feedback.
  - Even worse, pressing `DOWN+A` when moving/landing (`f07791`–`f07851`) accidentally triggers rapid-fire `HOLD A` shooting instead of healing!
  - **Genuine Death #1 (`f03302`, 00:55.0):** Hopper leapt across half the screen onto my head. During the death animation (`f03302`–`f03347`), the HP bar still displays **1 flame** instead of 0. Respawned immediately at Room 5 entrance with full 6/6 HP (nice, no tedious run-back!).
  - Discovered `PIN` thrust right after a roll (`f03287`) — feels great!
  - Discovered `CLASH` parry (`f04292`) and style words (`WARM`, `LIT`, `BOLD`, `BODY`) — snappy feel, though cryptic (`BODY`? `NEW TRIPLE`?).
  - Wave 3 spawned a tall wizard right in front of me (`f04137`) with no spawn warning.
  - Clearing arena popped `[flame] SNUFFER'S CAP` (`f04746`) — unclear what it is or where to equip it.

- **01:27.7–01:36.0 (`f05264`–`f05758`) — Room 6 / Crossing Hub**
  - Walking right out of Room 5 spawned me on the RIGHT side of Room 6 (`f05264`), spatially disorienting.
  - Mirror (`f05397`) shows `BLACK SUIT / A WEAR B BACK` with no other outfits visible (left/right did nothing; `SNUFFER'S CAP` wasn't there).
  - Exit confusion: wasted time checking the hanging chain up top (`f05678`); didn't notice the narrow 2-tile ceiling shaft (`f08507`) until Run 2, and the floor gap (`f05738`) initially looked like a pit rather than the entrance to Rootwell.
  - On returning after Death #2 (`f08289`), the hub is named `CROSSING` with 3 rooms on the map (`O .. o .. o`), yet the right doorway where we entered is now an unmarked solid wall (`f08369`–`f08567`)!
  - Also on Run 2 (`f08289`), max HP dropped from `6/6` to `5/5` with no explanation, and `WAX` reset to `0000` despite the death screen saying `BANKED WAX 0060`!

- **01:36.3–02:16.7 (`f05778`–`f08201`) — Rootwell (Run 1) & Death #2**
  - Dropping into Rootwell Room 1 landed me **directly on top of an enemy's head** (`f05802`–`f05822`), taking an unavoidable hit on entry!
  - Rootwell Room 1 exit (`f06433`) on bottom-right is a dark 3-tile gap that blended into the shadow/wall border (`f05956`), causing me to walk left into a dead-end alcove (`f06253`) that looked more like an exit.
  - Rootwell map (`f05922`) looks great! Shows a chest below Room 2, a fork (`Y`) at Room 4 (3 gold nuggets up vs Sword down, `f07771`), and a skull boss.
  - **Genuine Death #2 (`f08136`, 02:15.6):** In the Sword path room, tried to heal a second time on the top platform; pressing `DOWN+A` slashed instead (no feedback why heal failed), then a cricket and a hopper jumped straight up through 2 floors of platforms to snipe me out of midair.
  - Run-over screen (`f08201`, `CANDLE 1 / FELL TO A CRAWLER / BANKED WAX 0060 / A LIGHT ANOTHER`): great art, but bottom line `A LIGHT ANOTHER` touches bottom edge (0px margin) and sword hilt touches top edge. Still showed 1 HP flame during death pose (`f08156`).

- **02:17.8–03:11.4 (`f08269`–`f11483`) — Crossing Hub Investigation & Run 2 (Candle 2)**
  - Spent ~1 minute in Crossing hub (`O .. o .. o` on map `f08289`) trying to reach rooms 2 & 3 of Crossing:
    - The right doorway (`f08369`–`f08567`) looks open (recessed dark corridor), yet is a completely solid invisible wall even when slashing or rolling (`f11385`)!
    - Top center has a 2-tile vertical notch (`f11004`), which also turned out to be solid ceiling (`f11065`).
    - Discovered **wall-sliding** by accident (`f11125`–`f11170`)! Never taught anywhere on walls or Controls screen.
  - Rootwell rooms randomize layout each run (roguelite!).
  - Room 2 of Run 2 had an enemy placed ~4 tiles from the left entrance (`f08938`), hitting me immediately on entry.
  - Discovered `HOLD A` is **rapid-fire auto-shooting** (`f07811`–`f07851`, `f11891`–`f11951`) — feels awesome!
  - Found a weapon drop **`SCATTER`** (`f09709`, triple-spread shotgun) and swapped it for `SPARK` with `UP` (`f09904`–`f09979`) — swapping & firing `SCATTER` felt GREAT!
  - **Genuine Death #3 (`f10487`, 02:54.8, Candle 2):** Blind drop down a vertical shaft landed directly on top of a `TOUGH CHARGER` beetle offscreen at the bottom. Run-over screen `A LIGHT ANOTHER` again flush against pixel row 143 (`f10547`).

- **03:11.4–04:25.2 (`f11483`–`f15911`) — Run 3 & Run 4 (Candles 3 & 4): Thin-Platform Drop-Through Mystery & Softlock Scare**
  - Discovered `NEW BOWLING` combo (`f11951`) when shooting enemies into each other.
  - **Major UX gap — Dropping through thin platforms:** In Run 3 Room 2, the map showed a **CHEST** directly beneath Room 2 (`f11971`), and the floor had shafts covered by thin platforms (`f12359`, `f12966`). Neither `DOWN`, double-tap `DOWN`, `IN AIR DOWN+A`, nor simultaneous `DOWN+B` (which **rolls**!) dropped me through (`f12494`–`f12524`, `f12981`).
  - In Run 4 Room 2 (`f14037`–`f15442`), I rolled (`DOWN+B`) under a 2-tile low ceiling into a crystal pocket (`f14096`), then got **trapped for ~25 seconds** because the diagonal pinch point (`f15239`) is too narrow to jump back up through! Only by testing every button combination did I discover that **holding `DOWN` first (while still), then pressing `B`** drops through thin platforms (`f15457` -> `f15472` -> `f15487`). This is NEVER taught on any wall or on the Controls menu, and directly conflicts with `DOWN+B: ROLL`!
  - **Genuine Death #4 (`f13041`, 03:37.3, Candle 3):** Cricket dropped onto me in Room 3.
  - **Genuine Death #5 (`f15911`, 04:25.2, Candle 4):** Cricket leapt up onto me in vertical shaft.
