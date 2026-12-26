# Music → effects, version 1

Copy music/knight_music.blood. Emit player in fixed bank, data in one music bank. Tick music first, effects second, once per video frame including hit-stop. No new tick. All five shared names are one-byte WRAM labels.

* mu_chord = index 0..23, C C# D Eb E F F# G Ab A Bb B major, then same order minor. Dominant sevenths use their major triad. mu_pings in bank 0 holds four ascending square pitches per chord. Address = mu_pings + 8*mu_chord + 2*degree, degree 0..3. Two bytes NR13 then NR14 (includes trigger). Fetch afresh at every strike in a phrase. CALL music_ping with A=degree returns B=NR13, C=NR14, clobbers AF DE HL. No hardware write.
* mu_step = 0 on the sixteenth boundary, then 5,4,3,2,1 for Deadpan (6 frames). Use zero to play a queued reward this frame. mu_wait stays compatible, 6,5,4,3,2,1. When mu_wait=0 music is stopped, mu_step=0 for immediate reward fallback. No row before first tick.
* mu_bar = current sixteenth 0..15, downbeat 0. Quarter if (mu_bar & 3)==0. All tracks 4/4. Slower feels use half-time. Sixteenth lengths at most six frames.
* mu_hook = byte offset in fixed mu_hooks. Read four unpacked bytes mu_hooks+mu_hook+[0..3], each degree 0..3. Deadpan is 0 0 1 2. Song ID times four.
* mu_heat = requested 0 calm, 1 fight, 2 chain x4, 3 WICKED. Write any frame after music_start (default 1 for the approved kit). mu_heat_now is the current bar latch. Music filters mu_kit. In the copied SFX player route every song to mu_borrow after effects, remove the old wicked check for drum 5, keep the same mu_instruments table (indices 1..5) and priority checks. Do not add any other drums. For 0, ordinary hats and ghost snares thin out. 1 is the written part. 2 adds hats. 3 adds WICKED hats.
* CALL music_duck once at the actual big reward/hurt onset, not every frame. Fixed bank, preserves BC DE HL, clobbers AF. Brief lead-only dip, never writes channels 1,3,4. No change to bank or allocator. music_lit stays compatible. No new effects-side dependency.
* IDs 0 Crossing, 1 Rootwell, 2 Belfry, 3 Cistern, 4 Mothwood, 5 worm, 6 Snuffer, 7 rest, 8 Great Lamp, 9 ability, 10 death, 11 title, 12 Hall, 13 bell, 14 drain, 15 moth, 16 ending, 17 credits, 18 blackout. IDs above 11 must not index the old fx_song_keys table. For the old fallback, extend its 12 entries by [6,2,3,4,7,1,6].

## Joining

[HANDOFF.md](HANDOFF.md) gives all engine calls and overrides the old transfer notes. All 19 entries are scored. Use area 5 → song 12. Call music_lamps with the count after starting song 0. Call music_blackout at black, then music_answer with A = 0..3 at the four reveals.

mu_stride is internal. Its high bit alternates the low seven bits and one more frame. mu_speed is the actual length of the current row. Use mu_step for rewards.

The ping table starts at MIDI 80 (Ab5). The earlier effects preview began at 79. Check G and Gm rewards when joining. mu_row is the banked routine, mu_step is its WRAM countdown.
