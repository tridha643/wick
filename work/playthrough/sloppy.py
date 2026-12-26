"""A slow controller. Reconsider every 12 frames and miss one B press per triple."""
import random

import klib as k
from recovery import Detour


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
    taken = set()
    while True:
        if not r('masks'):
            reason = 'death'
            break
        if r('run_wins'):
            reason = 'win'
            break
        if r('room') != room:
            room = r('room')
            moved = g.frames
            last = g.pos()
            flap = 0
            detour = None
            target = None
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
        # Use the prompt that is actually visible. Do not swap a dropped
        # weapon back on the next decision, or open the shop by mistake.
        drops = [a for a in g.actors(k.WEAPON) if abs(a[1]-x) <= 13 and abs(a[2]-y) <= 6]
        pickup = (room, *drops[0][1:3]) if drops else None
        if (pickup and not fighting and r('near_weapon') and not r('near_gift') and
                pickup not in taken and not flap and r('ground')):
            taken.add(pickup)
            g.play('u4 8')
            g.log('pickup, gear', r('blade'), r('ember'))
            continue
        if not fighting and blocked >= 60 and room not in faults:
            faults.append(room)
            g.log('lost', g.pos())
        side = None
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
            spikes = g.grid().g[-1]
            jump = r('ground') and any(c == '^' and 12 <= 16*i-x <= 40
                                       for i, c in enumerate(spikes))
        elif room == 84:
            direction = g.steer(88, 7)
            attack = False
        elif room == 96 and not r('lit'):
            # The Great Lamp must be struck before the door opens.
            lamps = g.actors(k.GREAT)
            if lamps:
                _, tx, ty, *_ = lamps[0]
                direction = g.steer(tx, 8)
                jump = r('ground') and y > ty
        elif room < 92 or room >= 97:
            # Follow the passage, using only the local room and its open doors.
            sides = [s for s in range(4) if r('run_exits', s) != 255
                     and not r('run_locks', s) and s != r('run_enter')]
            side = sides[0] if sides else None
            if side is not None and r('run_leave') in sides and r('run_arrive') != r('run_enter'):
                side = r('run_leave')
            if side is None and r('run_kind') in (k.TREASURE, k.TRIAL):
                side = r('run_enter')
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
        # After a failed crossing, steer through intermediate landings.
        # Keep the same twelve-frame reactions and the same missed presses.
        if room == 96 and r('lit') and detour and detour.goal[0] != r('room_right'):
            detour = target = None
        if not fighting and r('boss_phase') != 2 and (blocked >= 60 or g.frames-g.progress.last >= 150):
            if room == 96 and not r('lit') and g.actors(k.GREAT):
                goal = tuple(g.actors(k.GREAT)[0][1:3])
            else:
                if side is None:
                    side = 3 if room == 84 else 1
                cells = g.grid().door(side)
                goal = (sum(x*16 for x, _ in cells)//len(cells), max(y for _, y in cells)*16) if cells else g.pos()
            if detour is None or goal != detour.goal:
                detour = Detour(g, goal)
                g.log('replan', goal, 'from', g.pos())
        if detour and not fighting:
            if r('ground') and not flap:
                target = detour.next()
            if target:
                tx, ty = target
                if abs(x-tx) < 9 and abs(y-ty) < 8 and target == detour.goal:
                    detour = target = None
                else:
                    direction = g.steer(tx, 7)
                    jump = r('ground') and (ty < y or ty == y and abs(tx-x) > 24)
                    down = ty > y and r('on_ledge')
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
