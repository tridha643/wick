# Game Boy & Game Boy Color Action Audio Research — Craft & Fixes for Wick

## Scope & Evidence Provenance

- **What was read externally:** Primary Game Boy hardware specifications (Pan Docs), open-source sound drivers (`hUGEDriver`, `GBT Player`, `CBT-FX`, `VGM2GBSFX`, `DevSound`), full ROM disassemblies of published Nintendo/Capcom GB/GBC action and RPG titles (*The Legend of Zelda: Link's Awakening DX*, *The Legend of Zelda: Oracle of Ages/Seasons*, *Pokémon Crystal*), composer interviews (Kazumi Totaka & Koji Kondo via Shmuplations; Jake Kaufman via Nintendo World Report), tracker guides (GB Studio Central `hUGETracker` / SFX series; LSDj documentation), and soundtrack analyses/catalogs (Ludamusea, VGMPF).
- **What was inspected locally (read-only):** Wick's audio source and design docs (`knight_music.blood`, `knight_sfx.blood`, `knight_sfx_world.blood`, `design/FEEL.md`, `COMBOS.md`, `SOUNDS.md`, `PLUS-SOUNDS.md`, `FEEL-SOUNDS.md`). All Wick timings, volumes, meters, and register writes cited below are measured directly from those files.
- **What was NOT done:** This sub-agent did not listen to rendered WAVs or run the ROM. Every claim about how Wick sounds is **reasoned** from Wick's register writes and score data compared against verified GB/GBC craft.

---

## 1. The Four Channels, SFX Borrowing, and Clean Music Restoration

### What the sources say

- **Hardware constraints ([Pan Docs — Audio Registers](https://gbdev.io/pandocs/Audio_Registers.html), [Pan Docs — Audio Details](https://gbdev.io/pandocs/Audio_details.html)):**
  - The DMG/GBC APU has exactly four monophonic channels:
    - **CH1 (`NR10–NR14`):** Pulse wave (12.5%, 25%, 50%, 75% duty — 25% and 75% sound identical) **with a 128 Hz hardware period sweep (`NR10`)** and 64 Hz volume envelope (`NR12`).
    - **CH2 (`NR21–NR24`):** Pulse wave with envelope, **no sweep**.
    - **CH3 (`NR30–NR34`, Wave RAM `$FF30–$FF3F`):** 32-sample 4-bit custom waveform, 4 output levels (`00` mute, `01` 100%, `10` 50%, `11` 25%), **no envelope** (runs one octave lower than CH1/CH2 at the same divider).
    - **CH4 (`NR41–NR44`):** LFSR noise generator (`NR43` clock shift, divider, and **15-bit white noise vs. 7-bit tonal/metallic mode**) with 64 Hz volume envelope.
  - **Pop/click rule ([Pan Docs — Audio Details](https://gbdev.io/pandocs/Audio_details.html)):** Disabling a DAC, toggling channels in `NR51` (`AUDTERM`), or changing `NR50` (`AUDVOL`) creates a DC-offset jump that the hardware high-pass filter turns into an audible pop. Drivers should silence pulse/noise channels by writing `$08` to `NRx2` (volume 0, envelope up, keeping the DAC on) and retriggering with `$80` in `NRx4`.
  - **Sweep overflow quirk ([Pan Docs — Audio Registers](https://gbdev.io/pandocs/Audio_Registers.html)):** Writing `NR10` in addition mode can shut off CH1 on overflow even when pace is 0; leaving stale `NR10` sweep state behind after an SFX corrupts the next music note.

- **How published Nintendo/Capcom GB/GBC drivers share all 4 channels:**
  - ***The Legend of Zelda: Oracle of Ages / Seasons* ([`oracles-disasm/code/audio.s`](https://github.com/Stewmath/oracles-disasm/blob/master/code/audio.s)):** Uses **8 virtual channels** mapped onto the 4 hardware channels: music uses virtual channels `0` (CH1), `1` (CH2), `4` (CH3), and `6` (CH4); SFX use parallel virtual channels `2` (CH1), `3` (CH2), `5` (CH3), and `7` (CH4). Every sound carries a 4-bit priority in its channel header (`and $f0; swap a; inc a`). While an SFX virtual channel is active, the matching music channel **keeps advancing its sequencer silently** without writing to hardware registers (`@musicSquareChannel` checks `wChannelsEnabled[ch+2]`). When the SFX hits terminator `cmdff`, `@sfxSquareChannel` silences with `$08`, and `@sfxWaveChannel` explicitly **reloads music CH3's waveform into `$FF30–$FF3F` and restores `NR32`**, so the bass returns cleanly on the next row without losing sync. Most everyday SFX steal **only CH1 (`Channel2`) or CH4 (`Channel7`)** — e.g., `menuMove.s` (8 frames on CH1), `damageEnemy.s` (13 frames on CH1), `rupee.s` (15 frames on CH1), `heartBeep.s` (15 frames on CH1), `swordSlash.s` (9 frames on CH4). Link taking damage (`damageLink.s`) steals **CH3 (`Channel5`) for just 4 frames**, leaving both melodies untouched.
  - ***The Legend of Zelda: Link's Awakening DX* ([`LADX-Disassembly/src/code/audio/sfx_entry_point.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx_entry_point.asm), [`sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx.asm), [`constants/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/constants/sfx.asm)):** Splits SFX across three concurrent slots — `JINGLE` (CH1, e.g., enemy hit, menu move, shield ting, jump), `WAVE_SFX` (CH3, e.g., Link hurt, low hearts, rupee, boss hurt), and `NOISE_SFX` (CH4, e.g., sword swings, enemy destroyed, explosions). Multi-channel fanfares (like `BeginJingleTreasureFound`) set bit 7 on `wMusicChannel2.loopCounter` and `wMusicChannel3.loopCounter` to mute music on those channels for the exact fanfare duration, then `res 7` and trigger a wave reload when finished. **CH2 (the primary melody) is left untouched during normal combat SFX.**
  - ***Pokémon Crystal* ([`pokecrystal/audio/engine.asm`](https://github.com/pret/pokecrystal/blob/master/audio/engine.asm)):** Maps music to Channels 1–4 and SFX to Channels 5–8 on the exact same 4 hardware voices. Music ticks normally while an SFX owns a channel; when `sound_ret` ends Channel 5, the driver explicitly zeros `rAUD1SWEEP` (`NR10`) so sweep state never leaks back into music. Low-HP warning (`PlayDanger`) uses CH1 **only when no SFX is active** (`_CheckSFX`).
  - **Published homebrew drivers — `hUGEDriver`, `GBT Player`, `CBT-FX`, `VGM2GBSFX`:**
    - [`hUGEDriver`](https://github.com/SuperDisk/hUGEDriver/blob/master/hUGEDriver.asm) exposes `hUGE_mute_channel(ch, 1/0)` to lock a channel out of the music tick while an SFX owns it; its [README](https://github.com/SuperDisk/hUGEDriver/blob/master/README.md) specifically warns that after borrowing CH3, callers must set `hUGE_current_wave = hUGE_NO_WAVE` so music reloads its waveform on unmute.
    - [`GBT Player`](https://github.com/AntonioND/gbt-player/blob/master/gb/rgbds/rgbds_example/gbt_player.asm) uses a 4-bit `gbt_channels_enabled` mask (`$0F` default) and caches `gbt_channel3_loaded_instrument` (`$FF` to force reload).
    - [`CBT-FX`](https://github.com/coffeevalenbat/CBT-FX/blob/main/README.md) (FX-Hammer driver for GBDK/hUGEDriver) borrows **only CH2 and CH4** via `MUSIC_DRIVER_CH2_OFF/ON` and `MUSIC_DRIVER_CH4_OFF/ON`, must be ticked **after** the music driver so SFX wins the frame, and resets `NR51` if music is mono.
    - [`VGM2GBSFX`](https://github.com/untoxa/VGM2GBSFX/blob/main/README.md) encodes per-frame register bitmasks; Coffee Bat notes in [*Sound Effects and Music in GB Studio 3.1*](https://gbstudiocentral.com/tips/sound-effects-and-music-in-gb-studio-3-1/) that raw VGM exports from trackers often contain stray writes to unused channels that glitch music unless stripped, and notes the rare alternative strategy used by Jeroen Tel on *Warlocked* — restricting in-game music to **CH2 + CH3 only** so CH1 and CH4 are permanently free for SFX — while warning that even then you must compose deliberately for 2 voices rather than leaving holes.
  - **Composer perspective ([Kazumi Totaka & Koji Kondo, *Nintendo Online Monthly* 2001 via Shmuplations](https://shmuplations.com/nintendogamemusic/)):** Totaka explicitly describes trimming music around SFX rather than isolating them blindly: *"you'd write a song, and then have to remove notes one-by-one, to let the sound effects stand-out better."*

### Reasoning & what this means for Wick

Wick currently copied the *Warlocked* channel split (music locked to CH2 + CH3; CH1 + CH4 reserved exclusively for SFX) **without** having the dense 2-voice chiptune craft (fast arps, strong bass, active phrasing) that *Warlocked* needed to survive on two channels. Worse, Wick's `+` lamp-muting strips out half of CH2 and up to 75% of CH3 before the lamp is lit, leaving an empty skeleton playing at low volume (`0x56–0x75`, wave dropping to 25% after 9 frames) while CH1 and CH4 sit silent between bursts of loud (`0xD–0xF`) multi-note SFX.

Switching Wick to **4-channel music with per-channel SFX borrowing** (the *Zelda: Oracles* / *Link's Awakening* / *Pokémon* / `hUGEDriver` model) fixes both problems at once:
- Keep **CH2 = primary melody** and **CH3 = continuous bass** (almost never stolen during gameplay).
- Give **CH1 = harmony / fast arpeggios / counter-melody** and **CH4 = drums** to the music driver by default, and let SFX **borrow CH1 and/or CH4** for **4–18 frames**, keeping the music sequencer advancing silently underneath and handing the channel back on the very next music row (or immediately silencing via `NRx2 = $08; NRx4 = $80` and clearing `NR10 = 0`).
- Because neither the hook (CH2) nor the bass (CH3) is ever interrupted by swings, hits, coins, or warnings, the song never falls apart when combat gets frantic.

---

## 2. Drums on the Noise Channel Alongside Noise Hits

### What the sources say

- **How classic drivers synthesize drums on CH4 without blocking hits:**
  - ***Zelda: Oracle of Ages / Seasons* ([`oracles-disasm/audio/common/noise.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/noise.s), [`mus/boss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/boss.s), [`mus/miniboss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/miniboss.s)):** Keeps a tiny lookup table of 13 noise presets (`NR42` decay + `NR43` polynomial) and builds grooves from **1- to 5-frame bursts** (`vol $8 note $28 $01` + `vol $2 note $27 $05` in `boss.s`; `vol $3 note $52 $04; rest $02` in `miniboss.s`). When Link slashes (`swordSlash.s`, 9 frames on virtual CH7), CH7 overrides music CH6 for 9 frames (~1.5 sixteenth-note rows), and the music drum track resumes seamlessly on the next scheduled hit.
  - ***Pokémon Crystal* ([`pokecrystal/audio/drumkits.asm`](https://github.com/pret/pokecrystal/blob/master/audio/drumkits.asm)):** Builds kits from single-trigger noise notes with fast envelopes (`HiHat1`: vol 8, decay 1, `NR43 = 16` [`$10`]; `Snare1`: vol 12, decay 1, `NR43 = 51` [`$33`]; `Kick1`/`Kick2`: two-step drop, `NR43 = 107` [`$6B`] into `0` with vol 8–10 and decay 1). Because each drum is a tiny transient, CH8 hit SFX (`Sfx_Tackle`: 4+15 ticks, `Sfx_Damage`: 4+1+4+16 ticks) briefly replace 1–2 beats of percussion and hand CH4 right back.
  - **Beatscribe's `hUGETracker` guides ([Lesson 2: Noise Channel](https://gbstudiocentral.com/tips/hugetracker-lesson-2-noise-channel/), [Lesson 3: Duty Channels](https://gbstudiocentral.com/tips/hugetracker-lesson-3-duty-channels/), [Part 6: Subpatterns](https://gbstudiocentral.com/tips/hugetracker-part-6-subpatterns/)):**
    - Recommends building drums first so the groove stays locked to the grid; uses 15-bit white noise for hats/snares and **subpatterns** (frame-by-frame noise pitch drops) for punchy noise kicks.
    - Explicitly highlights **Pulse 1 (`CH1`) hardware-sweep kicks** (*"Notice with instrument 3 (called drum) we are using the sweep function"* — downward `NR10` sweep + fast decay) so a clean, punchy kick can live on CH1 when CH4 is busy with hi-hats or SFX.
  - **LSDj & chiptune practice ([LSDj documentation](https://www.littlesounddj.com/lsd/latest/documentation/), general documented technique in *Shantae* and *Castlevania II: Belmont's Revenge*):** Kicks are built either via rapid downward pitch tables on CH4 (3–5 frames from mid-high snap to low `$54/$64` thud), via CH1 downward hardware sweep, or via short CH3 wave-channel pitch drops (borrowing 2–3 frames of the bass channel on beat 1 before the bass note speaks). Snares use mid-band 15-bit noise (`NR43 ≈ $33–$44`) with fast decay (`C1`/`D1`); closed hi-hats use high-band 15-bit noise (`NR43 ≈ $00–$14`) with decay `1` and short length (`2–3` frames).
  - **Pan Docs LFSR warning ([Pan Docs — Audio Registers, `AUD4POLY`](https://gbdev.io/pandocs/Audio_Registers.html)):** Switching between 15-bit noise (drums/impacts) and 7-bit tonal noise without retriggering CH4 can lock up the LFSR and silence the channel. Always retrigger (`NR44` bit 7) on mode changes.

### Reasoning & what this means for Wick

Right now Wick leaves CH4 completely silent during 95% of combat (multipliers ×1–×8) and only enables a 3-sound drum pattern (`kick`, `snare`, `hat`) at `×9 WICKED` — and then breaks it by indexing on `mu_rows & 3` against 6-, 7-, 9-, and 10-step bars!

In a fast action game, **a hit on CH4 IS a percussion accent** — as long as the drum pattern is running underneath and hits are short (5–9 frames) and clean:
1. Run a real per-song drum track on CH4 during combat (and a light pulse/shaker or kick-hat groove in exploration).
2. Let weapon swings/hits borrow CH4 for 4–9 frames only (`TAIL` drops priority to 2 after the 2–4 frame attack so the next drum hit or next slash can cut the tail cleanly).
3. Keep drum envelopes short (hi-hat 2f, snare 4–5f, kick 4–6f) so drums and noise hits never smear into constant static.
4. Optionally put strong beat-1 kicks on **CH1** via a 3–4 frame `NR10` downward sweep when CH1 isn't playing an SFX, so the downbeat thump survives even while a weapon slash owns CH4.

---

## 3. What Makes a 2- or 3-Voice Tune Hummable and Coherent

### What the sources say

- **Motif economy & reuse ([Kazumi Totaka, Shmuplations](https://shmuplations.com/nintendogamemusic/)):** Totaka emphasizes repeating and varying compact cells: *"I would try to be clever about re-using phrases and patterns as I wrote, making sure that it remained a pleasing and 'listenable' song... how many variations can I create from just this small pattern?"*
- **Concrete structure & numbers from real GB/GBC scores and tracker docs:**
  - ***Zelda: Oracle of Ages / Seasons* ([`mus/overworld.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/overworld.s), [`mus/boss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/boss.s), [`mus/miniboss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/miniboss.s)):**
    - **Motif length:** 2-bar call-and-response motifs (e.g., `overworld.s` Measure 1–2 repeats a 1-bar rhythmic cell `dotted-quarter + triplet eighths` transposed up a minor third before resolving in Measure 3; `boss.s` uses a 2-bar oscillating 5th ostinato `B4–E4–B4–E4–B4` shifted down a semitone to `A#4–F#4` for immediate tension).
    - **Built-in single-channel echo:** `boss.s` literally writes echo into the melody track by dropping volume in half on the tail (`vol $6; note b4 $24; vol $3; note b4 $18`) and repeating short staccato notes 3 frames later at `vol $3` (`note b4 $06; rest $03; vol $3; note b4 $03`).
    - **Articulated wave bass:** Because CH3 has no hardware envelope, `boss.s` and `overworld.s` swap between two waveforms per note (`duty $12` for 4 frames → `duty $17` for 2 frames in `boss.s`; `duty $0e` 4 frames → `duty $0f` 3 frames → `rest $01` in `overworld.s`) to create a punchy plucked bass envelope without dropping into dead silence.
  - ***Castlevania II: Belmont's Revenge* ([Ludamusea analysis](https://ludamusea.com/what-should-castlevanias-music-carry-forward-part-i/), [VGMPF track list](https://www.vgmpf.com/Wiki/index.php/Castlevania_II:_Belmont%27s_Revenge_(GB))):** Hidehiro Funauchi's stage themes (*New Messiah*, *Ripe Seeds*, *Praying Hands*, *Original Sin*) weave a bold, forward-driving lead against an answering counter-melody, active moving bass/arpeggios, and tight percussion, with full song cycles running ~1:10 to ~2:00 per loop (32–48+ bars before repeating).
  - **Tracker & chiptune composition conventions ([Beatscribe `hUGETracker` Lesson 3](https://gbstudiocentral.com/tips/hugetracker-lesson-3-duty-channels/), [Lesson 4: Wave Channel](https://gbstudiocentral.com/tips/hugetracker-lesson-4-wave-channel/), [Lesson 5: Effects](https://gbstudiocentral.com/tips/hugetracker-lesson-5-effects-portamentos-volume-control-and-note-cuts/), [LSDj documentation](https://www.littlesounddj.com/lsd/latest/documentation/), and chiptune composition guides):**
    - **Timbre separation across channels:** Lead at **25% duty** (bright, smooth, cuts through) or **50% duty** (flute-like/hollow); harmony/arpeggio at **12.5% duty** (thin, reedy, stays out of the lead's way); Wave CH3 drawn with sharper harmonics (not a pure soft triangle, which Beatscribe explicitly warns is *"too soft for GB hardware honestly"*).
    - **Fast arpeggios for 1-channel chords:** On monophonic pulse channels, cycling root–3rd–5th (or root–3rd–5th–octave) every **1–3 ticks (20–60 Hz)** via tracker effect `0xy` (hUGETracker/MOD) or LSDj chord command `Cxy`/tables creates a fused chord pad on a single channel (widely used in *Shantae* via Paragon 5 tracker and European/NES-derived GB drivers).
    - **Standard loop and phrase geometry:** Trackers default to **16-step phrases** (LSDj) or **64-row patterns = four 4/4 bars of 16th notes** (`hUGEDriver` `PATTERN_LENGTH EQU 64`). Standard hummable action loops run **16 to 48 bars** (e.g., 4-bar intro + 16-bar A/A' + 8-bar B + 8–16-bar A''/C), built from **2-bar or 4-bar motifs** with antecedent/consequent endings.
    - **Single-channel echo:** Repeating a staccato melody note **2–3 sixteenth-note steps later at ~40–50% volume** fills rests with rhythmic momentum without needing a second melody channel.

### Reasoning & what this means for Wick

Reading `knight_music.blood` explains why Wick's area songs don't feel hummable or coherent:
1. **No harmonic glue:** With only 1 melody voice + 1 bass voice (and no fast arpeggios or chordal CH1 accompaniment), harmony is barely implied — and when `+` strips out 3 of every 4 bass notes before the lamp is lit, even the chord roots vanish for entire bars (e.g., Rootwell phrase A bar 2 has *zero* unlit bass notes: `"+C3. +G3 +E3. +G3"`).
2. **Steps are way too slow for echo or groove:** Area songs run at `mu_speed = 10–16` frames per step (`0.17–0.27 s/step`). Wick's `~` echo flag already exists in the sequencer (`knight_music.blood:167–170`), but at 14–16 frames/step a "2-step echo" lands **half a second later** — sounding like an unrelated slow note rather than a crisp chiptune delay!
3. **Weak, dying bass:** `knight_music.blood:83–91` sets `mu_decay = 63`, drops NR32 from 50% (`0x40` — it doesn't even start at 100% `0x20`!) down to 25% (`0x60`) after just **9 frames**, and kills CH3 completely after 63 frames. That makes the bass a faint puff followed by silence.

---

## 4. How Fast Action Games Keep Energy (Tempo, Rows, Meter, Layering)

### What the sources say

- **Tempo & frames-per-row in real GB/GBC action tracks:**
  - ***Zelda: Oracle of Ages / Seasons* ([`mus/overworld.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/overworld.s), [`mus/boss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/boss.s), [`mus/miniboss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/miniboss.s)):**
    - `overworld.s`: quarter note = `$18` (**24 frames** = 0.402 s → **149 BPM**), 4/4 meter with triplet 8ths (`$08` = 8 frames) driving the heroic march.
    - `miniboss.s`: 16th-note pulse = `$03` (**3 frames** on chromatic lead runs) and 8th-note bass/drum ostinato = `$06` (**6 frames** → quarter note = 24 frames = **149 BPM**, or 12 frames = **298 BPM** cut-time feel), strict 4/4.
    - `boss.s`: 16th-note = `$03` (**3 frames**), 8th-note bass ostinato = `$06` (**6 frames**, split `4f + 2f` waveform pluck), quarter note = `$0c` (12 frames) / half note = `$18` (24 frames), relentless 4/4 drive.
  - **`hUGETracker` & `LSDj` speed standards ([Beatscribe `hUGETracker` Effects Part 2](https://gbstudiocentral.com/tips/hugetracker-effects-part-2-tempo-pattern-break-and-pattern-jump-and-stereo-panning/), [LSDj documentation](https://www.littlesounddj.com/lsd/latest/documentation/)):**
    - `hUGETracker` defaults to `F07` (**7 ticks/row** at 60 Hz → 4 rows/beat = 28 frames/beat ≈ **128 BPM**); `F06` = **6 ticks/row** ≈ **150 BPM**; `F05` = **5 ticks/row** ≈ **180 BPM**; `F08` = **8 ticks/row** ≈ **112 BPM**. Beatscribe notes *"Most songs won't go above F0F"* (15 ticks/row is considered very slow).
    - LSDj's standard groove is **6 ticks per 16th-note step** (scaled by BPM: `LSDj BPM = Desired BPM × TicksPerStep / 6`), with typical action/battle tracks sitting at **130–170 BPM** (16th-note rows every **5–7 frames**).
  - **Action soundtrack range across classic GB/GBC benchmarks:**
    - Driving action platformers (*Castlevania II: Belmont's Revenge*, *Mega Man IV/V*, *Shantae*, *Donkey Kong Land*) overwhelmingly use **4/4** (occasionally driving **6/8** or **12/8**) so the player's jumps, slashes, and enemy rhythms lock onto a predictable pulse; tempos cluster in **125–155 BPM** for stage themes and **150–185 BPM** for bosses.
    - *Metroid II: Return of Samus* (Ryoji Yoshitomi) is the famous deliberate *exception*: it drops tempo and pulse specifically to evoke lonely, oppressive subterranean dread — the opposite of a John Wick / *Dead Cells* combo-action rhythm.
- **Dynamic layering & escalation on GB/GBC:**
  - ***Zelda: Link's Awakening DX* ([`LADX-Disassembly/src/constants/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/constants/sfx.asm)):** Demonstrates both **additive track layering** (`MUSIC_EGG_BALLAD_DEFAULT` through `MUSIC_EGG_BALLAD_ALL`, 7 variants adding instruments progressively) and **combat adrenaline replacement** (`MUSIC_ACTIVE_POWER_UP`, swapping to a faster, high-energy theme when Piece of Power is active).
  - ***Wario Land* series & classic Nintendo urgency cues ([Beatscribe Tempo Guide](https://gbstudiocentral.com/tips/hugetracker-effects-part-2-tempo-pattern-break-and-pattern-jump-and-stereo-panning/)):** Escalate intensity by shifting tempo (`Fxx` stepping down 1 tick/row) or bringing in denser percussion/ostinato layers when a timer or combat state peaks.

### Reasoning & what this means for Wick

Compare Wick's `mu_songs` table (`knight_music.blood:97–105`) directly against GB/GBC action norms:

| Wick Song | `mu_speed` (frames/row) | Steps/bar | Bar duration | Effective feel |
|---|---:|---:|---:|---|
| 0 Crossing | 16 | 8 | 2.14 s | ~112 BPM 8ths (held notes last **1.34 s**!) |
| 1 Rootwell | 13 | 6 | 1.31 s | Odd 6-step crawl |
| 2 Belfry | 12 | 9 | 1.81 s | Slow 9-step drift |
| 3 Cistern | 10 | 10 | 1.67 s | 3+3+2+2 asymmetric 10-step |
| 4 Mothwood | 14 | 7 | 1.64 s | Slow 4+3 asymmetric 7-step |
| 5 BOSS | 6 | 16 | 1.61 s | **~149 BPM 16ths** (actually action speed!) |
| 6 FINAL | 5 | 16 | 1.34 s | **~179 BPM 16ths** (actually action speed!) |

**This is a smoking gun:** Wick's `BOSS` and `FINAL` songs are already at real GB action speeds (`5–6` frames/row, 16 steps/bar = 4/4 at 149–179 BPM), whereas **all five playable area songs** run at `10–16` frames/row in rotating odd meters (6, 7, 9, 10) with sparse long notes and no drums! When a player slashes through a Dead Cells–style room at 60 fps while the music crawls in 7/8 at 14 frames/row — and then hits `×9 WICKED` only to trigger a 4-step drum loop (`mu_rows & 3`) that drifts out of phase with 6-, 7-, 9-, and 10-step bars — the rhythm literally becomes nonsensical.

---

## 5. Hardware Anatomy of Core Action SFX in Well-Loved Games

### What the sources say (exact disassembled register data)

All durations below are at ~59.73 fps (1 frame ≈ 16.7 ms).

#### A. Hit / Slash / Impact
- ***Zelda: Oracle of Ages / Seasons* — `swordSlash.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/swordSlash.s)):**
  - **Channel:** CH4 (Noise, virtual CH7).
  - **Structure:** **9 frames total** — nine 1-frame steps sweeping `NR43` downward (`$47 → $46 → $45 → $44 → $37 → $35 → $27 → $26 → $25`, 15-bit white noise from low-mid to crisp high whoosh) while volume climbs (`$20 → $c0`). Zero pitched notes!
- ***Zelda: Oracle of Ages / Seasons* — `damageEnemy.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/damageEnemy.s)):**
  - **Channel:** CH1 (Square 1, virtual CH2).
  - **Structure:** **13 frames total** — 12.5% duty (`$00`), vol `13`, `NR10 = $81` (upward/steep sweep) on `F4` for **4 frames**; then vol `12`, `G2` for **2 frames**; then vol `14`, `NR10 = $7f` (fast sweep) on `G2` for **7 frames**. Punchy impact via **hardware sweep**, not a melody.
- ***Pokémon Crystal* — `Sfx_Tackle` & `Sfx_Damage` ([`pokecrystal/audio/sfx.asm`](https://github.com/pret/pokecrystal/blob/master/audio/sfx.asm)):**
  - **Channel:** CH4 (Noise, virtual CH8) **only**.
  - **Structure:** `Sfx_Tackle` = 2 noise steps (`4 ticks` vol 15 decay 1 `NR43 = 52 [$34]`, then `15 ticks` vol 15 decay 2 `NR43 = 100 [$64]` — crack into low thud). `Sfx_Damage` = 4 noise steps (`NR43 = $5E → $12 → $32 → $44`, fast attack + crunchy tail).

#### B. Coin / Rupee / Pickup
- ***Zelda: Oracle of Ages / Seasons* — `rupee.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/rupee.s)):**
  - **Channel:** CH1 (Square 1, virtual CH2).
  - **Structure:** **15 frames total** (0.25 s) — 12.5% duty (`$00`), envelope `env $0 $03`, high register **two-note major-6th/fourth leap** `G#7` (2f, vol 13) → 1f rest → `E8` (2f, vol 15) → decaying 2–3f echo bounce (`G#7` vol 9 → `E8` vol 7 → `G#7` vol 4 → `E8` vol 2).
- ***Zelda: Link's Awakening DX* — `WAVE_SFX_RUPEE` ([`LADX-Disassembly/src/code/audio/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx.asm)):**
  - **Channel:** CH3 (Wave) — leaves both square melodies untouched!
  - **Structure:** **12 frames total** (0.20 s) — 6 steps of **2 frames each**, alternating two bright pitches (`$7DA` and `$7EA`), stepping `NR32` down `100% ($20) → 50% ($40) → 25% ($60)` every 2 steps for a sparkling built-in echo.
- ***Pokémon Crystal* — `Sfx_GetCoinFromSlots` & `Sfx_Transaction` ([`pokecrystal/audio/sfx.asm`](https://github.com/pret/pokecrystal/blob/master/audio/sfx.asm)):**
  - **Channel:** CH1 (50% duty, `duty_cycle 2`).
  - **Structure:** `Sfx_GetCoinFromSlots` = **2 notes, 10 ticks total**: `2 ticks` vol 15 decay 1 at `1792` (`$700`, ~512 Hz) → `8 ticks` vol 8 decay 1 at `2016` (`$7E0`, ~4096 Hz — bright octave+ jump). `Sfx_Transaction` adds a 1-tick delayed quieter echo on CH2 (`vol 9 → 10`) for shimmer.

#### C. Hurt / Damage Taken / Error
- ***Zelda: Oracle of Ages / Seasons* — `damageLink.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/damageLink.s)):**
  - **Channel:** CH3 (Wave, virtual CH5) — doesn't even interrupt square melodies!
  - **Structure:** **4 frames active** (`F2` 1f → `C5` 3f with downward pitch shift `$fd` and sweep `$e7`), harsh custom wave `duty $2d`. Short, unmistakable low-to-gritty crunch.
- ***Zelda: Link's Awakening DX* — `WAVE_SFX_LINK_HURT` ([`LADX-Disassembly/src/code/audio/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx.asm)):**
  - **Channel:** CH3 (Wave), loads a dedicated harsh waveform into `$FF30–$FF3F`, runs **5 single-frame pitch-drop steps** with length `$EF` (~17 frames max).
- ***Zelda: Oracle of Ages / Seasons* — `error.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/error.s)) & Pokémon Crystal `Sfx_Wrong` ([`sfx.asm`](https://github.com/pret/pokecrystal/blob/master/audio/sfx.asm)):**
  - **Channel:** CH1 (25% or 75% duty).
  - **Structure:** Low, static/descending **buzzed double-tap**: `error.s` pulses low `D#3` in 2-frame bursts with 1-frame gaps; `Sfx_Wrong` runs a low downward-swept (`pitch_sweep 5, -2`) flat-envelope buzz (`4 ticks` on, `4 ticks` off, `15 ticks` on) with a dissonant lower shadow on CH2.

#### D. Warning / Low Health Alarm
- ***Zelda: Oracle of Ages / Seasons* — `heartBeep.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/heartBeep.s)):**
  - **Channel:** CH1 (50% duty, `duty $02`).
  - **Structure:** **15 frames total** — crisp **octave pair** `B5` (2f, vol 11) → rest (2f) → `B6` (4f, vol 13), repeated once quieter (`B5` 2f vol 9 → rest 2f → `B6` 3f vol 6). Only **two pitches** (an octave), clean 50% duty, unmistakable even over dense music.
- ***Zelda: Link's Awakening DX* — `WAVE_SFX_LOW_HEARTS` ([`LADX-Disassembly/src/code/audio/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx.asm), [`constants/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/constants/sfx.asm)):**
  - **Channel:** CH3 (Wave), two alternating high notes (`$7C0`, `$7E0`), **4 frames each × 2 passes = 16 frames**, stepping `NR32` from 50% to 25%, spaced by `LOW_HEALTH_SFX_PAUSE = $30` (**48 frames** = 0.80 s).
- ***Pokémon Crystal* — `PlayDanger` ([`pokecrystal/audio/engine.asm`](https://github.com/pret/pokecrystal/blob/master/audio/engine.asm)):**
  - **Channel:** CH1, 50% duty (`$80`), `NR12 = $E2`, **two alternating fixed tones** (`DangerSoundHigh` `$750` at frame 0, `DangerSoundLow` at frame 16, 30-frame cycle), **yielding automatically whenever any SFX plays**.

#### E. Menu Cursor / Select
- ***Zelda: Oracle of Ages / Seasons* — `menuMove.s` ([link](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/menuMove.s)):**
  - **Channel:** CH1, 50% duty (`$02`).
  - **Structure:** **8 frames total** — single high tone (`$7A0`, ~1365 Hz) for **3 frames**, followed by a quiet **5-frame echo** at `vol $1`.
- ***Zelda: Link's Awakening DX* — `BeginJingleMoveSelection` ([`LADX-Disassembly/src/code/audio/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx.asm)):**
  - **Channel:** CH1, 50% duty (`NR11 = $9F`, short hardware length), `NR12 = $80` (medium volume, flat), `$7A0` for **2 frames**, then drops `NR12 = $10` (volume 1 echo!) for **8 frames** = **10 frames total**.
- ***Pokémon Crystal* — `Sfx_Menu` ([`pokecrystal/audio/sfx.asm`](https://github.com/pret/pokecrystal/blob/master/audio/sfx.asm)):**
  - **Channel:** CH4 (Noise) — doesn't touch music melodies at all! 2 tiny crisp ticks (`1 tick` `NR43 = $33`, `8 ticks` fast-decay `NR43 = $22`).

### Reasoning & what this means for Wick

Look at the stark contrast between those real GB/GBC SFX and Wick's `knight_sfx.blood` / `knight_sfx_world.blood`:
1. **Wick never uses `NR10` hardware sweep** (`start_pulse` only writes `NR11–NR14`). Every sweep is faked by stepping 3–9 separate notes and retriggering `NR14` (`$80`) on every step — creating choppy pitched arpeggios where smooth physical sweeps belong.
2. **Wick's 30 enemy warnings are atonal 4–9 note melodies** (9–23 frames, arbitrary hardcoded Hz, priority 8, volume `0xE2–0xF2`), and overlapping warnings dump arbitrary 7-bit tonal noise melodies onto CH4 (`trill(hz)`). In *Zelda* and *Pokémon*, warnings are **1–2 pitches or a clean swept chirp** (6–15 frames), instantly readable without competing musically with the soundtrack.
3. **Wick's 16 weapon swings and 16 hits also play discrete multi-note melodies in arbitrary Hz**, and `fx_hit_*` randomly detunes them by ±5% (`952 / 1000 / 1050` millihertz scaling — ~±85 cents!), producing sour out-of-tune notes over the song on every strike. Real GB action games keep swings on **noise** (`swordSlash.s`) and hits on **noise + a short swept transient** (`damageEnemy.s`, `Sfx_Tackle`).
4. **Wick's reward pings use all 7 scale degrees** (`fx_keys` stores full minor/dorian/major scales) and chain 6-tick-delayed multi-note fanfares right inside active fights, producing semitone clashes against chords and cluttering CH1 right when the player needs to hear enemy warnings and weapon impacts.

---

## Ten Changes That Matter Most for Wick (Most Important First)

Keep these sound rules in every revision. a ringing ping on every gain, a low minus sound on every loss, a bag-of-coins sound on spending, 16 distinct weapon sounds, tight enemy sounds, and clear audio feedback with no on-screen status bar.

### 1. Give music all four hardware channels and add per-channel SFX borrowing + clean restore
- **Files:** `knight_music.blood`, `knight_sfx.blood`
- **Concrete change:**
  - Upgrade `knight_music` from 2 voices (`CH2 + CH3`) to **4 voices**: `CH1` (harmony / fast arpeggios / counter-melody), `CH2` (primary melody — **protected during combat**), `CH3` (continuous bass — **protected during combat**), and `CH4` (drums).
  - Add a 4-bit `sfx_mask` (or check `pulse[0] != 0` for CH1 and `noise[0] != 0` for CH4) inside `mu_step` / `music_tick`: while an SFX owns CH1 or CH4, **keep advancing the music sequencer pointers and row counters**, simply skipping hardware register writes (`0x10–0x14` for CH1, `0x20–0x23` for CH4).
  - Tick `music_tick` first, then `sfx_tick` (matching `CBT-FX` / `oracles-disasm` order).
  - When an SFX finishes on CH1 (`tick_pulse` hits terminator `0`), explicitly write `NR10 = 0x00` (clear hardware sweep so it never bleeds into music), silence with `NR12 = 0x08; NR14 = 0x80` (DAC stays on — no pop), and let `music_tick` seamlessly reclaim CH1 on the next music row. Do the same `NR42 = 0x08; NR44 = 0x80` handoff on CH4. (If a big non-combat fanfare ever borrows CH3, reload the 16-byte Wave RAM table and `NR32` on return, matching `oracles-disasm` `@sfxWaveChannel` and `hUGEDriver` `hUGE_NO_WAVE`.)

### 2. Make unlit (`mu_light == 0`) area songs complete; turn the Great Lamp into a layer upgrade, not missing skeleton notes
- **Files:** `knight_music.blood`
- **Concrete change:**
  - Remove `+` flags from all structural bass roots and primary melody notes in songs `0–4` (`Crossing`, `Rootwell`, `Belfry`, `Cistern`, `Mothwood`). Every bar must have a continuous, grooving CH3 bassline and an unbroken CH2 melody from frame 1 of a run.
  - Reassign `mu_light == 1` (after Great Lamp ignition) to an **additive musical reward** instead of unmuting missing essentials: e.g., enable a brighter CH1 upper counter-melody/octave shimmer, switch CH2 lead duty from `50%` (`0x80`) to `25%` (`0x40`) for extra warmth/bite, and add a CH4 offbeat hi-hat/shaker accent.

### 3. Move all five area songs to action-game tempos (`6–8` frames/row) and regular meters (`4/4` or `6/8`), and delete the `mu_rows & 3` drum hack
- **Files:** `knight_music.blood`, `knight_sfx.blood`
- **Concrete change:**
  - Change `mu_songs` speeds for area songs `0–4` from `10–16` frames/row down to **`6–8` frames/row** (16th-note resolution at **112–150 BPM**; keep `BOSS` at `6` frames/row = 149 BPM and `FINAL` at `5` frames/row = 179 BPM).
  - Convert Crossing, Cistern, Belfry, and Mothwood to **4/4** (16 steps per bar, 64-step 4-bar phrases) and keep at most one area (e.g., Rootwell or Belfry) in **driving 6/8** (12 steps per bar) if desired — no 7-step or 10-step exploration meters that fight hack-and-slash rhythm.
  - Delete the `p.load("mu_rows"); p.and(3)` hardcoded 4-step drum trigger in `knight_sfx.blood:295–312`. Drive CH4 drums directly from the song's own 4-channel pattern data (or a per-song bar-aligned drum pattern table) so kick/snare/hat always land on the true downbeat and backbeat.

### 4. Wire `NR10` hardware sweep into `knight_sfx.blood` and replace multi-note atonal SFX (enemy warnings, swings, hits) with short swept/noise gestures
- **Files:** `knight_sfx.blood`, `knight_sfx_world.blood`
- **Concrete change:**
  - Extend the pulse SFX step format in `knight_sfx.blood` to include an **`NR10` sweep byte** (written to `0x10` before `NR11–NR14`; always write `0x00` on non-swept steps and on SFX end). Also allow frequency updates without setting bit 7 (`$80`) on `NR14` when sliding smoothly, avoiding envelope/phase click chatter.
  - **Enemy & boss warnings (30 cues in `knight_sfx_world.blood`):** Replace the 4–9 note arbitrary-Hz melodies (currently 9–23 frames) with **"tight" 6–12 frame iconic tells** built from **1–2 pitches + `NR10` sweep + distinct rhythm/duty** (e.g., rapid upward chirp for flyers/divers, tight double-blip octave for shields/gunners, heavy downward sweep for slams/chargers — following *Oracles* `heartBeep.s`'s 2-pitch clarity). Differentiate the 13 creatures and 17 boss tells by **rhythm (single / double / triple pulse), sweep direction (up / down / flat), duty (12.5% / 25% / 50%), and register (low / mid / high)** — never by playing a 6-note unrelated melody over the BGM.
  - Replace the second-warning `trill(hz)` 7-bit tonal noise melody fallback with a **tight 2-tap crisp metallic/short-noise tick** (`NR43` with bit 3 set, 2–3 frames per tap, 8–10 frames total) that always retriggers `NR44 = $80` (avoiding Pan Docs' LFSR lockup).

### 5. Rebalance music vs. SFX gain, fix CH3 bass decay, and remove the `NR51` pop in `fx_last`
- **Files:** `knight_music.blood`, `knight_sfx.blood`
- **Concrete change:**
  - **Music levels:** Raise CH2 lead envelope in `mu_songs` from `0x56–0x75` to **`0x94–0xA5`** (volume 9–10); put CH1 harmony/arps at **`0x53–0x73`** (volume 5–7) so it sits cleanly underneath CH2.
  - **CH3 bass envelope:** Stop starting CH3 at 50% (`0x40`) and dropping to 25% (`0x60`) after 9 frames. Start accented bass notes at **100% (`0x20`)** or **50% (`0x40`)**, hold for the full note duration (or swap between a bright attack waveform and a rounder sustain waveform after 3–4 frames, matching *Zelda: Oracles* `mus/boss.s` `duty $12 → $17`), and damp cleanly on rests (`-`). Use a bright saw-triangle or slightly gritty custom waveform in `$FF30–$FF3F` so bass stays audible on small speakers.
  - **SFX levels:** Pull frequent combat/movement SFX (swings, hits, footsteps, wax ticks) down to **`0x71–0xA1`**, reserving **`0xC1–0xF2`** exclusively for high-priority events (hurt, death, enemy warnings, tough kills, finishers).
  - **Fix `fx_last` hardware pop (`knight_sfx.blood:269–276`):** Stop writing `0x00` to `NR51` (`0x25`) for 4 frames (Pan Docs documents that toggling `NR51` causes a DC pop). Achieve the dramatic 4-frame silence cut cleanly by writing `NR12 = 0x08; NR14 = 0x80`, `NR22 = 0x08; NR24 = 0x80`, `NR32 = 0x00`, `NR42 = 0x08; NR44 = 0x80` (keeping DACs and `NR51` untouched) and pausing `music_tick` for those 4 frames.

### 6. Run continuous short-envelope drums on CH4 during combat that yield cleanly to noise hits
- **Files:** `knight_music.blood`, `knight_sfx.blood`
- **Concrete change:**
  - Build a tight 4-piece CH4 drum kit modeled on `pokecrystal/audio/drumkits.asm` and `oracles-disasm/audio/common/noise.s`:
    - **Closed hi-hat:** 2 frames, `NR42 = 0x51–0x61`, `NR43 = 0x10` or `0x14` (15-bit high hiss).
    - **Snare:** 4–5 frames, `NR42 = 0xA1–0xB1`, `NR43 = 0x33` → `0x34` (15-bit mid snap).
    - **Noise kick:** 4–5 frames, `NR42 = 0xB1`, 2-step drop `NR43 = 0x54` (1f) → `0x64` (3f).
    - **Optional CH1 sweep-kick:** 3–4 frames on beat 1 when CH1 is idle, `NR10 = 0x1E` (downward sweep), `NR11 = 0x80`, `NR12 = 0xB1`, low start pitch (~180 Hz plunging to ~60 Hz).
  - Keep drum priority at `1` (just like existing `fx_kick`/`fx_snare`/`fx_hat`), so any weapon swing (`2`), hit (`4`), kill (`6`), or hurt (`9`) immediately borrows CH4 for 4–9 frames and drops back to music drums automatically on the very next drum row.

### 7. Replace `×9`-only drums with progressive 4-stage combat layering
- **Files:** `knight_music.blood`, `knight_sfx.blood`
- **Concrete change:**
  - Replace the single `wicked` boolean with a 2-bit **`mu_heat` (0–3)** intensity byte updated by room/chain state:
    - **`0` (Exploration / safe room):** CH2 melody + CH3 bass + sparse CH1 harmony/echo (no drums or minimal soft hat).
    - **`1` (In combat / `×1–×3`):** Add baseline CH4 kick-snare-hat groove on beats 1–4.
    - **`2` (`×4 LIT` to `×8 BLAZING`):** Upgrade CH4 to 16th-note driving hats/ghost snares + denser CH1 fast arpeggios.
    - **`3` (`×9 WICKED`):** Add CH1 beat-1 sweep-kicks / syncopated stabs and optionally trim `mu_speed` by 1 tick (e.g., `7 → 6` frames/row, capped at `5`) for an immediate adrenaline surge until the chain drops.

### 8. Restrict all gain/kill/wax/reward pings to the song's pentatonic scale and cap combat reward cues to 4–12 frames
- **Files:** `knight_sfx.blood`
- **Concrete change:**
  - Change `fx_keys` in `knight_sfx.blood:395–417` from 7-note diatonic scales (`[0, 2, 3, 5, 7, 8, 10, 12]`) to **5-note pentatonic scales** (`minor_pent = [0, 3, 5, 7, 10, 12, 15, 17]`, `major_pent = [0, 2, 4, 7, 9, 12, 14, 16]`). Eliminating the 2nd and 6th in minor (and 4th/7th in major) removes almost all harsh minor-2nd clashes regardless of what chord the song is currently playing.
  - Keep the settled **ringing ping on every gain**, but tighten durations to match *Zelda: Oracles* (`rupee.s` 15f, `gainHeart.s` 3f) and *Link's Awakening* (`WAVE_SFX_RUPEE` 12f):
    - **Wax drop (`wax_note`):** 4–5 frames total (1f bright 12.5% attack + 3–4f fast-decay ring, rising through pentatonic degrees above 1 kHz).
    - **Kill ping (`kill_note` / `chain_note`):** 6–9 frames total (`TAIL` on frame 4 so rapid multi-kills never clog CH1).
    - **Combat combos / style words (`combo_s/m/l`, `warm`..`wicked`, weapon signatures):** Cap at **8–14 frames** (2–3 crisp rising pentatonic notes + optional 3f noise sparkle), dropping the 6-tick delayed queue stack when another kill or warning arrives. Reserve long multi-bar fanfares (30–60+ frames) strictly for non-combat stops (`clear`, `grade`, `payout`, `great_lamp`, `upgrade`).

### 9. Rebuild the 16 weapons, hurt/loss ("minus"), bag-of-coins ("spend"), and menu cues around distinct, non-melodic hardware signatures
- **Files:** `knight_sfx.blood`, `knight_sfx_world.blood`
- **Concrete change:**
  - **16 Weapons (`fx_*` & `fx_hit_*`):** Preserve all 16 distinct weapon identities, but remove the random `952 / 1000 / 1050` (±5%) pitch-detuning table in `fx_pitch` (which makes hits sound like sour wrong notes) and strip multi-note melodies out of swings/hits. Differentiate all 16 by **hardware recipe** in **4–9 frames total**:
    - *Light blades / needles / scissors (`cut`, `twins`, `scissors`, `needle`):* 15-bit high-band noise slash (`NR43 = $13–$35`) + 1–2 frame metallic 12.5% CH1 click or fast upward/downward `NR10` nick.
    - *Guns / projectiles (`shot`, `scatter`, `mines`, `jet`):* CH4 blast/stream (`NR43 = $24–$64`) + tight downward `NR10` CH1 punch (1–4 frames; `jet` stays pure CH4 noise).
    - *Heavy / blunt / bell (`hammer`, `cap`, `spear`, `whip`, `hook`, `gob`, `halo`, `swarm`):* Distinct `NR10` sweep curves (steep plunge for `hammer`/`cap`, upward-then-downward for `gob`/`hook`, whipcrack gap + `$13` snap on CH4 for `whip`, 7-bit buzz pulse for `swarm`, single octave ring for `halo`/`hammer` clapper).
  - **Hurt & loss (settled low minus sound):** Build `hurt` as a **10–12 frame** low downward `NR10` sweep on CH1 (`50%` duty, ~360 Hz → ~95 Hz, `NR12 = 0xE2`) + gritty 7-bit CH4 crunch (`NR43 = $2D → $3F`, 8f). Build `chain_lost` as a crisp **9-frame** falling minor-second/tritone pair on CH1 (`260 Hz → 155 Hz`) with a soft dull noise drop — clearly low, clearly negative, never overlapping awkwardly.
  - **Spend (settled bag of coins):** Keep the 3 price bands (`14 / 24 / 36` frames) and two alternating variants, using **high pentatonic 12.5% duty coins** (`>1.2 kHz`, 2–3 frames per clink with varied 1–3 frame gaps) + a tight CH4 leather-pouch thud (`NR43 = $54 → $64`, 4f) + one final settled coin ping.
  - **Menus (`move` / `choose` / `refuse`):** Keep `move` to **4–6 frames** (one clean high blip + 2–3f quiet `vol 1` echo like *Oracles* `menuMove.s` / *LADX* `BeginJingleMoveSelection`, or a crisp CH4 click like *Pokémon* `Sfx_Menu`), `choose` to a **7–8 frame** rising fifth/octave pair, and `refuse` to an **8–10 frame** low double-buzz (`NR10` slight dip, 25% duty).

### 10. Rewrite area themes around tight 2–4 bar motifs, 16–32 bar loop forms, fast CH1 chord arpeggios, and rhythmic CH2 echoes
- **Files:** `knight_music.blood`
- **Concrete change:**
  - Restructure each area song (`Crossing`, `Rootwell`, `Belfry`, `Cistern`, `Mothwood`) into an explicit **16- or 32-bar loop** (`A A' B A''`, 4 bars per phrase at 16 steps/bar in 4/4) anchored by a **2-bar hook** with stepwise motion and one signature interval leap (4th, 5th, or octave) — immediately hummable within 4 seconds of entering a room.
  - Add a **3-tick or 4-tick chord arpeggiator** (a 1-byte chord mask per row on CH1, e.g., `root / +3 or +4 / +7` semitones cycled every 2–3 frames at `12.5%` duty, volume `0x5x–0x6x`) directly into `music_tick`, giving Wick rich, unmistakable harmony on a single channel at tiny ROM cost.
  - Use Wick's existing `~` echo flag on CH2 **2–3 sixteenth-note steps after staccato melody accents** at half volume (`vol 4–5` vs. `vol 9–10`), matching *Zelda: Oracles* `mus/boss.s` — at `6–8` frames/row, that lands at `12–24` frames (`0.20–0.40 s`), turning `~` from a slow stray note into a real driving chiptune echo.

---

## Primary Sources Index

- Pan Docs — Audio Registers: https://gbdev.io/pandocs/Audio_Registers.html
- Pan Docs — Audio Details (DAC pops, DIV-APU, HPF): https://gbdev.io/pandocs/Audio_details.html
- `hUGEDriver` README & source (`hUGE_mute_channel`, `hUGE_NO_WAVE`): https://github.com/SuperDisk/hUGEDriver/blob/master/README.md and https://github.com/SuperDisk/hUGEDriver/blob/master/hUGEDriver.asm
- `GBT Player` GB docs & source (`gbt_channels_enabled`): https://github.com/AntonioND/gbt-player/blob/master/gb/readme.rst and https://github.com/AntonioND/gbt-player/blob/master/gb/rgbds/rgbds_example/gbt_player.asm
- `CBT-FX` README (FX-Hammer driver, hUGEDriver mute macros): https://github.com/coffeevalenbat/CBT-FX/blob/main/README.md
- `VGM2GBSFX` README: https://github.com/untoxa/VGM2GBSFX/blob/main/README.md
- `DevSound` README: https://github.com/DevEd2/DevSound/blob/master/README.md
- *The Legend of Zelda: Oracle of Ages/Seasons* disassembly (`Stewmath/oracles-disasm`):
  - Audio engine: https://github.com/Stewmath/oracles-disasm/blob/master/code/audio.s
  - Noise drum table: https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/noise.s
  - SFX: [`damageEnemy.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/damageEnemy.s), [`damageLink.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/damageLink.s), [`rupee.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/rupee.s), [`heartBeep.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/heartBeep.s), [`menuMove.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/menuMove.s), [`swordSlash.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/swordSlash.s), [`error.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/sfx/error.s)
  - Music: [`overworld.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/overworld.s), [`boss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/boss.s), [`miniboss.s`](https://github.com/Stewmath/oracles-disasm/blob/master/audio/common/mus/miniboss.s)
- *The Legend of Zelda: Link's Awakening DX* disassembly (`zladx/LADX-Disassembly`):
  - [`src/constants/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/constants/sfx.asm), [`src/code/audio/sfx_entry_point.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx_entry_point.asm), [`src/code/audio/sfx.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/sfx.asm), [`src/code/audio/music_1.asm`](https://github.com/zladx/LADX-Disassembly/blob/master/src/code/audio/music_1.asm)
- *Pokémon Crystal* disassembly (`pret/pokecrystal`):
  - [`audio/engine.asm`](https://github.com/pret/pokecrystal/blob/master/audio/engine.asm), [`audio/sfx.asm`](https://github.com/pret/pokecrystal/blob/master/audio/sfx.asm), [`audio/drumkits.asm`](https://github.com/pret/pokecrystal/blob/master/audio/drumkits.asm)
- Kazumi Totaka & Koji Kondo interview (*Nintendo Online Monthly* 2001, Shmuplations): https://shmuplations.com/nintendogamemusic/
- Jake Kaufman interview (*Nintendo World Report*): https://www.nintendoworldreport.com/interview/28011/nwr-interview-jake-kaufman
- Coffee Bat — *Sound Effects and Music in GB Studio 3.1*: https://gbstudiocentral.com/tips/sound-effects-and-music-in-gb-studio-3-1/
- Beatscribe — `hUGETracker` tutorial series:
  - [Lesson 2: Noise Channel](https://gbstudiocentral.com/tips/hugetracker-lesson-2-noise-channel/)
  - [Lesson 3: Duty Channels](https://gbstudiocentral.com/tips/hugetracker-lesson-3-duty-channels/)
  - [Lesson 4: Wave Channel](https://gbstudiocentral.com/tips/hugetracker-lesson-4-wave-channel/)
  - [Lesson 5: Effects](https://gbstudiocentral.com/tips/hugetracker-lesson-5-effects-portamentos-volume-control-and-note-cuts/)
  - [Effects Part 2: Tempo & Jumps](https://gbstudiocentral.com/tips/hugetracker-effects-part-2-tempo-pattern-break-and-pattern-jump-and-stereo-panning/)
  - [Part 6: Subpatterns](https://gbstudiocentral.com/tips/hugetracker-part-6-subpatterns/)
- Little Sound Dj (LSDj) official documentation archive: https://www.littlesounddj.com/lsd/latest/documentation/
- Ludamusea — *Castlevania II: Belmont's Revenge* analysis: https://ludamusea.com/what-should-castlevanias-music-carry-forward-part-i/
- VGMPF Wiki — [*Castlevania II: Belmont's Revenge (GB)*](https://www.vgmpf.com/Wiki/index.php/Castlevania_II:_Belmont%27s_Revenge_(GB)) and [*Mega Man V (GB)*](https://www.vgmpf.com/Wiki/index.php/Mega_Man_V_(GB))
