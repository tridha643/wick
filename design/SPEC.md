# Wick: pocket Hollow Knight for GBC — merged spec for the first slice

Decisions are final unless the slice proves them wrong. Numbers are starting points to tune.

## Pillars in the slice
Nail combat with recoil, pogo, soul + Focus heal, geo, bench, death + shade. No map, shop, charms, abilities, bosses yet.

## Controls (no dash)
- D-pad move; Up/Down aim the nail.
- A: jump, variable height (release early = short hop).
- B press: slash immediately (side, or up with Up, or down with Down while airborne).
- Hold B on the ground with no D-pad: Focus starts if B is still held 16 frames after the press; 44-frame channel heals 1 mask for 3 soul pips; repeats every 44 while held and pips remain. Moving, releasing or being hit cancels; spent pips stay spent.
- Up at a bench: rest (heal fully, set respawn, save).

## Tuning (60 fps, 16x16 hero, Wickfall fixed-point = 1/16 px)
- Run ~1.25 px/frame (keep Wickfall acceleration feel); instant-ish stop.
- Jump ~33-40 px apex (Wickfall launch 0xC6 = -58/16, gravity 3/16 held, 7/16 released); fall cap 40/16.
- Coyote 6, jump buffer 6.
- Side slash box: x +12..+30 from player left (mirrored when facing left), y +1..+15. Up: x 0..16, y -14..+2. Down (air only): x 0..16, y +14..+28.
- Swing: active frames 1-5, next swing allowed at 18, 6-frame input buffer. One hit per enemy per swing (store swing id in the enemy slot).
- On enemy hit: enemy knockback 10 px over 5 frames (through wall probes), flash 8 frames, hit-stop 3 (5 on kill), +1 soul pip (max 9; max 6 while a shade exists). Hero recoil 4 px away on side hits.
- Pogo: down-slash connecting with an enemy or spike tile sets vy = -50/16 and forces held-gravity (3/16) until apex regardless of A.
- Hurt: -1 mask, 16 px knockback, 75 i-frames (blink), hit-stop 10. Spikes: -1 mask, then return to last safe ground.
- Masks 4 (max 5 later). Geo: enemies drop 2-5, cache in S5.
- Death: everything freezes, shade spawns where you died holding all geo, geo = 0, save, respawn at bench. Shade = a flyer variant with HP 2 hits that drifts toward you; killing it returns the geo. Dying again before killing it loses that geo for good.

## Enemies in the slice
- Crawler: 2 hits, paces and turns at walls and ledges (Wickfall crawler logic).
- Shade: flyer homing (Wickfall moth logic), 2 hits.

## Slice rooms (one screen = 10x8 cells of 16 px, like Wickfall rooms)
S1 start, one crawler            R:S2
S2 BENCH                         L:S1 R:S3
S3 two crawlers, a ledge         L:S2 R:S4
S4 spike pit, pogo crossing      L:S3 R:S5
S5 four crawlers, geo cache      L:S4

## Engine (from the Opus engine plan; Wickfall labels refer to wick.blood)
- New game files: knight.blood (logic), knight_rooms.blood (rooms as text grids), knight_art.blood (art). Namespace pepper.knight etc. Add to main.blood (writes build/wick-knight.gbc + .sym) and emulator/build.py so it appears on the shelf.
- Flip-screen rooms, fixed records per room: cells + exits (L/R/U/D room ids, 0xFF none) + up to 8 entity spawns. Runtime or build-time autotile (build-time baking like wick_level.blood is fine for 5 rooms; keep the format ready for compact storage later).
- Exits: leaving an edge loads the neighbour and places you on the opposite edge. Transition: short palette fade or a black frame; upload the room by CGB DMA with the screen blank or in VBlank only.
- Enemy slots: 8 x 16 bytes (kind, x, y, dir, hp, timer, state, flash, knock, vy, yfrac, swing, flag, spare).
- HUD on the window layer (WY=128, 2 rows): soul vessel, masks, geo digits.
- Battery save (MBC5+RAM+battery header like wick.blood program()): magic, version, bench room, masks, geo, shade room/x/y/geo, checksum; two alternating copies; save at bench rest and at death.
- Sprites: draw hero and slash first, rotate enemy order each frame, cull off-screen x too.
- Reuse verbatim where possible: memcpy, memzero, lcd_off, draw_rows/send_row, random, probe, clear_block/mark_row, step_right/left, burst, sprite/sprite16, put_digits, dma_code, sound effect routines (copy them; the Wickfall sound code is being rewritten in wick.blood by another agent right now, so do NOT edit wick.blood).

## Fun test for the slice
With no coaching for 10 minutes, a player: chases their shade after the first death; Focuses mid-fight at least twice; pogos a crawler by choice; starts another attempt after S5 or after losing their geo.

## Art direction (study these references)
Reference posters: noah/9.jpg (Little Nightmares II), noah/7.jpg (Darkest Dungeon), noah/10.jpg (Obra Dinn), all next to this folder.
- One warm light in a cold world. The candle's flame, the nail slash and the bench glow are the only warm, bright things on screen. Everything else is cold and dim. Hazards get the one other loud colour: red.
- Small hero, huge props: the background holds oversized silhouettes (chains, a giant keyhole, broken bells, window bars) that make the 16 px candle feel tiny.
- Heavy black ink: rock is near-black, with a thin lit rim only on open edges. No mid-tone noise next to playable edges.
- Shade with ordered (Bayer) dither between two of a palette's four colours, in backgrounds only. Keep it low contrast. Never dither sprites or platform tops.
- Light pool: near the bench and lamps, swap to a warmer background palette via tile attributes.
- Slash: a bold 2-frame crescent, white core with a warm edge, readable at a glance. Flash the nail with a palette sweep when a soul pip fills.
- The hero is an original character: a wax candle with a pin or needle for a nail. Don't copy Hollow Knight's Knight, names, logo or art.
Palette, 0-31 RGB, a starting point:
  Crossing (cold teal): back 2,4,7 / dim 4,8,12 / rock 0,1,2 / rim 12,19,22
  Lamp pool (warm):     back 5,4,5 / dim 12,8,5 / rock 0,1,2 / rim 31,23,9
  Flame: 31,30,20 / 31,20,4 / 24,8,2.  Danger: 28,4,6
