# Wick: the feel of a hit, a kill and a point

> **SCREEN.md beats this file on what is shown during play:** no status bar, no pick-up card, no banners. The systems stay; their readouts live behind Start.

Synchronise enemy reactions, points and sound precisely. This file wins on feedback timing. 60 frames a second. Starting points, but each one is measured in proofs.py, not judged by eye.

## Three laws
1. **Same frame.** Picture, sound, freeze and number for one event start on the same frame. Never one frame apart.
2. **Every press answers within 2 frames**, and a slash can hurt by frame 3 (heavy weapons by 8, with their wind-up shown).
3. **Louder means better.** Small hit, critical, kill, chain kill, finisher, last kill of a room: six clear steps in freeze, burst size and sound. Nothing small may look or sound like something big.

## The ladder
| Event | Freeze | Seen | Heard |
|---|---|---|---|
| Hit | 2 | white flash 2 frames, spark, knock-back | the weapon's own hit |
| Critical | 4 | big star, flash 4 | hit plus the bright ting |
| Kill | 4 | body flies, burst, wax sprays, number pops | the weapon's kill, one note up per chain step |
| Tough kill | 7 | bigger burst, 2 px shake for 8 frames, weapon drops | low thump under the kill |
| Finisher | 9 | close blast, flash, 3 px shake | slash and shot together |
| Last kill of a room or wave | 10, then 20 frames at half speed | doors open, all wax flies in | a short rising phrase that ends on the song's home note |
Freeze stops the hero and the thing hit. Sound, sparks and numbers keep running. Several kills on one frame share the longest freeze; they never add up. Twin needles freeze 1 frame on a stab that kills nobody, at most once in 8 frames, or a crowd would stutter. The end of their string and every kill keep the table's freeze. A thrown body adds none where it lands. Buttons pressed during a freeze are kept, each with the direction held at that moment: a roll tapped in a freeze is a roll. A slash pressed a little early waits for its turn: 8 frames with the Pin, 10 with the hammer, 6 with the rest.

## Points
- Weak 10, tough 50, boss 1,000, smoke 100. Multiplied by the chain.
- **Chain:** x1 to x9, up one step every 2 kills. Holds 2 seconds after a kill, and a hit on anything keeps it for at least half a second more. Shown as a big digit beside the wax count with a bar that burns down. Being hurt ends it.
- **Style doubles that kill, and says which in one tiny word:** FLUNG (killed by a thrown body), CLASH (finisher), BELL, WALL (into a hazard or wall), BACK (own shot sent back). One word on screen at most.
- **The number** pops at the body, rises 12 px in 24 frames, and is gone by 30. Two sprites wide at most. New ones replace the oldest; three at once at most. They are the first thing dropped when a line has too many sprites.
- **Points are worth something:** a rest room turns every 100 points of that area into 1 wax, counted up fast with a rising tick. The run's total goes on the candle's shelf, with the best one marked.

## Wax
- Sprays out in 2-4 drops, falls for 14 frames, then flies to the hero from anywhere in the room, faster and faster. All of it is in hand within 50 frames of the kill. Nobody ever walks back for wax.
- Each drop collected ticks one note higher in the song's scale, up to 8 steps, and starts over after 40 frames without one. The counter bumps 1 px on each.
- Glow fills the meter with its own soft tick; full glow gives one shine and one sound, once.

## Creatures
- **Readable at a glance:** one shape, one trick, one answer. Wind-up is a new outline plus its own warning sound plus the DANGER colour, all on the same frame.
- **Quick to meet:** the first creature in a fight room can be hit within 3 seconds of coming in. They notice within 20 frames of seeing you, with a hop or a jolt.
- **They come to you.** No creature runs off screen or waits out of reach. After 90 quiet frames, the nearest one on screen can take its turn even while resting. This applies to the last one too. None of them shoots from off screen: a shot nobody could see coming is left out.
- **They take turns:** two attackers at most in any half second, and never from both sides on the same frame.
- **They react to everything:** each hit staggers a weak one for 14 frames and moves it. No dead hits. A tough one shows a flash and a small slide, and every fourth hit staggers it.
- **Worth a combo:** with the local Pin on Normal, ordinary creatures take 4 slashes in Rootwell and 4–6 beyond it. Tough creatures take 11–14, the Belfry needle fly 11 and your smoke 5–9. Count full strings without criticals or finishers. A kill gives 45 frames of rush, 90 with the oil.
- **Kills lead forward:** bodies fly toward the next creature within 30 degrees of the way you hit, if there is one.
- **Hits are fair:** the hero's hurt box is 2 px smaller than he looks on each side; his weapon's box is 2 px bigger than its arc.

