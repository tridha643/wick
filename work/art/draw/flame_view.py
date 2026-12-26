"""Key poses at the four flame sizes, at real size and at 4x."""
from export_hero import *
from kit import to8
from fighter import paint
SHOW = ['idle_1', 'run_1', 'run_5', 'rise', 'fall_1', 'land_1', 'roll_1', 'roll_3', 'roll_6', 'slash_a2', 'slash_c1', 'fire_1', 'fire_up_1', 'thrust_2', 'dash_2', 'hurt_1', 'heal_2', 'sit_1']
if __name__ == '__main__':
    BG = [(7, 14, 18), (12, 14, 3), (3, 5, 11), (28, 18, 6)]
    B, Hd, Fi, _ = LOOKS['suit']; o = Image.new('RGB', (len(SHOW) * 44, 4 * 60))
    for s in SIZES:
        for i, n in enumerate(SHOW):
            c = Image.new('RGB', (44, 60), to8(BG[s - 1])); x0, y0 = 22, 56; mood, _ = sorted(shows[n], key=str)[0]; st = int(n[-1]) - 1 if n.startswith('roll') else 0
            if flame_at(n) and mood: a, x, y, _ = flames[mood, st, s]; fx, fy = flame_at(n); paint(c, a, x0 + fx + x, y0 + fy + y, Fi)
            for k, a, x, y, _ in reversed(frames[n][1]): paint(c, a, x0 + x, y0 + y, {'body': B, 'head': Hd, 'iron': STEEL}.get(k, Fi))
            for w, (hx, hy), row in held_of(n):
                a, x, y, _ = guns[GUNN[row - 32]] if row >= 32 else blades[ANGLES[row]]; paint(c, a, x0 + hx + x, y0 + hy + y, STEEL)
            o.paste(c, (i * 44, (s - 1) * 60))
    o.save('../hero_flames_1x.png'); h = o.width // 2; q = Image.new('RGB', (h, 480)); q.paste(o.crop((0, 0, h, 240)), (0, 0)); q.paste(o.crop((h, 0, o.width, 240)), (0, 240)); q.resize((h * 4, 1920), 0).save('../hero_flames.png')
