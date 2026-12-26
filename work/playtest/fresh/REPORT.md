# Wick — Fresh Blind Playtest Report

**Build:** `build/wick-knight.gbc` (built from current worktree before reading any design docs or source)  
**Session:** 06:53.9 of game time (24,833 frames across 152 steps), starting from an empty save on the title screen, through First Light, the Crossing hub, and 9 Candle runs into Rootwell (including a secret chest room and both fork branches). Stopped and reported at the lead's request.

---

## Ten Worst Problems (in order)

### 1. Healing and ranged shooting share a hidden resource with no meter and zero empty feedback
![Aiming empty gun with no feedback](evidence/01_empty_gun_no_feedback.png)
*(05:36.4, `f20186` — also observed at 00:46 `f02758`, 00:49 `f02978`, 04:58 `f17869`)*

**Why it's a problem:** Both `HOLD DOWN+A` (heal) and `HOLD A` (rapid-fire shoot) silently fail when you don't have enough melee-earned charge, with no gauge anywhere on screen (not even in the pause menu) and no fizzle, shake, or empty-click visual. Standing directly under `DOWN A HEALS` at `HP 2/6` (`f02978`), holding `DOWN+A` for 1.5s did nothing at all; later (`f17869`, `f20186`) I stood frozen aiming an empty weapon for over a second while enemies rushed and killed me (`Candle 6`). Compounding this, `HOLD DOWN+A` conflicts with `HOLD A`: pressing `DOWN+A` while still landing or moving triggers rapid-fire shooting instead of healing (`f07811`).

**Smallest fix:** Give the player's head flame (or a tiny diegetic spark/wick pip) a clear visual state when charge is available, play a short "dry puff / sputter" animation when pressing shoot or heal without charge, and prevent `DOWN+A` from falling through into rapid-fire shoot.

---

### 2. Dropping through thin platforms is never taught, conflicts with Roll (`DOWN+B`), and creates a near-softlock in a low-ceiling pocket
![Trapped under low-ceiling pinch point](evidence/02_thin_platform_pinch_trap.png)
*(04:14.0, `f15239` — also `f12494`, `f12981`; drop-through finally discovered at 04:17.9 `f15472`)*

**Why it's a problem:** Neither the tutorial walls nor the `CONTROLS` menu mention that you can drop through thin platforms. Simultaneous `DOWN+B` rolls (`f12981`), while `DOWN`, double-tap `DOWN`, and aerial `DOWN+A` do nothing (`f12494`–`f12569`). First, this stopped me from reaching a visible chest shaft below Rootwell Room 2 (`f11971`). Then, in Run 4 Room 2, rolling under a 2-tile overhang into a crystal alcove (`f14096`) trapped me for ~25 seconds because the diagonal pinch (`f15239`) is too narrow to jump back up through; I only escaped after testing every button order and discovering that holding `DOWN` first while stationary, then tapping `B`, drops through thin floors (`f15472`).

**Smallest fix:** Widen the pinch gap above that crystal alcove by 1 tile so you can jump back out, make `DOWN+B` while standing on a thin platform reliably drop through (or bind drop-through cleanly without rolling), and list it on the `CONTROLS` screen.

---

### 3. Blind drops directly onto enemies at room entrances
![Dropping directly onto a hopper in Rootwell Room 1](evidence/03_blind_drop_onto_enemy.png)
*(01:36.7, `f05802` — repeated at 03:41 `f13274`, 04:29 `f16149`, 05:42 `f20526`, 06:00 `f21632`; instant death on offscreen beetle at 02:54.8 `f10487`)*

**Why it's a problem:** Dropping down the shaft from Crossing into Rootwell Room 1 lands directly on top of a crawler/hopper unless you immediately steer left in midair before the screen finishes fading in — I took an unavoidable-feeling hit on entry in 5 separate runs (even when the room mirrored in Runs 7–8, `f20526`, `f21632`). The same thing happened on a vertical fork shaft in Run 2 (`f10467` -> `f10487`), where dropping down landed directly on an offscreen `TOUGH CHARGER` beetle and killed me on impact (`Candle 2`).

**Smallest fix:** Keep a 3-tile enemy-free safe zone underneath every ceiling entry shaft and vertical drop-in landing point.

---

