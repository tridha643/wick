# What Wick can use from bbox3d

**Borrow the replay test. Skip the physics port.** José García reports 2.9× on the joint grid, one Ryzen thread, fastest of five. Wick’s Blood generator emits SM83 instructions. That benchmark predicts neither build time nor cartridge speed.

## Ranked recommendations

1. **Use — find the first changed frame.** For behavior-preserving edits, replay one tape sequentially against both ROMs in `work/final/replay.py`. At `Player.observe` in `work/playthrough/playthrough.py`, compare named fields using each ROM’s symbols. One extra replay can pinpoint a changed hit even when both runs reach credits. Keep bbox3d’s deliberate one-bit test.

   **Measured on Wick 78c92c9.** Two blank starts of the same ROM played 1,200 frames of `ordinary.keys`. All 1,096 in-room samples matched across rooms 92–94, including inputs, seeds, hero motion, health and actor state. Flipping a bit in the copied trace flagged `px` at frame 605 (183 to 182). Cross-build parity remains untested.

2. **Use — skip redundant playtest builds.** While sources are unchanged, `ROM="$PWD/build/wick-knight" work/playthrough/run` reuses the existing ROM and symbols. Check the pair for freshness. Time the same tape with and without that setting to measure savings. Keep the final gate clean.

   **Measured once.** Fresh worktree, Blood 0.0.23, `blood run` took 12.18 s. Child process sampling showed 11.38 s before generator launch and about 0.80 s left for all four cartridges and symbols. Both legacy hashes matched. No compiler phase trace was emitted. Tuning `sm83.blood` byte writes could save only part of that last second.

3. **Maybe — compare a fixed fight before tuning actors.** Run `work/final/speed.py` with `78 0 1500 6 14` on each build. **Measured** zero drops and a 121-line peak at frame 1,305, with 68 lines between `actors_update` and `throws_update`. One extra run can catch regressions below the limit. Compare peak lines and sprite loss with gameplay held constant.

## Skip the rest

bbox3d uses eight-lane floats, dynamic trees and sleeping groups. Wick already has sixteenth-pixel drift, tile probes, six creatures at most per room grid and idle weapon checks. Sleeping enemies risks changing attack timers. Keep the baked sparks and floor marks in `knight_fx.blood`.

At 45 s the film credits bgpu for particles and bbox3d for cubes. The README credits Bloodshot for editing. I found stills but no film project in the repo. I sampled frames every two seconds and read the source without running it. X replies were unavailable.

[Post](https://x.com/Joseluk/status/2136839470121124293) · [Source and MIT notices](https://github.com/Joseluk/bbox3d/tree/12847bea0c299acd20e5c259411d2581d26154b4) · [Parity test](https://github.com/Joseluk/bbox3d/blob/12847bea0c299acd20e5c259411d2581d26154b4/tools/oracle/case.sh) · [Author’s timings](https://joseluk.github.io/bbox3d/)
