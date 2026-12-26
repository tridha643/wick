# Who does what

Handoff snapshot from 2026-12-26. Where a note says `docs/` or `wick-knight/*.md`, that is `design/` here. Each part's `work/<part>/HANDOFF.md` has its details and traps.

| Part | Folder | State | Proof |
|---|---|---|---|
| Engine, joining | `work/engine` | in the game: the run, 100 rooms, creatures, weapons, menus, dash, wall grip and kick | `proofs.py`, `banks.py` |
| Whole run by script | `work/playthrough` | plays from an empty save to the credits by controller alone, reacting to what it sees | `run --start 90` |
| Bosses | `work/bosses-early`, `work/bosses-late` | all five in the game | `bossproofs.py` |
| Creatures | `work/creatures` | in the game | engine proofs, `work/final/speed.py` |
| Art | `work/art` | effects, scenes, menus, jump, dash, wall moves, six outfits | `work/art/*/proof_*.py` |
| Pages | `work/pages` | every menu follows the drawings in `work/art/menus` | `pages.py`, `coats.py` |
| Power, points, combos | `work/power` | combos, flares, oils, pops, supplies at the shortcuts | `buttons.py` |
| Weapons | `work/weapons` | all 16 | `work/engine/tools/arms.py` |
| Music and effects | `work/music`, `work/effects` | in the game. A future set of effects needs a blind listening test and approval first | `verify.py` |
| Rooms | `tools`, `knight_pool.blood`, `work/rooms` | all follow ONE GLANCE | `solve_rooms.py`, `arrivals.py` |
| Wickfall | `work/wickfall` | new look and sound on the old rules, and a bigger build on top | `tapes.py` |
| Playtest | `work/playtest`, `emulator` | blind reports by fresh players, and the shelf page | `arcade.cjs` |
| Final check | `work/final` | runs every point under "Finished means" in FULL.md | `work/final/check` |

## How the lead works
- Balance the workload by assigning new work to several Astra (`codex`, `gpt-6.3-astra`) and Gemini Neon (`antigravity`, `gemini-4-neon`) workers. Neon can listen to audio, but it once reported drums that weren't there, so check it.
- Report Wick as unfinished in short progress notes until all seven criteria under "Finished means" in FULL.md pass.
- Get feedback on a small sample before producing a whole set.
- Check each part yourself before joining it. Agents' reports are claims until then.
- The hero's flame shows his health. Nothing else is on screen in a quiet moment.
