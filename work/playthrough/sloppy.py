"""A slow controller. Reconsider every 12 frames and miss one B press per triple."""
import random

import klib as k


def play(g, start):
    rng = random.Random(start)
    g.step('', start)
    assert g.page() == 12
    g.play('s2 58')
    seed = g.word('run_seed')
    r = g.r
    attempts = misses = 0
    drop = -1
    room = None
    faults = []
    reason = 'time out'
    for _ in range(6000):
        if not r('masks'):
            reason = 'death'
            break
        if r('run_wins'):
            reason = 'win'
            break
        if r('room') != room:
            room = r('room')
            entered = moved = g.frames
            last = g.pos()
            flap = 0
            retry = 0
        if r('leave') or r('shade_bg') != 3 or r('asleep'):
            g.step('', 12)
            moved = g.frames
            continue

        x, y = g.pos()
        blocked = g.frames - moved
        if last != (x, y):
            moved = g.frames
            last = x, y
            blocked = 0
        enemies = g.actors(*range(1, k.SMOKE))
        fighting = enemies and (r('ambush') or r('doors_on') or r('waves'))
        if not fighting and blocked >= 60 and room not in faults:
            faults.append(room)
            g.log('lost', g.pos())
        if blocked >= 240 or g.frames - entered >= 2400:
            reason = 'stuck' if blocked >= 240 else 'no progress'
            break
        direction = 'r'
        jump = False
        down = False
        attack = True
        if fighting:
            _, tx, ty, *_ = min(enemies, key=lambda a: abs(a[1]-x)+abs(a[2]-y))
            direction = g.steer(tx, 14)
            if (r('face') == 0) != (tx > x):
                direction = g.steer(tx, 0)
            jump = ty < y-25 and r('ground')
            down = ty > y+18 and r('on_ledge') and abs(x-tx) < 32
        elif room == 92:
            jump = 72 <= x <= 124 and r('ground')
        elif room == 95:
            jump = r('ground') and (x < 30 or 96 < x < 152)
        elif room == 84:
            direction = g.steer(88, 7)
            attack = False
        elif room < 92:
            # Follow the passage, using only the local room and its open doors.
            sides = [s for s in range(4) if r('run_exits', s) != 255
                     and not r('run_locks', s) and s != r('run_enter')]
            side = sides[0] if sides else None
            if side is None:
                direction = ''
                attack = False
            elif side < 2:
                direction = 'lr'[side]
                jump = r('ground') and blocked >= 24
            else:
                cells = g.grid().door(side)
                direction = g.steer(sum(x*16 for x, _ in cells)//len(cells), 7)
                jump = r('ground') and (side == 2 or blocked >= 24)
                down = side == 3 and r('on_ledge')
        # If the straight route fails, try dropping or back up for another jump.
        if not fighting and blocked >= 60 and not retry:
            if r('on_ledge'):
                down = True
            else:
                retry = 4
                back = 'l' if direction == 'r' or x > r('room_right')//2 else 'r'
        if retry:
            direction = back
            retry -= 1
            jump = retry == 0 and r('ground')
        if down:
            g.play('db4 8')
            flap = 0
            continue

        # A held jump lasts 18 frames. Plan the second press 24 frames later.
        if jump and not flap:
            flap = 4
        b = ''
        if flap in (4, 2):
            if attempts % 3 == 0:
                drop = rng.randrange(3)
            if attempts % 3 == drop:
                misses += 1
            else:
                b = 'b'
            attempts += 1
        elif flap:
            b = 'b' if 'b' in g.held else ''
        if direction and r('tap_wait') and g.buttons[direction] not in g.held:
            direction = ''
        g.step(direction + b + ('a' if attack else ''), 6)
        g.step(direction + (b if flap in (4, 2) else ''), 6)
        flap = max(0, flap-1)
    assert not g.dashes, g.dashes
    print(f'slow start {start} seed {seed:04x} {reason} room {room} frame {g.frames}'
          f' missed {misses}/{attempts} lost {faults} position {g.pos()}')
