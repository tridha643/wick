# Wickfall's new look and sound: rules for everyone working on it

Wickfall is a small Game Boy Color game: a candle in a suit falls down a well and shoots from its boots. **The game must play exactly as before.** You only make pictures or sound. Someone who loves it today must find everything they love.

Read first: `design/DIRECTION.md` (the look and the references: Dead Cells for the hero, Hollow Knight second), `design/FEEL.md` ("Effects: how big moments look"), the "Style rules" in `work/art/HANDOFF.md`. Look at `art/outfits.png`, `art/jump_frames.png`, `art/dash_frames.png` and `work/art/contact.png`: that is the level to reach. The game itself is `wick.blood`.

## Working together
- Work in this same folder. **Only create or change the files your task names.** Don't run git: the owner commits. Don't change `kit.py`: put helpers in your own file.
- Python is `~/.wick-py/bin/python`, scripts live in `work/wickfall/draw/`. Scratch files go in `/tmp/<your part>/`. No absolute home paths in files.
- **No emulators** unless your task says so. No subagents.
- `kit.py` has the picture tools, the rooms, `Frame` (a sprite drawing in layers) and `Screen` (ten sprites a line). `old_well.py` is depth 1 and sets the style. `commons.py` has the sprite palettes.
- Judge everything at **real size and at 4x, on the well walls**, moving as well as still. Look at your own pictures often, be hard on them, redraw what's weak. Save a contact sheet as you go, so others can see it.
- All art and music is original. References are for ideas only.

## Style
- Everything reads as a flat black shape first, then colour. One hue family per place, few colours, many steps. One lit edge, light from above.
- **Red means it hurts, and nothing else has red in it.** Orange and yellow are good (his flame, his shots, gifts, wood). White is a flash.
- No dithering in sprites or effects. Dither only for light on walls.
- Sprites have a one pixel outline that separates them from every wall. Colour 1 of a sprite palette is the outline.
- Never a drawing held over 3 frames at speed. Squash, stretch, lag and overlap.

## Screen facts
- 160x144. The shaft is 128 pixels wide between two walls of 16, scrolling up at up to 4 pixels a frame. The bottom 8 lines are the bar.
- Sprites are 8x16, three colours and clear, **ten on a line, 40 in all**. `Frame.sprites()` shows what a drawing costs.
- The candle's box is 10 wide and 14 high, his point is the middle under his feet: (0, 0) in a Frame, up is negative.
