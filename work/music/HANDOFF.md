# Wick music handoff

[Play the 27 tracks](album/index.md). All 19 song slots are written. This folder is the implementation for joining with effects. The root game still uses its original sound files. The player heard and approved Deadpan, Belfry and Cistern. The player approved the direction. [Two blind tests](blind/2026-12-26.md) informed the revisions. The latest Hall has been measured and still needs a listen in play.

## Score

BPM counts quarters at 4,194,304 / 70,224 video frames per second. Some parts suggest half-time. Each letter spans four bars and a prime marks an arrangement change. Times give one loop or the whole cue, excluding eight extra frames at the end of one-shot recordings. The first four areas each have dark and lit arrangements. Every boss lifts at bar 17 on the song clock, independent of health. The low-health phase keeps playing through the change.

| ID | Song | BPM | Form | Seconds |
| --- | --- | ---: | --- | ---: |
| 11 | Title | 149.32 | A B A′ C B′ D | 38.575 |
| 0 | Crossing, 0–4 lamps | 162.89 | A B A C B D | 35.361 |
| 1 | Rootwell, Deadpan | 149.32 | A B A C D E A F | 51.434 |
| 2 | Belfry | 179.18 | A B A C D E A F | 42.861 |
| 3 | Cistern | 149.32 | A B A C D E A F | 51.434 |
| 4 | Mothwood | 199.09 | A B A C D E A F | 38.575 |
| 12 | Snuffer’s Hall | 149.32 | A B A′ C B′ D | 38.575 |
| 5 | Thorn worm | 179.18 | A B A C D E A F | 42.861 |
| 13 | Great bell | 199.09 | A B A C D E D F | 38.575 |
| 14 | Drain | 162.89 | A B A C D E D F | 47.147 |
| 15 | Great moth | 223.98 | A B A C D E A F | 34.289 |
| 6 | Snuffer | 179.18 | A B A C D E D F | 42.861 |
| 18 | Blackout | event driven | silence and four replies, 3 frames per row | 6.463 in demo |
| 16 | Ending | 149.32 | A B C D once | 25.717 |
| 17 | Credits | 149.32 | A B A C D E A F | 51.434 |
| 7 | Rest | 149.32 | 2 bars once | 3.215 |
| 8 | Great Lamp | 223.98 | 2 bars once | 2.143 |
| 9 | Ability | 223.98 | 1 bar once | 1.072 |
| 10 | Death | 179.18 | 1 bar once | 1.339 |

## Last pass on Snuffer’s Hall

[Track 15](album/15-snuffers-hall.ogg) clips the title’s A–C–B short, waits, then springs up to E. The answer falls down a B-flat chord, with a small echo an octave below. The bass walks through the last two bars and G-sharp leads into the opening A. The kick and snare now mark all four beats from the start.

- First 11 seconds, pulse 2 and noise isolated via NR51. The lead went from −30.98 to −30.64 dBFS RMS, drums from −34.58 to −32.08. That puts the drums 1.45 dB below the lead, previously 3.60 dB. The Hall row below compares the final loop with the second audition.
- Album audio from 36.5 to 37.0 seconds went from −68.03 to −24.46 dBFS RMS. The surrounding half seconds now measure −25.02 and −25.64. The quietest 200 ms in the new loop measures −34.69 dBFS. A second build reproduced its WAV byte for byte.
- [Album gap scan](proof/gaps.log) lists every span containing 200 ms below −50 dBFS RMS, including loop joins. The old Hall had a 0.90-second gap. Other loops with rests were Crossing 0–3, Deadpan, Belfry, Cistern, Mothwood and credits. Deadpan and credits share a written false ending. The intermittent gaps in dark Mothwood and the brief rests near the loop joins in Crossing and dark Belfry are worth checking by ear. The scan also picked up the blackout waits, ending pauses and tails of short cues. No boss theme crossed the threshold.
- Decoding both cartridges confirmed only song 12 changed, including its four reward degrees. The other 18 scores and 26 album files are unchanged. Whether the hook sticks and the drums read clearly in combat still needs a listener.

## Listening revisions

