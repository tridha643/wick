# Wick Blind Playtest Report (Fresh 2)

**Session scope:** Played completely blind from screenshots only, starting from an empty save.
- **Played:** ~01:51 of game time (6,670 frames at 60 fps) across 2 runs (stopped early).
- **Reached:** Title screen; all 5 rooms of **First Light** (tutorial); **Crossing** hub (including the Mirror and resting candle); all 4 Start/Select menu pages (**Map**, **Weapons**, **Combos**, **Controls** presets 1/2 & 2/2); **Death** screen; **Rootwell** rooms 1–3.
- **Not reached (due to stopping early):** Shop, cabinet, forge, prize doors, weapon comparison prompt (`START TO COMPARE`), oils, bosses, deeper zones, and full 25-minute / 6-run duration.

---

## Top 10 Problems (Worst First)

### 1. Weapons grid navigation traps players: Left/Right changes menu pages instead of moving across the 4×4 grid
- **Where:** Run 1, First Light Room 2 (00:18.4–00:26.9, `f001107`, `f001417`, `f001596`).
- **What I saw:** The `WEAPONS` menu displays a 4×4 grid with `PIN` at top-left (col 0, row 0) and `SPARK` two columns to the right (col 2, row 0). Pressing Right immediately leaves `WEAPONS` for `COMBOS` instead of moving across the grid. To view `SPARK`, I had to press Down 8 times to wrap column-by-column through 7 `NOT FOUND` slots. There is also no header or divider explaining that columns 1–2 are melee and columns 3–4 are guns.
- **Why it's a problem:** Any player looking at a 2D grid presses Right to inspect the icon two squares to the right; getting kicked to another page makes the gun section feel unreachable.
- **Smallest fix:** Let Left/Right move within the grid and only switch menu pages when crossing the grid's outer edges (or via Select), and add a simple Melee / Gun divider.
- **Evidence:** ![Weapons grid navigation](evidence/01_weapons_grid.png)

### 2. Controls `A 1/2` looks like a second help page, but silently rebinds Jump, Shoot, and Interact
- **Where:** Run 1, First Light Room 2 (00:27.9–00:29.5, `f001671`, `f001701`, `f001752`).
- **What I saw:** On `CONTROLS`, the top-right badge shows `[A] 1/2`, using the exact same `X/Y` pagination format as `COMBOS` (`[dpad] 1/8`). Pressing `A` expecting page 2 of controls silently switched my active control layout to `2/2` (Jump moved from `B` to `Up`, Shoot from hold-`A` to `B`, Interact from `Up` to `Select`). Back in Room 2, pressing `B` fired the gun instead of jumping, while the wall still taught `B`-based moves.
- **Why it's a problem:** Players reading the controls screen accidentally scramble their controls mid-run without realizing they changed a setting.
- **Smallest fix:** Label the preset clearly (e.g., `SET 1/2` or `MODE 1/2`) in a distinct style from page counters, and ideally add a confirmation or active checkmark.
- **Evidence:** ![Controls silent rebind](evidence/02_controls_rebind.png)

### 3. Crossing hub puts the one-way dungeon pit directly between the candle spawn and the Mirror
- **Where:** Run 1 & Run 2, Crossing hub (01:27.0–01:27.8, `f005235`–`f005250`; 01:50.0–01:51.0, `f006611`–`f006641`).
- **What I saw:** Wick spawns on the right side by the candle while the Mirror sits on the left, separated by an open glowing pit in the floor. Walking left to inspect the Mirror immediately dropped me into Rootwell on Run 1. On Run 2, after jumping left to inspect the Mirror, a single jump right toward the newly opened right doorway still dropped me straight into the pit and started Run 2 unintentionally.
- **Why it's a problem:** Exploring the hub or walking back from the Mirror accidentally starts a run with no confirmation and no way to climb back out.
- **Smallest fix:** Put a one-way grate/platform over the pit so players intentionally drop in with `DOWN+B` (or press `UP` at a hatch), or move the pit to one side of the room.
- **Evidence:** ![Crossing pit trap](evidence/03_crossing_pit.png)

