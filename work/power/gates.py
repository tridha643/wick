"""From the repo root with WORK set to a built cartridge's root:
PYTHONPATH=work/pages:work/engine/tools:tools python work/power/gates.py [sheet.png]
Stage the unlocked doors and optional gear, then use the engine and real pause menu.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

from pages import BANK, G, OILS, REST, SYM, line, page, ram, read, tap

gates = {1: (0, 3), 2: (0, 2), 3: (2, 3), 4: (2, 1), 5: (1, 2)}
names = ('Rootwell', 'Belfry', 'Cistern', 'Mothwood', 'Snuffer’s Hall')
pictures = {}


def equipment(g):
    return tuple(g.r('blade', i) for i in range(8)), tuple(g.r('run_oils', i) for i in range(3))


def enter(area, choice=255):
    g = G(boot=150, ram=bytes(8192))
    g.crossing()
    g.w('lit', 31)
    node, side = gates[area]
    g.walk(node)
    g.w('glow', 0)
    if choice != 255:
        g.w('run_oils', choice)
        g.w('blade', 3)
        g.w('ember', 12)
    sounds = []
    g.p.hook_register(BANK['fx_oil'], SYM['fx_oil'], sounds.append, 'oil')
    g.walk(128+area, side, wait=47)
    assert g.r('run_area') == area and g.r('run_step') == 1
    assert g.r('glow') == g.r('run_glow_max') and not g.wax() and not g.wax('run_bank')
    assert not any(g.r('run_points', i) for i in range(3))
    gear, oils = equipment(g)
    expected = {1: [], 2: [5], 3: [5], 4: [2], 5: [2, 5]}[area]
    if choice in expected:
        expected[expected.index(choice)] = 4 if area == 5 and choice == 2 else 1
    held = ([choice] if choice != 255 else []) + expected
    assert oils == tuple(held + [255]*(3-len(held))), (area, choice, oils)
    bits = g.r('run_oil_mask') + 256*g.r('run_oil_mask', 1)
    assert bits == sum(1 << oil for oil in held)
    assert bool(g.r('power_roll')) == (5 in held)
    assert gear[1] == 1 + int(area >= 4) and gear[5] == 1
    if choice == 255:
        assert g.r('w_damage') == (10 if area >= 4 else 8)
    else:
        assert gear[0::4] == (3, 12)
    assert sounds == (['oil'] if expected else [])
    assert page(g) is None and g.r('power_pop') == (7 if expected else 0)
    if expected:
        tiles = [200+gear[0]*2, 201+gear[0]*2, 199] if area >= 4 else []
        for oil in expected:
            tiles.extend((232+oil*2, 233+oil*2))
        assert [g.r('pw_tiles', i) for i in range(g.r('pw_wide'))] == tiles
    if choice == 255:
        if area > 1:
            pictures[names[area-1]] = g.p.screen.image.copy()
        image = ram(g)
        g.step(45)
        assert g.r('power_pop') != 7
        g.w('glow', 2)
        g.walk(1)
        g.walk(0)
        assert equipment(g) == (gear, oils) and g.r('glow') == 2 and g.r('power_pop') != 7
        g.p.stop(False)
        g = G(boot=150, ram=image)
        assert equipment(g) == (gear, oils) and g.r('glow') == g.r('run_glow_max')
        assert g.r('run_area') == area and g.r('power_pop') != 7
        if area == 5:
            for key in ('start', 'right', 'right'):
                tap(g, key, 14)
            for i, (name, effect) in enumerate([('THICK SKIN', 'IGNORE FIRST HIT'), ('HOT ROLL', 'ROLLING BURNS THEM')]):
                if i:
                    tap(g, 'down', 14)
                assert page(g) == OILS and read(g, 'pg_item') == 16+oils[i]
                assert (line(g, 14).strip(), line(g, 16).strip()) == (name, effect)
                pictures[name.title()] = g.p.screen.image.copy()
    g.p.stop(False)


def no_gift():
    g = G(boot=150, ram=bytes(8192))
    g.crossing()
    g.w('glow', 3)
    g.walk(133, 2)
    assert (g.r('run_area'), g.r('glow'), g.r('run_step')) == (0, 3, 0)
    g.walk(129, 3)
    g.walk(next(n for n in range(16) if g.r('run_nodes', 8*n) == REST))
    g.w('glow', 2)
    gear = equipment(g)
    g.walk(128+g.r('run_options'))
    assert g.r('run_step') == 2 and g.r('glow') == 2
    assert equipment(g) == gear and g.r('power_pop') != 7
    g.p.stop(False)


def sheet(path):
    out = Image.new('RGB', (692, 1004), '#11101c')
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype('DejaVuSans.ttf', 16)
    for i, (name, img) in enumerate(pictures.items()):
        x, y = 18+336*(i%2), 10+330*(i//2)
        draw.text((x, y), name, font=font, fill='#ffdb9a')
        out.paste(img.resize((320, 288), Image.Resampling.NEAREST), (x, y+25))
    out.save(path)


if __name__ == '__main__':
    no_gift()
    for area in gates:
        enter(area)
        if area > 1:
            for oil in range(9):
                enter(area, oil)
        print(names[area-1], 'passed', flush=True)
    if len(sys.argv) > 1:
        sheet(sys.argv[1])
