"""python pictures.py TAPE FROM TO STEP OUT.png [COLS]   pictures of the new game while a tape plays."""
import sys
from tapes import *
from PIL import Image


def shots(rom, tape, a, b, step):
    keys, pokes = load(TAPES / tape)
    g = Game(rom)
    out = []
    for i, k in enumerate(keys[:b]):
        g.view = i >= a and (i - a) % step == 0
        g.step(k, pokes.get(i, ()))
        if g.view: out.append(g.image())
    g.p.stop(save=False)
    return out


def grid(ims, cols, scale=2):
    w, h = ims[0].size
    out = Image.new('RGB', (cols * (w * scale + 6), -(-len(ims) // cols) * (h * scale + 6)), (90, 90, 90))
    for n, i in enumerate(ims): out.paste(i.resize((w * scale, h * scale), 0), (n % cols * (w * scale + 6), n // cols * (h * scale + 6)))
    return out


if __name__ == '__main__':
    tape, a, b, step, out = sys.argv[1:6]
    grid(shots(NEW, tape, int(a), int(b), int(step)), int(sys.argv[6]) if len(sys.argv) > 6 else 5).save(out)
