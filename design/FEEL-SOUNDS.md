# Wick combat sound

Each fight lasts 20 seconds with twelve kills, two attack warnings, one flare and 25 wax pickups. The last kill replaces the ordinary burst with four silent frames and a keyed rising phrase. These are PyBoy test-ROM recordings at one gain, in 48 kHz mono.

| Fight | Key | Peak dBFS | First warning dB over backing | Second warning dB over backing |
|---|---|---:|---:|---:|
| [Crossing](crossing.wav) | E minor | −3.49 | 4.26 | 3.78 |
| [Rootwell](rootwell.wav) | D Dorian | −3.12 | 8.50 | 8.08 |
| [Belfry](belfry.wav) | D major | −3.69 | 10.28 | 6.95 |
| [Cistern](cistern.wav) | C minor | −3.26 | 7.18 | 5.36 |
| [Mothwood](mothwood.wav) | A Dorian | −2.99 | 7.50 | 9.95 |
| [Snuffer’s Hall](snuffer.wav) | A minor | −2.77 | 5.31 | 3.09 |

The test recorded channel 1 and channels 2–4 separately and compared RMS over each warning, removing DC per frame. All 203 warning frames retained priority 8 with both outputs routed. This tests the scripted overlaps. It cannot establish audibility for every listener on a physical speaker. The ROM’s NR13/14 writes matched all 222 expected kill, wax and ending pitches across these six fights within 8.6 cents.

## How to call

Pass the currently mapped bank in C. BC survives. Keep ticking through freezes. Music start records the key automatically. [World ID list and priorities](../world/index.md)

| Entry | When to call |
|---|---|
| sfx_hit | A = weapon 0–15. Cycles through three tunings. Same-frame repeat contacts reinforce the first strike. |
| [sfx_multi](multi.wav) | Once with A = weapon if the swing hit multiple targets. |
| [sfx_crit](crit.wav) | Immediately after the impact. A kill takes priority over the bright ting. |
| [sfx_kill](chain.wav) | A = weapon, B = previous kills. B = 0 starts over. Consecutive kills rise up to eight steps and reset after 40 ticks. |
| [sfx_tough](tough.wav) | Same inputs as sfx_kill. Use for a tough target. |
| [sfx_finisher](finisher.wav) | Slash and blast on the same frame. |
| [sfx_last](last.wav) | Once instead of a regular kill for the room or wave’s last target. A warning, hurt or death can override the cut. |
| [sfx_chain_up](chain_up.wav) | Multiplier rose. Call after the kill. |
| [sfx_chain_low](chain_low.wav) | Once when the chain is about to expire. |
| [sfx_chain_lost](chain_lost.wav) | On expiry or immediately after hurt. The cue waits 14 frames for hurt to finish. |
| [sfx_style](style.wav) | A style bonus was awarded. When both bonuses follow a kill, call style last. It gets the single accent after the kill note. |
| [sfx_count](count.wav) | Once per count-up step. [Hear the sequence](points.wav). |
| [sfx_count_done](count_done.wav) | Resolve and reset the point tally. |

## Weapon checks

Each clip plays hit, critical, kill, chain kill, tough kill, finisher and room clear in order. All sixteen had increasing AC RMS over equal 53-frame windows in the test ROM.

- [Bell hammer](ladder-bell-hammer.wav)
- [Drain jet](ladder-drain-jet.wav)
- [Fishhook](ladder-fishhook.wav)
- [Gob](ladder-gob.wav)
- [Halo](ladder-halo.wav)
- [Long needle](ladder-long-needle.wav)
- [Match spear](ladder-match-spear.wav)
- [Moth swarm](ladder-moth-swarm.wav)
- [Pin](ladder-pin.wav)
- [Scatter](ladder-scatter.wav)
- [Scissors](ladder-scissors.wav)
- [Snuffers cap](ladder-snuffers-cap.wav)
- [Spark](ladder-spark.wav)
- [Thorn whip](ladder-thorn-whip.wav)
- [Twin needles](ladder-twin-needles.wav)
- [Wax mines](ladder-wax-mines.wav)
