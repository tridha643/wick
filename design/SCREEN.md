# Wick: only the game on screen

Leave the playfield clear. Keep the bar and card behind the menu button.

**This file beats every other one on what is shown during play.** No system is cut: points, chain, flares, combos, tempers and oils all still work. They're felt and heard in play, and read behind Start.

## The rule
1. **No status bar.** The world fills all 160x144.
2. **In a quiet moment there's nothing on screen but the world.** Anything else appears because something just changed, sits next to where it happened, and is gone within a second. A shrine name gets half a second more to carry through the door.
3. **One small pop at a time.** A newer or bigger one replaces it. Every ping still sounds.
4. **Nothing opens by itself.** Full screens come only from Start, or from pressing Up at a stall, forge or table. The title, death and ending are the only others.

## Where each thing went
| Was in the bar or card | In play | Behind Start |
|---|---|---|
| Health | **The hero's own flame: tall, half, a small guttering one at 1 health.** When hurt or healed, a row of tiny flames shows over his head for 60 frames | exact count |
| Glow (shots) | Shooting on empty gives a puff of smoke, a dry click and `NO GLOW`. In the Broken Hall, `SLASH!` sits just below it. His flame glints once when glow fills | exact count |
| Wax | drops fly into him with a ting. One +N over his head once they stop coming | total |
| Points | one +N at the kill. A pile-up merges into one number | total |
| Chain | part of the kill's pop: from x2, `x3` shows beside the +N. No lasting digit, no fuse line. Broken chain: the falling pair of notes, and the digit cracks only from x4 up | best chain |
| Style words (LIT, WICKED...) | once each time the chain reaches it, small, over his head. | |
| Combo names | **the first time ever**: name and NEW over his head for 60 frames. After that a brighter ping and a bigger +N, no name. Signatures get their hit effect, not a banner | the combo book |
| Shrine gifts | `AIR DASH`, `WALL CLING`, `WINGS` or `FLARE` over his head for up to 90 frames of play. The name follows him through a door | |
| Room grade | its coins shower out and the word shows once. No band | |
| Flare running | the colour of his flame. It blinks for the last 2 seconds | name and time |
| Weapon icons | the weapon is in his hand | both, big |
| Critical ready | the blade in his hand flashes white | the rule line |
| Pick-up card | the weapon lies on its spot with its **name** over it and one mark: up arrow better, down arrow worse, NEW never held. Up takes it, and the old one drops | press Start beside it: the card, comparing the two |
| Boss's name | none | |
| Boss's health | **one thin line, 3 pixels, along the very top edge**, only in the boss's room, with small ticks at its changes of phase | |

At one health the edges of his light also shrink, and the heartbeat sounds, so danger is never a surprise.

## Start
One press answers everything: the first page is the map with one strip under it (health, glow, wax, points, chain, the two weapons, flare). The old bar art lives there, and on the shop, forge and cabinet pages. Left and right go to weapons, oils, combos, controls. Start or B closes at once.

## For the builders
- **View is 144 lines, not 128.** The window stays off in play except for the boss line, which switches the window off again after line 3.
- Rooms 8 cells tall are only 128 lines. Draw one more row of the room's own ground under them (outside the grid, never reachable). No room's grid changes, so the room proofs stand.
- The camera clamps to the taller view. Creatures wake and sprites clip against 144.
- Pops are the first sprites dropped when a line is full. The row of tiny flames packs two to a sprite and never sits on the hero's own lines.
- Any full page puts the area's tiles and palettes back when it closes.

## Proofs to add
- With no input and nobody near for 90 frames, no sprite is on screen except the hero and things in the room, and the window is off.
- Hurt, heal, kill, pick up wax, land a combo: each pop is gone within 60 frames, and never two at once.
- At every health value the flame has the right size.
- No page opens without a press.

## Alignment, on every page

- One frame: columns 1 to 18, nothing below row 16. Only the title, full-width pictures and the side arrows go outside.
- Lists: labels on the left edge, values on the right edge. Labels dim, values bright.
- What is centred is centred to the pixel, with even gaps. Prices sit under the middle of their item.
- `work/pages/pages.py` proves it from the ROM.
