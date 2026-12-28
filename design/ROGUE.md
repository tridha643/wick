# Wick: roguelike metroidvania, and its weapons

This file wins over PRINCIPLES.md, GAME.md and SPEC.md where they disagree. Numbers are starting points.

**You are a candle from a dead world's last box. Each run you burn down; the next candle is lit from what you left.** Runs are shuffled. What you learn, light and unlock stays.

## Baseline: Dead Cells
Get as close to Dead Cells' loop, combat and animation as this hardware allows. When a rule is unclear, do what Dead Cells does. Our own world, characters, art and names stay. This section wins over the rest of the file.

| Dead Cells does | Wick does |
|---|---|
| Roll: 0.4 s, 0.37 s cooldown, dodges most attacks and shots, passes enemies, fits one-tile gaps, breaks doors, doesn't reset a weapon combo, doesn't save you from floor spikes | **Roll from the first minute.** 24 frames, about 60 px, 22 frames before the next. Can't be hurt except by spikes and hot wax. Goes through creatures and one-cell gaps, smashes breakable walls, keeps your place in the slash chain. Any slash or shot can start straight out of it |
| Recovery: most of a hit can be won back by attacking quickly | A lost health point smoulders for 2 seconds. Land three slashes in that time and it relights |
| Breach: heavy damage interrupts an attack | Any slash interrupts a weak creature. Tough ones need a clash or a finisher |
| Air stall: attacking near an enemy holds you up briefly | An air slash that hits holds you up for 6 frames |
| A fast kill streak gives a speed boost, renewed by kills | The kill rush in "Momentum" |
| Passages between areas: heal, pick one mutation per area (3 at most), spend cells | A rest room after each boss: full health, pick one of three **oils** (3 at most), spend wax on permanent unlocks |
| Doors that open only if you were fast, or killed many without being hit | Two open shelves in each rest room. Beat the area's target time or kill 15 in a row unhurt to earn a weapon or wax. Only earned prizes appear |
| Tougher areas push you to swap weapons | Weapons found in later areas hit harder |

**Roll input:** Down+B on the ground rolls the way you face, or the way you hold. On a one-way ledge, Down+B alone drops through and Down+direction+B rolls. The roll ends at running speed when you leave the ground, so it adds nothing to a jump's reach. Collision box while rolling: 10x14 (same width as standing, so a roll never starts or ends inside a wall); he stays tucked until there is headroom.
**Rootwell's ability is now the air dash** (Down+direction+B in the air), since the roll is there from the start. It has no invincibility.
**Oils, first set:** kill rush lasts twice as long; every fifth kill fills the glow; the first hit in each room costs nothing; finishers heal one; shots pierce once; rolling through a creature hurts it; smouldering lasts twice as long; Greed (`2X WAX, HURT 2X`) doubles wax drops and the damage you take; once per run, survive a killing blow.

Numbers from https://deadcells.wiki.gg/wiki/Mechanics and https://deadcells.wiki.gg/wiki/Mutations. Left out: the parry shield (our clash does that job), the dive attack (our down slash does), skills, curses and stat scrolls.

## Controls
Two buttons, so the slice ships two layouts and the player picks by playing. Start opens pause; Left or Right there switches the layout, and it is saved. Moves are the same in both; only the input decoder changes. This table wins over inputs written elsewhere.

| Move | Layout 1: jump and attack (default) | Layout 2: blade and gun |
|---|---|---|
| Jump, double jump, wings (hold for higher) | B | Up |
| Slash | A | A |
| Shoot | keep holding A | hold B |
| Dash, from the start: on the ground for everyone, in the air with the air dash, once until he lands | tap a side twice | tap a side twice |
| Roll, or air dash in the air | Down+direction+B; Down+B also rolls on solid ground | Down+direction+B; Down+B also rolls on solid ground |
| Drop through a ledge | Down+B | Down+B |
| Slash up / down | Up+A / in the air, Down+A | in the air, Up+A / Down+A |
| Shoot up / down | hold Up+A / in the air, hold Down+A | in the air, Up+B / Down+B |
| Heal (on the ground) | hold Down+A | hold Down+A |
| Take a weapon, rest at a lamp | Up | Select |
| Map | Select | from pause |

**Layout 1 has no wait before the gun.** A slashes on the frame it is pressed. If A is still held as the slash ends, about 12 frames later, the gun fires straight out of it. That is also the Spark's critical: slash, then shoot. While A stays held, shots keep coming with no more slashes.
In Layout 2 a jump needs a fresh press of Up, so holding Up to aim never causes a second jump.

