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
- Take-off -61 (0xC3). Gravity 3 a frame while the button is held or after a pogo, 7 once it's let go. Fall cap 40.
- Coyote 6 frames, jump buffer 6 frames.

| Held (frames) | Height px | Air frames | Distance px | Distance in a kill rush |
|---|---|---|---|---|
| 1 | 16 | 20 | 32 | 32 |
| 2 | 18 | 22 | 30 | 36 |
| 4 | 22 | 25 | 34 | 40 |
| 6 | 25 | 26 | 36 | 42 |
| 8 | 28 | 29 | 40 | 47 |
| 12 | 33 | 34 | 46 | 55 |
| full | 36 | 40 | 54 | 64 |

- **Climb: 2 cells.** Never 3.
- **Gap, level:** 3 cells always. 4 cells only from the last coyote frames, or any time in a kill rush. **5 cells never**, tested at 13 take-off points, with and without the rush.
- Design rule: 3 cells is a plain jump, 4 is a skill jump, 5 needs a pogo, dash or wings.

## Reach, from the middle of the feet
- Pin: first two slashes 29 px ahead and 28 px up, third 37 px ahead and 36 px up. Up slash: 52 px up. Down slash: 13 px below.
- Shots leave the barrel 17 px above the floor and hit from 20 px up down to 6 px.

## Pogo
- Down slash in the air. Take-off -50 (0xCE), gravity 3 whatever is held. Measured rise 23-24 px.
- Works off creatures, spikes and lanterns; not off hot wax. Gives back dash and wings.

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
- **Ledge lift:** in the air, pushing towards a wall with the feet at most 6 px below its top and room to stand there, he's set on top. Rising or falling. Not onto spikes, hot wax or a one-way ledge's side, and not while rolling, dashing or staggered.
- **Coyote 8 frames, jump buffer 8 frames.**
- **A press just before landing isn't wasted:** falling with floor at most 8 px below the feet, A waits for the landing and gives a full jump, not the air jump.
- Goal, measured on the ROM: a 100 ms press gets onto a 2-cell ledge from every distance from 0 to 24 px.

## Other things that move the hero
- Side slash steps in up to 4 px toward a creature just out of reach, never off a ledge.
- A slash that lands in the air while falling holds the hero up for 6 frames. Ignore it for reachability.
- Hurt: pushed 16 px, hop -28.
