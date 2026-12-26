"""After blood run, run ~/.wick-py/bin/python work/rooms/timings.py [room ...].

For the previous layouts, set ROM to the older build's stem and pass --before.
"""
import io
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
os.environ['WORK'] = str(ROOT)
sys.path.insert(0, str(ROOT / 'work/engine/tools'))
from klib import G
import poolview

# Last takeoff tile and first landing tile, indexed by the row of the feet.
DASH = {
    'thorn bed': (9, 5, 14, 5),
    'under the bells': (9, 7, 4, 7),
    'open stairwell': (4, 5, 9, 5),
    'flooded cellar': (7, 5, 12, 5),
    'dry dock': (6, 6, 1, 6),
}
WINGS = {
    'scaffold': (12, 14, 13, 8),
    'window seat': (4, 9, 3, 3),
    'too high': (6, 14, 7, 8),
    'dry fountain': (12, 8, 13, 2),
    'down the roots': (11, 8, 12, 2),
    'thread bridge': (12, 12, 13, 6),
    'there and back': (12, 9, 11, 4),
}


before = '--before' in sys.argv
if before:
    sys.argv.remove('--before')
    DASH.update({
        'thorn bed': (4, 3, 12, 3), 'under the bells': (10, 6, 2, 6),
        'open stairwell': (3, 3, 11, 3), 'flooded cellar': (3, 3, 11, 3),
        'dry dock': (10, 6, 2, 6),
    })
    WINGS.update({
        'window seat': (2, 9, 1, 3), 'thread bridge': (13, 12, 14, 6),
        'there and back': (10, 9, 9, 4),
    })


def sample(name, flip, tap=False):
    dash = name in DASH
    x, y, tx, ty = (DASH if dash else WINGS)[name]
    g = G(boot=150)
    room = poolview.number(name)
    g.goto(room, flip=flip)
    assert g.r('room') == room and g.r('room_flip') == flip
    if flip:
        end = g.r('room_w') - 1
        x, tx = end - x, end - tx
    sign = 1 if tx > x else -1
    side = 'right' if sign == 1 else 'left'
    if tap and not dash:
        x -= sign  # Leave room to dash across the rim.
    g.clear()
    for i in range(8):
        g.w('throws', 0, i*16)  # and whatever they had already thrown
    abilities = 1 if dash else (5 if tap else 4)
    for k, v in dict(abilities=abilities, masks=5, inv=0, px=16*x, py=16*y,
                     ground=1, vy=0, speed=0, winged=0, dashed=0, dir=int(sign < 0)).items():
        g.w(k, v)
    g.step(5)
    assert g.r('ground') and g.r('py') == y*16, (name, flip, g.info())
    save = io.BytesIO()
    g.p.save_state(save)
    wins = 0
    for i, second in enumerate(range(16, 32, 2)):
        for j, delay in enumerate((4, 8, 12, 16, 20) if dash else (14, 18, 22, 26, 30)):
            g.hold()
            save.seek(0)
            g.p.load_state(save)
            # Rotate takeoff across the last 24 px. Start already running.
            if dash:
                back = (2, 7, 12, 17, 22)[(i + j) % 5]
                g.hold(side)
                g.w('px', x*16 + sign*(8 - back - 1))  # one running frame before jump
                g.w('speed', 21)
                g.w('hfrac', 0)
                g.w('keys', 1 if sign > 0 else 2)
            g.step()
            last = second + delay
            # On climbs, tap to dash over the rim near the third peak.
            fire = last if dash else last + 16
            first = fire - 6 - i
            dashed = False
            for t in range(last + 55):
                # klib maps 'a' to jump (B on the default layout).
                steering = dash or (t >= first if tap else name != 'too high' or t >= last)
                if tap and (first-2 <= t < first or fire-2 <= t < fire):
                    steering = False
                keys = [side] if steering else []
                release = second-2 <= t < second or (not (dash and tap) and last-2 <= t < last)
                if not release:
                    keys.append('a')
                if dash and not tap and last <= t < last+3:
                    keys.append('down')
                g.hold(*keys)
                g.p.tick(1, False)
                if t >= fire and g.r('dash_time') and g.r('dashed'):
                    dashed = True
                if g.r('room') != room or g.r('masks') < 5:
                    break
                if t > 2 and g.r('ground'):
                    landed = g.r('py') == ty*16 and sign*(g.r('px')-tx*16) >= -11
                    wins += landed and (dashed or not (dash or tap))
                    break
    g.p.stop(save=False)
    return wins


if __name__ == '__main__':
    print('Landings / 40         direction   normal  mirror   tap  tap mirror')
    failed = False
    for name in sys.argv[1:] or [*DASH, *WINGS]:
        x, _, tx, _ = (DASH if name in DASH else WINGS)[name]
        direction = 'R/L' if tx > x else 'L/R'
        counts = [sample(name, flip, tap) for tap in (False, True) for flip in (0, 1)]
        print(f'{name:22} {direction} {counts[0]:10} {counts[1]:7} {counts[2]:5} {counts[3]:9}', flush=True)
        failed |= min(counts) < 30
    sys.exit(failed and not before)