- Great moth now opens E–C–A, D–B–G. Between 0:16 and 0:25 the lead drops from 51 attacks to 25. Its two-bar lines end a beat early. A longer envelope carries the held notes. Bass and drums stay at the original speed with identical rows.
- Great bell’s second half carries a rising line over the bar line, answers lower and reprises it. Only its lead changed.
- Title and Crossing use the same five drum sounds. The title starts with kick and snare in half-time. Crossing keeps a lighter backbeat at three and four lamps. Counts 0–2 still have no percussion.
- Run `python3 drums.py` in the current harness to route pulse 2 and noise separately through NR51, then measure one loop at album gain. Values below are RMS over the entire track, including gaps. Perceived impact and masking need another listening pass.

| Mix | Drum hits, old → new | Lead dBFS, new | Drums dBFS, old → new | Drums relative to lead, dB, old → new |
| --- | ---: | ---: | ---: | ---: |
| Title | 42 → 123 | −30.78 | −39.56 → −33.36 | −8.79 → −2.59 |
| Crossing 3 | 78 → 90 | −30.35 | −37.15 → −34.71 | −6.79 → −4.36 |
| Crossing 4 | 78 → 90 | −28.75 | −37.15 → −34.71 | −8.40 → −5.96 |
| Hall | 138 → 200 | −30.70 | −33.30 → −31.73 | −1.94 → −1.04 |

## Joining the player

- Copy the generated **knight_music.blood** here to the game at joining. Emit `pepper.knight_music.player(mut p)` in bank zero and `pepper.knight_music.data(mut p)` in a separate 16 KiB bank. Zero audio WRAM at boot. Update the placement assertion in **knight.blood** and the existing bank-switch exception in **tools/banks.py** from `mu_step` to `mu_row`. The former is now a WRAM byte. Keep the check limited to the explicit bank switch from `music_tick`.
- Keep the engine's `wait_frame` order. Load A from `bank_now`, call `music_tick`, then `say_tick` (C = current bank for `sfx_tick`). Once per frame, including freezes, pages and the blackout. Starts and stops are fixed-bank calls. Treat AF, BC, DE and HL as scratch. A = ID before `music_start`. The first row plays on the next tick. `music_stop` cuts owned voices and leaves active effects intact. It is implicit in every start. `mu_wait == 0` indicates completion.
- Keep the effects worker’s scheduler. The two patches in this folder build the test cartridge against the old effects. Reconcile their `mu_borrow` tail and instrument table with the joined player. Borrow only idle pulse 1 and noise after effects have advanced. Priority 8+ on either blocks both. Keep lead on pulse 2 and bass on wave. The legacy `fx_song_keys` requires 19 entries. Append [6,2,3,4,7,1,6] to the original twelve. Avoid doubling the old pitched lamp, ability and death scripts over these replacement tunes. Retain any distinct unpitched impact with the effects owner.
- Write `mu_heat` after starting and whenever combat changes. Use 0 calm, 1 fight (start default), 2 chain x4, 3 WICKED. It latches at the next bar. Keep 1 for scripted pieces. Effects call `music_duck` once at a big reward or hurt onset and `music_ping` with A = degree 0–3 for each reward note on `mu_step == 0`. B and C return NR13 and NR14. Read `mu_hook` as a byte offset into `mu_hooks`. See [INTERFACE.md](INTERFACE.md) and [COMBINE.md](COMBINE.md). G and Gm pings moved up an octave relative to the earlier effects preview to keep clear of G5. Recheck those two by ear at joining.

## Engine and boss calls

