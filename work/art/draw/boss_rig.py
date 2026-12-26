"""The live rig: one table of parts, poses and moves, and a player that uses only the sums the game's processor can do each frame."""
from kit import np
from fighter import packs
NONE = 255
RIGID, EASE, SPRING, BETWEEN = range(4)
ALONG, HEADING = 1, 2                                                     # ways a part picks its own picture
HURTS, OPEN, AIM, KEEP, TRAIL, SHAKE, REACH = 1, 2, 4, 8, 16, 32, 64                  # step flags; KEEP: carry on at the last step's speed.
                                                                          # REACH: the speed down is a height in pixels to ease to, and ay how gently
SPOT = 2                                                                  # beside a picture's flip: x counts from the spot AIM noted, not from the parent
                                                                          # AIM notes where the hero is. A boss that `walks` goes there itself
def line_of(w):
    l = np.zeros(320, int)
    for _, y in w: l[y + 160:y + 176] += 1
    return l
def pack(a, x, y):
    best = min((tuple(q) for q in packs(a)), key=lambda w: (len(w) + 1.5 * line_of(w).max(), len(w))); return [(q[0] + x, q[1] + y) for q in best]
def cut_tiles(a, x, y, w):
    """8x16 pixels for each sprite; what two cover goes to the first."""
    big = np.zeros((400, 400), np.uint8); big[y + 200:y + 200 + a.shape[0], x + 200:x + 200 + a.shape[1]] = a; out = []
    for sx, sy in w: out.append(big[sy + 200:sy + 216, sx + 200:sx + 208].copy()); big[sy + 200:sy + 216, sx + 200:sx + 208] = 0
    assert not big.any(); return out
class Boss:
    """parts: (name, parent, x, y, how, lag, most x, most y, turn, slot). Poses: {part: (dx, dy, picture, flip)}; what a pose leaves out comes from its base.
    moves: name -> steps (pose, frames, vx, vy, ay, flags, hurting parts, open parts, cue). Speeds are in sixteenths of a pixel, ay in 256ths."""
    def __init__(s, name, area): s.name, s.area = name, area; s.parts = []; s.pics = []; s.pic_id = {}; s.poses = []; s.pose_id = {}; s.moves = {}; s.order = []; s.cues = ['']; s.look = 0; s.fixed = 1; s.share = {}; s.back = {}; s.whole = []; s.walks = 0; s.walls = []
    def part(s, name, parent=None, x=0, y=0, how=RIGID, lag=0, mx=0, my=0, turn=0, to=None): s.parts.append(dict(name=name, parent=NONE if parent is None else s.no(parent), x=x, y=y, how=how, lag=lag, mx=mx, my=my, turn=turn, to=to)); return s
    def no(s, n): return next(i for i, p in enumerate(s.parts) if p['name'] == n)
    def pic(s, name, d, pal=0, group=None):
        a, x, y = d; w = pack(a, x, y); ys, xs = np.nonzero(a > 1); s.pic_id[name] = len(s.pics)
        s.pics.append(dict(name=name, a=a, x=x, y=y, spots=w, tiles=cut_tiles(a, x, y, w), pal={0: 1, 1: 3}.get(pal, pal),   # 0 the main palette, 1 the second, 2 danger
                            box=(int(xs.min()) + x, int(ys.min()) + y, int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1)))
    def pose(s, name, base=None, **kw):
        r = dict(s.poses[s.pose_id[base]]['parts']) if base else {}; wall = kw.pop('wall', s.poses[s.pose_id[base]]['wall'] if base else '')   # the background picture this pose wants; '' leaves it alone
        for k, v in kw.items():
            i = s.no(k); old = r.get(i, (0, 0, NONE, 0)); v = tuple(v) if isinstance(v, (tuple, list)) else (old[0], old[1], v)
            r[i] = (v[0], v[1], (old[2] if len(v) < 3 else NONE if v[2] is None else s.pic_id[v[2]] if isinstance(v[2], str) else v[2]), v[3] if len(v) > 3 else (old[3] if len(v) < 3 else 0))
        s.pose_id[name] = len(s.poses); s.poses.append(dict(name=name, wall=wall, parts={i: r.get(i, (0, 0, NONE, 0)) for i in range(len(s.parts))}))
    def cue(s, c):
        if c not in s.cues: s.cues.append(c)
        return s.cues.index(c)
    def move(s, name, *steps):
        q = []
        for st in steps:
            pose, n, vx, vy, ay, fl, hurts, opens, cue = list(st) + [0, 0, 0, 0, '', '', ''][len(st) - 2:]
            bits = lambda t: sum(1 << s.no(p) for p in (t.split() if isinstance(t, str) else t))
            q.append((s.pose_id[pose], n, vx, vy, ay, fl, bits(hurts), bits(opens), s.cue(cue)))
        s.moves[name] = q