### 4. `"HOLD DOWN / A TO HEAL"` is ambiguous in English, and tiny D-pad icons on Controls are hard to distinguish
- **Where:** Run 1, First Light Room 5 (00:55.0, `f003297`) and Controls page (00:27.9, `f001671`).
- **What I saw:** Room 5's wall reads `HOLD DOWN / A TO HEAL`. Because Room 3 already taught `HOLD A / SHOOT`, "HOLD DOWN A" reads like "hold down the A button" rather than "hold D-pad Down + A". Meanwhile, on `CONTROLS`, the 8×8 D-pad icons for `BOUNCE`, `HEAL`, `ROLL`, and `TAKE` use only a tiny highlighted nub for Up vs. Down; I misread `HEAL` as `UP+A` and fired upward instead of healing on my first try (`f002617`).
- **Why it's a problem:** Healing is vital to survival, and both places that teach it invite misreading.
- **Smallest fix:** Change the Room 5 sign to `DOWN + HOLD A / TO HEAL` (or `HOLD DOWN+A`) and replace the tiny 8×8 D-pad crosshairs on `CONTROLS` with bold directional arrows (`↓`, `↑`, `←/→`).
- **Evidence:** ![Heal sign and Controls d-pad](evidence/04_heal_sign_and_dpad.png)

### 5. Map screen bottom stats have an unlabeled `x3`/`x5`, unexplained icons, and uneven spacing
- **Where:** Run 1, First Light Room 2 Start menu (00:16.2, `f000972`) and Rootwell Room 1 Start menu (01:28.6, `f005315`).
- **What I saw:** With no persistent in-game HUD, the map screen is the only place showing your numbers, yet the bottom bar displays `[flame]6/6`, a bare `x3` / `x5` with no icon at all, `[drop]   0027` with a wide 2-tile gap, `[star]8`, and `[crown]000210` where the crown sits right against the leading `0`. None of the icons are labeled on screen.
- **Why it's a problem:** A new player cannot immediately tell which number is gun/heal sparks, which is wax currency, what `x3` tracks, or why spacing differs across columns.
- **Smallest fix:** Give `x3` an icon or short tag, align icon-to-number spacing consistently between `[drop]` and `[crown]`, and add short labels where space allows.
- **Evidence:** ![Map stats bar](evidence/05_map_stats.png)

### 6. Room 2 interact prompts (`↑` / `SEL`) overlap the wall tutorial text
- **Where:** Run 1, First Light Room 2 (00:14.5, `f000870` and 00:29.5, `f001772`).
- **What I saw:** Standing by the candle pedestal puts the bright cream `↑` prompt (or `SEL` in preset 2) directly on top of `TAP SIDE TWICE`, turning it into `TAP SI[↑]E TWICE` / `TAP S[SEL]E TWICE`. The wall text tiles also stamp uniform rectangles across the darker background pillars behind them.
- **Why it's a problem:** Clashes visually in the second room of the game and muddies both the prompt and the tutorial text.
- **Smallest fix:** Shift Room 2's wall text up by one tile row or anchor the interact prompt above the pedestal instead of over Wick's head.
- **Evidence:** ![Room 2 prompt overlap](evidence/06_room2_prompt_overlap.png)

### 7. OAM sprite-per-scanline overflow clips crystal mounds and cuts off new-combo banners mid-fight
- **Where:** Run 1, First Light Room 1 (00:08.8–00:09.4, `f000526`–`f000562`), Room 3 (00:37.3–00:37.5, `f002237`–`f002247`), and Room 5 (01:03.8, `f003830`; 01:13.5–01:13.7, `f004407`–`f004423`).
- **What I saw:** When Wick, enemies, and slash effects align horizontally, sprites drop out on that scanline: the Room 1 upper orange mound squashed into a 2px strip (`f000526`), the Room 5 mound vanished mid-swing (`f003830`), and the once-only discovery banner `NEW ONE TWO BANG` lost its last three letters (`NEW ONE TWO B`) while a mosquito hovered on the same row (`f004407`).
- **Why it's a problem:** Breakable objects look broken/invisible in combat, and one-time combo discovery text gets truncated right when the player tries to read it.
- **Smallest fix:** Draw static crystal mounds as background tiles (cleared when broken) and give combo discovery text higher OAM priority or an upper reserved row so enemies don't erase its letters.
- **Evidence:** ![OAM sprite clipping](evidence/07_oam_clipping.png)

