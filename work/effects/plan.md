# Let Rootwell play the fight

**[Old effects over Deadpan](rootwell-old.wav) · [New effects over Deadpan](rootwell-new.wav)**

These are the listening pair. Same 20 seconds, same inputs, same song 1 and bar changes. Both measure −23.00 integrated LUFS in the local meter. The only mastering change is a constant gain per file. For a mix decision at the identical raw gain, use [old](gain-old.wav) and [new](gain-new.wav). For the effects on their own use [old dry](fight-old.wav) and [new dry](fight-new.wav).

**Start at 2.54 seconds.** A kill, chain-up, combo and style award become one percussion strike on frame 152 with a single G chord answer four frames later. Three arriving wax beads share one ping. The old version launches the kill, a separate bonus and three ticks. At 4.67 seconds the next rank quotes the opening. The chord changes under the quote. At 11.70 seconds the descending hurt absorbs the chain loss.

[Timing](timing.html) · [Old solo reel](old-reel.wav) · [New solo reel](new-reel.wav) · [All solo timings](solos.tsv) · [Playback proof](run.log)

The game project is untouched. I measured ROM calls, registers and PCM. My audio output was omitted by the tool, so I can't claim I heard these files. The old recognition examples come from the separate blind report and answer key from the first review. I used the individual guesses only. No fresh recognition score is available here.

**Before integrating, fix repeated deaths.** The captured game ROM can repeatedly pay out two dead enemies. Changing the sound alone would hide a gameplay bug. The musical changes follow [the replacement brief](COMBINE.md) and [the shared interface](combined/INTERFACE.md). The first, superseded audition is archived in v1.

## What the game actually asks for

The project was moving during this review. [live.py](v1/live.py) runs a frozen game ROM (omitted from handoff) with its own symbols. SHA-256 starts with 30fecce89538. It injects four enemies every 120 frames in room 1, taps B twice then holds it, for 1,195 frames, about 20 seconds. Only the spawns, positioning, health setup and inputs are scripted. Engine logic issues the sounds. These are deliberately busy cases, not typical play rates.

| Stress case | Effect calls | Peak calls in 60 frames | Starts on individual voices | Frames with a start | Kill calls including last |
|---|---:|---:|---:|---:|---:|
| Spread out | 357 | 29 | 396 | 207 | 23 |
| Two adjacent crawlers | 286 | 22 | 462 | 214 | 193 |
| Same crawlers, ignore breaking bodies in the collision check | 275 | 23 | 343 | 162 | 40 |

The spread case gives **17.85 requests/s, 19.8 voice starts/s and 10.35 frames/s with at least one start**. Six requests can arrive in a frame. Wax accounts for 136 requests, attack 90 and fizzle 36. The old sequencer accepts 98 wax voice starts. A start can be replaced within the frame. Two voices can make one sound. No counter here measures how many events a person perceives.

**Cause of the 193.** In the captured build, the body_meets loop excludes state FLUNG (5) but admits BURST (6). body_hits clears the target state and reduces hits to zero. The actor's next update takes the ordinary death path again. Kill calls start on frames 4, 7, 16, 21, 30 and 35, before any new enemies. The kill count still rose with audio hooks removed. In the diagnostic run I substituted 5 for 6 only in the CPU register at that comparison. The same inputs then produced 30 normal kills and 10 room clears from 40 enemies. Exclude both dead states explicitly, including in aim selection. Preserve SPECIAL (7) for live enemies. Add a check that an actor can pay once per spawn. No collision fix is applied to either audition.

The frozen engine passes its previous kill count as B and increments it after the sound. The sound bank caps B at 8. The design calls for the actual multiplier minus one, which may advance differently. I found no normal calls to the reward, chain or spend entry points in the engine snapshot I inspected. The scripted A/B includes these planned events so it exercises the busier design too. It deliberately avoids the repeated-death bug.

[Probe counts](live.txt) · [Spread requests](range-requests.tsv) · [Spread starts](range-voices.tsv) · [Crowded requests](live-requests.tsv) · [Diagnostic requests](skip-burst-requests.tsv)

## Why the meanings blur