def asr(v, n): return v >> n
class Player:
    """Runs a rig. `r` needs parts, poses (lists of rows), moves, pics, order; from the drawings or from the compiled bytes."""
    def __init__(s, r, x, y, face=1): s.r = r; s.x, s.y = x << 8, y << 8; s.vx = s.vy = s.ay = 0; s.face = face; s.path = [(x, y)] * 128; s.p = [[x << 8, y << 8, 0, 0] for _ in r.parts]; s.pic = [NONE] * len(r.parts); s.shown = list(s.pic); s.flip = [0] * len(r.parts); s.steps = []; s.t = 0; s.i = 0; s.half = 0; s.bytes = 0; s.late = 0; s.spot = x
    def start(s, move, aim=None): s.steps = s.r.moves[move]; s.i = -1; s.t = 0; s.aim = aim; s.next(); return s
    def next(s):
        s.i += 1
        if s.i >= len(s.steps): s.i = len(s.steps) - 1; s.done = True; return
        s.done = False; pose, n, vx, vy, ay, fl, _, _, cue = s.steps[s.i]; s.t = n; s.cue = cue
        if not fl & KEEP: s.vx, s.vy, s.ay = vx * 16, 0 if fl & REACH else vy * 16, 0 if fl & REACH else ay; s.to = (vy << 8, ay or 3)
        if fl & AIM and s.aim is not None:
            s.spot = s.aim() if callable(s.aim) else s.aim
            if s.r.walks: s.x = s.spot << 8
    @property
    def step(s): return s.steps[s.i]
    def snap(s):
        for _ in range(90): s.move_parts()
    def tick(s):
        """One frame. Returns the cue of a step that has just begun."""
        c = s.cue; s.cue = 0; s.vy += s.ay; s.x += s.vx * s.face; s.y += s.vy + (asr(s.to[0] - s.y, s.to[1]) if s.step[5] & REACH else 0); px, py = s.path[0]; hx, hy = s.x >> 8, s.y >> 8
        while max(abs(hx - px), abs(hy - py)) >= 2: px += max(-2, min(2, hx - px)); py += max(-2, min(2, hy - py)); s.path = [(px, py)] + s.path[:127]
        s.move_parts(); s.stream(); s.t -= 1
        if s.t <= 0 and not s.done: s.next()
        return c
    def move_parts(s):
        pose = s.r.poses[s.step[0]]; fl = s.step[5]
        for i, q in enumerate(s.r.parts):
            me = s.p[i]; dx, dy, pic, flip = pose[i]; bx, by = (s.x, s.y) if q['parent'] == NONE else s.p[q['parent']][:2]
            tx = bx + ((q['x'] + dx) * s.face << 8); ty = by + (q['y'] + dy << 8); tx = (s.spot + dx * s.face << 8) if flip & SPOT else tx; flip &= 1; how, lag = q['how'], q['lag']
            if fl & TRAIL and q['turn'] == ALONG: me[0], me[1] = (v << 8 for v in s.path[min(127, q['lag2'])]); tx = ty = None
            elif how == RIGID: me[0], me[1] = tx, ty
            elif how == EASE: me[0] += asr(tx - me[0], lag); me[1] += asr(ty - me[1], lag)
            elif how == SPRING:
                for k, t in ((0, tx), (1, ty)): me[2 + k] += asr(t - me[k], lag & 15); me[2 + k] -= asr(me[2 + k], lag >> 4); me[k] += me[2 + k]
            elif how == BETWEEN: ex, ey = s.p[q['to']][:2]; me[0] = tx + asr((ex - bx) * lag, 3); me[1] = ty + asr((ey - by) * lag, 3)
            if tx is not None and how in (EASE, SPRING):
                for k, m, b in ((0, q['mx'], bx), (1, q['my'], by)):
                    if m: me[k] = max(b - (m << 8), min(b + (m << 8), me[k]))
            f = flip ^ (s.face < 0)
            if q['turn'] == ALONG and pic != NONE:
                ox, oy = (bx, by) if how != BETWEEN else s.p[q['to']][:2]; mx, my = me[:2] if how != BETWEEN else (bx, by)   # a link lies along the whole line it belongs to
                ux, uy = asr(ox - mx, 8), asr(oy - my, 8); ax, ay = abs(ux), abs(uy); k = 0 if ax > 2 * ay else 2 if ay > 2 * ax else 1 if (ux < 0) != (uy < 0) else 3
                pic += k; f = 0
            if q['turn'] == HEADING and fl & TRAIL and pic != NONE:
                ax, ay = abs(s.vx), abs(s.vy); pic += (0 if ax > 2 * ay else 1 if 2 * ax > ay else 2) + (0 if s.vy < 0 or ax > 2 * ay else 2); f = (s.vx < 0) ^ (s.face < 0)
            s.pic[i] = pic if pic == NONE else pic + s.half * s.r.look; s.flip[i] = f
    def stream(s):
        """Copies at most 256 bytes a frame; a part keeps its old picture until its turn comes. The parts of a `whole` body have
        two places each in video memory: the new pictures load into the spare one, and all of them change together."""
        room = 256; r = s.r; new = [(n, s.flip[i]) for i, n in enumerate(s.pic)]; s.shown_flip = getattr(s, 'shown_flip', list(s.flip))
        def load(n):
            nonlocal room
            need = len(r.pics[n]['tiles']) * 32
            if need > room: s.late += 1; return False
            room -= need; s.bytes += need; return True
        w = r.whole
        if w and any(new[i][0] != s.shown[i] for i in w):
            goal = tuple(new[i][0] for i in w)
            if goal != getattr(s, 'goal', None): s.goal = goal; s.wait = [i for i in w if new[i][0] != NONE]
            while s.wait and load(new[s.wait[0]][0]): s.wait.pop(0)
            if not s.wait:
                for i in w: s.shown[i], s.shown_flip[i] = new[i]
                s.goal = None
        else:
            for i in w: s.shown_flip[i] = new[i][1]
        for i, (n, f) in enumerate(new):
            if i in w: continue
            slot = r.parts[i]['slot']
            if n == s.shown[i] or n == NONE or any(s.shown[j] == n and r.parts[j]['slot'] == slot for j in range(len(new))) or load(n): s.shown[i], s.shown_flip[i] = n, f
    def sprites(s, floor=0, pal=4):
        """Front to back. All but the first part take turns at the back, so no part is the one to go missing for long."""
        s.turn = getattr(s, 'turn', 0) + 1; out = []; q = s.r.order; rest = [i for i in q[s.r.fixed:] if s.shown[i] != NONE]; k = s.turn % max(1, len(rest))
        for i in q[:s.r.fixed] + rest[k:] + rest[:k]:
            if s.shown[i] == NONE: continue
            q = s.r.pics[s.shown[i]]; x, y = s.p[i][0] >> 8, s.p[i][1] >> 8
            if y + q['y'] >= floor: continue                                   # nothing of it shows above the floor
            both = list(zip(q['spots'], q['tiles']))
            for (sx, sy), t in (both[::-1] if s.turn // max(1, len(rest)) & 1 else both): out.append((x + (-8 - sx if s.shown_flip[i] else sx), y + sy, t, pal + q['pal'], bool(s.shown_flip[i])))
        return out
class Table:
    """The numbers a Player needs, straight from the drawings."""
    def __init__(s, b):
        s.parts = [dict(p) for p in b.parts]; s.poses = [[p['parts'][i] for i in range(len(b.parts))] for p in b.poses]; s.moves = b.moves; s.pics = b.pics; s.order = [b.no(n) for n in b.order]; s.look = b.look; s.fixed = b.fixed; s.whole = [b.no(n) for n in b.whole]; s.walks = b.walks; s.cues = b.cues; s.names = [p['name'] for p in b.poses]; s.wall = [p['wall'] for p in b.poses]
        for i, p in enumerate(s.parts): p['slot'] = b.no(b.share[p['name']]) if p['name'] in getattr(b, 'share', {}) else i; p['lag2'] = getattr(b, 'back', {}).get(p['name'], 0); p['to'] = b.no(p['to']) if p['to'] else 0
        s.slots()
    def slots(s):
        """The most tiles each slot ever holds, over every pose and look."""
        s.need = {}
        for row in s.poses:
            for i, (_, _, pic, _) in enumerate(row):
                if pic == NONE: continue
                t = s.parts[i]['turn']
                for k in range({0: 1, ALONG: 4, HEADING: 5}[t]):
                    for h in ((0, s.look) if s.look else (0,)):
                        if pic + k + h < len(s.pics): j = s.parts[i]['slot']; s.need[j] = max(s.need.get(j, 0), len(s.pics[pic + k + h]['tiles']) * 2)
