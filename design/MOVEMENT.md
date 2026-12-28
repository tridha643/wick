# Wick: movement numbers

Measured on the running ROM with PyBoy in `work/weapons/weight.py` and `work/engine/tools/ledge.py`. Speeds and gravity use sixteenths of a pixel per frame. A cell is 16×16 px and the screen is 160×144 px.

## Body
- Standing box: 10 wide, 22 tall. Left edge is px+3, feet are on the bottom of the cell at (px, py), head is py-6.
- Rolling: 10 wide, 14 tall as drawn. Walls are whole cells, so it takes any gap one cell high. Only the roll does. It keeps rolling until there's room to stand.
- The feet hold on while px+4 or px+11 is over ground, so 2 px of each side may hang over an edge.
- Every passage that isn't roll-only is at least 2 cells high.

## Weapon weight and running

Add the blade and gun. The Arms page shows the total class. The comparison card shows the current class on the left and the class after the swap on the right.

| Starting weight | Stays the same | Gains one at each of II, IV and VI |
|---|---|---|
| 0 | Pin, Twin needles, Lightning fork, Moth Queen | |
| 1 | Match spear, Thorn whip, Snuffer's cap, Dawn bow | Scissors, Scatter, Long needle, Halo, Wax fists |
| 2 | Fishhook, Chain spear | Gob, Fire gatling |
| 3 | | Rocket hammer |

Run right from rest for 20 frames, then release or reverse. Count from the frame the game sees the input. The last column is a separate run from rest, holding forward through the first 12 frames of a Pin swing.

| Load | Frames to top | Top speed | Frames to stop | Coast px | Skid on turn px | Ground dash rest frames | Pin travel px |
|---|---:|---:|---:|---:|---:|---:|---:|
| Light (0–2) | 7 | 21 | 3 | 1 | 0 | 16 | 11 |
| Medium (3–4) | 11 | 21 | 6 | 2 | 0 | 20 | 13 |
| Heavy (5+) | 8 | 16 | 8 | 4 | 2 | 26 | 16 |

- A kill rush adds 4 to the cap for 45 frames. In the air all loads use light movement, including on take-off.
- Holding forward on the first live frame of a side swing carries medium up to 4 px and heavy up to 8 px. The last swing adds 2 px more. Skip the extra steps with a target closer than 32 px. Attack timing stays the same.
- A gun weighing at least 3 kicks back 4 px on a level shot from rest, even with a medium load. Fire down while falling to rise 7 px, once per landing. A room still waiting for its required ability blocks the lift.
- The extra steps from a swing, skid, coast or gun recoil stop at edges, spikes, hot wax and water. Walking, rolling and dashing can still take him off the edge.
- A heavy landing after a drop of at least 48 px stuns light creatures within 48 px horizontally and 12 px vertically for 50 frames. Dash into the stars to scoop one up.

## Jump
- Take-off -61 (0xC3). Gravity 3 a frame while the button is held or after a pogo, 5 once it's let go. Fall cap 40.
- Coyote 8 frames, jump buffer 8 frames. A press the game sees up to 7 frames after leaving the edge is still a whole jump; later it's the one in the air.
- In the air: one more jump at -61, two with bit 4. Landing, a pogo or a clash gives all of them back.
- Falling with floor at most 8 px below, B waits for the landing. Down and B there rolls on landing.
- Ledge lift: feet up to 8 px below the top.

All three loads follow the same paths from a full run. Start with the same horizontal fraction of a pixel and include the landing step in distance. A different run-up can change the rounding by 1 px. For two jumps, press again at the start of the fall and hold.

| Held frames | Height px | Air frames | Distance px | In a rush | Double height px | Air frames | Distance px | In a rush |
|---|---|---|---|---|---|---|---|---|
| 1 | 22 | 27 | 36 | 43 | 57 | 63 | 84 | 100 |
| 2 | 24 | 29 | 39 | 46 | 60 | 64 | 85 | 101 |
| 4 | 26 | 30 | 40 | 48 | 61 | 65 | 86 | 103 |
| 6 | 29 | 33 | 44 | 53 | 65 | 68 | 90 | 107 |
| 8 | 31 | 34 | 45 | 54 | 67 | 70 | 93 | 110 |
| 12 | 34 | 37 | 49 | 59 | 70 | 72 | 95 | 114 |
| full | 36 | 41 | 55 | 65 | 71 | 76 | 101 | 120 |

- **Climbing against a wall** takes one jump for 2 cells, two for 4 and three with bit 4 for 7. A six-frame press clears the 2-cell ledge from 0–24 px away in either direction.
- **Level gaps with one jump** reach 3 cells, or 4 from the edge or during a rush. A late press in a rush reaches 5.
- **Level gaps with two jumps** reach 7 cells, or 8 during a rush. A late press in a rush reaches 9. These limits use the press timings in the weight proof.
- For room design stick to 2 cells up or 3 across for a plain jump and 4 up or 6 across for two. A rise of 5 needs bit 4, a pogo or a wall.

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

