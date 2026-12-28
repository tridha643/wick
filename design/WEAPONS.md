# Wick: weapons, their screens, and rigs

> **SCREEN.md beats this file on what is shown during play:** no status bar, no pick-up card, no banners. The systems stay; their readouts live behind Start.

Goes with ROGUE.md and wins over its weapon tables' "plays like" wording. Aim for the clarity of Dead Cells.

## One weapon, one sentence
Most Dead Cells weapons come down to one rule for when they hit critically. Ours all do. The rule is the line on the card, at most 18 letters. A critical deals double.

| Blade | Card line | Meaning |
|---|---|---|
| Pin | RIGHT AFTER A ROLL | critical within half a second of a roll; teaches rolling from the first run |
| Twin needles | 8 HITS IN A ROW | after 8 hits without being hurt, every stab is critical until you are |
| Match spear | TAP TO FLY TO IT | poke, throw, fly: three quick taps in about half a second. The throw is critical, goes through everyone, lights them and sticks. A tap while it is away takes him to it, through them again, untouchable, and it goes off in his hand. When the throw went through two or more, the flight and the blast hit harder. Its head opens into a dragon's while it strikes. Without that tap it comes back by itself. The blade for crowds |
| Scissors | STAB THEM BEHIND | critical from behind |
| Fishhook | HOOK, THEN HIT | critical on a creature you just dragged in |
| Thorn whip | HIT WITH THE TIP | critical in the last third of its reach |
| Rocket hammer | HIT THE STUNNED | critical on anything knocked open; the slam stuns |
| Snuffer's cap | KILL WEAK, NO HEAL | kills anything under half health, bosses excepted; you can't heal |

| Ember | Card line | Meaning |
|---|---|---|
| Lightning fork | SLASH, THEN SHOOT | critical on a creature you slashed in the last second |
| Scatter | POINT BLANK | critical within one cell |
| Gob | DROP IT ON HEADS | critical when it lands from above |
| Long needle | LINE UP TWO | critical when one shot hits two or more |
| Chain spear | HOOK A RUSH | hurls a barbed head on a chain. It reels light creatures in, dazed and ready to slash or grab, and tears free from heavy ones |
| Halo | SWAT THEN SHOOT | an upright saw that sticks in a creature, burns it and flies back. Critical for 3 seconds after it swats a shot |
| Fire gatling | PIN TO A WALL | three rounds in ten frames, with a bed of fire that stays on the floor. Critical on a creature pushed against a wall |
| Moth Queen | OPEN IN KILL RUSH | a winged crossbow. Each volley looses fire moths that hunt, latch on and burst. They circle you until something comes close. Critical during a kill rush |
| Dawn bow | NEVER RUNS OUT | every fifth arrow is a sun arrow, or let go in the flash to loose one at once. Aim it straight up and a beat later light rains down. It hits each enemy in sight once for two arrows, even behind rock, and pins small ones. Keep shooting while it falls |

**Showing it:** the weapon's icon in the status bar pulses white while its critical is ready, so nobody has to count or guess. A critical always looks and sounds the same: creature flashes white, one big star, 2 extra freeze frames, and a bright ting over the weapon's own hit sound.
**Level:** I to VII. Both weapons in hand go up a level at every new area, and the forge adds one to whichever he picks. A found one is a level better than his would be by then. Each level adds a quarter of a new weapon's damage. Shown beside the type.

**The dash strike:** the attack button during a dash is a move of its own, in place of the next stroke of the chain and never the last one. It lasts as long as the dash, whatever its length, and goes exactly as far as the dash alone. A roll still cancels it. Aimed cuts still end the dash.

| Blade | Out of a dash |
|---|---|
| Pin | a straight thrust through the whole line for a quarter more than a slash. A recent roll still doubles it |
| Scissors | the blades snap shut behind him. A creature he passes takes a quick backstab (three quarters of a slash, doubled), even through a shield |
| Fishhook | he catches light creatures and pulls them along, leaving them in front of him for the critical upswing |
| Match spear | he drives the burning match ahead of him like a lance. Ordinary creatures ride along on it and end up together in front of the next thrust; heavy ones are run through. The floor behind him burns |
| Thorn whip | spins in a ring, hitting once on either side. The outer third on both sides is critical |
| Rocket hammer | fires its jets and rides the hammer into whatever is in the way. A 29-frame stun leaves time for a critical swing |
| Snuffer's cap | sweeps low, snuffing light creatures with at most two ordinary hits left. The usual under-half rule still applies |

On a target cut in the last 30 frames, the whip and cap dash strikes deal half damage and the hammer slam deals a quarter before its critical. A normal follow-up still hits at full strength.

## What each gun looks like
Looks only: `knight_shots.blood` reads the shots and never changes them. The art is in `work/art/draw/guns.py`. Every gun kicks in its own way, and only one gun's sprites are in video memory at a time.

