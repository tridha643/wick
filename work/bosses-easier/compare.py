"""python compare.py /old/build/wick-knight /new/build/wick-knight output.gif [boss]
Set SCALE=2 and FRAMES=160 for smaller clips."""

import os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def record(rom):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "frames.png"
        env = dict(os.environ, ROM=rom, FILM=str(out), BOSS=boss)
        subprocess.run([sys.executable, Path(__file__).with_name("measure.py")], env=env, check=True)
        return Image.open(out).copy()


boss = sys.argv[4] if len(sys.argv) > 4 else "worm"
scale = int(os.getenv("SCALE", "4"))
width = 160 * scale
old, new = map(record, sys.argv[1:3])
frames = []
font = ImageFont.load_default(size=22)
for y in range(0, min(old.height, new.height), 144):
    frame = Image.new("RGB", (2 * width, 144 * scale + 44), "#14111c")
    draw = ImageDraw.Draw(frame)
    for x, film, title in [(0, old, "Before"), (width, new, "After")]:
        draw.text((x + width // 2, 21), title, "#fff2d4", font, anchor="mm")
        frame.paste(film.crop((0, y, 160, y + 144)).resize((width, 144 * scale), 0), (x, 44))
    # Mark time above each view so identical freeze frames retain their own 50 ms.
    draw.rectangle((0, 41, 2 * width * (y + 144) // old.height - 1, 43), fill="#f5a439")
    frames.append(frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
frames[0].save(sys.argv[3], save_all=True, append_images=frames[1:], loop=0, duration=50, optimize=False)
with Image.open(sys.argv[3]) as gif:
    assert gif.n_frames == len(frames)
    for i in range(gif.n_frames):
        gif.seek(i)
        assert gif.info["duration"] == 50
