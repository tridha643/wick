#!/usr/bin/env python3
"""Minimal picture-only PyBoy playtest driver for Wick.

Never inspects emulator memory, tilemaps, sprites, or symbols.
Works purely by sending Game Boy buttons and saving rendered screenshots.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import shutil
import sys
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw
from pyboy import PyBoy

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
ROM_PATH = REPO_ROOT / "build" / "wick-knight.gbc"
STATE_PATH = HERE / "state.bin"
SESSION_PATH = HERE / "session.json"
SHOTS_DIR = HERE / "shots"
EVIDENCE_DIR = HERE / "evidence"
LATEST_SHEET = HERE / "latest_sheet.png"
LATEST_END = HERE / "latest_end.png"

VALID_BUTTONS = {"up", "down", "left", "right", "a", "b", "start", "select"}
FPS = 60.0


def fmt_time(frame: int) -> str:
    secs = frame / FPS
    mins = int(secs // 60)
    rem = secs - mins * 60
    return f"{mins:02d}:{rem:04.1f}"


def make_pyboy() -> PyBoy:
    if not ROM_PATH.exists():
        raise SystemExit(f"ROM not found: {ROM_PATH}")
    pb = PyBoy(
        str(ROM_PATH),
        window="null",
        ram_file=None,
        rtc_file=None,
        sound_emulated=False,
    )
    pb.set_emulation_speed(0)
    return pb


def save_session(pb: PyBoy, session: dict) -> None:
    with STATE_PATH.open("wb") as f:
        pb.save_state(f)
    SESSION_PATH.write_text(json.dumps(session, indent=2) + "\n")


def load_session(pb: PyBoy) -> dict:
    if not STATE_PATH.exists() or not SESSION_PATH.exists():
        raise SystemExit("No active session. Run 'init' first.")
    with STATE_PATH.open("rb") as f:
        pb.load_state(f)
    return json.loads(SESSION_PATH.read_text())


def grab_frame(pb: PyBoy) -> Image.Image:
    return pb.screen.image.convert("RGB").copy()


def build_contact_sheet(
    items: list[tuple[int, str, Image.Image]],
    cols: int = 4,
    scale: int = 2,
) -> Image.Image:
    if not items:
        return Image.new("RGB", (320, 288), (0, 0, 0))
    cell_w = 160 * scale
    cell_h = 144 * scale
    header_h = 18
    pad = 4
    rows = math.ceil(len(items) / cols)
    sheet_w = cols * (cell_w + pad) + pad
    sheet_h = rows * (cell_h + header_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)

    for idx, (frame, btn_str, img) in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + header_h + pad)
        label = f"f{frame:05d} {fmt_time(frame)} [{btn_str}]"
        draw.text((x + 2, y + 3), label, fill=(235, 235, 210))
        scaled = img.resize((cell_w, cell_h), Image.Resampling.NEAREST)
        sheet.paste(scaled, (x, y + header_h))
    return sheet


def parse_tokens(tokens: Iterable[str]) -> list[tuple[set[str], int]]:
    segments: list[tuple[set[str], int]] = []
    for raw in tokens:
        if raw.startswith("tap:"):
            parts = raw.split(":")
            btn_spec = parts[1]
            hold = int(parts[2]) if len(parts) > 2 else 6
            after = int(parts[3]) if len(parts) > 3 else 24
            btns = parse_buttons(btn_spec)
            segments.append((btns, hold))
            if after > 0:
                segments.append((set(), after))
            continue
        if ":" not in raw:
            raise SystemExit(f"Invalid action token '{raw}'. Expected <btns>:<frames> or tap:<btn>[:hold[:after]]")
        btn_spec, frames_str = raw.rsplit(":", 1)
        frames = int(frames_str)
        if frames < 1:
            raise SystemExit(f"Frame count must be >= 1 in '{raw}'")
        segments.append((parse_buttons(btn_spec), frames))
    return segments


def parse_buttons(spec: str) -> set[str]:
    spec = spec.strip().lower()
    if spec in ("", ".", "none", "wait"):
        return set()
    btns = set()
    for part in spec.split("+"):
        p = part.strip()
        if p not in VALID_BUTTONS:
            raise SystemExit(f"Unknown button '{p}'. Valid: {sorted(VALID_BUTTONS)}")
        btns.add(p)
    return btns


def apply_button_diff(pb: PyBoy, held: set[str], target: set[str]) -> set[str]:
    for b in sorted(held - target):
        pb.button_release(b)
    for b in sorted(target - held):
        pb.button_press(b)
    return set(target)


def run_segments(
    pb: PyBoy,
    session: dict,
    segments: list[tuple[set[str], int]],
    every: int,
    cols: int,
    keep_held: bool,
) -> None:
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    held = set(session.get("held", []))
    # Ensure joypad hardware state matches session['held'] cleanly
    for b in sorted(VALID_BUTTONS - held):
        pb.button_release(b)
    for b in sorted(held):
        pb.button_press(b)
    frame = int(session.get("frame", 0))
    last_shot_frame = int(session.get("last_shot_frame", -every))
    captured: list[tuple[int, str, Image.Image]] = []

    for target_btns, count in segments:
        held = apply_button_diff(pb, held, target_btns)
        btn_label = "+".join(sorted(held)) if held else "."
        for _ in range(count):
            pb.tick(1, True)
            frame += 1
            if frame - last_shot_frame >= every:
                img = grab_frame(pb)
                img.save(SHOTS_DIR / f"f{frame:06d}.png")
                captured.append((frame, btn_label, img))
                last_shot_frame = frame

    if not keep_held and held:
        held = apply_button_diff(pb, held, set())
        pb.tick(1, True)
        frame += 1

    # Always ensure final frame is captured
    if not captured or captured[-1][0] != frame:
        img = grab_frame(pb)
        img.save(SHOTS_DIR / f"f{frame:06d}.png")
        btn_label = "+".join(sorted(held)) if held else "."
        captured.append((frame, btn_label, img))
        last_shot_frame = frame

    sheet = build_contact_sheet(captured, cols=cols, scale=2)
    sheet.save(LATEST_SHEET)
    end_img = captured[-1][2].resize((160 * 3, 144 * 3), Image.Resampling.NEAREST)
    end_img.save(LATEST_END)

    session["frame"] = frame
    session["last_shot_frame"] = last_shot_frame
    session["held"] = sorted(held)
    session["step"] = int(session.get("step", 0)) + 1
    save_session(pb, session)

    print(
        f"step={session['step']} frame={frame} time={fmt_time(frame)} "
        f"shots={len(captured)} ({captured[0][0]}..{captured[-1][0]})"
    )


def cmd_init(args: argparse.Namespace) -> None:
    if SHOTS_DIR.exists():
        shutil.rmtree(SHOTS_DIR)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    for p in (STATE_PATH, SESSION_PATH, LATEST_SHEET, LATEST_END, Path(str(ROM_PATH) + ".ram"), Path(str(ROM_PATH) + ".rtc")):
        if p.exists():
            p.unlink()

    pb = make_pyboy()
    try:
        session = {"frame": 0, "last_shot_frame": -args.every, "held": [], "step": 0}
        run_segments(pb, session, [(set(), args.frames)], every=args.every, cols=4, keep_held=False)
    finally:
        pb.stop(save=False)


def cmd_step(args: argparse.Namespace) -> None:
    segments = parse_tokens(args.actions)
    pb = make_pyboy()
    try:
        session = load_session(pb)
        run_segments(pb, session, segments, every=args.every, cols=args.cols, keep_held=args.keep)
    finally:
        pb.stop(save=False)


def cmd_export(args: argparse.Namespace) -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    src = Path(args.source)
    if not src.exists():
        if args.source.isdigit():
            src = SHOTS_DIR / f"f{int(args.source):06d}.png"
        elif args.source.startswith("f") and args.source[1:].isdigit():
            src = SHOTS_DIR / f"{args.source}.png"
        else:
            src = SHOTS_DIR / args.source
    if not src.exists():
        raise SystemExit(f"Shot not found: {src}")
    img = Image.open(src).convert("RGB")
    if args.scale > 1:
        img = img.resize((img.width * args.scale, img.height * args.scale), Image.Resampling.NEAREST)
    dest = EVIDENCE_DIR / (args.name if args.name.endswith(".png") else f"{args.name}.png")
    img.save(dest)
    print(f"exported {src.name} -> {dest}")


def cmd_sheet(args: argparse.Namespace) -> None:
    """Build a custom contact sheet from a frame range or explicit frame numbers."""
    items: list[tuple[int, str, Image.Image]] = []
    for spec in args.frames:
        f = int(spec.lstrip("f"))
        p = SHOTS_DIR / f"f{f:06d}.png"
        if p.exists():
            items.append((f, "", Image.open(p).convert("RGB")))
    if not items:
        raise SystemExit("No matching frames found.")
    sheet = build_contact_sheet(items, cols=args.cols, scale=args.scale)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"wrote {out} ({len(items)} frames)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Picture-only PyBoy playtest driver")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Start fresh session from boot/title")
    p_init.add_argument("--frames", type=int, default=180, help="Initial frames to run")
    p_init.add_argument("--every", type=int, default=30, help="Screenshot interval in frames")
    p_init.set_defaults(func=cmd_init)

    p_step = sub.add_parser("step", help="Advance session with button actions")
    p_step.add_argument("--every", type=int, default=30, help="Screenshot interval in frames")
    p_step.add_argument("--cols", type=int, default=4, help="Contact sheet columns")
    p_step.add_argument("--keep", action="store_true", help="Keep last buttons held")
    p_step.add_argument("actions", nargs="+", help="<btns>:<frames> or tap:<btn>[:hold[:after]]")
    p_step.set_defaults(func=cmd_step)

    p_exp = sub.add_parser("export", help="Export a shot to evidence/")
    p_exp.add_argument("source", help="Frame number or filename")
    p_exp.add_argument("name", help="Destination filename in evidence/")
    p_exp.add_argument("--scale", type=int, default=3, help="Nearest-neighbor upscale factor")
    p_exp.set_defaults(func=cmd_export)

    p_sh = sub.add_parser("sheet", help="Build custom contact sheet")
    p_sh.add_argument("--out", required=True)
    p_sh.add_argument("--cols", type=int, default=4)
    p_sh.add_argument("--scale", type=int, default=2)
    p_sh.add_argument("frames", nargs="+")
    p_sh.set_defaults(func=cmd_sheet)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