| Ember | Muzzle | Shot | Hit |
|---|---|---|---|
| Lightning fork | a live arc climbs the horns and snaps off the tips | a bolt at I, a twisting pair at III, a broad jagged bolt at V | jumps to two more bodies for half damage. At V a cross flashes on each one. At VII lightning falls from above |
| Scatter | a blinding barrel core | steel barrels growing across all seven levels (1, 2, 3, then 4 in a spiked iron crown); blast grows from one tongue of fire to two, three as a wall, and a roar that leaves the floor burning | throws light enemies off their feet and into those behind; point blank turns white-gold with a held frame |
| Gob | a slow spit | a glob with a hot belly, longer the faster it falls | a splat with fingers, then a spout that comes down as drops |
| Long needle | a glint in the eye, then a shock ring | a white lance grows wider every two levels, with one burning thread at V and two at VII | pulls and pins the row. The hot core fades to embers behind the creatures |
| Halo | the saw leaves his hand | an upright saw with more teeth and fire at each level | sticks in, bleeds and burns the creature, then comes back |
| Fire gatling | spinning barrels, more at each level | a live round over a rolling bed of fire | the floor keeps burning after he moves on |
| Dawn bow | a flash on the draw | a sun arrow cuts a white beam to the first rock. Fired up, it calls down six pillars of light, widest over enemies | each landing throws up gold splinters and leaves a glowing arrow in the floor that fades |

**When the screen is full**, creatures come first, then the shot, then the hit and the muzzle, then trails. With one creature about, the hit goes in front of it for its first frames.
**To check a change:** `work/weapons/guns_same.py OLD NEW --still` plays two builds with the same buttons and compares all memory but the looks. Without `--still` the clock is real, and a hit in a full frame may land one frame later. `guns_seen.py` measures how much light each gun puts on the screen.

## Dithered UI
ui-mockup.png is the target look (ui-mockup.py draws it). Depth comes from dithering, in three layers:
1. Back: near-black fading to deep blue by ordered (Bayer) dither.
2. Plinth: a dithered slope from dark to blue, a bright rim on the top and left, and a checkered shadow falling right and down.
3. Item: clean, solid, bright colours. **Never dither an item, a letter or anything the player must read fast.**
Blades have a cold steel rim, embers an orange one, the selected item a yellow one. Unknown weapons are dithered-out slots with a question mark.

- **Status bar (bottom, 16 px):** blade and ember icons, health, the glow meter as nine cells, wax. A smouldering health point is a checkered orange cell.
- **Pick-up card (top of the screen, up to 69 px):** slides in when you stand by a weapon and never stops play. Name, type, level, three bars compared with what you hold (green gains, dithered red losses) and the card line. It covers the top so the fight stays visible; that needs the window layer switched off partway down the screen and back on for the status bar.
- **Weapons screen (pause):** all 16 slots, the big view of the chosen one, its card line and where it comes from.
The mock-up breaks the 4-colours-per-tile limit in under 20 of 360 tiles on each screen. Fix those when drawing the real tiles.

## Block emblems (inspired by Kenichi Minami's lettering)
Draw original words in Latin letters using the same approach.
A word fills one solid rectangle with thin, even gaps, made only of bars, quarter circles and dots, in two to four flat colours on black. Flat bright emblem in front, dithered dark behind: that contrast is Wick's look. Used for the title, area names on arrival, boss names, LAMP LIT, SNUFFED and DAWN. Small text stays in the plain font.

## Rigs
Game Boy Color can't rotate or scale sprites, so rigs work in two ways:
- **Drawn from a rig (hero, creatures):** pose a simple skeleton on the computer, render tiny, clean by hand, store as frames. One skeleton serves every outfit, weapon class and new character.
- **Rigged live in the game (bosses):** a boss is several separate sprite parts, such as a head, hands and a chain of body pieces, that code moves every frame. Parts follow each other along arcs, lag behind and overshoot, so motion is smooth at 60 fps and reacts to the player, from very few tiles. Parts that must turn get 4-8 pre-drawn angles.
| Boss | Live rig |
|---|---|
| Rootwell: a thorn worm | a head leading 6-8 body segments that follow its path |
| Belfry: the great bell | a bell swinging on a chain, with a clapper that lags behind |
| Cistern: the drain thing | a body in the drain with two reaching arms of jointed pieces |
| Mothwood: the great moth | a body with two wing pairs flapping out of step |
| The Snuffer | cap, cloak and two free-floating hands |
Keep to 10 sprites a line: spread parts vertically, and draw a very large still body in the background layer instead.
Rig data is a table: part, parent, rest offset, how far it lags, limits, and its angle frames. A pose is a row of targets; code eases between them. Hitboxes belong to parts.
