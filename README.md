# Wick

You're a candle in a black suit. Fight through the dark, light the four Great Lamps and hunt down the Snuffer. Land slashes to build glow, then spend it on shots or healing. Your flame shows how much health you have left.

Wick is an action roguelike for Game Boy Color and the ModRetro Chromatic, written in [Blood](https://github.com/anomalyco/blood).

**[Play Wick in your browser](https://claude.ai/artifact/JMrwJPhh7PwDxRJy7JY4kQ)**, on a computer or a phone. It's free, and there's nothing to install.

![Wick slashes through a swarm above a bell](art/shot-full-view.png)

## Play

Open the [play page](https://claude.ai/artifact/JMrwJPhh7PwDxRJy7JY4kQ) and choose Wick. To play on your own hardware or emulator, build `build/wick-knight.gbc` below.

| Action | Default buttons | Keyboard |
| :--- | :--- | :--- |
| Move | Left or right | A/D or ←/→ |
| Jump (again in midair) | B | K, Z or Space |
| Slash | A | J or X |
| Shoot | Hold A | Hold J or X |
| Roll | Down + B | S + K |
| Heal | Hold Down + A | Hold S + J |
| Dash | Double-tap left or right | Double-tap A or D |
| Wall kick | Hold toward the wall, then B | Hold toward the wall, then K |
| Take or use | Up | W or ↑ |
| Map and menu | Select or Start | Shift or Enter |
| Compare nearby weapon | Start | Enter |

![Kicking off a wall](art/wall.gif) ![Fighting the Great Bell](art/fight_bell.gif)

## Build and test

Run from the repository root with Blood 0.0.23 and Python 3.

```sh
blood check && blood test --timeout=300 && blood run
python3 emulator/build.py
```

This also builds Wickfall and Pepper Pop. Test Wick's ROM with Python 3.13 and PyBoy.

```sh
python3.13 -m venv "$HOME/.wick-py"
export PY="$HOME/.wick-py/bin/python" WORK="$PWD"
"$PY" -m pip install pyboy==2.9.1 numpy pillow
(cd work/engine/tools && ./py banks.py "$WORK" && JOBS=2 ./py proofs.py)
```

## Explore

- The root `knight*.blood` files make Wick. `main.blood` builds all three cartridges.
- [Watch three blades and the Dawn Bow](art/weapon-demo.gif) or explore the [art](art/) and [design rules](design/DIRECTION.md).
- [tools](tools/) checks room routes. [work](work/) holds the art and sound generators, test scripts and development notes.
- [emulator](emulator/) packs the games with [binjgb](https://github.com/binji/binjgb) ([MIT](emulator/binjgb-LICENSE)).

## Licence

[MIT](LICENSE) for the code, art and music. The packed emulator keeps its own MIT licence.