[Inventory](inventory.tsv) decodes the captured test cartridge. It has **227 named script groups** comprising 162 pulse and 162 noise streams. Of the groups, 97 use both voices. That total includes 30 alternate warning trills, 16 kill textures, six bag variants, three drum helpers and legacy effects. The bank exposes 85 world IDs, 19 reward IDs and 16 weapon choices. These overlap. Counting each ID, tuning and internal helper as another sound would inflate the tally.

- **Same script.** World 66 jumps straight to 62. Full glow, heal and relight route through rekindled. World 50 and bead use the same wax counter. Buy is medium spend. Critical goes to ting. The aliases share code even though the 227 stored pulse/noise pairs are individually distinct.
- **Same contour.** First Rootwell kill and first wax both move from 1,049 to 1,170 Hz. The kill changes duty and carries noise. Wax is softer. The medium combo starts on that same 1,049 Hz and climbs through four pitches. The medium bag plays six pitched attacks before its delayed thump and final chink.
- **Same register.** In Rootwell with counters at zero and center hit tuning, 15/30 primary warnings, 6/16 attacks and 17/19 reward scripts touch the 1,049–2,341 Hz kill range. Warnings span 82–1,986 Hz and 9–23 frames. 28/30 warnings and 17/19 rewards use at least three distinct pitches. That counts slides too. The strongest miniature tunes are charger, gunner, jump, Halo, combo tiers, signature spin, style words, upgrade, last-kill cadence and payout. A long Great Lamp ceremony has room to sing. A repeated telegraph doesn't.
- **Weak physical clues.** The blind model called charger a power-up, hammer contact a warning, jump a pickup, wax a menu tick, roll a boss slam, big spend a level-up and the lever a blow. Pin swing and contact differed by just about 0.4 dB RMS over identical windows. Keep hurt's rough fall, death's sinking tail, the single metal clash, the kill's impact and the Great Lamp's ceremonial scale. These guesses still need testing with players.

## Six families

One frame is about 16.74 ms. Channel 1 is pulse, channel 4 is noise. Channels 2 and 3 are left to music. These ranges describe fundamentals and programmed durations in the prototype. Broadband transients and harmonics can cross every range.

| Family | First clue | Register and channel | Usual length |
|---|---|---|---|
| Strike | A swell for the swing, a sharp snare into a kick on contact, a hat and dry after-click for Spark. | 4 only. The actual kit uses 0x54, 0x25, 0x12 and 0x35. No pulse. | 5–7 frames |
| Loss | A short mechanical failure ends with a low knock. A coarse downward buzz means damage. | 4 for the stop, 1 falls 495–104 Hz on hurt. | 5–11 frames, death longer |
| Danger | Two urgent rasps with a two-frame hole. No upward run. | 1 only, narrow duty at 607/683 Hz. The noise voice remains available for contact. | 9 frames for charger, proposed 7–11 across enemies |
| Reward | One bright decaying ring at the next sixteenth. The largest moments answer with Deadpan’s double knock and leap. | 1 only for the pitched answer, 785–2,081 Hz in this fight. The kill drum is immediate on 4. | 4–6 frames, hook occupies 23 |
| Spend | Low pouch knock, irregular metal collisions, low close. | 4 only, alternating short-period metal and the kit's low noise. | 16 frames medium, proposed 12 / 22 small / large |
| World | Air and material motion. Toe-off with a gap before a lift, dry footfall, two quiet cloth contacts on roll. | 4 only, no reward interval. | 3–7 frames in play |

**Every gain gets a ring and every loss gets a low end.** Group credits from one act. A cluster of physical wax drops is one collection. Wax takes a soft, short degree 2. A heal gets a warm, sustained ping, full gets a shorter one, relight opens from narrow to round. A shop debit gets the pouch plus its low stop. A glow debit gets only the low stop. For upgrades, let the bag close before the separate acquisition ring. Change the material or decay on repeats. Keep the direction and timing familiar. Avoid a new tune for a larger number.

[Complete mapping](families.tsv) covers every world ID, all 19 reward IDs, all 227 named scripts including legacy and alternate voices, and all 16 weapons. [Coverage check](mapping.py) fails on missing scripts. The following is the integration policy. The audition implements the core subset.

