# Wick world sounds

Emit `pepper.knight_sfx_world.player(mut p)` in bank zero after `pepper.knight_sfx.player(mut p)`. Emit `pepper.knight_sfx_world.data(mut p)` immediately after `pepper.knight_sfx.data(mut p)` in the same switchable bank. Zero WRAM at boot. The existing `sfx_tick` advances everything once per frame, including during hit-stop.

Call `sfx_world` with ID in A and the current ROM bank in C. BC and the selected bank survive. AF, DE and HL are scratch. IDs above 84 return without starting a sound.

- Start creature calls 0–12 with their tell, at least 18 frames before contact or 24 for tough ones. Start boss calls 13–29 at least 24 frames ahead.
- ID 49 lasts 120 frames. Stop the previous music at ignition, then start the area's song and call `music_lit` after 120 ticks. [Hear the transition](mix-lamp.wav).
- Call ID 50 per wax pickup. Gaps shorter than 40 ticks advance the pitch, capped at eight notes in the active song’s scale. The existing sfx_bead call does the same. [Hear a chain and reset](wax-chain.wav).
- Call ID 60 each frame while health is low. It waits for an idle pulse voice and plays at most once per 120 ticks.
- Play 71 at spawn and 72–76 on collection, in flare order. Play 77 at 120 and 60 frames remaining, 78 on expiry or early loss, and 79 for an uncollected flare fading. When a kill is playing, 77 and 78 retry eight frames later. [Hear all five in a fight](mix-flares.wav).
- Play 80 while forging, then 81 on choosing a temper. Play 82 for oil and 83 for a permanent upgrade. [Hear the forge](forge-temper.wav).
- Call 84 on Echo’s second strike, 12 frames after the critical. [Hear the pair](echo-strike.wav).

## Priorities

Higher numbers win independently on each channel. An equal priority retriggers. A marked decay step drops to 2. When a warning owns channel 1, a second warning plays its own rhythm and pitch contour on short-period noise. A third simultaneous warning can replace that second one. A hurt or death can interrupt a warning. Music stays on channels 2 and 3.

| Priority | Cues |
|---:|---|
| 10 | Hero or boss death |
| 9 | Hero hurt |
| 8 | Creature and boss attack warnings |
| 7 | Last kill, finisher, phase, Great Lamp, ability, permanent upgrade |
| 6 | Kills, tough kills, clash, stagger, ambush, clear, bell, rest, flare spawn and five pickups, temper |
| 5 | Critical, chain step, style, point count finish, flare running low, heal, shut, smoke back, weapon taken, title start, flare end, forge, Echo |
| 4 | Weapon and boss impacts, health recovered, open, wall, weapon drop, multi-hit, chain lost, oil |
| 3 | Wax, chain low, point count, Pin combo end, lever, web, burn, bounce, smoke near, glow full, buy |
| 2 | Weapon swings, rolls, wings, dash, cling, water, empty, choose, refuse, outfit, interruptible tails |
| 1 | Jump, land, ready, heartbeat, move, page, healing buildup, floor flare fading |

## PyBoy renders

These are scripted fights in a sound test ROM. They use real weapon, music and warning routines at a common gain, in 48 kHz mono. Listen to [creatures over Rootwell](mix-creatures.wav), [bosses over the boss theme](mix-bosses.wav), and [pairs over the final theme](mix-double.wav). The first two follow ID order. The last pairs ID n with (n + 8) mod 30, starting at 0.

[Combat previews and entry points](../feel/index.md) cover the scoring and kill calls. With the player, music, and all effects, sound uses 857 fixed bytes, 14,146 of 16,384 banked bytes and 40 WRAM bytes. Across the stress fights the peak tick cost was 2,276 T-cycles and the peak tick plus triggers was 3,916. Forcing timers due together reached 3,660 on the tick alone. Measurements exclude the music tick.

## IDs

Channel is the default voice. A second warning uses 4. Frames include any gaps and interruptible decay.

