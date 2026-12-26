# Wickfall: the new look, the new sound, and the bigger game

A candle in a suit falls down a well and shoots from its boots. The first build plays exactly as it always did. The second one adds to it.

| Build | From | What it is |
|---|---|---|
| `build/wickfall.gbc` | `program(false)` | the old game to the frame, with new pictures and sound |
| `build/wickfall-more.gbc` | `program(true)` | the same, and the additions below |

The switch is that one argument, in `main.blood`. Wherever `more` is asked in `wick.blood`, `wick_level.blood` and `wick_show.blood`, the off side is the old game.

## How it is built
- `wick.blood`: the rules. Its random numbers are mixed with the console's clock, so every rule must run at the same moment as in the old game. Where old drawing code went away, `pause` waits exactly as long. The old sound code still runs, into memory nobody hears.
- `wick_show.blood`: everything seen. It runs after the rules, in time that used to be idle, and never writes what the rules read.
- `wick_sound.blood`: everything heard. See `sound/README.md`.
- `wick_data.blood`: all drawings. **Made by `python draw/export.py`, don't edit it.** Change a drawing in `draw/`, run that, then `blood run`.

## What the bigger game adds
Nothing new in the first depth, no new buttons, words or displays.
- **Anvil shell**, from depth 3: shots ring off it, a stomp kills it.
- **Golden crawler**, rare, from depth 2: it always walks, and pays 100 points.
- **Two gifts**: one takes the next hit, one gives a shot back for every broken crate.
- **Eight more rooms**, and an eleventh depth under an open night sky.
- **Suits**: his suit changes at a best score of 500, 1000 and 2000.

Scores stay comparable: only the golden crawler pays anything new. Best scores in old saves carry over.

## Proofs
Python is `~/.wick-py/bin/python`. Each uses two emulators, so run one at a time.

    python tapes.py check ../../build/wickfall   # every tape on the old and the new game, compared after every frame
    python lines.py        # sprites on a line of the screen
    python saves.py        # an old save keeps its best score
    python falls.py 200    # the scripted player in the old and the bigger game: how deep, how long
    python falls.py 200 6  # the same, but every fall starts at depth 6
    python sheet.py        # the pictures and the GIF in art/
    python pictures.py fall0.tape 100 400 20 OUT.png

The old game is kept in `old/`, the recorded buttons in `tapes/`.

## Drawing
- Everything reads as a flat black shape first, then colour. One hue family per place, few colours, many steps. One lit edge, light from above.
- **Red means it hurts, and nothing else has red in it.** Orange and yellow are good: his flame, his shots, gifts, wood. White is a flash.
- No dithering in sprites or effects, only for light on walls.
- Colour 1 of a sprite palette is the outline that separates it from every wall. The bar and the card never use colour 1, or creatures shine through.
- Sprites are 8x16, three colours and clear, **ten on a line, 40 in all**. `Frame.sprites()` shows what a drawing costs.
- The candle's box is 10 wide and 14 high. His point is the middle under his feet: (0, 0) in a `Frame`, up is negative.
- `kit.py` has the picture tools, `commons.py` the sprite palettes, `old_well.py` is depth 1 and sets the style. The `show_*.py` scripts make the sheets in `draw/out/`.
- Everything is original. References were for ideas only.
