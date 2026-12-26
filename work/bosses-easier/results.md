# Boss trials

Across 150 attempts on each build, unanswered swings fell from 4,308 of 8,613 to 0 of 9,568. No swing counted twice.

Before → after, from `78c92c9` to `362c3db`. The later build also has the dash and input changes through `f6a7d3b`. These are repeatable PyBoy trials. Win counts describe this controller. Human results may differ.

From this checkout, run `~/.wick-py/bin/python work/bosses-easier/measure.py`. For the baseline, point `ROM` at the earlier build’s absolute path ending in `build/wick-knight` without an extension. Both builds need the matching symbols and game source. Use `JOBS=2` or fewer.

The controller acts on positions and cues 15–20 frames late and aims at the nearest part. First visits react to dust and jump at swings. Repeat visits try timed rolls. Both use starting damage without oils. Pin + Spark fires at distant targets. Spark first switches to Pin when out of glow. Pin alone waits an extra reaction after the blade recovers.

Reach is the percentage of active fight updates with a damaging target in range from somewhere on the main floor. Blades can aim up. Spark fires level and ignores ammo for this check. Gap is the longest stretch out of reach in updates. Unanswered counts distinct swings crossing visible ink bounds without damage or a parry, divided by all swings touching those bounds. These are pose rectangles. Chains and effects are excluded.

Seconds average all attempts, including losses. Win time is the median of victories at 60 fps. Damage counts masks lost before healing. No trial dropped a gameplay frame.

