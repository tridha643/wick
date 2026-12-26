# Wick

You're a candle in a black suit. Fight through the dark, light the four Great Lamps and hunt down the Snuffer. Land slashes to build glow, then spend it on shots or healing. Your flame shows how much health you have left.

Wick is an **unfinished action roguelike** for Game Boy Color and the ModRetro Chromatic, written in [Blood](https://github.com/anomalyco/blood).

![A fight in Wick](art/shot-full-view.png)

## Play

Open `build/wick-knight.gbc` in a Game Boy Color emulator, or open `build/arcade.html` in a browser and choose Wick. Build both below.

| Move | Default buttons | Keyboard |
| --- | --- | --- |
| Move | D-pad | Arrows |
| Jump, then jump again in the air | B | Z or Space |
| Slash | A | X |
| Shoot | Hold A | Hold X |
| Roll | Down + B | ↓ + Z |
| Heal | Hold Down + A | Hold ↓ + X |
| Dash | Double-tap left or right | Double-tap ← or → |
| Grip a wall and kick off | Hold toward the wall, then press B | Hold toward the wall, then press Z |
| Map | Select | Shift |
| Menu | Start | Enter |

**On a real console:** a Game Boy Color only starts cartridges that carry Nintendo's boot logo. It's a trademark, so it isn't in this repo. `rgbfix -v build/wick-knight.gbc` from [RGBDS](https://rgbds.gbdev.io) adds it to your own copy.

![Kicking off a wall](art/wall.gif) ![Fighting the Great Bell](art/fight_bell.gif)

## Build and test

With Blood 0.0.23 and Python 3 on your path, run from the repository root.

```sh
blood check && blood test && blood run
python3 emulator/build.py
```

This also builds Wickfall and Pepper Pop. To test Wick on the compiled ROM, use Python 3.13 with PyBoy, NumPy and Pillow.

```sh
python3.13 -m venv "$HOME/.wick-py"
export PY="$HOME/.wick-py/bin/python" WORK="$PWD"
"$PY" -m pip install pyboy==2.9.1 numpy pillow
(cd work/engine/tools && ./py banks.py "$WORK" && JOBS=2 ./py proofs.py)
```

## Explore

- The root `knight*.blood` files make Wick. `main.blood` builds all three cartridges.
- [art](art/) has screenshots and animation studies. [Design rules](design/DIRECTION.md) explain how the game should feel.
- [tools](tools/) checks room routes. [work](work/) holds the art and sound generators, test scripts and development notes.
- [emulator](emulator/) packs the games with [binjgb](https://github.com/binji/binjgb) ([MIT](emulator/binjgb-LICENSE)).

## Licence

[MIT](LICENSE) for the code, art and music. The packed emulator keeps its own MIT licence.
