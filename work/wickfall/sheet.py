"""python sheet.py   art/wickfall_before_after.png (same moments of the same game, old and new, 3x) and art/wickfall.gif (one run).
And art/wickfall_more.png: what only the bigger game has."""
from pictures import *
from PIL import ImageDraw, ImageFont

# Tape and frame. The title is the first picture anyone sees, so nobody has pressed anything yet.
MOMENTS = [('the title', None, 90), ('depth 1', 'fall0.tape', 148), ('a camp', 'deep0.tape', 605), ('depth 2', 'deep0.tape', 1200),
           ('depth 3', 'deep0.tape', 1800), ('depth 4', 'deep0.tape', 2300), ('depth 5', 'deep0.tape', 3100), ('game over', 'fall0.tape', 1726)]

# The same for the bigger game: pictures of one long run of the scripted player, whose hearts never run out.
MORE = [('anvils: only a stomp', 4109), ('new gifts: shield...', 1365), ('...and crates that load', 3332), ('a golden crawler', 5894), ('under the last depth', 7112), ('the moon', 7180)]


def pick(job):
    rom, tape, frames = job
    keys, pokes = load(TAPES / tape) if tape else (bytes(max(frames) + 1), {})
    g = Game(rom)
    out = {}
    for i, k in enumerate(keys[:max(frames) + 1]):
        g.view = i in frames
        g.step(k, pokes.get(i, ()))
        if g.view: out[tape, i] = g.image()
    g.p.stop(save=False)
    return out


def more():
    g = Game(ROOT / 'build/wickfall-more')
    bot = Bot(g, 3)
    out = {}
    for i in range(max(f for _, f in MORE) + 1):
        if g['state'] == 1 and g['hearts'] < 4: g['hearts'] = 4
        g.view = any(i == f for _, f in MORE)
        g.step(bot.keys())
        if g.view: out[i] = g.image()
    g.p.stop(save=False)
    s, gap, top = 3, 24, 34
    w, h = 160 * s, 144 * s
    sheet = Image.new('RGB', (gap + 3 * (w + gap), top + 2 * (h + top + 8)), (18, 18, 22))
    d = ImageDraw.Draw(sheet)
    for n, (name, f) in enumerate(MORE):
        x, y = gap + n % 3 * (w + gap), top + n // 3 * (h + top + 8)
        d.text((x, y - 26), name, fill=(255, 200, 110), font=ImageFont.load_default(20))
        sheet.paste(out[f].resize((w, h), 0), (x, y))
    sheet.save(ROOT / 'art/wickfall_more.png', optimize=True)


def main():
    tapes = {t: {f for _, u, f in MOMENTS if u == t} for _, t, _ in MOMENTS}
    fall = range(20, 620, 2)
    jobs = [(rom, t, f) for rom in (OLD, NEW) for t, f in tapes.items()] + [(NEW, 'fall0.tape', set(fall))]
    with Pool(2) as pool:
        done = pool.map(pick, jobs, chunksize=1)
    half = len(tapes)
    old, new = ({k: v for d in part for k, v in d.items()} for part in (done[:half], done[half:half * 2]))
    s, gap, top = 3, 24, 34
    w, h = 160 * s, 144 * s
    font = ImageFont.load_default(20)
    sheet = Image.new('RGB', (gap + 2 * (2 * w + 8 + gap), top + (h + top + 8) * (len(MOMENTS) // 2) + gap), (18, 18, 22))
    d = ImageDraw.Draw(sheet)
    for n, (name, t, f) in enumerate(MOMENTS):
        x, y = gap + n % 2 * (2 * w + 8 + gap), top + n // 2 * (h + top + 8)
        d.text((x, y - 26), name + ': before', fill=(150, 150, 160), font=font)
        d.text((x + w + 8, y - 26), 'after', fill=(255, 200, 110), font=font)
        for i, side in enumerate((old, new)): sheet.paste(side[t, f].resize((w, h), 0), (x + i * (w + 8), y))
    sheet.save(ROOT / 'art/wickfall_before_after.png', optimize=True)
    ims = [done[-1]['fall0.tape', i].resize((320, 288), 0) for i in fall]
    wide = Image.new('RGB', (320, 288 * 8))
    for i in range(8): wide.paste(ims[i * len(ims) // 8], (0, 288 * i))
    pal = wide.quantize(255, dither=0)
    ims = [i.quantize(palette=pal, dither=0) for i in ims]
    ims[0].save(ROOT / 'art/wickfall.gif', save_all=True, append_images=ims[1:], duration=33, loop=0, optimize=False)
    more()


if __name__ == '__main__': main()