- **Danger** owns world 0–29, phase, ambush and approaching smoke. Start with the visible wind-up. Keep the first rasp identical. Clip, stretch or roughen the second by attack class. Use one softer rasp for chain expiry warning, low health and flare low. Rate-limit low health as today. Actual rush is a quiet motion cue. A second attacker can roughen the next alarm accent. Do not take noise away from contact.
- **Strike** includes attack, hit, multi, boss hit, stagger, clash, clink, crit and echo. Put the hard transient exactly on the freeze. Multi gives it width, crit adds an edge and echo is a quieter contact at the actual second hit. No pitched bonus for an ordinary hit.
- **Loss** includes hurt, death, expiry, lost chain, spent glow, fizzle, empty and refusal. A broken chain inside damage deepens the same fall. Timeout alone gets the low stop. Fizzle gets wet air above it.
- **Reward** includes kill, tough kill, finisher, last, boss death, room clear, recovery, unlock, pickup, count, chain up and style. Use the actual step for a single keyed ring. Tough deepens the body. Last lengthens the decay into a pause. No extra stamp while threats remain. Reward 0–2 changes the length of the chord answer, 3–10 borrows the signature's own strike, 11 opens the timbre, 12–16 increases the kill ring, 17–18 gets a spaced payout only after combat. Count-up ticks share a window. A grade, boss payout or lamp may have a longer ending once the room is safe.
- **Spend** owns the three shop price bands and world 67. Vary the number and timing of collisions. End each with the same low close. Keep the metal unpitched or too short to form a scale.
- **World** includes locomotion, materials, menu movement and notices before collection. A lever catches, pauses and clicks. A door grinds. A bell has one short material decay. A flare appearing gets a hiss, a collected flare gets a ring. Idle percussion yields immediately.

## Weapon identity

Use the public order in knight_weapons.blood. IDs 1–9 occupy different slots in the old effect table. Translate by name at the old bank boundary only. In particular the old audition calls attack 3 for Spark. New shoot is Spark 8. Signature reward IDs are a separate namespace. Their original order is Pin, Match, Needles, Scissors, Hook, Whip, Hammer, Cap. With the public order the signature lookup by blade ID is [3, 5, 4, 6, 7, 8, 9, 10].

| ID | Weapon | Release | Contact body |
|---:|---|---|---|
| 0 | PIN | thin rising air | sharp nick, tight round punch |
| 1 | NEEDLES | two short cuts | two close teeth on a light tap |
| 2 | MATCH | shaft rasp | wood pop with a brief sizzle |
| 3 | SCISSORS | two blades opening | one dry metal snap |
| 4 | HOOK | unspooling wire | taut click and inward tug |
| 5 | WHIP | silk swell, short gap | narrow crack with little low end |
| 6 | HAMMER | heavy falling air | deep compressed knock, one clapper, no trill |
| 7 | CAP | inward breath | muffled choke, abruptly cut |
| 8 | SPARK | sharp report and casing | compact hollow knock |
| 9 | SCATTER | wide low blast | gravel after one heavy body |
| 10 | GOB | wet release | uneven splat and one smaller drop |
| 11 | NEEDLE | compressed hiss | short piercing pinprick, no sustained whistle |
| 12 | MINES | latch | low double pressure wave |
| 13 | HALO | circulating swish | single rebounding rim |
| 14 | JET | valve opens into a stream | soft, rate-limited sputter |
| 15 | MOTHS | two papery wingbeats | dry flutter choking off |

Carry the first noise transient of that weapon into its kill. Vary a contact's body slightly across repeated strikes. Never detune the warning or the kill step. The table is a design for all sixteen. The rendered proof uses Pin and Spark, plus a generic armored hit. The other weapons weren't rebuilt.

## Resolve the frame, then the musical step

