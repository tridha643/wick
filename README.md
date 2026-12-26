# Wick

A hack-and-slash roguelike metroidvania for the Game Boy Color, made for the ModRetro Chromatic and written in [Blood](https://github.com/anomalyco/blood). You're a living candle in a black suit. The repo also builds two smaller games, Wickfall and Pepper Pop.

![A fight in the current build](art/shot-full-view.png)

## Build and test
Needs Blood 0.0.23, and Python 3.13 with `pyboy==2.9.1 numpy pillow` for the tests that play the real ROM.
```sh
export PATH="$HOME/.blood/bin:$PATH"
blood check && blood test && blood run   # writes build/wick-knight.gbc
python3 emulator/build.py                # writes build/arcade.html, playable in a browser
```

## Where things are
| Folder | Holds |
|---|---|
| `*.blood` | the games. `knight*.blood` is Wick |
| `design/` | how it should play, look and sound. Start with DIRECTION, FULL and SCREEN; ENGINE says how to write code here |
| `work/` | each unfinished part, with a HANDOFF.md |
| `tools/` | the proof that every room can be crossed |
| `emulator/` | the browser player ([binjgb](https://github.com/binji/binjgb), MIT) |
| `art/` | previews |
