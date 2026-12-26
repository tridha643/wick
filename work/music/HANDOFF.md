# Wick music handoff

**Keep the tune, bass and feel of Rootwell ("Deadpan"), Belfry and Cistern.** All three are approved. Keep Rootwell’s upbeat, upstart first-area mood. The first fight mix clashed with it. Read COMBINE.md and INTERFACE.md before integrating. The effects worker owns the new fight arrangement. I worked entirely in private copies and left the project unchanged. I did not hear the tracks myself.

## What is safe

- approved-wavs.tar.xz contains the exact original seven WAVs. Extract them with `tar -xJf approved-wavs.tar.xz` and check with `sha256sum -c wav.sha256`. These are 48 kHz mono PCM files at the same gain. The three dark/lit pairs are the listening masters. rootwell-fight.wav is the **old comparison** with clashing effects. Do not present that as the fix.
- approved/ contains the first approved Deadpan source and old comparison renderer. score.txt is the human-readable score. areas/ contains the exact playback version for Belfry and Cistern. The earlier player was recovered from my copy shared with effects. All seven files rerendered byte for byte from this handoff on the Mac. proof/rerender.log records the comparisons.
- The root knight_music.blood is the latest compiled source for continuing work. songs.py is the readable composition source for the new scores. build.py reads the original Deadpan 512 rows from a **locally rebuilt** approved cartridge, adds the chord map, modifies the approved player template, and writes new banked data with identical bars shared. Never run build.py directly. Its old smoke-test entry point fills all slots with Deadpan. Run the generate command below. The machine migration began before cleanup.
- The main.blood here is only a sound-test cartridge harness. Do not replace the game entry point with it. Shared SFX edits are unified diffs against the original project. Apply them only to private test copies. The kit playback at the end of the effects tick is needed for the new music. Reconcile this with the effects worker’s code instead of overwriting it.
- proof/plan.md and transcription.md document the older score critique, all twelve original songs and the first prototype. The measurements there predate the chord interface. The first prototype passed all 61 private game tests after correcting a fixture that incorrectly assumed music and effects shared one bank. The fixture patch preserves timing tests. The new player has only been built and tested in the sound harness.

## Restore and verify on Linux

Use a clean checkout of the original Wick .blood sources as SRC. The output directory must be new and outside the repo. Have Blood v0.0.23, patch, shasum, Python 3.12+ with lzma, PyBoy 2.9.1, and NumPy 2.5.5 available. On Linux shasum is provided by libdigest-sha-perl. Alternatively replace shasum -a 256 in restore.sh with sha256sum. I verified the following restore and seven byte comparisons on the source machine. Linux playback has not been tried.

```sh
# From this music handoff folder
SRC=/absolute/path/to/original/wick
WORK=$(mktemp -d)
python3 -m venv "$WORK/venv"
. "$WORK/venv/bin/activate"
python3 -m pip install pyboy==2.9.1 numpy==2.5.5
export PATH="$HOME/.blood/bin:$PATH"
sh restore.sh "$SRC" "$WORK/sound"
cd "$WORK/sound"
(cd approved && python3 audit.py && python3 stress.py && python3 render.py)
(cd areas && python3 listen.py 2 3)
for f in approved/rootwell*.wav areas/album/*.wav; do cmp "$f" "wav/${f##*/}" || exit 1; done
cd current
python3 -c 'from songs import *; generate(songs)'
blood run
python3 verify.py
# Draft listening renders only, omit all placeholder IDs.
python3 listen.py 0 1 2 3 4 7 8 9 10 11 12
```

The separate four harnesses are deliberate. Blood recursively loads .blood files unless another package.blood marks a subpackage. It rejects symlinks. Do not build directly inside the archive folder. restore.sh materializes complete working copies elsewhere. Keep the top-level source directory as the durable master when editing, or copy changed files back from current/. No ROMs, caches or environments were transported. The old Mac-only py launcher was omitted. No transferred scripts rely on a Mac path. BRIEF.md contains obsolete Mac scratch paths for provenance only. The original project and sibling handoffs replace them.

