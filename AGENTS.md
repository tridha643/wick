# Working on Wick

- Setup on the Linux machine: Blood 0.0.23 in `~/.blood/bin`, and Python with PyBoy at `~/.wick-py/bin/python`. Override the interpreter with `PY` for the engine proofs.
- Read `design/DIRECTION.md` first, then SCREEN, FULL and FEEL. ENGINE before writing game code. COMBINE and INTERFACE before touching sound.
- When documents disagree: DIRECTION, then SCREEN and COMBINE, then the newer of the rest.
- Each file has one owner (`design/TEAM.md`). Work in a copy, install only your own file, and only when `blood check`, `blood test` and the ROM proofs pass.
- `wickfall.gbc` and `pepper-pop.gbc` must keep building byte for byte: sha256 `1f2aa3829615f30b…` and `27615d001982d95a…`.
- `bloodshot`, `vfxsmith` and other downloads were only references. They aren't in this repo and aren't needed.