### 8. Early tutorial signs in Rooms 2–4 don't match where the moves are needed, and a mosquito interrupts your first lantern bounce
- **Where:** Run 1, First Light Room 2 (00:13.8, `f000825`), Room 3 (00:32.5, `f001950`), and Room 4 (00:48.4–00:49.5, `f002903`–`f002973`).
- **What I saw:** Room 2 teaches Roll and Dash in a tiny safe room with nothing to dodge or cross; Room 3 puts `HOLD INTO WALL / TO SLIDE / B KICK OFF` where there is no vertical shaft requiring wall-kicks (and enemies spawn around you immediately as you walk past); Room 4 places a diving mosquito right over the first lantern-bounce spike pit, knocking me into the spikes while trying to practice (`f002923`), and once past it a plain double-jump cleared the gap without bouncing at all.
- **Why it's a problem:** Players don't get a clean, memorable moment to actually need and learn Roll, Wall-Kick, or Lantern Bounce when each sign appears.
- **Smallest fix:** Add a short wall-kick chimney in Room 3, keep the first lantern pit enemy-free (moving the mosquito past the first landing), and widen the gap slightly so bouncing feels purposeful.
- **Evidence:** ![Room 3 and Room 4 tutorial layout](evidence/08_room3_room4_signs.png)

### 9. Unexplained combat callouts (`BODY`, `WARM`, `LIT`) and jammed score popups (`x511`)
- **Where:** Run 1, First Light Room 1 (00:11.2, `f000672`), Room 3 (00:42.4–00:45.1, `f002543`, `f002707`), and Room 5 (01:19.4, `f004763`).
- **What I saw:** Floating words (`BODY`, `WARM`, `CLASH`, `LIT`) pop up above Wick in combat with no explanation in the menus. `BODY` in particular was confusing — it appeared during scrambles where I was taking contact hits, leaving me unsure if it was a combo or a damage warning. Also, when orbs rained in at the end of Room 3 (`f002707`), `x5` and `11` ran together as `x511`.
- **Why it's a problem:** Players can't tell whether `BODY` is positive feedback or a penalty, and colliding popup digits look buggy.
- **Smallest fix:** Distinguish negative warnings from style ranks by color/wording (or clarify `BODY`), and offset multiplier popups from point/orb numbers so they never touch.
- **Evidence:** ![Combat callouts and x511 overlap](evidence/09_callouts_overlap.png)

### 10. Mirror screen text is flush-left with no Back/Select prompt
- **Where:** Run 2, Crossing Mirror (01:48.9, `f006536`).
- **What I saw:** The golden circular Mirror portrait and `◄` / `►` arrows are centered nicely, but `BLACK SUIT` sits flush-left near the bottom edge with empty space to the right, and there is no button prompt explaining how to equip or exit.
- **Why it's a problem:** Feels visually unbalanced next to the polished Title and Death screens, and leaves players guessing which button exits.
- **Smallest fix:** Center the outfit name under the mirror and add a small `B BACK` hint at the bottom.
- **Evidence:** ![Mirror alignment](evidence/10_mirror_alignment.png)

---

## What Is Good
- **Atmosphere and pixel art:** The Title screen, Death screen (melted smoking candle beside a sword), candlelit radial dithering, gothic windows in Room 5, and Rootwell's green mossy palette look fantastic on GBC.
- **Crisp animation and game feel:** Wick's coat, flame size reflecting health, double-jump somersault, dash flame streak, superhero landing, and punchy slash/gun recoil all feel lively and readable.
- **Strong enemy attack telegraphs:** Snuffers flash a white sparkle before swinging, mosquitoes sparkle and turn bright red when diving, and hoppers/beetles flash red before leaping or charging — every hit I took felt clearly telegraphed.
- **Clean, minimal diegetic HUD:** Showing Wick's flame bar only when damaged/healing keeps the 160×144 screen wonderfully uncluttered.
- **Fast death-to-restart loop:** The Death screen tells you what killed you (`FELL TO HOPPER`), shows banked wax (`BANKED 0060`), and puts you right back in Crossing with one press of `A`.