## Sound rules
- A fight should sound like a drum part over the song. Kill notes and wax ticks take their pitches from the current song's key, so they never clash with it.
- One swing plays one hit sound however many it hits, a little fuller for two or more.
- Repeated hits vary pitch slightly, in 3 versions, never the same twice in a row.
- Order when channels run out: hurt and death, warnings, finisher, kill, critical, hit, wax, swing, steps.
- Silence is a tool: the last kill's freeze cuts everything for 4 frames before its phrase.

## Measured, not felt
proofs.py records, for each event: press to picture, press to hurt box, hit to flash, hit to sound, freeze length, kill to last wax, and creature warning to hurt box. A table of these prints on every run and fails if a number leaves its limit.

**The view** shows more of where he's going: 16 px ahead of the middle once he has run that way for 20 frames, a pixel a frame. Fights, taps and shakes never move it by themselves.

## Effects: how big moments look
Effects reference: https://github.com/seraseraqqq/vfxsmith-skill (MIT; its demo is a Dead Cells style finisher). We borrow the craft and draw our own within Game Boy limits.
1. **Five beats, always in this order:** coil (hero gathers, 4-8 frames), strike (longest reach on its first frame), hold (the freeze, target solid white), break (sparks and smoke leave along the direction of the hit), settle (hero in a finished pose, blade down).
2. **Nothing fades by dithering.** Things end the way they would: a slash's tail catches up with its head and thins to nothing; a ring breaks into arcs that shrink; fire cools from white to yellow to red to dark; smoke rises in fewer, smaller puffs. Dithering is for menus and light on walls only.
3. **The trail is where the blade went.** Each frame's arc starts at the blade tip of the frame before, using the hero's anchor points, so it never looks pasted on.
4. **One white-hot edge.** The leading edge is white, the body yellow or orange, the tail burnt orange (never red: red means it hurts). The brightest pixel on screen is always the point of contact.
5. **After-images:** a dash, a roll out of a kill and a finisher leave one or two ghosts of the hero in one flat dark colour, shown on alternate frames so they cost no more sprites a line.
6. **Let the floor do the work.** Cracks, scorch marks, a flat shock ring on the ground and settled dust are background tiles, which cost no sprites. They appear on the hit, cool, and are gone in a second.
7. **Parts, not one-offs:** arc, contact star, ring, spark, ember, smoke puff, crack, ghost. Every big moment is these eight at different sizes, so the whole game shares one hand.

**The finisher** is the showpiece (a slash on anything knocked open): coil 5 frames; the hero crosses *through* the target in one step, leaving a long thin arc and a ghost; hold 9 with the target white; then the close shot over his shoulder without looking; the body bursts, the floor cracks; he settles with the blade low and fixes his cuff if nothing else is near. Never longer than 40 frames, and any button after the hold cancels the rest.
Each boss's last blow uses the same five beats, slower and larger.

## Plus and minus
**Do something good: a +number and a bright ping. Do something bad: a -number and a low buzz.** Always, everywhere, on the same frame, so a player learns the game by ear and eye without reading.

| Pop | When | Look | Sound |
|---|---|---|---|
| **+10**, +50... | a kill: its points, already multiplied | orange, jumps up from the body, bounces once, rises 12 px | ping, one note higher per chain step |
| **+1** and a coin of wax | each drop reaching the hero | small, orange, at the wax count, which bumps | coin ting, rising while they keep coming |
| **+1** and a flame | full glow, or a health point won back or healed | white, above the hero | soft double ping |
| **x2, x3 ... x9** | the chain steps up | big digit, stamps in at twice its size for 3 frames | two-note rise |
| **FLUNG, CLASH, BELL, WALL, BACK** | style kill | the word, then the doubled number | the ping plus a sparkle |
| **-1** and a flame | the hero is hurt | **red, drops down** from him and falls away | low buzz under the hurt sound |
| **chain breaks** | hurt, or too slow | the digit cracks in two and falls | short falling pair |
| **-25** | wax spent | a small pouch drops from the count and lands with a bounce, coins spilling towards the seller; the count runs down | **a bag of coins handed over**: a loose jingle, a rattle as it lands, one last coin settling. Longer for bigger prices. Pleased, never a buzz |
| **shut** | can't afford, no glow, locked | the thing shakes 2 px sideways | dull double knock, no number |

Rules:
- Up, orange, high note: good. Down, red, low note: bad. Never mix them.
- **The first ping is instant**, on the killing frame. The wax pings follow as it flies in, so one kill sounds like *ping, ting-ting-ting*.
- Bigger reward, brighter and longer ring: weak kill, tough kill, flare, weapon, boss. A boss pays out in a shower of about 2 seconds.
- Pings keep to the song's key and never cover an attack warning. In a big pile-up, pops merge into one bigger number instead of stacking.
- Numbers are two or three digits at most in a fight, drawn as sprites with a dark outline so they read on every background, and they are the first thing dropped when a line is full. The buzz and the ping always play.