## What is fixed, what is shuffled, what is kept
| Fixed | Shuffled each run | Kept for good |
|---|---|---|
| The five areas, how they join, where abilities, bosses and Great Lamps are | Which handmade rooms you get and in what order, creatures, weapon and wax drops | Abilities, lit Great Lamps, unlocked weapons, health upgrades, banked wax |

- **The rooms are handmade.** The run chooses from 97 rooms. Each is 10–16 cells wide and 8–16 tall.
- **Each area has a fixed route.** Most have a fork with two open ways forward and a reward picture over each one. A quiet lamp room precedes the boss.
- **The shrine has a guardian.** Win the fight and touch the gift on your way out. Side doors appear only when you have the move to use them. Other walls look like rock. A closed door always means a fight.
- **Route.** From the Crossing go to Rootwell, then the Belfry or Cistern, Mothwood and any remaining area before Snuffer's Hall. Defeating each boss lights its Great Lamp and opens that area's shortcut. The Hall appears after all four wins.
- A run is about 15-25 minutes (a target, not measured). The game saves at every doorway, so the handheld can be switched off any time.

## Death
The run ends and the next candle starts in the Crossing. You keep everything in the "kept" column. Wax you were carrying and the weapon you were holding stay with your **smoke**, which waits in the area where you died. Beat it in a later run to take them back. Only the latest smoke exists.
The Crossing keeps a shelf of your burnt candles, each showing how far it got and what beat it.

## Fairness, on a short leash
- Every room is proven crossable from each doorway to each other doorway with the abilities it is tagged as needing. The main route requires only the air dash, and only after Rootwell’s shrine.
- Every area offers at least two weapons. Never the one you are holding.
- No ambush straight after an ambush. Always a quiet room before a boss.
- The run's shuffle comes from a saved seed, so a bug or a great run can be replayed.

## Two weapon slots
**Blade** on tap B, **ember** on hold B. Walk over a dropped weapon, press Up to swap; the old one drops where you stand. Show its name and one plain line. All weapons are rows in a table: damage, timing, reach, shot kind, glow cost, effect. Double every creature's health so weapons can deal 1, 2, 3 or more; the Pin deals 2.
No two weapons may play alike. If a player wouldn't change how they move, cut it.

| Blade | Plays like | From |
|---|---|---|
| Pin | balanced three-slash chain, finisher knocks a group back | start |
| Twin needles | very fast, tiny reach, five stabs for 1 | tough fly |
| Match spear | long poke through a line; the throw sets them alight, and a tap flies him to it | tough charger |
| Scissors | weak from the front, triple from behind | shield bearer |
| Fishhook | drags light creatures to you, stuns heavy ones | tough crawler |
| Thorn whip | long sweeping reach, weak up close | Rootwell boss |
| Wax fists | two quick hooks, then a huge punch whose ring sends a crowd flying | tough hopper, treasure rooms |
| Rocket hammer | slow and huge, driven by its own jets; hitting the ground shakes everything near it | Belfry boss |
| Snuffer's cap | kills any weak creature outright, but you can't heal | the Snuffer |

| Ember | Plays like | From |
|---|---|---|
| Lightning fork | steady bolts that jump between bodies | start |
| Scatter | wide, short blast that shoves | tough acolyte, ringer |
| Gob | lobbed arc that splashes; good over walls | spitter |
| Long needle | slow, one shot pierces everything | treasure rooms |
| Chain spear | hooks a light creature and reels it in, dazed | treasure rooms |
| Halo | a saw that sticks in, burns and comes back; it also swats enemy shots | wisp |
| Fire gatling | a stream of rounds that pushes creatures into hazards and sets the floor alight | Cistern boss |
| Moth Queen | a winged crossbow whose fire moths hunt, latch and burst | Mothwood boss |

Tough creatures always drop their weapon the first time and sometimes after. The first four bosses drop theirs on every victory unless you already hold it. The drop waits in the arena until taken, even after leaving the room or continuing. Each lit Great Lamp also gives the weapon to every future candle in the Crossing, even if you left the drop. The first win gives the Snuffer's cap there too. All five still join the pool. An ambush ends with a choice of one of two.
Feel comes from freeze frames, sparks, sound and one held frame on heavy swings, so every weapon needs its own hit-stop, arc and sound.

