# Wickfall's sound

All of it is in `wick_sound.blood`: the player, fifteen songs, the effects. It lives alone in one 16 KB bank. The old `sound.blood` and the sound part of `wick.blood` keep running silently, because the game's random numbers depend on their timing.

## What the game does
- `declare` names the memory, `code` emits the bank, `ws_tick` runs once per picture, freezes too.
- `ws_song` = song + 1 starts a song. It is heard one picture later.
- An effect is a number: bit `n % 8` of `ws_ask0`, `ws_ask1` or `ws_ask2`. A tick starts the two most important ones and drops the rest.
- `ws_chain` 0–9 with a kill or a stomp. A stomp rings by itself, so don't ask for both.
- `ws_heat` 0, 1 or 2, taken up at the next bar. `ws_low` = 1 plays the heartbeat, 2 a softer one, half as often, for the camp.

## Songs
| No. | Name | Pictures a step | Bars | Seconds | Key | Form, four bars a letter |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 0 | `SONG_TITLE` | 8 | 16 | 34.3 | A minor | AA BB, the well song at half speed |
| 1 | `SONG_WELL` | 8 | 32 | 68.6 | A minor | A A′ BB A′ CC A″ |
| 2 | `SONG_ROOTS` | 7 | 32 | 60.0 | D minor | A A′ BB A′ CC B |
| 3 | `SONG_BELLS` | 7 | 32 | 60.0 | A minor | AA BB CC AA |
| 4 | `SONG_CISTERN` | 7 | 32 | 60.0 | E minor | AA BB CC AA |
| 5 | `SONG_SILK` | 6 | 32 | 51.4 | A minor | AA BB CC AA |
| 6 | `SONG_HALL` | 5 | 40 | 53.6 | A minor | AA BB AA CC BB |
| 7 | `SONG_CAMP` | 8 | 32 | 68.6 | C major | AA BB A′A′ CC, longer than most people rest |
| 8 | `SONG_OVER` | 8 | 3 + 4 | 6.4 once, then 8.6 | A minor | phrase, then the last four bars for ever |
| 9 | `SONG_BEST` | 7 | 4 + 4 | 7.5 once, then 7.5 | C major | tune, then the last four bars for ever |
| 10 | `SONG_ROOTS_DEEP` | 6 | 32 | 51.4 | E minor | like 2 |
| 11 | `SONG_BELLS_DEEP` | 6 | 32 | 51.4 | E minor | like 3 |
| 12 | `SONG_CISTERN_DEEP` | 5 | 32 | 42.9 | D minor | like 4 |
| 13 | `SONG_SILK_DEEP` | 5 | 32 | 42.9 | D minor | like 5 |
| 14 | `SONG_SKY` | 7 | 32 | 60.0 | A major | AA BB AA CC, the well song at half speed and in major |

## Changing notes
Every song is a function in `wick_sound.blood`. `b.part(voice, chords, tune, second, bass, drums)` adds one bar per chord. The other lists start over when they run out, so four bars of drums serve eight bars of song.
- A bar has 16 steps. The tune is note names with a space between them: `A4 . C5 .`. `.` holds the note, `-` stops it, `~A4` plays it softly.
- Second voice: one character a step, `0` to `9` climbing the chord from about E3. `echo 3` repeats the tune three steps later.
- Bass: `R` root, `T` third, `F` fifth, `S` seventh, and an octave up `O`, `U`, `G`. `H` is two octaves up. Note names work here too, and in the second voice.
- Drums: `K` kick, `S` snare, `T` `t` toms, `c` rim. Light ones follow `ws_heat`: `h` hat, `o` open hat, `g` ghost snare, `r` metal.
- Speed in pictures a step, wave and loop bar are in `b.close`. A speed must be 5 or more. `voice` sets loudness and tone.
- Effects are the `effect(...)` lists. `CHORD` takes a note from the song's chord of the moment, `SLIDE` changes pitch without a new strike.

## Listening and measuring
    sh cartridge.sh            # builds the test cartridge in /tmp/sound/cart
    python measure.py songs    # renders /tmp/sound/song-*.wav, prints loudness. Song names can follow
    python measure.py effects
    python fight.py fight well # a scripted fight over a song. `reel`: every effect alone
    python same_fight.py fall0 300 2700   # a recorded game, once with the old sound and once with the new
    python stay.py ../../../build/wickfall-more stay      # a real game with one heart left: a fight, a minute at the camp, a fight
    python checks.py           # proofs. Names of single ones can follow
    python clashes.py          # held tune notes that rub against their chord

## Measured
- 14,928 of 16,384 bytes in the bank, 66 bytes of work RAM.
- Machine cycles a tick: 800 at most with music alone, 1,200 at most under random fights harsher than the game's, about 400 to 540 on average. All effects asked in the same tick: 1,116.
- Tune and bass of the well song match `sound.blood` for 128 steps, at the same tempo: 8.57 s for the four bars.
- With effects on top, tune and bass keep every note on the same picture. Afterwards the second voice is where it would have been, at the same loudness.
- At a song change the wave jumps 0.89 as far as the biggest step inside the songs. Nothing keeps ringing.
- The old song is -35 dB RMS, the new one -28. Songs lie between -27 and -30, endings excepted. The master volume (NR50) is half of what it was, so that Wickfall is as loud as Wick on the shelf. PyBoy ignores that register, so these numbers are from before it.
- Kill rings climb from 440 to 3,520 Hz in A minor and stay in the chord of the moment.

Effects alone, for `low` with a quiet song under it:

| Effect | Pictures | Peak dB | RMS dB |
| --- | ---: | ---: | ---: |
| death | 40 | -16.0 | -30.3 |
| ouch | 17 | -15.1 | -28.6 |
| spit | 14 | -19.3 | -30.9 |
| warn | 27 | -15.8 | -29.8 |
| stomp | 26 | -12.6 | -26.2 |
| best | 38 | -22.2 | -32.1 |
| gift | 27 | -21.3 | -33.2 |
| heal | 36 | -23.1 | -31.3 |
| boom | 14 | -15.0 | -29.8 |
| start | 25 | -13.7 | -28.9 |
| gate | 27 | -17.6 | -31.7 |
| crate | 14 | -16.0 | -30.7 |
| chip | 8 | -16.1 | -32.0 |
| slam | 11 | -16.9 | -30.1 |
| shot | 7 | -17.3 | -32.0 |
| empty | 7 | -18.2 | -31.2 |
| load | 8 | -19.5 | -35.2 |
| jump | 11 | -22.6 | -34.1 |
| land | 6 | -30.1 | -42.1 |
| near | 4 | -19.3 | -43.6 |
| clink | 8 | -16.2 | -33.3 |
| wind | 78 | -34.3 | -41.2 |
| low, in a fight | 100 | -12.4 | -28.1 |