| ID | WAV | Priority | Channel | Frames |
|---:|---|---:|---|---:|
| 0 | [crawler](00-crawler.wav) | 8 | 1 | 12 |
| 1 | [fly](01-fly.wav) | 8 | 1 | 9 |
| 2 | [hopper](02-hopper.wav) | 8 | 1 | 12 |
| 3 | [charger](03-charger.wav) | 8 | 1 | 17 |
| 4 | [spitter](04-spitter.wav) | 8 | 1 | 12 |
| 5 | [shield](05-shield.wav) | 8 | 1 | 12 |
| 6 | [wisp](06-wisp.wav) | 8 | 1 | 16 |
| 7 | [diver](07-diver.wav) | 8 | 1 | 11 |
| 8 | [lunger](08-lunger.wav) | 8 | 1 | 14 |
| 9 | [dropper](09-dropper.wav) | 8 | 1 | 14 |
| 10 | [acolyte](10-acolyte.wav) | 8 | 1 | 14 |
| 11 | [gunner](11-gunner.wav) | 8 | 1 | 10 |
| 12 | [ringer](12-ringer.wav) | 8 | 1 | 18 |
| 13 | [worm burst](13-worm_burst.wav) | 8 | 1 | 19 |
| 14 | [worm sweep](14-worm_sweep.wav) | 8 | 1 | 20 |
| 15 | [thorn rain](15-thorn_rain.wav) | 8 | 1 | 19 |
| 16 | [bell swing](16-bell_swing.wav) | 8 | 1 | 20 |
| 17 | [bell slam](17-bell_slam.wav) | 8 | 1 | 20 |
| 18 | [call flies](18-call_flies.wav) | 8 | 1 | 21 |
| 19 | [arm sweep](19-arm_sweep.wav) | 8 | 1 | 19 |
| 20 | [arm slam](20-arm_slam.wav) | 8 | 1 | 18 |
| 21 | [inhale](21-inhale.wav) | 8 | 1 | 21 |
| 22 | [moth dive](22-moth_dive.wav) | 8 | 1 | 19 |
| 23 | [dust](23-dust.wav) | 8 | 1 | 21 |
| 24 | [wings push](24-wings_push.wav) | 8 | 1 | 22 |
| 25 | [cap slam](25-cap_slam.wav) | 8 | 1 | 21 |
| 26 | [clap](26-clap.wav) | 8 | 1 | 21 |
| 27 | [mimic](27-mimic.wav) | 8 | 1 | 19 |
| 28 | [snuff](28-snuff.wav) | 8 | 1 | 21 |
| 29 | [blackout](29-blackout.wav) | 8 | 1 | 23 |
| 30 | [boss hit](30-boss_hit.wav) | 4 | 1+4 | 6 |
| 31 | [stagger](31-stagger.wav) | 6 | 1+4 | 22 |
| 32 | [phase](32-phase.wav) | 7 | 1+4 | 44 |
| 33 | [boss death](33-boss_death.wav) | 10 | 1+4 | 121 |
| 34 | [slam](34-slam.wav) | 5 | 1+4 | 16 |
| 35 | [open](35-open.wav) | 4 | 1+4 | 12 |
| 36 | [ambush](36-ambush.wav) | 6 | 1+4 | 26 |
| 37 | [clear](37-clear.wav) | 6 | 1 | 30 |
| 38 | [wall](38-wall.wav) | 4 | 4 | 15 |
| 39 | [bell](39-bell.wav) | 6 | 1+4 | 40 |
| 40 | [lever](40-lever.wav) | 3 | 1+4 | 11 |
| 41 | [splash](41-splash.wav) | 2 | 1+4 | 14 |
| 42 | [surface](42-surface.wav) | 2 | 1+4 | 10 |
| 43 | [web](43-web.wav) | 3 | 1+4 | 14 |
| 44 | [burn](44-burn.wav) | 3 | 4 | 17 |
| 45 | [bounce](45-bounce.wav) | 3 | 1+4 | 10 |
| 46 | [smoke near](46-smoke_near.wav) | 3 | 1+4 | 25 |
| 47 | [smoke back](47-smoke_back.wav) | 5 | 4 | 14 |
| 48 | [rest](48-rest.wav) | 6 | 1+4 | 24 |
| 49 | [great lamp](49-great_lamp.wav) | 7 | 1+4 | 120 |
| 50 | [wax](50-wax.wav) | 3 | 1 | 4 |
| 51 | [drop](51-drop.wav) | 4 | 1+4 | 13 |
| 52 | [weapon](52-weapon.wav) | 5 | 1+4 | 12 |
| 53 | [ability](53-ability.wav) | 7 | 1+4 | 46 |
| 54 | [jump](54-jump.wav) | 1 | 1 | 9 |
| 55 | [land](55-land.wav) | 1 | 4 | 3 |
| 56 | [wings](56-wings.wav) | 2 | 1+4 | 10 |
| 57 | [dash](57-dash.wav) | 2 | 4 | 9 |
| 58 | [cling](58-cling.wav) | 2 | 4 | 8 |
| 59 | [hurt](59-hurt.wav) | 9 | 1+4 | 13 |
| 60 | [low](60-low.wav) | 1 | 1 | 16 |
| 61 | [full](61-full.wav) | 3 | 1 | 10 |
| 62 | [empty](62-empty.wav) | 2 | 1+4 | 5 |
| 63 | [death](63-death.wav) | 10 | 1+4 | 32 |
| 64 | [move](64-move.wav) | 1 | 1 | 3 |
| 65 | [choose](65-choose.wav) | 2 | 1 | 8 |
| 66 | [refuse](66-refuse.wav) | 2 | 1 | 9 |
| 67 | [buy](67-buy.wav) | 3 | 1+4 | 14 |
| 68 | [page](68-page.wav) | 1 | 4 | 7 |
| 69 | [title start](69-title_start.wav) | 5 | 1+4 | 26 |
| 70 | [outfit](70-outfit.wav) | 2 | 1+4 | 8 |
| 71 | [flare appear](71-flare_appear.wav) | 6 | 1+4 | 11 |
| 72 | [wildfire](72-wildfire.wav) | 6 | 1+4 | 15 |
| 73 | [white heat](73-white_heat.wav) | 6 | 1+4 | 16 |
| 74 | [hard wax](74-hard_wax.wav) | 6 | 1+4 | 18 |
| 75 | [quicksilver](75-quicksilver.wav) | 6 | 1+4 | 14 |
| 76 | [magnet](76-magnet.wav) | 6 | 1+4 | 16 |
| 77 | [flare low](77-flare_low.wav) | 5 | 1 | 7 |
| 78 | [flare end](78-flare_end.wav) | 5 | 1+4 | 13 |
| 79 | [flare fade](79-flare_fade.wav) | 1 | 4 | 12 |
| 80 | [forge](80-forge.wav) | 5 | 1+4 | 37 |
| 81 | [temper](81-temper.wav) | 6 | 1+4 | 20 |
| 82 | [oil](82-oil.wav) | 4 | 1+4 | 19 |
| 83 | [upgrade](83-upgrade.wav) | 7 | 1+4 | 52 |
| 84 | [echo](84-echo.wav) | 5 | 1+4 | 7 |
