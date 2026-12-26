# Effects handoff

**Play [old over Rootwell](rootwell-old.wav) and [new over Rootwell](rootwell-new.wav) first.** Same 197 inputs over the approved song, 20 seconds each, matched to −23 LUFS. Match the effects to the approved song. Retain these clips for comparison. [New effects alone](fight-new.wav) and [old effects alone](fight-old.wav) have identical output gain. [New reel](new-reel.wav) gives the 14 core sounds. The old and new folders each have 23 separate clips including all nine kill levels and shop refusal.

Read [COMBINE.md](COMBINE.md), [the interface](combined/INTERFACE.md) and [plan.md](plan.md) in that order. COMBINE overrides all earlier design documents. The game checkout was read-only for this work. No changes were integrated. No ROMs are included.

## Finished and checked

- The music worker's fixed December 26 snapshot has the real shared player. Only test song 1. At that point other slots temporarily played Deadpan too. Never apply these snapshots to production. The source patches recreate the private test harness, including its own main. The effect scripts, event resolver, pitch adapter and proof are complete in combined/arrange.py. combined/check_outputs.py checks the result. v1 holds just the original inventory and game probe tools.
- The SM83 player renders each voice through PyBoy. The scripted resolver runs in Python. It reads a prepass of mu_step, then calls the real fixed-bank music_ping on each note via the effect bank's private fx_pitch replacement. The renderer checks the live chord, subdivision, bar and returned pitch. The comparison keeps the melody and bass, with only the intended five-frame lead dip on large answers and damage. Scores use channels 2 and 3, with 1 and 4 borrowed while idle. Attacks use the actual drum palette. No pitched swing, ordinary hit or gunshot.
- 36/36 reward notes on a sixteenth in the current chord. 42 impact requests on 41 distinct frames and 8 warnings all started on time. Overlap fell from 362 to 117 of 1,195 frames. The effect pulse fell from 738 to 236. Nonzero pitch writes went from 397 to 88. All 1,196 inspected states per mix matched its music-only control for lead, bass and tracked music state. The new control included the four deliberate dips. See run.log and both trace TSVs.
- Independently rebuilt both private cartridges and all 54 WAVs from this handoff in a clean temporary folder on the Mac. All 12 patched-source checks and all 54 file hashes passed. Linux itself is untested. 52 finished files ship under the size limit. Two additional raw same-gain mixes regenerate as gain-old.wav and gain-new.wav. No mastering beyond DC removal and a single scalar per matched mix.
- The local tool omitted audio playback for me. I measured the signals, and used another model's blind impressions of the old bank. I cannot vouch for recognition or fatigue. No blind score for this pass yet. Keep both comparison files available for review.

## Reproduce on Linux

Use the project source directory containing main.blood, sm83.blood and knight_sfx.blood at the migration commit, before later gameplay or music changes. The runner builds solely in its own folder. Use a disposable copy, as below. Blood must be on PATH and working for this project. Also use patch, Python 3.13, sha256sum and an isolated Python environment.

From this effects folder in the migrated repo, set WICK to that source path.

```sh
export WICK="$(git rev-parse --show-toplevel)"
sha256sum -c delivered.sha256
work=$(mktemp -d)
cp -R . "$work/effects"
cd "$work/effects"
python3.13 -m venv "$work/venv"
export PYTHON="$work/venv/bin/python"
"$PYTHON" -m pip install pyboy==2.9.1 numpy==2.5.5 Pillow==13.0.0
sh run.sh "$WICK"
sha256sum -c checksums.sha256
```

If the source check fails, rebuild against the original migration commit in a separate directory. Do not force the patches onto the moving production player. The v1 probe of the actual game is independent of the paired renders. After the above build, optionally rerun the probe against a newly built game with the same symbols and actor layout.

```sh
mkdir -p v1/build
cp "$WICK/build/wick-knight.gbc" "$WICK/build/wick-knight.sym" v1/build/
(cd v1 && "$PYTHON" live.py)
```

The historical live results refer to game SHA-256 30fecce895385e4540f91dff53d6463eadd58de9ba95e4e0d84ac586ddd6f008. That frozen game ROM was omitted as required. A moved engine can have different byte patterns and behaviour. The diagnostic comparison searches for a specific CP FLUNG instruction and can fail once fixed. The live probe writes only to emulator memory. Historical TSVs and live.txt are included.

**Paths.** Set `PYTHON` to the virtual environment interpreter. The default ROM path is `build/wick-knight` relative to each harness.

## Unfinished work and next three steps

1. For any future revision, share the matched pair and run a fresh blind check of the 14 core clips. Aim for 12/14 actions with no positive warning. Keep the key and timing out of the listening folder. Watch for confusion between swing, jump and roll, an inaudible wax ping and a spend that doesn't evoke coins. The repeated hook is deliberately limited to three major moments here.
2. Check the gameplay bug with the engine owner. A thrown body could hit a BURST actor, resetting its state and awarding death again. Ten waves of four crowded enemies generated 193 kills. Ignoring BURST only for that comparison gave 30 regular plus 10 last kills. Exclude both FLUNG and BURST explicitly, including targeting, while preserving SPECIAL. Verify one payout per spawn. The spread stress case made 357 requests in about 20 seconds. It is not the scripted audition.
3. Once approved, port the Python resolver to the actual player as a per-frame noise winner plus one pending chord answer and hook cursor. Reserve immediate alarm priority. Use the current music worker's player, not the test snapshot. Use mu_step and mu_hook live at every action. Check chord changes mid-quote, heat at bar lines, CPU and bank budget, all songs and physical speaker playback. Then complete the remaining weapons and world variants using families.tsv. Only Pin, Spark and a generic armor impact are rendered in this core proof. The 16-weapon design uses knight_weapons.blood order, especially Spark 8. The old sound bank calls Spark 3. Original signature IDs need [3,5,4,6,7,8,9,10] by new blade ID. Four legal chord degrees cannot give nine strictly ascending pitches, so the nine levels vary duration, duty and strength as well.