1. Start TITLE (11) on entering the title. In `area_song`, use `run_area` (6 maps to 0 in the opening). Map 0–4 directly and 5 to HALL (12). Keep the song through ordinary doors into the same region. **Boss rooms never play area music.** Check for a boss room before any region lookup, including on re-entry and after a cue. Call `music_stop` on entry and invalidate the cached region. Stay silent until the doors shut. After starting 0 call `music_lamps` with A = **count** of lit Great Lamps, 0–4, before tick one. The layers add bass pickups, harmony, kit, then higher answers and bright duty. For 1–4 call `music_lit` if that area's bit is set. Hall and bosses use their own single arrangement.
2. On rest room arrival start REST (7, 192 frames). On a newly granted ability start ABILITY (9, 64). Resume the region at completion if still there and outside a boss room. A doorway or new scene can supersede a cue immediately. Invalidate the cached region whenever a cue or boss replaces it. At ignition start LAMP (8, 128) in place of the old 120-frame pitched effect. The current `light_area` lasts 24 + 4×12 + 60 = 132 frames. Resume the lit area after the scene only outside a boss room. For death, stop on the initial dim, then start DEATH (10, 80) at the burst on the full death path. Keep the opening retry’s short 24-frame path separate.
3. Set each Boss row’s `song` to BOSS (5 worm), BELL (13), DRAIN (14), MOTH (15), FINAL (6 Snuffer). The engine calls `music_start` once at door lock. Keep the phase warning and all immediate attack tells. The first tick of all five songs attacks on lead, bass and kick. On defeat call `music_stop` and leave music off through the death effect, payout and the rest of the room. Only start the destination song after leaving, even when both rooms share a region. The Snuffer transitions into the scripted ending.
4. Leave the immediate 23-frame world warning at `snuf_snuffs_you`. Replace `music_stop` in `snuf_blackout` with `music_blackout` (18). This plays a silent bar and stays silent until called. In the four-reveal loop replace each `say_great_lamp` with A = k (0 Rootwell, 1 Belfry, 2 Cistern, 3 Mothwood), CALL `music_answer` just before the first palette write. No waits added. Attacks at 0, 6 and 12 frames follow flame, glow and lamp. The first three answers run 48 frames each within 18 + 36 + 10 = 64. The last runs 96 within 18 + 36 + 44 = 98. The demo allows 96 frames for the opening black. The actual transfer time can vary. Keep the LAMP start when the room turns white for the last blow. Avoid starting another pitched full-glow tune over it.
5. In the morning sequence start ENDING (16) in place of TITLE. It resolves its first phrase in 384 frames. The existing 16×14 + 150 = 374 frames before totals lead into that cadence. Let it continue under totals. Start CREDITS (17) as the credit page opens. Stop on leaving it and let the next title or area start normally.

## Verification and limits

- The Linux restore on source d7d1e0e reproduced the seven frozen WAVs byte for byte, including the rejected old fight comparison. [Checksums](proof/linux.sha256). The six approved album tracks use those area masters. The current player has the same 96 packed bars, tempi and instruments. Its new register timing changes PCM relative to the historical cartridges. Only track 15 changed after the second audition. Mono 48 kHz, shared gain, DC removal, no normalization. All 27 Ogg files decoded successfully.
- [Sound proof](proof/score.log). All variants ran through a full return bar or their natural stop with silent output checked after settling. The harness used 864 fixed music bytes, 11,632/16,384 music bank bytes, 11,671 effects bank bytes and 53 shared audio WRAM bytes. Peak observed music tick 2,224 T-cycles, both ticks 3,272 in music playback and 4,096 under stress. Including stress calls the peak was 6,372 of 140,448 T-cycles per double-speed frame.
- All 900 ordered warning pairs started on their request frame and retained priority for the scripted duration under repeated attacks, kills and criticals. The blackout warning survived song start. Isolating the first warning channel in 30 paired runs at one position each put it 2.32–21.95 dB RMS above the backing, median 7.79 dB. These measurements cannot prove perceptual separation, especially for simultaneous tells.
- Private copy of the game at 151aed1 with these sound files, both SFX patches and the two label updates above passed Blood check, 61 tests, 994 bank checks and 74 engine ROM proofs. Packed-room logic reached line 116/154, zero drops. Wickfall and Pepper Pop retained their expected hashes. The standalone harness passed five tests. This does not exercise the eventual combined effects scheduler, new boss call sites, picture sync or a real player's hearing. Recheck those when joining.

## Reproduce outside the repo

Use the original source checkout (d7d1e0e) for SRC if the root sound files have changed. Run from this folder. Blood recursively finds source, so keep the temporary builds separate. The harness main is for the sound cartridge only.

```sh
set -eu
export PATH="$HOME/.blood/bin:$HOME/.wick-py/bin:$PATH"
M=$PWD
SRC=$(git rev-parse --show-toplevel)
WORK=$(mktemp -d)
sh restore.sh "$SRC" "$WORK/sound"
cd "$WORK/sound"
(cd approved && python3 audit.py && python3 stress.py && python3 render.py)
(cd areas && python3 listen.py 2 3)
sha256sum -c "$M/proof/linux.sha256"
cd current
python3 songs.py
blood check && blood test && blood run
python3 verify.py && python3 check_score.py
python3 listen.py 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18
```

Edit **songs.py** for notes and **build.py** for the player generator. Copy the rebuilt **knight_music.blood** back here with source changes. The generator reads the original 512 Deadpan rows from the freshly rebuilt approved ROM. Preserve the approved and areas folders. The older reports under **proof/** describe earlier versions.
