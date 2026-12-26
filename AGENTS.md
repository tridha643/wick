# Working on Wick

- Setup on the Linux machine: Blood 0.0.23 in `~/.blood/bin`, and Python with PyBoy at `~/.wick-py/bin/python`. Override the interpreter with `PY` for the engine proofs.
- Read `design/DIRECTION.md` first, then SCREEN, FULL and FEEL. ENGINE before writing game code. COMBINE and INTERFACE before touching sound.
- When documents disagree: DIRECTION, then SCREEN and COMBINE, then the newer of the rest.
- Each file has one owner (`design/TEAM.md`). Change only your own files and your own `work/<part>/` folder.
- Every worker has their own git worktree and branch. Build and commit there. The lead merges into `main`; workers don't push.
- Commit a game file only when `blood check`, `blood test`, `banks.py` and the ROM proofs pass. Commit unfinished work under `work/<part>/`.
- `work/package.blood` keeps Blood in the repo root from reading the copies under `work/`. Don't delete it. To build something under `work/`, copy it out first.
- Engine proofs: `blood run`, then in `work/engine/tools`: `WORK="$(git rev-parse --show-toplevel)" PY=~/.wick-py/bin/python ./py proofs.py` and `./py banks.py "$(git rev-parse --show-toplevel)"`.
- Eight cores are shared by all workers: at most 4 parallel emulators each.
- `wickfall.gbc` and `pepper-pop.gbc` must keep building byte for byte: sha256 `fa6d4d37c3d2f46c…` and `3abf07b55f8e421e…`.
- `bloodshot`, `vfxsmith` and other downloads were only references. They aren't in this repo and aren't needed.