1. On channel 4 choose the strongest physical consequence immediately. Hurt, kill, armored or critical hit, ordinary hit, shot, failure, swing, motion, then an idle drum. Replace the scored drum with the hit. Keep continuous motion quiet and discard incidental footsteps during an impact. At frame 116 the shot and armored hit share one crack while channel 1 warns. At 593 a hit and tough hit make one tough hit.
2. On channel 1 hurt beats danger, danger beats the hook, then kill, then wax. A warning starts immediately even if a hit lands. The second rasp follows the gap without another command. Do not replay a money notification after a warning. Group wax starting within ten frames of the first drop. A chain step, style and combo on a kill belong to that kill. Keep the greatest reward on a grid step. All credits still count.
3. At the first mu_step of zero, read the live mu_chord via music_ping. A plain kill has one answer. Nine multiplier steps use chord degrees 0,0,1,1,1,2,2,2,3 and vary the duration, duty or strength. Four available degrees mean nine strictly ascending notes are impossible within one chord. A harmonic change can lower absolute pitch. Preserve harmony. Only wax uses the short, soft fixed degree 2 as its default.
4. A major style crossing takes the hook instead of stacking it on a normal kill ring. In this proof, styled ×4 and ×9 and the standalone combo illustrate that rule. Read the four degrees from mu_hooks using mu_hook, one per sixteenth, refreshing harmony on every note. A production finisher, room clear or signature should use that same path. Frames 282, 288, 294 and 300 demonstrate the change from D minor into A minor. Each note is legal in its own bar. The new mix calls music_duck once per quote and hurt at 282, 630, 699 and 1008.
5. Music owns the arrangement. The same requested heat runs on both sides. The actual bar latch changes at frames 288, 672, 768 and 1056. The test begins in fight mode, crosses ×4, hits WICKED and falls back on damage. Channels 2 and 3 stay with the lead and bass. The old WICKED drum path is bypassed in this shared player.

## Proof from the paired renders

The immutable [event list](events.tsv) contains 197 requests, 9.85/s, peaking at 17 in a rolling 60 frames. It includes 15 kills, 45 airborne wax pickups, eight warnings, five crits, chain loss and same-frame conflicts. New and old use the same captured double-speed ROM, song 1 dark, 48 kHz mono, 16-bit PCM, 960,000 samples each. Old uses the existing effect entry points. New appends private scripts in memory using the same sequencer and live fixed-bank pitch routine. The harness resolves calls in Python from the actual song clock. The production game has no new dispatcher or data.

| Metric | Old | New |
|---|---:|---:|
| Individual voice starts | 234 | 152 |
| Frames with a start, per second | 7.65 | 7.00 |
| Peak such frames in 60 frames | 11 | 12 |
| Nonzero pulse writes | 397 | 88 |
| Effect pulse occupied | 738 / 1,195 | 236 / 1,195 |
| Effect noise occupied | 438 / 1,195 | 482 / 1,195 |
| Both occupied | 362 / 1,195 | 117 / 1,195 |
| Either occupied | 814 / 1,195 | 601 / 1,195 |
| Same-gain integrated loudness | −21.06 LUFS | −23.95 LUFS |
| Matched integrated loudness | −23.00 LUFS | −23.00 LUFS |
| Matched peak | −6.05 dBFS | −5.56 dBFS |

The main gain is room for the song's inner voice. Peak onset density actually rises by one because the drum and its answer can begin on separate frames. Noise gets busier. Occupancy counts active scripts with a nonzero initial envelope at frame end. It excludes the music's borrowed notes and doesn't model the instantaneous decay level. RMS and peak use PCM. Loudness uses local 48 kHz K weighting and gated 400 ms windows with 100 ms hops. Different raw loudness required different playback gains. No compression or limiting.

- **36/36 reward notes** match the exact NR13/NR14 pair in the current chord at mu_step zero. This includes 12 ordinary kill answers, three four-note quotes and 12 collection pings. Three overlapping collection groups share a note of the quote. The first note waits 0–5 frames. Across notes the mean offset from their intended subdivision is 2.33 frames. Each hook continuation is six frames after the preceding note.
- **42 impact requests across 41 frames** all have a contact on that frame. **8/8 alarms** begin immediately. Every requested shot and swing has an immediate noise onset, including collisions where a more important strike owns that onset. All five strike scripts use only the kit's four noise settings. The reward and warning fundamental ranges don't intersect here. Their harmonics can still mask one another.
- **1,196/1,196 sampled states per pass** match the corresponding music-only control for the lead and bass registers and the tracked sequencer state. The new control includes precisely the same four intentional lead dips. No routing dropouts. Muting music and disabling idle borrowing yields identical effect event traces. The exported WAVs trim the last partial frame to exactly 20 seconds.
- The 800 ms solo windows show swing to hit separation growing from about 0.4 dB to 7.7 dB. Roll goes from 20 frames to 7. Spend goes from 30 to 16. Charger goes from 17 to 9. Wax occupies five frames. The bag, jump, empty and roll are the riskiest blind guesses because they share noise with other actions.

