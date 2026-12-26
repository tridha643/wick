# Who does what

Handoff snapshot from 2026-12-26. Where a note says `docs/` or `wick-knight/*.md`, that is `design/` here. Each part's `work/<part>/HANDOFF.md` has its exact state, traps and next three steps.

| Part | Folder | State at the move | Next | Model |
|---|---|---|---|---|
| Engine, joining | `work/engine` | Step A done: full view, hooks, 69 proofs, new weapon order installed. B1 (the run, all 97 rooms) fully designed, no code yet | write B1 as designed, then join each part | Opus 5.6 |
| Art | `work/art` | everything drawn and installed except effects | thin out crowded effects, install knight_fx, then emblems, title, Crossing pieces, full-screen pictures, five outfits | Opus 5.6 |
| Creatures | `work/creatures` | run system finished. knight_beasts not installed: one answer test fails | three steps in its note | Astra |
| Worm, bell, drain, rig | `work/bosses-early` | finished, in the game, rechecked by the lead: 32 of 32 boss proofs | set `WHOLE` to 4 when damage moves to quarters, recheck times with real weapons | Opus 5.6 |
| Moth, Snuffer, ending | `work/bosses-late` | all playable, not proven, not installed | page after the credits, fairness of the Snuffer, proofs | Opus 5.6 |
| Pages | `work/pages` | working in a private build with the old menu art | move to the new art, purchase power-cut proof | Astra |
| Power, points, combos | `work/power` | written, waiting for B1 | real-input proofs for every combo | Astra |
| 16 weapons | `work/weapons` | finished and rechecked by the lead: all 16 suites, 69/69 engine proofs, nobody vanishes in crowds. File and engine patch go in together | engine worker joins it after B1, then reprofile | Astra |
| Music | `work/music` | finished and approved: all 19 songs, Hall gap fixed and measured | joined together with the effects | Astra |
| Rooms | `tools`, `knight_pool.blood` | 97 rooms proven for the old jump | double jump from the start: teach the solver, fix the wings locks | Astra |
| Playtest | `work/playtest`, `emulator` | new | find bugs with sloppy, human input | Astra |
| Sound effects | `work/effects` | 14 core sounds and a before/after fight, pending comparison | blind test with Neon, then all sounds once approved | Astra |

## How the lead works
- Balance the workload by assigning new work to several Astra (`codex`, `gpt-6.3-astra`) and Gemini Neon (`antigravity`, `gemini-4-neon`) workers. Neon can listen to audio, but it once reported drums that weren't there, so check it.
- Report Wick as unfinished in short progress notes until all seven criteria under "Finished means" in FULL.md pass.
- Get feedback on a small sample before producing a whole set.
- Check each part yourself before joining it. Agents' reports are claims until then.
- The hero's flame shows his health. Nothing else is on screen in a quiet moment.
- Known bug to fix in the engine: a thrown body can hit a creature that's already bursting and award its kill again (`work/effects/HANDOFF.md`).

## Still to do after joining
Scripted playthrough from title to ending, dying in every area; frame time and sprites in the busiest room of each area; balance (combo players earn about twice the wax); someone fresh reads the first five rooms; update the shelf page and the project board.
