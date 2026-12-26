"""Fight a gun line while keeping acolytes at the edge of the blade."""
import klib as k

GUN = k.K['gunner']
MELEE = {k.K[name] for name in ('acolyte', 'tough_acolyte', 'shield_bearer', 'tough_shield_bearer')}


def incoming(g):
    """Where a bolt will be over the next ten frames, relative to Wick."""
    x, y = g.pos()
    if not g.r('throws_n'):
        return
    # knight.blood throw records have lifetime at 0, signed velocity in
    # sixteenths at 5 and 6, and the thrower's kind at 15.
    shots = g.p.memory[k.SYM['throws']:k.SYM['throws']+128]
    soonest = None
    for i in range(0, 128, 16):
        if shots[i] < 2 or shots[i+15] != GUN:
            continue
        dx, dy = shots[i+1]-x-4, shots[i+3]-y
        vx, vy = (shots[i+j] for j in (5, 6))
        vx -= 256 if vx >= 128 else 0
        vy -= 256 if vy >= 128 else 0
        for t in range(min(11, shots[i])):
            if abs(dx+vx*t/16) < 11 and -18 < dy+vy*t/16 < 11:
                if soonest is None or t < soonest[1]:
                    soonest = dx, t
                break
    return soonest


def defend(g, living, travel=''):
    r = g.r
    x, y = g.pos()
    if r('roll_time'):
        return travel
    bolt = incoming(g)
    ready = r('ground') and not r('on_ledge') and not r('roll_wait')
    if travel:
        ahead = 1 if travel == 'r' else -1
        if ready and any(kind in MELEE and 0 < (tx-x)*ahead < 40 and abs(ty-y) <= 36
                         for kind, tx, ty, *_ in living):
            return travel + 'db'
        if bolt:
            if ready:
                return travel+'db'
            return travel+'b'
        return travel+g.slash()
    # Acolytes can roll through the first cut. Dodge at contact or
    # during the last ten frames of a nearby wind-up.
    for i in range(0x400, 0x4c0, 16):
        kind, tx, ty, _, _, _, state = g.mem[i:i+7]
        if kind not in MELEE or abs(ty-y) > 24 or abs(tx-x) > 46:
            continue
        close = abs(tx-x) < 24 and state in (0, 7)
        swing = state == 2 or state == 1 and g.mem[i+13] < 10
        if (close or swing) and not r('inv') and 'b' not in g.held:
            d = 'l' if tx < x else 'r'
            if ready:
                return d+'db'
            if r('ground'):
                return d+'b'
    # Turn the bolt back with a fresh cut. With fewer than three frames
    # to spare, roll on stone or dash in the air.
    if bolt and not r('inv') and not r('cut') and not r('cut_wait'):
        dx, t = bolt
        d = 'l' if dx < 0 else 'r'
        if t < 3 and (ready or not r('ground') and not r('dashed')) and 'b' not in g.held:
            return d+'db'
        return d + ('a' if 'a' not in g.held else '')
    if not living:
        if not r('ambush'):
            return g.steer(42 if x < r('room_right')//2 else r('room_right')-42)
        if r('ground') and (r('kindle') or r('masks') < r('masks_max') and r('glow') >= r('run_heal')):
            return 'da'
        return g.steer(23 if x < r('room_right')//2 else r('room_right')-23)
    if r('kindle') >= 20:
        return 'da'

    kind, tx, ty, *_ = min(living, key=lambda a: abs(x-a[1])+2*abs(y-a[2]))
    dx, dy = tx-x, ty-y
    d = abs(dx)
    aim = 'r' if dx > 0 else 'l'
    turn = (r('face') == 0) != (dx > 0)
    walk = aim if d > 23 or turn else ''
    if dy > 17 and r('on_ledge') and d < 40:
        return 'db' if 'b' not in g.held else ''
    if dy > 32 and r('ground') and not r('on_ledge'):
        # Walk off the projecting stone, instead of attacking through it.
        return 'l' if x < r('room_right')//2 else 'r'
    if dy < -32:
        # Jump beside the stone the gunner is standing on, clear its lip,
        # then turn back. Jumping directly below just bonks the ceiling.
        if dy < -45:
            grid = g.grid().g
            row = ty//16+1
            gaps = [16*i for i, c in enumerate(grid[row]) if c != '#']
            if gaps:
                launch = min(gaps, key=lambda xx: abs(xx-tx))
                side = g.steer(launch, 2)
                if r('ground') and side:
                    return side
                if r('ground') or r('vy') >= 128:
                    return side + ('b' if not r('ground') or 'b' not in g.held else '')

        if d < 22 and dy > -48:
            return g.steer(tx, 8)+'u'+g.slash()
        if r('ground') or r('vy') >= 128 and 'b' in g.held:
            jump = 'b' if not r('ground') or 'b' not in g.held else ''
            return g.steer(tx, 8) + jump + ('u' if d < 20 else '') + g.slash()
    if g.preferred_blade != 0 and kind != k.K['shield_bearer'] and d > 23 and abs(dy) < 16 and (r('glow') or r('embers')):
        # Hold A to fire from outside their reach.
        return (aim if d > 110 or turn else '') + 'a'
    if dy > 20 and d < 14 and not r('ground'):
        return walk+'d'+g.slash()
    return walk+g.slash()


def heal(g):
    r = g.r
    charges = min(r('masks_max') - r('masks'), r('glow') // r('run_heal'))
    # Allow for the initial hold, then 44 frames per mask.
    if charges:
        g.play(f'da{27 + 44*charges} 7')
