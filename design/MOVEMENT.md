# Wick: movement numbers

Current as of the build in the project. "Measured" means read off the running ROM with PyBoy (m1.py, gap.py). The rest are the constants in knight.blood.
Speeds and gravity are in 1/16 pixel a frame. A cell is 16x16. The screen is 160x128 of world.

## Body
- Standing box: 10 wide, 22 tall. Left edge is px+3, feet are on the bottom of the cell at (px, py), head is py-6.
- Rolling: 10 wide, 14 tall as drawn. Walls are whole cells, so it takes any gap one cell high. Only the roll does. It keeps rolling until there's room to stand.
- The feet hold on while px+4 or px+11 is over ground, so 2 px of each side may hang over an edge.
- Every passage that isn't roll-only is at least 2 cells high.

## Run
- Starts at 8, gains 3 a frame, tops out at 21 (1.31 px a frame; measured 63 px in 48 frames). Brakes 9 a frame.
- Kill rush: tops out at 25 for 45 frames (measured 75 px in 48 frames).

## Jump
- Take-off -61 (0xC3). Gravity 3 a frame while the button is held or after a pogo, 5 once it's let go. Fall cap 40.
- Coyote 8 frames, jump buffer 8 frames. A press the game sees up to 7 frames after leaving the edge is still a whole jump; later it's the one in the air.
- In the air: one more jump at -50, two with bit 4. Landing, a pogo or a clash gives all of them back.
- Falling with floor at most 8 px below, A waits for the landing. Down and A there rolls on landing.
- Ledge lift: feet up to 8 px below the top.

Measured with `work/engine/tools/ledge.py`. Air frames and distance read about 1 higher than the older table did for the same jump.

| Held (frames) | Height px | Air frames | Distance px | Distance in a kill rush | With a second press at the top, held: height | Air frames | Distance | In a rush |
|---|---|---|---|---|---|---|---|---|
| 1 | 22 | 27 | 37 | 44 | 45 | 55 | 74 | 88 |
| 2 | 24 | 29 | 39 | 47 | 48 | 56 | 75 | 89 |
| 4 | 26 | 30 | 41 | 49 | 49 | 58 | 78 | 92 |
| 6 | 29 | 33 | 45 | 53 | 53 | 60 | 80 | 96 |
| 8 | 31 | 34 | 46 | 55 | 55 | 62 | 83 | 99 |
| 12 | 34 | 37 | 50 | 60 | 58 | 64 | 85 | 102 |
| full | 36 | 41 | 55 | 66 | 59 | 69 | 92 | 110 |

- **Climb, whole jumps against a wall:** 2 cells with one jump, 4 with two, 5 with bit 4. Never one more than that.
- **Gap, level, one jump:** 3 cells always. 4 from the edge or the coyote frames, or any time in a kill rush. 5 only in a rush from the last coyote frames.
- **Gap, level, two jumps:** 6 cells always. 7 in a rush, or from the last coyote frames. 8 only in a rush, from the edge or later. 9 never.
- Design rule: up to 2 cells up or 3 across is a plain jump. Up to 4 up or 6 across takes the second jump. 5 up needs bit 4, a pogo or a wall.

## Reach, from the middle of the feet
- Pin: first two slashes 29 px ahead and 28 px up, third 37 px ahead and 36 px up. Up slash: 52 px up. Down slash: 13 px below.
- Shots leave the barrel 17 px above the floor and hit from 20 px up down to 6 px.

## Pogo
- Down slash in the air. Take-off -50 (0xCE), gravity 3 whatever is held. Measured rise 23-24 px.
- Works off creatures, spikes and lanterns; not off hot wax. Gives back the dash and every jump in the air.

## Roll
- Ground only. 24 frames, measured 58 px (3 px a frame for 11, then 2). 22 frames' rest, cleared by a kill or a clash.
- Leaving the ground ends it at run speed, so it adds nothing to a jump. In a gap too low to stand in, it keeps rolling, and turns round at a dead end.
- Smashes breakable cells. Spikes and hot wax still hurt.

## Air dash (off in the slice, bit 1 of `abilities`)
- 12 frames at 3 or 4 px a frame, level. Once per airtime.

## Easier jumping (decided 2026-12-26, replaces older numbers and words everywhere)
- **Double jump from the start.** One more jump in the air at -50, always, with no ability bit. Any A press in the air does it, Down held or not, unless it's a dash.
- **Bit 4, the Cistern's gift, is now a second flap:** two jumps in the air instead of one. Name, art, sound and shrine stay. Whatever gave the wings back gives back all of them.
- **Letting go cuts less:** gravity 5 instead of 7 after release. Take-off stays -61 and gravity 3 while held, so a full jump is still 36 px.
- **Ledge lift:** in the air, pushing towards a wall with the feet at most 8 px below its top (6 missed the goal below by one frame at 24 px) and room to stand there, he's set on top. Rising or falling. Not onto spikes, hot wax or a one-way ledge's side, and not while rolling, dashing or staggered.
- **Coyote 8 frames, jump buffer 8 frames.**
- **A press just before landing isn't wasted:** falling with floor at most 8 px below the feet, A waits for the landing and gives a full jump, not the air jump.
- Goal, measured on the ROM: a 100 ms press gets onto a 2-cell ledge from every distance from 0 to 24 px.

## Other things that move the hero
- Side slash steps in up to 4 px toward a creature just out of reach, never off a ledge.
- A slash that lands in the air while falling holds the hero up for 6 frames. Ignore it for reachability.
- Hurt: pushed 16 px, hop -28.