### 4. Crossing hub shows 3 rooms on the map and an open-looking right doorway, yet both the right doorway and ceiling notch are unmarked solid walls
![Crossing hub solid right doorway and ceiling notch](evidence/04_crossing_fake_doorway.png)
*(02:19.5, `f08369` — map showing 3 rooms and `HP 5/5` / `0000` wax at 02:18.2 `f08289`)*

**Why it's a problem:** After dying in Rootwell (`BANKED WAX 0060`), I woke up in `CROSSING`. The pause map shows 3 connected rooms (`O .. o .. o`, `f08289`), the right wall has a dark corridor cutout where I had entered from First Light (`f08369`), and three platforms lead up to a 2-tile notch in the ceiling beside a hanging chain (`f11004`). I wasted nearly a full minute walking, slashing, rolling (`f11385`), and double-jumping into both openings before concluding neither was passable. Meanwhile, my max HP quietly dropped from `6/6` to `5/5` with no explanation, and I never found where to view or spend my `0060` banked wax.

**Smallest fix:** Either seal the unused Crossing right doorway with visible iron bars/brickwork and remove the misleading ceiling notch + empty 3-room dots until those rooms are reachable, or make the right doorway actually lead to the rest of Crossing.

---

### 5. Rootwell room exits blend into dark walls while dead-end alcoves read as exits
![Rootwell Room 1 hard-to-see bottom-right exit](evidence/05_rootwell_r1_hidden_exit.png)
*(01:39.3, `f05956` — same issue in Run 5 vertical tower at 04:48.5 `f17308`)*

**Why it's a problem:** Room transitions in Rootwell are only a 3-tile break in a 1-pixel green wall border against an almost-black background. In Rootwell Room 1 (`f05956`), the bottom-right exit blended right into the shadow behind the hero, so I walked all the way left into a recessed alcove (`f06253`) that looked much more like a doorway. In Run 5's tower room (`f17308`), the top-right exit similarly blended into the dark rock edge, causing me to leap back left into crickets and die (`f17463`) without ever realizing the exit was right beside me.

**Smallest fix:** Give every active room exit a distinct visual cue — e.g. a subtle warm light gradient, threshold arch/frame, or drifting dust/ember motes at the doorway edge.

---

### 6. Post-damage invulnerability blinks the player completely invisible during jumps and crowds
![Hero completely invisible mid-jump over Room 4 spikes](evidence/06_iframe_invisible_over_spikes.png)
*(00:37.7, `f02260` — also `f01485`–`f01530`, `f03129`–`f03174`, `f06946`–`f07037`, and `f18384`–`f18414`)*

**Why it's a problem:** After taking a hit, the player sprite blinks totally off-screen for extended intervals. Losing sight of your own sprite while jumping over a spike pit (`f02245`–`f02299`), dodging leaping enemies (`f03129`–`f03174`), or entering a new room (`f18384`–`f18414`) makes it impossible to judge footing, hitbox position, or which way you're facing.

**Smallest fix:** Flash the hero's palette (e.g. white/dim silhouette) during i-frames instead of hiding the sprite completely, or keep any off-frames to 1–2 frames max.

---

### 7. Room 4's spike-pit entrance drops you straight into spikes before you can read the pogo sign, with mosquitoes camping the lantern
![Room 4 tiny entrance ledge right before spikes](evidence/07_room4_spike_entrance.png)
*(00:30.7, `f01841` — mosquito colliding over lantern at 00:37.2 `f02230`)*

**Why it's a problem:** Entering Room 4 from Room 3 places you on a 3-tile ledge (`f01841`); holding Right through the screen transition immediately walks you straight into the red spikes (`f01861`–`f01881`) before you have half a second to see the hazard or read `IN AIR DOWN A`. The wall text also never explains what `DOWN A` does (pogo bounce), its `A` touches the lantern chain, and two aggressive mosquitoes swoop directly across the tutorial lantern (`f02230`).

**Smallest fix:** Widen Room 4's entrance ledge to at least 6 tiles, add a clear word (`BOUNCE` or `POGO`) away from the chain, and remove the first mosquito over the teaching lantern.

---

### 8. The `CONTROLS` pause screen stacks two contradictory layouts with no active marker or switch hint, and omits key moves
![Ambiguous Controls screen with two layouts](evidence/08_controls_screen_ambiguous.png)
*(00:12.3, `f00738` — accidental toggle discovered at 06:20.9 `f22855`)*

