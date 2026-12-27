"""Check FULL.md on a fresh build. Only the full suite can certify a finish."""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--jobs", type=int, choices=range(1, 7), default=3, help="parallel emulator workers")
parser.add_argument("--quick", action="store_true", help="daily sample, no full-run certification")
parser.add_argument(
    "--replay", action="append", help="New-to-credits .keys file or git revision:path, repeat for more"
)
parser.add_argument("--points", default="1234567", help="digits to run, e.g. 345")
args = parser.parse_args()
assert args.points and set(args.points) <= set("1234567")
quick = args.quick
py = sys.executable
start = time.monotonic()
logs = Path(tempfile.mkdtemp(prefix="wick-final-"))
print("Quick sample" if quick else "Full check", "logs", logs, flush=True)
# Never let a proof pick up a stale ROM, a local .ram or another worker's build.
scratch = tempfile.TemporaryDirectory(prefix="wick-cart-")
work = Path(scratch.name)
for src in root.glob("*.blood"):
    shutil.copy(src, work)
for folder in [
    "tools",
    "work/engine/tools",
    "work/rooms",
    "work/pages",
    "work/power",
    "work/weapons",
    "work/art/jump",
    "work/playthrough",
    "work/bosses-early/tests",
    "work/bosses-late/t",
]:
    dest = work / folder
    dest.mkdir(parents=True, exist_ok=True)
    for src in (root / folder).glob("*"):
        if src.suffix in (".py", ".c"):
            shutil.copy(src, dest)
shutil.copy(root / "work/package.blood", work / "work")
shutil.copytree(root / "work/wickfall", work / "work/wickfall", ignore=shutil.ignore_patterns("draw", "sound"))
shutil.copytree(root / "work/art/menus/new", work / "work/art/menus/new")
paths = ["tools", "work/engine/tools", "work/pages", "work/playthrough"]
os.environ.update(
    WORK=str(work),
    OUT=str(work),
    JOBS="1",
    BLOOD_JOBS="2",
    OPENBLAS_NUM_THREADS="1",
    PYTHONPATH=os.pathsep.join(str(work / p) for p in paths),
)
engine = "work/engine/tools/"
tapes = []
for i, source in enumerate(args.replay or []):
    if ":" in source:
        # Preserve the role name so a supplied Pin tape gets the same audit.
        tape = work / f"replay-{i}" / Path(source.split(":", 1)[1]).name
        tape.parent.mkdir()
        tape.write_bytes(subprocess.check_output(["git", "show", "--end-of-options", source], cwd=root))
    else:
        tape = Path(source).resolve()
    print("replay", source, hashlib.sha256(tape.read_bytes()).hexdigest())
    tapes.append(tape)
os.chdir(work)


