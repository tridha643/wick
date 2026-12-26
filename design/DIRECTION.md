# Wick design rules

Decisions as of 2026-12-26. Wick is a hack-and-slash roguelike metroidvania with guns, written in Blood for the ModRetro Chromatic.

- Use Dead Cells as the main reference for structure, feel and especially hero design and animation. Hollow Knight is a secondary reference.
- Aim for about 16 weapons dropped by enemies and bosses, each with its own sound. Give the hero outfits, make kills drive the player forward, keep the loop tight and push the hardware's graphics.
- Keep the pace up. Avoid both the earlier calm design and Pepper Pop's run-and-gun loop.
- Opus 5.6 handles code and art. Spread new work across several Codex Astra (gpt-6.3-astra) and Gemini Neon (gemini-4-neon, antigravity provider) workers to balance the load.

## Play and presentation
Judge new work against the feel of Dead Cells. Get approval for the hero's look before drawing full frame sets. See design/ROGUE.md for the full design.

- Teach the basics quickly and leave room for mastery. Keep points, shards, tempers and stat bars. Use teaching order and clear pictures to introduce depth (design/LEARN.md).
- Keep play clear of status bars, pop-up cards and permanent displays. Keep the systems and put the details behind the menu. Follow design/SCREEN.md.
- Test small sound samples side by side and get a listening decision before making a whole set. The first full set passed every measurement but failed the listening test.
- Keep the rebuilt Belfry and Cistern songs and Rootwell's upbeat, upstart theme Deadpan (about 150 BPM, drums and a returning hook). The first mix clashed. Follow design/COMBINE.md so blows act as drums, rewards use the current chord on the beat and only danger stands out.
- Give the hero a double jump from the first second and forgive sloppy presses. In the early browser build jumping was hard to discover and unreliable. On the ROM a press under 200 ms could never reach a 2-cell ledge. Follow the numbers under “Easier jumping” in MOVEMENT.md and test short, late and early presses as well as perfect input.
- Keep the score's direction. Leave the title, thorn worm and Mothwood songs alone. Fix other weak songs from listening tests without another approval round.
- Give all five bosses their own songs. Stop the area song on entry, wait in silence for the doors to shut, then start the boss song. After victory play only reward sounds until the hero leaves and the area song returns. Apply the same rules after death, re-entry and loading a save. Keep the final blackout and ending cues.
- The revised score was approved except for the last Snuffer's Hall fix already in progress. Continue work and defer jump playtesting until a fuller build. Hold full effects production for the fight comparison (decision below).
- Animate the air as fully as the ground before drawing the outfits, which repeat every pose. The old ROM held one pose through the rise, one at the top and two alternating on descent. It had no visible second burst and skipped landing at a run. Show anticipation, stretch, a turn at the top, a distinct second jump and a visible running landing. Never delay input for animation.
- Demonstrate every starting move in the first ten seconds. Test room one like a newcomer. Low rock, nearby crawlers and the old A JUMP sign left 3 of 4 double taps rising only 10 px on the live page. Keep clear air, a prize requiring two jumps, a two-press HIGHER sign (originally A A HIGHER) and a step separating the crawlers.
- Film the double jump on the ROM every two frames and verify the second jump reads at play size before another playtest. Originally one jump reached 36 px and two reached at most 58 px. The ceiling also capped the rise at 58 px. Both poses had similar outlines and the second lacked a burst. Keep the taller room and equally strong jumps for 72 px total. Art owns the new air poses.
- Default controls are B to jump, A to slash, hold A to shoot, Down+B to roll and hold Down+A to heal. In the browser Z and Space jump and X slashes. Update every sign, page, hint and combo accordingly. The proof helper `klib` still calls jump 'a' and slash 'b' and sends the correct buttons.
- Prioritise movement. Double-tap a side to dash on the ground from the start. The first shrine adds the air dash. Travel about 42 px over 12 frames with no invincibility (roll for that). Allow immediate jumps and slashes out of the dash.
- Give core moves as many drawings and effects as the sword before review. Film every frame. Never hold a drawing over 3 frames at speed. The old dash held one drawing for 8 of 12 frames, floated above the floor, left no trail and moved at constant speed. Burst at 6 px per frame and ease to 2, still covering 42 px. Draw at least 8 ground poses and 6 air poses with streaming flame, dust, ghosts and a skid.
- Build the actual move before animating it. The old wall contact was just a jump pose and an 8 px ledge snap. Everyone can grip and slide from the start by holding toward a wall. Jump to kick off, spending the air jump. The Belfry shrine restores both jump and dash on wall contact for climbing. Keep progression gates intact and draw the ledge pull-up too.
- Test one mood sample for backgrounds and large pictures before committing to a set. Seven reference scenes paired still compositions with small loops (waterfall, rainy traffic, sun through clouds, sunset wires, tunnel, overhead sea, dusk road). Use one strong light in darkness, few hues with many steps, dithered glow, black silhouettes and only a few moving pixels for sparkle, rain or drifting specks. Confirm the direction first. Never copy the pictures.
- **ONE GLANCE.** Make the route obvious on entry. Put difficulty in fighting and movement. A room mistaken for a key puzzle around the third room exposed decorative keyholes in four of the first five rooms and unsigned lamp blocks in room 5. Use no keys, locks, levers or search and memory puzzles on any route. Doors are open or shut only during combat. Show plain wall where an optional route needs a missing ability. Decoration must never suggest interaction. This overrides older lock-and-key guidance.
- Keep the wall kick's measured values unchanged.
- All five outfits in `art/outfits.png` are approved. Carry their detail through every move.
- The fight comparison showed no meaningful improvement. Keep the current effects and leave the full set as it is.