## Honest Verdict
Yes — even after just two short runs, the combat feel, art, and combo discoveries make me want to keep playing once the menu quirks and Crossing pit trap are smoothed out.

---

## Status of the 10 Old Problems (`work/playtest/fresh/REPORT.md`)

*(Judged strictly from what I saw in this session; areas not reached are noted.)*

1. **Hidden heal/shoot resource with no meter and zero empty feedback — `partly`.** The Start/Select map screen now shows a spark counter (`[star] 8`, dropping to `7` after shooting and refilling at Crossing, `f000972`, `f001784`, `f005315`) and pickups show `+4`/`+1`, though the `[star]` icon is unlabeled and there is still no diegetic gauge on Wick (I did not drain sparks to 0 to check empty-fire/empty-heal feedback).
2. **Thin-platform drop-through untaught, conflicts with Roll, low-ceiling pinch trap — `partly`.** `DROP` (`down+B` on thin floors) is now shown on `CONTROLS` (`f001671`) and dropped cleanly without rolling (`f002347`, `f006143`), though it still isn't taught on any First Light wall. I did not reach the old low-ceiling crystal alcove in Rootwell.
3. **Blind drops directly onto enemies at room entrances — `fixed` (in Rootwell Room 1; deeper vertical shafts not reached).** Dropping from Crossing into Rootwell Room 1 landed safely on an empty middle thin platform away from enemies on both runs (`f005347`, `f006670`).
4. **Crossing hub shows 3 map rooms and solid right doorway / ceiling notch — `partly`.** The Crossing map now shows only 1 room (`f005100`), max HP stays `6/6`, `BANK 0000` is displayed, and the right wall starts sealed (`f005085`) before opening into a glowing doorway after Run 1 (`f006476`, though I fell into the pit before entering it). The decorative upper ceiling notch and hanging chain are still there.
5. **Rootwell room exits blend into dark walls — `fixed` (in Rootwell Rooms 1–3 reached).** Open exits now have bright dithered light cones that stand out immediately (`f005347`, `f005792`, `f006143`).
6. **Post-damage i-frames blink the player completely invisible — `fixed`.** Wick now flashes a solid bright white/yellow silhouette during i-frames (`f000597`–`f000645`, `f005629`–`f005665`) and never vanishes.
7. **Room 4 tiny entrance ledge into spikes, unclear sign, mosquitoes over lantern — `partly`.** The entrance ledge is now wide and safe (`f002737`) and the sign clearly reads `IN AIR / DOWN A TO / BOUNCE ON / LANTERN` away from the chain, but a diving mosquito still attacks right over the first tutorial lantern (`f002893`–`f002973`).
8. **`CONTROLS` screen stacks contradictory layouts with no active marker/switch hint and omits key moves — `partly`.** `CONTROLS` is now a clean single layout including `SLIDE`, `KICK`, `DROP`, and consistent `SHOOT` naming (`f001671`), but the `[A] 1/2` preset toggle still looks like a page counter and silently rebinds controls when pressed (`f001701`, `f001752`).
9. **Cryptic floating popups (`NEW JUGGLE`, `BODY`, `SNUFFER'S CAP`) and hidden `START` weapon compare — `still there` (for `BODY`/callouts; didn't reach floor weapons or `SNUFFER'S CAP`).** `NEW JUGGLE` triggered legitimately on flying enemies rather than a crystal (`f002237`), but unexplained `BODY` (`f000672`, `f004763`), `WARM`, and `LIT` popups still appear with no explanation in the menus. I did not reach `SNUFFER'S CAP` or dropped floor weapons.
10. **Text clipped flush to screen edges / wall borders, plus 1 HP flame shown during death — `fixed`.** Title (`f000180`), Weapons (`f001107`), Controls (`f001671`), Death (`f006320`), and Room 2 (`f000825`) all have clean margins inside borders, and the death animation (`f006233`–`f006278`) no longer shows a floating 1-HP flame.

