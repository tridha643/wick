"""python compare.py /old/build/wick-knight /new/build/wick-knight output.gif"""

import os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def record(rom):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "frames.png"
        env = dict(os.environ, ROM=rom, FILM=str(out))
        subprocess.run([sys.executable, Path(__file__).with_name("measure.py")], env=env, check=True)
        return Image.open(out).copy()


old, new = map(record, sys.argv[1:3])
frames = []
font = ImageFont.load_default(size=22)
for y in range(0, min(old.height, new.height), 144):
    frame = Image.new("RGB", (1280, 620), "#14111c")
    draw = ImageDraw.Draw(frame)
    for x, film, title in [(0, old, "Before"), (640, new, "After")]:
        draw.text((x + 320, 21), title, "#fff2d4", font, anchor="mm")
        frame.paste(film.crop((0, y, 160, y + 144)).resize((640, 576), 0), (x, 44))
    # Mark time above each view so identical freeze frames retain their own 50 ms.
    draw.rectangle((0, 41, 1280 * (y + 144) // old.height - 1, 43), fill="#f5a439")
    frames.append(frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
frames[0].save(sys.argv[3], save_all=True, append_images=frames[1:], loop=0, duration=50, optimize=False)
with Image.open(sys.argv[3]) as gif:
    assert gif.n_frames == len(frames)
    for i in range(gif.n_frames):
        gif.seek(i)
        assert gif.info["duration"] == 50