**Why it's a problem:** Page 4 of the pause menu shows two different button mappings (`A SLASH / B JUMP` in orange above `UP JUMP / A SLASH / B:FIRE` in blue) with no "Scheme 1 / Scheme 2" header, no cursor, and no prompt explaining that pressing `A` switches between them — I read it as a broken/contradictory reference until accidentally toggling it 6 minutes later (`f22855`). It also omits wall-sliding, thin-platform drop-through, and `START` weapon comparison, and calls the ranged attack `FIRE` while Room 3's wall calls it `SHOOT`.

**Smallest fix:** Add a cursor/highlight frame around the active scheme, a `A: SWITCH` label, and consistent naming (`SHOOT`), plus one-line entries for thin-floor drop and wall-slide.

---

### 9. Cryptic floating popups (`NEW JUGGLE`, `BODY`, `SNUFFER'S CAP`) with no explanation, and hidden `START` weapon compare
![Cryptic NEW JUGGLE popup when slashing a stationary crystal](evidence/09_cryptic_new_juggle_popup.png)
*(00:06.8, `f00405` — also `SNUFFER'S CAP` at 01:19.1 `f04746`, `BODY` at 02:01.0 `f07263`, hidden compare at 05:12.6 `f18758`)*

**Why it's a problem:** My second slash in the entire game—hitting a stationary crystal on the ground (`f00405`)—popped `NEW JUGGLE` over my head, which made no sense until I dug into Start -> `COMBOS`. Later, `BODY` (`f07263`) and `[flame] SNUFFER'S CAP` (`f04746`) popped up with no clue what they did (`SNUFFER'S CAP` didn't appear in `WEAPONS` or the Mirror). Conversely, standing over dropped weapons (`SCATTER`, `LONG NEEDLE`) only shows an UP arrow (`f09709`); nothing hints that pressing `START` opens the helpful weapon stat comparison screen (`f18758`).

**Smallest fix:** Don't trigger combo popups on stationary crystals, show a 2–3 word subtitle or icon when unlocking items like `SNUFFER'S CAP`, and show a small `START` or stat pip hint when standing on a floor weapon.

---

### 10. Text clipped flush to screen edges and wall borders, plus death pose still shows 1 HP flame
![Room 2 wall text touching both cyan borders](evidence/10_text_clipping_wall_borders.png)
*(00:19.5, `f01169` — also 0px bottom margin on Title `f00180`, Weapons `f00678`, Controls `f00738`, Death screen `f08201`; 1 HP flame shown during death at `f03317`, `f08156`, `f10507`, `f20336`)*

**Why it's a problem:** Multiple UI strings sit on pixel row 143 with 0px bottom margin (`ERASE` on Title, `RIGHT AFTER A ROLL` on Weapons, `DASH TAP SIDE TWICE` on Controls, `A LIGHT ANOTHER` on the Candle death screen `f08201`, where the sword hilt also touches row 0). In Room 2, `RIGHT RIGHT DASH` collides directly with the cyan vertical borders on both sides (`f01169`), and Room 1's wall text is cut through by background brick seams (`f00360`). Additionally, every death animation displays **1 remaining HP flame** above the hero's head (`f03317`, `f08156`, `f20336`) instead of 0.

**Smallest fix:** Shift bottom-row UI text up by 4–8px across Title/Weapons/Controls/Death screens, shorten or re-center `RIGHT RIGHT DASH` (e.g. `TAP SIDE x2 DASH`) so it clears the borders, and clear the floating HP flame indicator when HP reaches 0.

---

## Moves Discovered (and How) & What I Never Found

- **Jump / Double Jump (`B`, `B B`):** Learned from Room 1 wall (`f00360`).
- **Slash (`A`):** Learned from Room 1 wall (`f00360`).
- **Roll (`DOWN+B`) & Dash (`RIGHT RIGHT`):** Seen on Controls menu (`f00738`) and taught on Room 2 wall (`f01169`). Also discovered rolling fits under 2-tile low ceilings (`f14096`).
- **Pin Thrust (`A` right after Roll):** Discovered by reading `WEAPONS` (`f00678`) and pulling it off in Room 5 (`f03287`).
- **Ranged Rapid-Fire (`HOLD A`):** Seen on Controls (`HOLD A:FIRE`) and Room 3 wall (`HOLD A SHOOT`); didn't realize it was continuous rapid-fire until accidental trigger in the Fork Room (`f07811`).
- **Aerial Pogo (`IN AIR DOWN+A`):** Learned from Room 4 wall (`f01841`) and landing it on the lantern (`f02468`).
- **Heal (`HOLD DOWN+A`):** Seen on Controls and Room 5 wall (`DOWN A HEALS`, omitting `HOLD`); only figured out it needed melee charge after failing twice with zero feedback.
- **Clash / Parry (slashing red attacks):** Discovered accidentally in Room 5 (`f04292`).
- **Wall-Slide:** Discovered accidentally in Crossing (`f11125`); never taught anywhere. (Never confirmed if wall-jump works off it.)
- **Thin-Platform Drop-Through (hold `DOWN` while still, then `B`):** Discovered by brute-force testing at 04:17 (`f15472`) while trapped in a pocket; never taught anywhere.
- **Weapon Stat Compare (`START` over floor weapon):** Discovered accidentally at 05:12 (`f18758`).
- **Control Scheme Toggle (`A` on `CONTROLS`):** Discovered accidentally at 06:20 (`f22855`).
- **Never found:** Where to spend `BANKED WAX 0060`, how to reach rooms 2–3 of `CROSSING`, what `SNUFFER'S CAP` actually did, or whether any additional outfits exist in the Mirror.