## Remaining work, in order

1. **Finish and render the sketches.** Current slots 0 Crossing, 4 Mothwood, 7–10 short cues, 11 Title and 12 Snuffer’s Hall have written scores and compile. They have not been auditioned or verified through their full loops yet. For Crossing, extend the test harness so music_lamps gets A=0 through 4 after music_start, before tick 1. listen.py currently renders only count zero. Compare the five versions. Check the halting of all short cues and the game’s transition durations. Check variable-speed rows in 0 and 4. Make sure no note tails remain after stop.
2. **Compose the missing music.** IDs 5 worm, 6 Snuffer, 13 bell, 14 drain, 15 moth, 16 ending and 17 credits currently play placeholder Deadpan data. Never ship these. Compose original, distinct driving boss songs with a second-half lift. Keep the guardian’s chromatic menace and the Snuffer’s interrupted title idea. Credits should develop Deadpan. Write the blackout and four lamp answers as a separate event-driven cue 18. The music_blackout stub currently points past the song array. Append its entry before calling it. See INTERFACE.md. The late boss art describes color reveals six frames apart. Coordinate the exact sync with the late boss worker.
3. **Integrate and prove.** Confirm the new effects worker’s implementation against the shared clock, actual chord on each reward, instant attacks and warnings, heat latch and one-step lead dip. Update game song IDs with engine and boss owners. Build the full cartridge, run all tests, verify the bank limits, measure cycles again, then deliver the remaining recordings together. Proceed without individual song approvals. Suggested listening order is title, Crossing 0 then 4, Deadpan, Belfry, Cistern, Mothwood, Hall, worm, bell, drain, moth, Snuffer, blackout, ending, credits, then short cues. Keep original melodies throughout.

## Decisions, measurements and traps

- Title’s little A–C–B–E–D call ties the game together. Crossing is its warmer transposition. Mothwood has 3+3+2 accents inside a regular four. Hall cuts the inverted call off. Dark needs the full shape. Keep lamp-only notes ornamental. Square 2 carries melody and wave carries bass. Square 1 borrows gaps for harmony. Noise uses the same instruments as percussion effects. Never queue a missed backing note. No additional tick or bank swap for the kit.
- The current build produced 828 bytes of fixed music player and tables, 6,420 bytes of music bank including placeholders, 11,671 bytes of test effects data and 53 audio WRAM bytes, measured from test.sym. These will grow as the remaining scores replace shared placeholders. mu_step is the new WRAM countdown, mu_row the banked routine. mu_bar counts sixteenths, not measures. Main lead duck estimates decayed volume and retriggers on the same pitch. Verify the quiet return on sustained notes by ear.
- Deadpan is 32 bars, 51.434 seconds, 149.32 BPM. The newest private player passed 512 rows plus loop, bar and step checks, chord progression, heat boundaries, lead dip, hook and four ping lookups in verify.py. This does not prove the effects mix. The earlier warning stress run passed all 900 pairs. Two wax requests were blocked by the earlier WICKED effect. That result belongs to the original fight.
- Belfry is 32 bars, 42.861 s, −25.85/−25.28 dBFS RMS dark/lit. Cistern is 32 bars, 51.434 s, −25.91/−25.57. Neither clipped. The frozen area and Deadpan WAVs are the references. Timing and register-write changes in the newer player can change samples without altering a single scored note. Protect the notes and phrasing.
- The lamp count routine is for Crossing only. Do not pass the lamp bit mask. IDs 5 and 12 have different meanings. The current private SFX patch includes fallback keys for 12–18. The new ping table starts at Ab5 so that area tunes can reach G5. The earlier effects author copy starts at G5. Resolve this with the effects worker before changing a reviewed mix.