def run(job):
    points, name, cmd = job
    path = logs / (name + ".log")
    before = time.monotonic()
    with path.open("w") as f:
        if name.startswith("replay-"):
            role = name.removeprefix("replay-")
            bot = [py, here / "record.py", logs, role]
            with (logs / f"bot-{role}.log").open("w") as out:
                if subprocess.run(bot, stdout=out, stderr=subprocess.STDOUT).returncode:
                    print("FAIL 14", role, "see", out.name, flush=True)
                    return points, name, False
            print((logs / f"{role}.txt").read_text().strip(), flush=True)
            tape = logs / (role + ".keys.gz")
            print("replay", tape, hashlib.sha256(tape.read_bytes()).hexdigest(), flush=True)
            cmd.append(str(tape))
        env = dict(os.environ, JOBS=str(args.jobs)) if name == "speed" else None
        result = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, check=False, env=env)
    output = path.read_text(errors="replace")
    ok = result.returncode == 0
    # proofs.py reports failures on stdout and can still exit zero.
    if name in ("engine", "forks", "bow") or name in bosses:
        expected = "4" if name in bosses else "2" if quick or name == "forks" else "[1-9][0-9]*"
        ok &= bool(re.search(rf"^failed: 0 of {expected}$", output, re.MULTILINE))
    if name == "arms":
        tested = {int(i) for i in re.findall(r"^PASS (\d+) DPS ", output, re.MULTILINE)}
        ok &= tested == {*range(16), 17}  # Includes Moth swarm and Wax fists.
    if name == "power":
        ok &= "5 flares, 8 tempers, 9 oils" in output
    if name == "tapes":
        ok &= output.count("SAME ") == len(list(Path("work/wickfall/tapes").glob("*.tape"))) >= 8
    if name == "rooms":
        total = re.search(r"(\d+) rooms, (\d+) with mirrors: all proven", output)
        ok &= bool(
            total and int(total[1]) >= (1 if quick else 100) and int(total[2]) >= (2 if quick else 192)
        )
    lines = [line for line in output.splitlines() if not line.startswith("blood: ignoring cache")]
    if name == "speed":
        for line in lines:
            if line.startswith("area "):
                print(line.split(", 'counts':")[0] + "}", flush=True)
    summary = (lines[-1] if lines else "")[:220]
    if not ok:
        failures = [l for l in lines if l.startswith("FAIL") or "equipped" in l]
        summary = "\n".join(dict.fromkeys(l[:260] for l in (failures[:2] + lines[-2:])))
    print(
        "PASS" if ok else "FAIL",
        points,
        name,
        round(time.monotonic() - before, 1),
        "s",
        summary,
        flush=True,
    )
    return points, name, ok


bosses = ["worm", "bell", "drain", "moth", "snuffer"]
if not run(("1", "build", ["blood", "run"]))[2]:
    sys.exit(1)
digests = {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in Path("build").glob("*.gbc")}
print(digests, flush=True)
jobs = []


def add(points, name, *cmd):
    if set(points) & set(args.points):
        jobs.append((points, name, list(map(str, cmd))))


# Some tools hardcode their pool size. Limit their processes only, keeping their
# proof functions, asserts, timeouts and exit handling intact.
def single(points, name, script, *params):
    add(
        points,
        name,
        py,
        "-c",
        "import multiprocessing as mp,os,runpy,sys; pool=mp.Pool; "
        "mp.Pool=lambda n,*a,**k:pool(1,*a,**k); sys.argv=sys.argv[1:]; "
        "sys.path.insert(0,os.path.dirname(sys.argv[0])); "
        'runpy.run_path(sys.argv[0],run_name="__main__")',
        script,
        *params,
    )


add("3", "seeds", py, here / "seeds.py", *(("100", "8") if quick else ("10000", "320")))
add("5", "speed", py, here / "speed.py", "--wide", *(["--quick"] if quick else []))
if tapes:
    add("14", "replay", py, here / "replay.py", "--deaths", *tapes)
elif not quick:
    for role, blade in (("pin", 0), ("whip", 5), ("hammer", 6)):
        add("14", "replay-" + role, py, here / "replay.py", "--blade", blade,
            *(["--deaths"] if not blade else []))
add("4", "battery", py, here / "battery.py")
if Path("work/pages/coats.py").exists():
    add("1", "mirror", py, "work/pages/coats.py", "mirror")
    if not quick:
        add("1", "feats", py, "work/pages/coats.py", "feats")
        for group in ("grant", "wear"):
            add("4", group, py, "work/pages/coats.py", group)
else:
    add("1", "outfits", py, here / "outfits.py")
add("1", "banks", py, engine + "banks.py", work)
if not quick:
    for boss in bosses:
        folder = "early/tests" if boss in bosses[:3] else "late/t"
        add("6", boss, py, f"work/bosses-{folder}/bossproofs.py", boss, "warnings", "beaten", "openings", "on_screen")
    single("1", "arms", engine + "arms.py")
    add("1", "bow", py, engine + "bow.py")
    single("1", "fists", "work/weapons/fists.py")
    add("1", "throws", py, "work/art/jump/proof_throw.py")
    add("1", "power", py, "work/power/buttons.py")
    for group in ("play", "rooms", "fight", "power"):
        add("1", "pages-" + group, py, "work/pages/pages.py", group)
    add("1", "engine", py, engine + "proofs.py")