## Later, not in the slice
One twist per found weapon, such as "double damage below half health", for more variety from the same 16.

## Momentum: every kill pushes you forward
The feeling to aim for is one calm, unstoppable fighter clearing a room without stopping: blade and gun as one motion.
- **A kill pays at once:** +1 glow on top of the hit, the roll, air dash and wings come back, and you run 20% faster for 45 frames. Another kill restarts the clock. The flame burns taller while it lasts.
- **Slashes step in.** Each side slash moves you up to 4 px toward a creature just out of reach, never off a ledge.
- **Blade and gun cancel into each other.** Any slash can go straight into a shot and any shot into a slash.
- **Finisher:** slashing a creature that was knocked open by a clash kills it in one close-up blast of slash and shot, and gives 3 glow.
- **Bodies fly.** A killed creature is thrown the way you hit it and hurts what it lands on.
- The speed bonus must never carry a plain jump over a 5-cell gap. The reach check covers it.

## The hero
Dead Cells is the benchmark for how the hero looks and moves. A lean fighter about 24 px tall with a melted-candle head and a flame for hair, leaning into everything, with one trailing piece. Collision box starts at 10x22, so every passage is at least 2 cells high. Attacks go pose to pose: few key poses, big silhouette changes, and the arcs carry the motion. Our own character, not a copy of theirs.

## Outfits
Looks only, so nobody has to wear an ugly one to win. An outfit is a table row: name, hero palette, and an optional small sprite worn on the head or neck that follows a per-frame anchor point. Unlock them by feats, change them in the Crossing, and start with six:
| Outfit | Look | Unlock |
|---|---|---|
| Black suit (default, ID 0) | near-black tailored jacket with tails, white shirt V, slim dark tie; the flame is the only warm colour | start |
| Plain wax | cream candle | clear an ambush without being hit |
| Beeswax | honey gold, striped scarf | bank 500 wax |
| Bell ringer | blue, small hood | beat the Belfry boss |
| Moth cloak | plum, ragged collar | beat the Mothwood boss |
| Burnt out | charcoal, red ember cracks, blue flame | reach the Snuffer |
New playable characters come later, with their own body art and starting weapons. Keep hero art, outfit and weapon as three separate tables so that needs no engine change.

## Graphics bar
Build a deep game with the best graphics this hardware can show. Cartridge space is not a limit (up to 4 MB), so never cut frames to save bytes. 60 fps and readable fights still come first. A visual pass, after the slice feels right, should try:
- Two sprites layered on the hero and bosses for 6 colours instead of 3, where the 10-per-line limit allows.
- Palette changes partway down the screen, for light pools, water lines and richer back walls.
- Animated tiles: flames, falling water, swaying chains and webs.
- Light that follows the candle in dark rooms, by changing nearby tiles' palettes.
- Screen shake, a flash on finishers, and slow motion on a boss's last hit.

## Sound
Every weapon has its own swing or shot, hit and kill sound, told apart with eyes closed. Kills in a chain rise in pitch. Effects use channels 1 and 4; music keeps 2 and 3.

## Build order
1. The slice: movement, slash, gun, packed rooms, ambush. Five rooms in a fixed order.
2. Weapon table and pick-ups with five weapons: Pin, Match spear, Twin needles, Spark, Scatter.
3. The run: shuffle, death, smoke, keeping progress. Rootwell only, one boss, dash.
4. If that is fun to replay, the other areas and weapons.

## Where this comes from
- Dead Cells' lead designer: the overall map and the keys to new paths never change; rooms are handmade, each area has a graph, and the algorithm only fills it. Fully handmade was too slow for them, and fully random was "illogical, chaotic". https://www.gamedeveloper.com/design/building-the-level-design-of-a-procedurally-generated-metroidvania-a-hybrid-approach-
- Dead Cells runes: permanent, guarded by an elite or a boss, and each opens new routes. https://deadcells.wiki.gg/wiki/Runes
- Dead Cells keeps randomness "on a short leash" to avoid missing loot and impossible levels. https://80.lv/articles/interview-with-the-developers-of-dead-cells
- Dead Cells weapons: ones that play the same add nothing, so each changes how you fight (read from a saved Game Developer interview).
- Rogue Legacy 2: abilities pass down the generations and open areas; a reviewer's complaint was that past heroes' deeds aren't recorded, hence the candle shelf. https://www.nme.com/reviews/game-reviews/rogue-legacy-2-review-3220102
The rest is our own design judgement.
