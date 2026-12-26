# Who does what

Handoff snapshot from 2026-12-26. Where a note says `docs/` or `wick-knight/*.md`, that is `design/` here. Each part's `work/<part>/HANDOFF.md` has its exact state, traps and next three steps.

| Part | Folder | State at the move | Next | Model |
|---|---|---|---|---|
| Engine, joining | `work/engine` | in main and rechecked by the lead: the run, 97 rooms, creatures, weapons, menus, dash, wall grip and kick, map on Select, pictures over fork doors. 99 of 99 proofs | **a song of its own for every boss and for the Hall**, then two lines off the bell's busiest frame (1 dropped frame in the stress test since the wall grip) | Opus |
| Boss proofs, whole run by script | `work/bosses-*`, `work/playthrough` | 64 of 64 boss proofs. **Three whole runs from an empty save to the credits by controller alone** on c03a51c, one replayed by the lead: 15 to 16 minutes each, back in play 91 frames after a death | new routes once all rooms are clear and the wall grip is in: again three seeds, wins and deaths by area, prices | Astra |
| Art | `work/art` | in main: effects, emblems, title, death, dawn, credits, mirror, Crossing with moonlit windows, jump, dash, wall moves. All five outfits are approved (`art/outfits.png`) | implement every pose. The Crossing has 1 background tile left | Opus |
| Creatures | `work/creatures` | finished: all 38 fights cleared, 25/25 answers. File, engine patch and lever patch go in together. Over its time budget in 14 of 182,933 calls (breaking walls and webs) | engine worker joins it; fights end in under 20 s, so try one more wave when balancing | Astra |
| Worm, bell, drain, rig | `work/bosses-early` | finished, in the game, rechecked by the lead: 32 of 32 boss proofs | set `WHOLE` to 4 when damage moves to quarters, recheck times with real weapons | Opus 5.6 |
| Moth, Snuffer, ending | `work/bosses-late` | finished, in the game, rechecked by the lead: 32 of 32 proofs. Snuffer is 2 lines over his time budget, no dropped frames | `HIT` to 4 when damage moves to quarters, page after the credits | Opus 5.6 |
| Pages | `work/pages` | in main and rechecked by the lead: 24 screens, 350 power cuts, 50 restores a page | prize doors and mirror when the run needs them | Astra |
| Power, points, combos | `work/power` | in main: 23 combos, grades, flares, oils, pops | balance after the whole run | Astra |
| 16 weapons | `work/weapons` | finished and rechecked by the lead: all 16 suites, 69/69 engine proofs, nobody vanishes in crowds. File and engine patch go in together | engine worker joins it after B1, then reprofile | Astra |
| Music | `work/music` | finished and approved: all 19 songs, Hall gap fixed and measured | joined together with the effects | Astra |
| Rooms | `tools`, `knight_pool.blood`, `work/rooms` | in main and rechecked by the lead: 97 rooms, 186 ways round, all follow ONE GLANCE and are proven with the wall grip | finished | Astra |
| Playtest | `work/playtest`, `emulator` | new | find bugs with sloppy, human input | Astra |
| Sound effects | `work/effects` | 14 core sounds and a before/after fight, comparison complete | keep the existing sounds. Any future set needs a blind test with Neon and approval first | Astra |

For the whole-run bot when it starts again: `work/playthrough/route.py` (about line 193) still has the old Thorn Bed shelf. The new one is at x 6 to 9, y 5. Run right from x 8 to x 9, hold jump 18 frames, release 2, jump 10, release 2, then Down+jump 3, holding right throughout; reversed in the mirror. From the rooms worker, who is testing it on the ROM.

## How the lead works
- Balance the workload by assigning new work to several Astra (`codex`, `gpt-6.3-astra`) and Gemini Neon (`antigravity`, `gemini-4-neon`) workers. Neon can listen to audio, but it once reported drums that weren't there, so check it.
- Report Wick as unfinished in short progress notes until all seven criteria under "Finished means" in FULL.md pass.
- Get feedback on a small sample before producing a whole set.
- Check each part yourself before joining it. Agents' reports are claims until then.
- The hero's flame shows his health. Nothing else is on screen in a quiet moment.
- Known bug to fix in the engine: a thrown body can hit a creature that's already bursting and award its kill again (`work/effects/HANDOFF.md`).

## Still to do after joining
Scripted playthrough from title to ending, dying in every area; frame time and sprites in the busiest room of each area; balance (combo players earn about twice the wax); someone fresh reads the first five rooms; update the shelf page and the project board.
