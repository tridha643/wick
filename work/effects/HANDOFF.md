# Effects handoff

## Second audition, 2026-12-26

[Rootwell](v2/rootwell.wav) · [Mothwood](v2/mothwood.wav) · [23 singles](v2/) · [Levels and pitches](levels.tsv) · [Prior blind result](blind/2026-12-26.md)

Use the 23 filenames from `new/` to select the singles in `v2/`. Copy under random names for the listener. Every single has the same 800 ms window. The WAVs contain just PCM and the format header. Keep the key and this note separate. The goal is 12/14 with nobody mistaking the alarm for a reward. I can't reliably judge these by ear here. Recognition, the feel of the ladder, masking on a handheld and fatigue all need listening. The comparison is complete. Keep the existing effects. Only the sample exists and nothing has been installed.

### Changes to hear

- The alarm is two rough descending buzzes separated by two silent frames. It uses pulse 1 alone, falling from 289 to 174 Hz. Damage keeps its single long fall and explosion.
- Swing swells through the hat and recedes into darker air. Contact is a dry slap, low body and brief rebound. Tough hit keeps its heavier tail. Spark fires a short high crack with a delayed casing click. These and the kill burst use the four kit colours on noise alone.
- Jump takes off from a kick and sweeps short-period noise upward. Land is a louder heel and scuff. Roll has two louder cloth accents. Empty leaves a gap between the trigger and catch. Refusal has two long, hollow knocks. Over the full 800 ms window, swing gained 7.18 dB RMS, land 7.83 and refusal 11.78 against the failed audition.
- Wax skips from chord degree 1 to 3. Spending scatters irregular little clinks around four short chord strikes, with a pouch thump and final stop. Combo keeps the song's hook, with the envelope raised to clear the backing.
- Every kill bursts immediately, then answers on three sixteenths. The first ends higher than it starts. Degrees run 001, 011, 111, 112, 122, 222, 223, 233, 333. With a held chord every column stays level or rises, and the mean pitch rises at every step. The nine measured solo centroids also climb from 1,863 to 2,491 Hz. A live chord change can still lower absolute pitch. Styled ×4 and ×9 use the area's hook instead. Wax sharing a step with a larger answer folds into it.

### Checks and cost

- Reproduced the original 54 WAV hashes on Linux. Rebuilt the new 25 WAVs and levels file identically in a second temporary build. Blood check, all five private cartridge tests and Blood run passed. FFmpeg EBU R128 measured both new fights and the existing Rootwell reference at −23.0 LUFS. Same 197 requests, heat changes and 960,000 samples per fight. One constant gain per mix after DC removal. Score and player came unchanged from the merged music folder.
- In each song all 42 impact requests had contact on their 41 distinct frames, and all eight tells started immediately. Rootwell matched 66/66 pulse answers to the live chord on the grid, first delay 0–5 frames. Mothwood matched 76/76, delay 0–4. Its sixteenths alternate four and five frames. Each mix and dry pass matched its backing-only control for lead, bass and tracked music state at all 1,196 frames, including the four intended ducks.
- The levels file compares the dry Rootwell singles at raw gain, over each script including gaps, with the full 20 s backing-only controls at the same gain. Columns give frames, pulse fundamentals, K-weighted RMS, dB over each backing, unweighted RMS and spectral centroid. The quietest relative result was −0.37 dB. For warnings alone, the eight corresponding 12-frame song windows gave +5.73 to +9.63 dB in Rootwell and +6.03 to +10.34 in Mothwood. These exclude other effects. Comparing six-band envelopes in 800-sample windows, the closest pair outside the kill family was swing and hurt at 0.814 cosine similarity. Listeners still need to identify the actions.
- The private build uses 570 fixed and 11,671 banked effects bytes before the sample, then 721 extra banked bytes including test dispatch entries and the pitch adapter. Shared audio WRAM stays at 53 bytes, 25 for effects. Peak effects tick plus event calls took 2,612 / 2,628 T-cycles in Rootwell / Mothwood. Including music, peaks were 4,236 / 4,564 of 140,448 T-cycles per double-speed frame. These are observed peaks. The Python resolver and clock prepass cost no cartridge cycles here. For a port, budget six more WRAM bytes for noise winner, pending answer, phrase ID, cursor, priority and wax timer before reuse. Resolver ROM and cycles still need measurement once implemented.
- After the blind pass and player approval, replace the prepass with live `mu_step`, fetch the area's hook for each quote and resolve the current frame before borrowing idle voices. Check rapid interrupts, bar changes, the other songs and worst-case frame cost then. The gameplay bug note below is historical.

### Rebuild the second audition

Run in Bash at the repository root. This uses the merged score, its private harness and the migration commit's base effects. The original comparison recipe follows below.

```sh
set -eu
export PATH="$HOME/.blood/bin:$HOME/.wick-py/bin:$PATH"
repo=$PWD
work=$(mktemp -d)
git archive 7b766bf sm83.blood knight_sfx.blood knight_sfx_world.blood | tar -x -C "$work"
cp work/music/{main,package,knight_music}.blood "$work"
cp work/effects/{audition.py,combined/arrange.py,events.tsv} "$work"
cd "$work"
for f in knight_sfx knight_sfx_world; do patch -p1 < "$repo/work/music/$f.blood.patch"; done
blood check && blood test && blood run
python3 audition.py
diff -rq v2 "$repo/work/effects/v2"
cmp levels.tsv "$repo/work/effects/levels.tsv"
```

## Archived first audition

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