else:
    single(
        "16",
        "engine",
        engine + "proofs.py",
        "bosses_wait_in_the_runs_own_rooms",
        "boss_fight_from_door_to_door",
    )
single(
    "3",
    "forks",
    engine + "proofs.py",
    "a_fork_shows_what_is_behind_its_doors",
    "doors_go_where_the_run_says",
)
add("3", "glance", py, "work/rooms/glance.py")
# Wickfall may look and sound new, but its rules must match the old game on every frame of the tapes.
single("7", "tapes", "work/wickfall/tapes.py", "check")
cpu = []
if not quick and "1" in args.points:
    # Blood cancels an earlier owner when two commands use the same package.
    cpu.append(("1", "blood-check", ["blood", "check"]))
    cpu.append(("1", "blood-test", ["blood", "test",
        "--timeout=pepper.knight.it builds, and the parts that must stay visible fit in bank 0=180"]))
geometry = []
if "2" in args.points:
    geometry.append(("2", "rooms", [py, "tools/solve_rooms.py", *(["split root"] if quick else ["--fresh"])]))
    if not quick:
        geometry.append(("2", "spots", [py, engine + "spots.py"]))
# Start long jobs first. Room search reads the linked ROM but never runs an emulator.
priority = ["speed", "engine", "replay-pin", "replay-hammer", "replay-whip", "arms", "tapes", "pages-rooms"]
jobs.sort(key=lambda j: priority.index(j[1]) if j[1] in priority else len(priority))
with ThreadPoolExecutor(1) as blood, ThreadPoolExecutor(1) as solver, ThreadPoolExecutor(args.jobs) as emulators:
    pending = [blood.submit(run, j) for j in cpu] + [solver.submit(run, j) for j in geometry]
    # The sweep fills its own pool. Use the whole emulator budget before sharing it among the other proofs.
    results = [run(jobs.pop(0))] if jobs and jobs[0][1] == "speed" else []
    pending += [emulators.submit(run, j) for j in jobs]
    results.extend(f.result() for f in pending)
seeds = set()
for log in logs.glob("replay*.log"):
    output = log.read_text()
    seeds.update(re.findall(r"^finished (\w+) ", output, re.MULTILINE))
    # A successful Continue does not erase a combat gap. The engine proofs
    # check music separately, including the Great Lamp cue after victory.
    for line in output.splitlines():
        if re.search(r"^\s*\d+ seed .* wax\s+\d+ gap ", line):
            print("FAIL 5", line)
            results.append(("5", "replay-gap", False))
if not quick and not tapes and set(args.points) & set("14"):
    print("winning seeds", sorted(seeds))
    results.append(("14", "three-seeds", len(seeds) == 3))
for name, digest in [
    ("wickfall", "ae7000cd9261e316c4f587eedbb9033bf1b3a5292b0c8b23b50f9b8a2c039b6e"),
    ("pepper-pop", "27615d001982d95a878a96c6059644bd4c92b0dd75cf349e974f57176baae18f"),
]:
    results.append(("7", name, digests.get(name) == digest))
failed = False
for point in sorted(set(args.points)):
    failures = dict.fromkeys(name for points, name, ok in results if point in points and not ok)
    print(point, "FAIL" if failures else "PASS", *failures)
    failed |= bool(failures)
print(
    round(time.monotonic() - start, 1),
    "seconds.",
    "NOT FINISHED" if failed else "Sample passed" if quick or tapes or len(set(args.points)) < 7 else "FINISHED",
)
sys.exit(failed)