## What Felt Good

- **Title & death screen pixel art (`f00180`, `f08201`)** and the **warm dithered candle lighting (`f01249`)** look terrific.
- **Movement & combat feel** when things click: double-jump flame ring (`f00956`), lantern pogo (`f02468`), roll-into-Pin thrust (`f03287`), `CLASH` parries (`f04292`), and swapping into `SCATTER` (`f09979`) / `LONG NEEDLE` (`f19406`) all feel snappy and punchy.
- **Instant room-entrance respawn in First Light (`f03379`)** kept learning smooth with zero tedious run-back.
- **The Rootwell pause map (`f05922`)** and **Fork Room picture signs (`f07771`)** communicate the run structure cleanly without walls of text.

---

## Where the Game Breaks Its Own Rules (`design/DIRECTION.md`)

*(Added after finishing the blind report above and then reading `design/DIRECTION.md`.)*

1. **"ONE GLANCE" — *every room is understood at first sight; decoration never looks like something to use; no searching.***
   - **Crossing (`f08369`, `f11004`, `f05678`)** breaks this directly: an open-looking corridor cutout on the right wall is solid, three platforms climb to a decorative chain and a 2-tile ceiling notch that go nowhere, and the pause map (`f08289`) shows 3 rooms with no way into rooms 2–3. I spent a full minute testing every wall and ceiling instead of understanding the room at a glance.
   - **Rootwell exits (`f05956`, `f17308`)** break "you come in, you see where to go": exits are nearly invisible breaks in a thin dark-green edge, while dead-end alcoves (`f06253`) look more like doorways.
   - **The Room 2 low-ceiling crystal pocket (`f15239`)** turns into a puzzle/softlock scare ("difficulty in the head" instead of "in the hands") because you can roll in but can't jump back out, and the only way down is an untaught thin-floor drop input.

2. **"A move that isn't shown doesn't exist" / "easy to learn through teaching order and clear pictures."**
   - **Wall-slide & wall-kick** (explicitly a core mechanic from frame 1 in `DIRECTION.md`) are never shown on any wall or on `CONTROLS` (`f00738`); I only noticed wall-slide by accident at 03:05 and never knew wall-kick existed.
   - **Thin-platform drop-through** (`hold DOWN, then B`) is also never shown anywhere and directly collides with `DOWN+B: ROLL`.
   - **The `CONTROLS` screen (`f00738`)** fails "clear pictures": two schemes stacked with no active highlight or switch hint read as contradictory rather than selectable.
   - **Room 4 (`f01841`)** breaks teaching order: `IN AIR DOWN A` doesn't name the bounce, sits 3 tiles past the entrance right over spikes, and has mosquitoes attacking over the tutorial lantern.

3. **"Clean play screen" — *keep the systems, hide the readouts, never add an always-on display.***
   - The rule itself works well when paired with diegetic cues (like the head flame shrinking on damage and the glowing candle), **but breaks down for heal/shoot charge (`f02978`, `f20186`)**: hiding the readout without *any* diegetic state on the hero or empty-sputter feedback makes `HOLD A` and `HOLD DOWN+A` feel broken when dry.
   - Meanwhile, cryptic floating combat popups (`NEW JUGGLE` on a stationary rock `f00405`, `BODY` `f07263`, unexplained `SNUFFER'S CAP` `f04746`) add unexplained text noise to the clean screen without teaching what happened.