## Dash
- **Tapped:** the same side twice. 12 frames, 42 px: 6 6 5 4 4 3 3 3 2 2 2 2. Ground rest is 16, 20 or 26 frames by load.
- **Held:** keep the second tap down and it goes on: 6 6 5 4 4 3 3 3, then 4 for 8 frames and 3 for 8. 24 frames, 90 px. Letting go ends it at once. It leaves him at 45/16, which comes down to his run by 3/16 a frame.
- **In the air** (bit 1 of `abilities`) it's always the short one, once until he lands.
- **Leap:** a jump in the dash, or up to 8 frames after it with the side still held. Take-off -52 (0xCC), 60/16 a frame, less 2/16 each frame. 34 air frames, 71 px including the landing step, 26 px high. From the lip it clears 5 cells, or 8 with a late jump in the air. A jump in the air keeps what speed is left.
- **Back the other way** needs no rest. From the first tap back he has turned round and slides on for about 5 px, slowing by 7/16 a frame. The second tap throws him off the other way.
- **Jump, roll and the dash back** cut it on the frame after the press. A dash strike runs with it. A slash up or down still cuts it short and slides on at 45/16.
- **A kill** clears the rest, and gives the one in the air back.
- **A lip:** in the air it goes up over the last 6 px of a step and on. **A corner:** in a leap, while rising and still fast, his head slips past up to 4 px of a block's edge, unless he steers into it.
- **Rooms with something meant for the gift** (`room_gated`, from `knight_pool.asks_for`): until he has it, a leap there spends the jump in the air, and a bounce its speed. Without that it opened eight of them. `tools/reach.c` knows this as `SHORT`.
- **On a full line** six sprites of him go first, then two creatures, then the end of his coat, the other creatures, and last his ghosts and dust. In a dash through six, none is cut for more than 2 frames.
- **For other code:** he's dashing while `dash_time` isn't 0. It never goes up in one dash, and waits at 4 during the long part. `dash_long` is what's left of that part, `dash_dir` the side (0 right), `dash_n` changes once a dash, and `dash_out` stays above 0 for 16 frames after. `cut_dash` is how a blow ends it.
- Proofs: `work/art/jump/proof_dash.py`.

## Catch and throw
- **Stars** mean he can take it. A light creature gets them from any hit after a string's first (40 frames), from the last hit and an up slash (50), and from the first if the next would kill it, which is how it goes with the hook, whip, hammer and cap. Tough ones only from a clash (40). Bosses and the smoke never.
- **Scoop:** dash into the stars, or leap into them out of a dash. Only towards it, and a slash asked for goes first. He moves exactly as if nobody had been there.
- **Carry:** 90 frames at most, then he throws it ahead by himself. He does everything but slash, shoot, roll and heal. The body takes one blow for him, and none in its first 24 frames, or the next in a row would always knock it out of his hands. Close to an open door he throws it. Spikes and hot wax burn it. A bow half drawn comes to rest without a shot, and a sun arrow already loosed burns out as usual. Any gun held down starts again 6 frames after the throw has left him.
- **Throw:** the slash button, 5 frames before it leaves him. To the side it goes 6 px a frame. From frame 4 it sinks 4 a frame until it's just over a floor, so a throw from the air gets down to those on the ground. Up and, in the air, down it goes straight. Down on the ground slams it at his feet, 40 px each way.
- **What it does:** two of the blade's last hits to everybody light in its way, and they burn. It ends at a wall, somebody tough, a boss or the edge of the screen. One freeze and one shake for the whole throw. Any part of a boss takes it once, like a blow of the blade: half through the bell's bronze and the Snuffer's cloak. It dies of it if it hits anybody. Into nothing it loses 12 quarters itself, half as much again as the Pin's plain hit.
- **For other code:** `carry` counts the frames he has held it, `carry_at` is its slot, `throw_time` runs from the press for 18 frames, `hurled` is the slot plus one of the one in the air. Its own state is `HELD` or `HURLED`: leave those alone. `dazed` has a byte for each slot.
- Proofs: `work/art/jump/proof_throw.py`.

## Easier jumping (decided 2026-12-26, replaces older numbers and words everywhere)
- **Double jump from the start.** One more jump in the air at -61, always, with no ability bit. Any B press in the air does it, Down held or not, unless it's a dash.
- **Bit 4, the Cistern's gift, is now a second flap:** two jumps in the air instead of one. Name, art, sound and shrine stay. Whatever gave the wings back gives back all of them.
- **Letting go cuts less:** gravity 5 instead of 7 after release. Take-off stays -61 and gravity 3 while held, so a full jump is still 36 px.
- **Ledge lift:** in the air, pushing towards a wall with the feet at most 8 px below its top (6 missed the goal below by one frame at 24 px) and room to stand there, he's set on top. Rising or falling. Not onto spikes, hot wax or a one-way ledge's side, and not while rolling or staggered. In a dash, at most 6 px.
- **Coyote 8 frames, jump buffer 8 frames.**
- **A press just before landing isn't wasted:** falling with floor at most 8 px below the feet, B waits for the landing and gives a full jump, not the air jump.
- Goal, measured on the ROM: a 100 ms press gets onto a 2-cell ledge from every distance from 0 to 24 px.

## Other things that move the hero
- Side slash steps in up to 4 px toward a creature just out of reach, never off a ledge.
- A slash that lands in the air while falling holds the hero up for 6 frames. Ignore it for reachability.
- Hurt: pushed 16 px, hop -28.