[Original trace](old-trace.tsv) · [Replacement trace](new-trace.tsv) · [Renderer](combined/arrange.py) · [Checks](combined/check_outputs.py)

## What the reference games teach

I found no defensible published number of sound families for these games. Six is a proposal for Wick. The following observations have narrower evidence than a claimed recipe for every game.

- **Dead Cells.** Sébastien Bernard describes the critical impact sound, one frame of freeze, slowdown and visible spray working together. Make physical contact unmistakable before any musical answer. [Developer interview on weapon feel](https://www.gamedeveloper.com/design/designing-each-of-the-50-weapons-in-i-dead-cells-i-to-feel-distinctive)
- **Hades.** Darren Korb discusses immersion, player feedback and satisfaction, plus moving other parts aside for the most important information. His three purposes are useful checks on a cue. They aren't a bank inventory. [Gameplay interview and transcript](https://lawson.media/shows/gameplay/episodes/hades-game-music-sound-design-darren-korb-supergiant-games)
- **Hollow Knight.** Christopher Larkin recorded his play, aligned effects with animation and used the legibility of enemy moves to decide timing. Start Wick's alarm on the visible tell and keep it distinct from the impact. [Larkin interview](https://indiegamefans.com/soundtrack-spotlight-hollow-knight/)
- **Downwell.** Moppin describes matching lo-fi sound to the graphics. A sound designer's contemporary assessment credits the crunchy feedback with supporting fast shoot/jump decisions. Preserve a distinct crack even when a shot shares the same control as a swing. [Creator interview](https://medium.com/%40zarawesome/creator-interview-probability-0-downwell-d80c78559358) · [Designing Sound analysis](https://designingsound.org/2016/01/our-favorite-sounds-of-2015/)
- **Shovel Knight.** Yacht Club explains that it layered effects over the music, avoiding the dropouts of old NES channel stealing. Its music also had VRC6 expansion voices. Wick has to choose which two parts can give way. Keep lead and bass continuous. [Yacht Club's technical account](https://www.yachtclubgames.com/blog/breaking-the-nes/)
- **Game Boy.** Hip Tanaka stresses testing relative levels together. Manfred Linzner describes how builds containing music and effects improved the result. Pokémon Gold's audio engine has an explicit priority switch capable of silencing music during effects. That is evidence for deliberate arbitration, not a reason to mute Deadpan. [Tanaka interview](https://www.videogameschronicle.com/features/interviews/the-original-game-boy-sounds-the-best-a-very-nerdy-conversation-with-legendary-nintendo-composer-hip-tanaka/) · [Game Boy development interview](https://gbstudiocentral.com/interviews/making-game-boy-music-during-its-heyday/) · [Gold engine, lines 136–155](https://github.com/pret/pokegold/blob/master/audio/engine.asm#L136-L155)
- **Repetition.** Gaetan Troutet's guest lecture discusses related cues, restraint and exhausting the player through repeated triggering. A quiet currency answer per cluster and one reused attack shape are hypotheses worth testing after long play. No source or measurement establishes thousandth-play comfort. [Lecture report](https://blogs.napier.ac.uk/sounddesign/2026/04/20/gaetan-troutet-game-audio-sound-design/)

## Reproduce and judge

Follow [HANDOFF.md](HANDOFF.md) for Linux commands. The two extra same-gain mixes are regenerated by run.sh. The combined test cartridge SHA-256 begins 494827ece201. Only song 1 is in scope.

The reels give 625 ms to each of swing, hit, tough-hit, kill-1, hurt, warning, jump, land, roll, shoot, empty, wax, spend and combo. [New](new/) and [old](old/) contain 23 isolated WAVs each, including kill-1 through kill-9 and refused. Tough-hit uses old world 30, a nonlethal boss contact, rather than the old tough-kill function. Spend uses the medium bag. Combo uses the old medium award.

The most important remaining check is a fresh blind pass. Ask for action and valence before revealing the labels. Target at least 12 of the 14 correct, with zero warnings called positive. In the mixed version ask the listener to tap danger without the event list and judge whether the song stays intact. The eight tell inputs are at 1.94, 4.09, 6.45, 9.88, 11.39, 12.79, 16.26 and 18.57 seconds. Keep the timing key out of the blind folder. Speaker playback, masking, fatigue, blind recognition and the runtime cost of an on-cartridge resolver remain unverified.
