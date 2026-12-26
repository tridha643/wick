# Wick: action-metroidvania principles, settled

ROGUE.md is newer and wins over this file. These are decisions. Where this file and GAME.md or SPEC.md disagree, this file wins. Numbers are starting points; tune them on the real ROM.

## Hack and gun (the central mechanic)
You hack and shoot your way through packed rooms. **Slashing loads the gun; the gun and healing spend the same glow.** That one meter is the choice in every fight.
- **B taps: a three-slash chain.** Slash, backslash, then a heavy finisher that knocks a whole group back. The next swing is allowed 12 frames after each of the first two, 20 after the finisher. A swing hits everything in its box. One hit-stop per swing, however many it hits.
- **Hold B: ember gun.** It starts after 12 frames held and fires a shot every 8 frames while held. You can move and jump while firing. It aims forward, or up with Up, or down with Down in the air. Firing down does not slow the fall. A shot does 1 damage; 3 shots cost 1 glow. With no glow it clicks. Shots don't earn glow.
- **Hold Down+B on the ground: heal.** This replaces plain hold B. 3 glow for 1 health, as before.
- **Rooms are full.** Usually 4-8 creatures, most of them dying in 1-2 hits, with one tougher creature that has a clashable attack. At most 6 active at once; the rest arrive as others die.
- **Ambush rooms**, about one in five: the doors shut, 2-3 waves come, then the doors open and wax rains down. Shut doors never hold a lamp or a save.
- **Kill chain:** kills within 2 seconds of each other build a chain, and a longer chain drops more wax. Taking a hit ends it.
- Cleared rooms stay clear until you rest at a lamp or die.
- Quiet rooms still matter. Put one before each boss and around each lamp.

## Combat
1. **The slash is the parry.** A slash in its active frames (1-5) that meets a flagged enemy attack cancels both. The enemy is open for 40 frames, the hero is safe for 12, and the player gains 1 glow. No separate parry button. Flagged attacks show a white glint during the wind-up. (Hollow Knight parries white-traced attacks with the basic nail and gives 0.25 s of safety; Metroid Dread's counter stuns an enemy that is about to strike, without stopping Samus.)
2. **Aggression buys movement.** A pogo, a clash or touching a clingable wall gives back the dash and the wings.
3. **Buffer the decoded move, not the button.** Decode input once, in one place.
4. **Boss openings last about 70 frames:** long enough for one heal (60) or three hits, never both. Every attack has a wind-up the player can read.
5. Left out on purpose: air dash invincibility (the roll has it), stamina, XP, charge attacks, random loot, grapple.

## Moves
| Move | Input | Numbers | Found in |
|---|---|---|---|
| Dash | A while holding Down and Left or Right | 12 frames x 3.5 px = 42 px | area 1 |
| Cling, wall jump | push into a wall, then A | vy -50/16, 2 px/frame away for 8 frames | area 2 |
| Wings | A in the air | vy -50/16 | area 3 |
| Flare | none: it upgrades the gun | shots burn webs, light dark rooms and pass through small creatures | area 4 |
Down+A with no Left or Right drops through a ledge on the ground and is wings in the air. That keeps pogo-then-wings working.

## Abilities, bosses and lamps
- **Each ability sits mid-area.** The rest of the area teaches it, and the boss tests it. Beating the boss opens the way to the Great Lamp. Bosses no longer hand out abilities.
- Small lamps always work, even in an unlit area. Lighting the Great Lamp changes palettes, music, creatures and lamp gates.
- Every ability also helps in a fight, not just at a door.
- Right after an ability, the way back closes behind the player and the nearest open path uses the new move.
- The map marks locks the player has seen.

## Gates
Simulated best case with the SPEC numbers: jump reach 52 px and height 36 px; wings 96 px and 64 px; dash 103 px; dash plus wings 147 px. One cell is 16 px.
| Gate | Build it as | Never |
|---|---|---|
| Dash (or wings) | 5-cell gap over hot wax | a 4-cell gap; it is too close to jumpable |
| Dash and wings | 9-cell gap over hot wax | |
| Wings | 3-cell wall in slick rock | a 4-cell wall; it is borderline |
| Cling | 5-cell wall in plain rock | |
| Flare | web | |
- **Spikes are never a gate.** They can be pogoed, so a player can cross any spike pit. New cell `v`, hot wax: 1 damage, returns you to safe ground, can't be pogoed.
- Keep creatures and lanterns out of reach of a gate, because a pogo off one can skip it.
- Skips that save time are welcome. Skips that strand the player are not; the solver checks this using the ROM's final movement numbers.

## Never stuck
- New cell `o`, hanging lantern: a pogo target and a breadcrumb. Hitting one gives 1 glow while the player has under 3, so the gun can always be loaded to burn a web.
- With smoke out in the world, glow is capped at 6, which still covers a heal and some shots.
- Dying to a boss leaves the smoke outside the boss room's door.

## Length
About 60 rooms is likely nearer 2 hours than 3-4 for a first run (an estimate). Make rooms denser rather than adding more.

Basis: a stopped research pass. The Hollow Knight and Dread facts in Combat 1 were read from a Hollow Knight wiki and Nintendo's Dread report. The rest is design judgement plus the reach simulation.