| Boss | Gear | Tries | Reach % | Gap | Unanswered | Seconds | Win time | Damage | Wins |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Thorn worm | Pin + Spark (first) | 10 | 33.5 → 72.7 | 200 → 152 | 165/268 → 0/253 | 50.2 → 31.5 | - → 30.3 | 6.8 → 3.2 | 0 → 10 |
| Thorn worm | Pin + Spark | 10 | 32.6 → 71.7 | 238 → 145 | 163/255 → 0/268 | 48.3 → 32.7 | - → 32.4 | 6.4 → 3.1 | 0 → 10 |
| Thorn worm | Pin alone (first) | 10 | 32.7 → 74.4 | 238 → 146 | 159/208 → 0/442 | 34.7 → 47.5 | - → 47.3 | 6.4 → 6.6 | 0 → 10 |
| Thorn worm | Pin alone | 10 | 31.6 → 76.5 | 238 → 101 | 229/287 → 0/456 | 43.8 → 48.0 | - → 47.2 | 6.3 → 5.6 | 0 → 10 |
| Thorn worm | Twin needles | 2 | 29.8 → 76.8 | 195 → 82 | 29/35 → 0/86 | 31.2 → 54.6 | - → - | 6.0 → 8.0 | 0 → 0 |
| Thorn worm | Match spear | 2 | 40.8 → 78.6 | 192 → 79 | 30/47 → 0/74 | 29.7 → 35.1 | - → 35.1 | 6.0 → 2.0 | 0 → 2 |
| Thorn worm | Spark first | 2 | 21.0 → 62.0 | 241 → 119 | 48/66 → 0/24 | 51.0 → 23.8 | - → 23.8 | 6.0 → 3.0 | 0 → 2 |
| Great bell | Pin + Spark | 10 | 46.5 → 91.4 | 237 → 126 | 149/344 → 0/764 | 30.3 → 50.5 | - → 49.9 | 7.1 → 8.7 | 0 → 10 |
| Great bell | Pin alone | 10 | 44.6 → 87.1 | 208 → 127 | 108/242 → 0/660 | 25.1 → 55.5 | - → 69.1 | 6.9 → 11.8 | 0 → 2 |
| Great bell | Twin needles | 2 | 41.8 → 81.8 | 199 → 107 | 21/36 → 0/45 | 22.2 → 34.5 | - → - | 7.0 → 10.0 | 0 → 0 |
| Great bell | Match spear | 2 | 46.8 → 86.9 | 196 → 126 | 33/87 → 0/142 | 35.5 → 52.6 | - → 52.6 | 7.5 → 10.5 | 0 → 2 |
| Great bell | Spark first | 2 | 18.0 → 75.5 | 443 → 58 | 36/60 → 0/69 | 32.5 → 29.3 | 38.0 → 29.3 | 6.5 → 3.5 | 1 → 2 |
| Drain | Pin + Spark | 10 | 74.7 → 86.8 | 148 → 96 | 311/1385 → 0/1029 | 113.7 → 77.0 | 131.9 → 76.0 | 8.9 → 6.5 | 2 → 10 |
| Drain | Pin alone | 10 | 76.7 → 87.5 | 148 → 95 | 296/1162 → 0/984 | 106.5 → 80.4 | - → 88.2 | 7.8 → 7.6 | 0 → 7 |
| Drain | Twin needles | 2 | 75.5 → 85.7 | 93 → 93 | 48/173 → 0/223 | 87.2 → 102.5 | - → - | 6.5 → 9.5 | 0 → 0 |
| Drain | Match spear | 2 | 76.9 → 89.6 | 93 → 48 | 65/269 → 0/190 | 107.2 → 68.9 | - → 74.9 | 8.0 → 8.5 | 0 → 1 |
| Drain | Spark first | 2 | 19.3 → 27.8 | 329 → 362 | 28/103 → 0/102 | 59.6 → 47.4 | - → - | 6.0 → 9.0 | 0 → 0 |
| Great moth | Pin + Spark | 10 | 42.2 → 69.3 | 363 → 126 | 133/390 → 0/585 | 35.0 → 47.9 | - → 50.0 | 8.1 → 7.2 | 0 → 8 |
| Great moth | Pin alone | 10 | 41.5 → 67.8 | 349 → 72 | 111/325 → 0/484 | 32.7 → 46.3 | - → 62.9 | 7.6 → 8.9 | 0 → 2 |
| Great moth | Twin needles | 2 | 48.8 → 69.9 | 216 → 67 | 30/70 → 0/69 | 36.2 → 42.9 | - → - | 6.5 → 7.5 | 0 → 0 |
| Great moth | Match spear | 2 | 68.5 → 80.5 | 67 → 67 | 19/80 → 0/135 | 34.6 → 56.7 | - → 56.7 | 8.5 → 8.5 | 0 → 2 |
| Great moth | Spark first | 2 | 29.1 → 35.1 | 332 → 224 | 24/52 → 0/47 | 32.5 → 25.4 | 28.5 → 25.4 | 5.0 → 0.0 | 1 → 2 |
| Snuffer | Pin + Spark | 10 | 25.4 → 95.3 | 330 → 29 | 919/1180 → 0/954 | 68.6 → 63.4 | - → 68.3 | 6.3 → 6.2 | 0 → 6 |
| Snuffer | Pin alone | 10 | 24.4 → 95.1 | 330 → 31 | 740/952 → 0/1035 | 61.7 → 77.6 | - → 82.5 | 6.0 → 6.4 | 0 → 8 |
| Snuffer | Twin needles | 2 | 26.0 → 95.3 | 330 → 29 | 184/237 → 0/167 | 76.3 → 53.8 | - → - | 6.0 → 7.0 | 0 → 0 |
| Snuffer | Match spear | 2 | 24.9 → 95.6 | 315 → 27 | 110/153 → 0/219 | 44.2 → 70.4 | - → 70.4 | 6.0 → 7.0 | 0 → 2 |
| Snuffer | Spark first | 2 | 80.2 → 94.2 | 58 → 27 | 120/147 → 0/62 | 47.7 → 36.7 | - → 36.7 | 6.0 → 1.0 | 0 → 2 |

## Ignoring the warnings

With `STYLE=mash TRIES=3 GEAR=pin`, the same player still moves, jumps to reach targets and can parry while attacking. It skips the planned responses to warning sounds. On the later build it won all three tries against both the worm and bell, one against the moth and none against the Drain or Snuffer. The first two fights can be won without deliberate dodging in this small sample.
