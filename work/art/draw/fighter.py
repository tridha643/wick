"""Wick, the lean fighter: every pose, animation and slash of the look test, built on rig.py."""
from rig import Rig, Fig, V, blade, tailored, dil, np, D, W, H, CX, GY
from hero_round import FIRE, STEEL, FL, MOODS, flame, paint, columns
from weapons import arc, SPARK, MUZZLE, HIT, PUFF, CLASH, burst
from kit import Pic, Image, to8
WICK = Rig(style=tailored, drop=1.0, reach=1.9, back=1.9, neck=3.9)


def slim(mood, i):
    """A flame no more than 8 wide, so that it costs one sprite a line."""
    c, st, fat, tip = MOODS[mood][0][i]
    while True:
        p = flame(3, c, st, fat, mood in ('flare', 'spit') and i == 0, tip); x = np.nonzero(p.a.any(0))[0]
        if x[-1] - x[0] < 8 or fat < .5: return p
        fat -= .04
FLAMES = {(f'{m}_{i + 1}', 3): slim(m, i) if m in ('swing', 'flare', 'calm', 'rise', 'fall') else FL[f'{m}_{i + 1}', 3] for m in MOODS for i in range(len(MOODS[m][0]))}


def rows(t): return np.array([[0 if c == '.' else int(c) for c in l] for l in t.split()], np.uint8)
# The head: a melted stub, 8x8 with its outline. Colour 3 is flame light soaking into the wax.
HEAD = {
    'up': rows("..1111.. .133331. 13322331 13222221 .1221211 .1221211 .1222221 ..11111."),
    'fwd': rows("...1111. ..133331 .1332233 .1322221 .1221211 .1221211 .122221. ..1111.."),
    'back': rows(".1111... 133331.. 23322331 13222221 .1212121 .1212121 ..122221 ...1111."),
    'shut': rows("...1111. ..133331 .1332233 .1322221 .1222221 .1211211 .122221. ..1111.."),
    'out': rows("........ ........ ........ ..1111.. .133221. 13222211 12222221 11111111"),
    'mean': rows("...1111. ..133331 .1332233 .1312221 .1221211 .1221211 .122221. ..1111.."),
}
HEAD['away'] = np.fliplr(HEAD['fwd'])
def head_of(f):
    (x, y), tilt, _ = f.head
    return HEAD[f.look if f.look in ('shut', 'mean', 'out', 'away') or str(f.look).startswith('spin') else 'fwd' if tilt > 9 else 'back' if tilt < -9 else 'up'], x - 4, y - 4


F = {}; HOW = {}
def f(n, **k): F[n] = WICK.pose(**k); HOW[n] = k
R, SL, DG, ST, DN = 0, 27, 45, 63, 90        # the blade's angles: level, slanting, diagonal, steep, straight down
# Idle: upright and unhurried. A breath lifts the chest and the tails drift after it.
for i, (b, t) in enumerate(((0, 0), (1, 6), (2, 14), (1, 10))):
    f(f'idle_{i + 1}', torso=8 + b * .5, near=(-20 - b, -24 - b * 2), far=(26 + b * 2, -4 - b), arm=(-27, -14 - b), off=(6 + b, 36 + b * 2), tail=((-14 - t * .6, 4), (-8 - t, 4), (-2 - t * 1.6, 3)), aim=180 - ST)
# After three quiet seconds he straightens his tie, then shoots a cuff.
STAND = dict(torso=8, near=(-20, -24), far=(26, -4), tail=((-14, 4), (-10, 4), (-4, 3)))
f('tie_1', **STAND, arm=(-27, -14), off=(40, 150), aim=180 - ST, cross=True)
f('tie_2', **STAND, arm=(-27, -14), off=(34, 196), aim=180 - ST, look='shut', cross=True)
f('tie_3', **{**STAND, 'torso': 5}, arm=(-29, -16), off=(40, 206), aim=180 - ST, look='shut', cross=True)
f('cuff_1', **STAND, arm=(-27, -14), off=(46, 112), aim=180 - ST, cross=True)
f('cuff_2', **STAND, arm=(-27, -14), off=(74, 98), aim=180 - ST, cross=True)
RUN = [((55, 22), (-34, -78), 0), ((38, -4), (-18, -105), 0), ((8, -22), (24, -100), 0), ((-24, -44), (60, -35), 2)]
def stride(i):
    a, b, l = RUN[i % 4]; n, r = (a, b) if i < 4 else (b, a)
    return dict(near=n, far=r, lift=l, foot=(30 if n[1] < -60 else 0, 30 if r[1] < -60 else 0),
                tail=((-84, 4), (-88 + 14 * np.cos(i * np.pi / 2), 4), (-92 + 22 * np.sin(i * np.pi / 2), 4)))
for i in range(8):
    sw = np.cos(i / 8 * 2 * np.pi)
    f(f'run_{i + 1}', torso=(36, 42, 38, 34)[i % 4], **stride(i), arm=(-10 - 55 * sw, 62 - 40 * sw), off=(-2 + 52 * sw, 78 + 42 * sw))
    f(f'run_fire_{i + 1}', torso=(16, 20, 18, 14)[i % 4], **stride(i), arm=(82, 88), off=(34, 126), look='mean')
f('turn', torso=-16, near=(46, 26), far=(16, -8), arm=(20, 60), off=(-50, -20), x=-3, tail=((50, 4), (70, 4), (84, 4)), foot=(-25, 0))
# The air. Each pose belongs to a speed, so a short hop and a whole jump both go through them in the time they take.
# Up: thrown off the back foot, one knee driving, then both gathered in. The coat hangs back along the way he came.
f('take_off', torso=16, near=(-30, -36), far=(-14, -24), arm=(-34, -22), off=(158, 172), y=13.5, tail=((-22, 5), (-10, 5), (-2, 5)), look='mean', foot=(65, 65))
f('take_off_2', torso=20, near=(-38, -48), far=(66, -18), arm=(-44, -26), off=(148, 168), y=13, tail=((-28, 5), (-14, 5), (-4, 5)), look='mean', foot=(60, 30))
f('drive', torso=20, near=(-34, -58), far=(96, 4), arm=(-54, -34), off=(126, 154), y=12, tail=((-32, 5), (-18, 5), (-8, 5)), foot=(50, 15))
f('rise', torso=22, near=(-6, -74), far=(104, -12), arm=(-58, -40), off=(104, 132), y=12, tail=((-44, 5), (-34, 5), (-22, 5)), foot=(35, 10))
f('tuck', torso=26, near=(44, -76), far=(108, -30), arm=(-62, -44), off=(82, 112), y=12, tail=((-62, 5), (-62, 5), (-52, 5)), foot=(20, 0))
# The turn: weightless, knees up, the coat floating past level, then the legs open for the way down.
f('top', torso=20, near=(66, -70), far=(108, -36), arm=(-82, -72), off=(88, 100), y=12, tail=((-86, 5), (-96, 5), (-92, 4)), foot=(20, 10))
f('over', torso=10, near=(36, -72), far=(90, -28), arm=(-98, -112), off=(98, 118), y=12, tail=((-104, 5), (-122, 5), (-128, 4)), foot=(30, 15))
# Down: arms and coat go up as the speed does. The plunge is only for a long drop.
f('unfurl', torso=14, near=(70, -66), far=(112, -34), arm=(-96, -112), off=(100, 124), y=12, tail=((-104, 5), (-120, 5), (-116, 4)), foot=(20, 10))
f('open', torso=12, near=(-10, -66), far=(66, -12), arm=(-116, -140), off=(108, 132), y=11.5, tail=((-106, 6), (-116, 6), (-140, 5)), foot=(40, 15))
f('fall_1', torso=12, near=(-30, -62), far=(48, -4), arm=(-132, -160), off=(122, 148), y=11.5, tail=((-104, 7), (-116, 6), (-146, 6)), foot=(45, 20))
f('fall_2', torso=10, near=(-26, -54), far=(42, 2), arm=(-136, -164), off=(126, 154), y=11.5, tail=((-98, 7), (-128, 7), (-162, 5)), foot=(45, 20))
# As fast as he gets: the legs swing in behind him and the coat lifts and beats.
f('stream_1', torso=16, near=(-40, -74), far=(20, -30), arm=(-140, -166), off=(134, 160), y=12, tail=((-96, 7), (-108, 7), (-124, 6)), foot=(50, 35))
f('stream_2', torso=15, near=(-38, -70), far=(18, -32), arm=(-144, -170), off=(138, 164), y=12, tail=((-112, 7), (-140, 7), (-120, 6)), foot=(50, 35))
f('stream_3', torso=14, near=(-36, -66), far=(17, -34), arm=(-140, -168), off=(136, 162), y=12, tail=((-122, 7), (-150, 7), (-172, 6)), foot=(50, 35))
f('plunge_1', torso=2, near=(-24, -44), far=(18, -14), arm=(-146, -168), off=(142, 166), y=12.5, tail=((-110, 7), (-150, 7), (-172, 7)), look='shut', foot=(60, 50))
f('plunge_2', torso=0, near=(-18, -36), far=(12, -20), arm=(-150, -174), off=(146, 172), y=12.5, tail=((-118, 7), (-140, 7), (-164, 7)), look='shut', foot=(60, 50))
f('land_1', torso=62, near=(30, -72), far=(98, -14), arm=(-88, -100), off=(20, 5), tail=((-112, 4), (-124, 4), (-128, 4)), look='shut')
f('land_2', torso=50, near=(22, -62), far=(92, -16), arm=(-70, -64), off=(25, 20), tail=((-96, 4), (-88, 4), (-66, 4)), look='mean')
f('land_3', torso=28, near=(-8, -47), far=(66, -14), arm=(-44, -20), off=(26, 60), tail=((-60, 4), (-40, 4), (-20, 4)))
# A small landing: only the knees give.
f('dip', torso=26, near=(20, -46), far=(66, -34), arm=(-40, -62), off=(52, 30), tail=((-112, 5), (-122, 5), (-128, 4)), look='shut')
# Landing at a run: he takes it in the knees and is running out of it, low, then less low. The steps go on into run_1.
f('skim_1', torso=66, near=(-36, -90), far=(94, -28), arm=(-84, -100), off=(40, 62), x=-1, tail=((-112, 4), (-126, 4), (-128, 4)), look='shut', foot=(20, 0))
f('skim_2', torso=62, near=(-8, -106), far=(62, -58), arm=(-70, -72), off=(50, 78), tail=((-104, 4), (-112, 4), (-104, 4)), look='shut', foot=(20, 0))
f('skim_3', torso=54, near=(36, -92), far=(6, -58), arm=(-44, -20), off=(20, 54), x=1, tail=((-96, 4), (-94, 4), (-84, 4)), look='mean', foot=(10, 15))
f('skim_4', torso=46, near=(74, -26), far=(-26, -58), arm=(-20, 20), off=(-10, 40), x=1, tail=((-90, 4), (-90, 4), (-86, 4)), look='mean', foot=(0, 25))
# Out of a long drop, standing: right down on one knee and a hand, held, then up.
f('slam_1', torso=78, near=(8, -86), far=(112, -6), arm=(-112, -130), off=(12, 0), tail=((-124, 4), (-150, 4), (-164, 4)), look='shut', foot=(55, 0))
f('slam_2', torso=66, near=(10, -86), far=(110, -8), arm=(-96, -104), off=(14, 2), tail=((-108, 4), (-122, 4), (-124, 4)), look='shut', foot=(60, 0))
f('slam_3', torso=48, near=(12, -80), far=(98, -10), arm=(-64, -50), off=(24, 30), tail=((-84, 4), (-70, 4), (-50, 4)), look='mean', foot=(45, 0))
# Roll: 24 frames, never taller than 14 pixels: a dive, a tucked body that turns once, and a low uncurl into the next move.
# In the turning frames the face is down against his knees, so only the flame shows where the head is.
# Tucked, drawn by hand: square shoulder top right, knees below it, a cuff where the hands lock, the face hidden in the gap between.
TUCK = """
...11111111...
..1333333331..
.133333333331.
.1333333133331
13333333133331
1333333331331.
133333333311..
1333331111221.
13333133333331
13333133333331
.133331333331.
.13333313331..
..13333113331.
...1111..111..
"""
def tuck(q):
    """The tucked body after q quarter turns, with the jacket tails dragging behind it."""
    f = Fig(); body = np.rot90(rows(TUCK), -q)
    hip = V(*((-4.5, -4), (-4, -11), (-1, -11), (-1, -3))[q])
    for dy in (-1.8, 1.4): f.put(f.limb([hip, hip + V(-4, dy * .5), hip + V(-6.4, dy * 1.2)], 1.7, .6), 3, dy < 0)
    y, x = GY - 14, CX - 7
    f.a[y:y + 14, x:x + 14] = np.where(body > 0, body, f.a[y:y + 14, x:x + 14])
    f.a[:GY - 14] = 0; f.a[GY:] = 0
    f.clean()
    f.head = (((5, -8), (1, -3), (-5, -7), (0, -11))[q], q * 90, None)
    return f
f('roll_1', torso=80, near=(-64, -84), far=(-48, -110), arm=(70, 84), off=(92, 96), y=6.5, tail=((-88, 4), (-84, 4), (-80, 4)), foot=(-20, -20), look='shut')
for i in range(4): F[f'roll_{i + 2}'] = tuck(i)
f('roll_6', torso=70, near=(48, -80), far=(104, -22), arm=(-60, -60), off=(52, 60), tail=((-92, 4), (-84, 4), (-76, 4)), look='mean')
def stream(i, size=3):
    """The flame blown flat along the back, for the dive and the uncurl: 16x8, its root at the right."""
    p = Pic(16, 8, 0)
    k, fat = {1: (.36, .6), 2: (.62, .8), 3: (1, 1), 4: (1, 1.12)}[size]; t = np.clip((15.5 - p.X) / 15.5 / k, 0, 1.01); mid = 2.2 + np.sin(t * 5 + i * 2) * .7 * t
    d = np.abs(p.Y - mid); w = 2.7 * fat * np.clip(1 - t, 0, 1) ** .6
    p.a[d < w] = 1; p.a[d < w - .8] = 2; p.a[(d < w * .55) & (t < (.55 if size < 4 else .85))] = 3
    if size == 1: p.a[p.a == 3] = 2; p.a[2, 13] = 3
    return p
STREAM = [stream(0), stream(1)]
def comet(i, size=3):
    """The smear of the roll, 32x16 with the body's middle at (24, 9): the flame's root rides the head round, and its tail drags behind in streaks."""
    p = Pic(32, 16, 0)
    hx, hy = F[f'roll_{i + 2}'].head[0]; hx, hy = hx + 24, hy + 16
    x, y = p.X - 24, p.Y - 9
    k, fat = {1: (.34, .55), 2: (.62, .8), 3: (1, 1), 4: (1, 1.2)}[size]; t = np.clip((hx - p.X) / (hx - (8., 5., 5., 5.)[i]) / k, 0, 1)
    mid = hy + (9 - hy) * np.minimum(1, t * 1.6) + np.sin(p.X * .55 + i * 2.1) * 1.6 * t
    w = 4.6 * fat * (1 - t) ** .55 * np.clip((hx + 3.4 - p.X) / 3, 0, 1) ** .5
    d = np.abs(p.Y - mid)
    p.a[(d < w + .6 * (t < 1)) & (p.X < hx + 3.4)] = 1; p.a[(d < w - .3) & (p.X < hx + 2.6)] = 2; p.a[(d < w * .62) & (t < (.72 if size < 4 else .92)) & (p.X < hx + 2)] = 3
    for k, (yy, x0, x1) in enumerate(((4, 0, 9), (8, 0, 13), (12, 1, 10))):            # loose streaks above and below
        q = (np.abs(p.Y - yy - .5) < .5) & (p.X > x0 + (i * 3 + k) % 4) & (p.X < x1 + (i * 3 + k) % 4)
        if size > 2 or (size == 2 and k == 1): p.a[q & (p.a == 0)] = 1 + (k == 1 or size == 4)
    if size == 1: p.a[p.a == 3] = 2; p.a[int(np.clip(hy, 3, 14)), int(np.clip(hx, 0, 31))] = 3
    p.a[:2] = 0; p.a[:, :(8, 5, 5, 5)[i]] = 0
    return p
SHELL = {f'roll_{i + 2}': comet(i) for i in range(4)}
MOODS['roll'] = ([0] * 6, 4)                                               # his flame in the roll: a step for each frame, at every size of flame
for _i in range(6):
    for _s in (1, 2, 3): FL[f'roll_{_i + 1}', _s] = Pic(16, 16, 0)
def roll_flame(i, size):
    """(picture, x, y from the feet) for frame roll_(i + 1)."""
    if 0 < i < 5: return comet(i - 1, size).a, -24, -16
    _, hx, hy = head_of(F[f'roll_{i + 1}']); return stream(i == 5, size).a, hx + (3 if size > 1 else 1) - 16, -14
# Slash one: from high behind to low in front, on a deep lunge.
f('slash_a1', torso=50, near=(-46, -58), far=(80, 2), arm=(80, 76), off=(-55, -70), x=2, tail=((-96, 4), (-108, 4), (-118, 4)), look='mean')
f('slash_a2', torso=54, near=(-50, -62), far=(86, -2), arm=(62, 52), off=(-64, -80), x=3, tail=((-86, 4), (-78, 4), (-72, 4)), aim=SL, look='mean')
f('slash_a3', torso=46, near=(-44, -56), far=(78, -4), arm=(44, 32), off=(-46, -50), x=2, tail=((-66, 4), (-50, 4), (-38, 4)), aim=SL, look='mean')
# Slash two: up out of the crouch, chest open.
f('slash_b1', torso=-4, near=(-38, -48), far=(42, 14), arm=(112, 122), off=(-55, -30), x=2, tail=((-46, 4), (-64, 4), (-80, 4)), look='mean', foot=(35, 0))
f('slash_b2', torso=-12, near=(-34, -46), far=(38, 14), arm=(112, 128), off=(-62, -40), x=2, tail=((-30, 4), (-44, 4), (-60, 4)), aim=-DG, look='mean', foot=(35, 0))
f('slash_b3', torso=0, near=(-30, -42), far=(38, 8), arm=(104, 128), off=(-34, -10), x=1, tail=((-32, 4), (-22, 4), (-12, 4)), aim=-ST)
# Slash three: hold the wind-up, then bring everything down.
f('slash_c1', torso=-26, near=(-18, -34), far=(88, -8), arm=(-92, -140), off=(-150, -125), x=-2, tail=((-10, 4), (4, 4), (14, 4)), aim=180 + ST, look='mean', head=10, foot=(0, -15))
f('slash_c2', torso=62, near=(-54, -60), far=(88, -8), arm=(76, 66), off=(84, 72), x=4, tail=((-112, 3.5), (-124, 3.5), (-128, 3)), look='shut')
f('slash_c3', torso=68, near=(-56, -62), far=(92, -12), arm=(62, 50), off=(70, 58), x=5, tail=((-118, 4), (-126, 4), (-128, 4)), aim=SL, look='shut')
f('slash_c4', torso=62, near=(-52, -60), far=(90, -12), arm=(58, 44), off=(66, 52), x=5, tail=((-90, 4), (-70, 4), (-50, 4)), aim=SL, look='mean')
f('slash_c5', torso=34, near=(-34, -52), far=(66, -10), arm=(0, 20), off=(30, 50), x=2, tail=((-60, 4), (-40, 4), (-22, 4)), aim=SL)
# The same cuts in the air, legs trailing.
AIR = dict(near=(-34, -66), far=(62, -26), y=11, foot=(45, 20))
f('air_a1', torso=40, **AIR, arm=(80, 76), off=(-55, -70), tail=((-96, 4), (-108, 4), (-118, 4)), look='mean')
f('air_a2', torso=44, **AIR, arm=(60, 48), off=(-62, -78), tail=((-86, 4), (-90, 4), (-94, 4)), aim=SL, look='mean')
f('air_b1', torso=-2, **AIR, arm=(112, 122), off=(-55, -30), tail=((-60, 4), (-76, 4), (-90, 4)), look='mean')
f('air_b2', torso=-8, **AIR, arm=(112, 128), off=(-62, -40), tail=((-44, 4), (-56, 4), (-68, 4)), aim=-DG, look='mean')
# Up and down.
f('up_1', torso=-4, near=(-28, -34), far=(30, 2), arm=(126, 152), off=(-40, -20), lift=0, tail=((-24, 4), (-14, 4), (-6, 4)), look='mean', head=-6, foot=(45, 0))
f('up_2', torso=-14, near=(-30, -40), far=(34, 6), arm=(-104, -140), off=(-30, 10), tail=((-16, 4), (-6, 4), (2, 4)), aim=180 + ST, look='mean', head=-6, foot=(45, 0))
f('up_3', torso=2, near=(-24, -32), far=(32, 0), arm=(-86, -100), off=(10, 40), tail=((-18, 4), (-10, 4), (-4, 4)), aim=180 + DG, foot=(20, 0))
f('down_1', torso=34, near=(56, -60), far=(84, -44), arm=(28, 6), off=(-70, -100), y=13, tail=((-108, 4), (-122, 4), (-128, 4)), look='shut', foot=(30, 20))
f('down_2', torso=30, near=(48, -66), far=(80, -48), arm=(22, 2), off=(-84, -112), y=13, tail=((-104, 4), (-118, 4), (-126, 4)), aim=DN, look='shut', foot=(30, 20))
f('bounce', torso=8, near=(74, -40), far=(92, -20), arm=(-120, -140), off=(110, 140), y=13, tail=((-40, 4), (-20, 4), (-6, 4)), foot=(30, 20))
# The finisher: gather, cross through them in one step, one shot back over the shoulder without looking, and the blade comes down.
f('coil', torso=52, near=(-6, -84), far=(84, -18), arm=(-58, -88), off=(64, 96), x=-3, tail=((-70, 4), (-54, 4), (-40, 4)), aim=180, look='mean')
f('through', torso=34, near=(-56, -70), far=(74, -4), arm=(122, 134), off=(-70, -88), x=5, tail=((-86, 5), (-96, 5), (-100, 4)), aim=-DG, look='shut')
f('no_look', torso=-2, near=(-16, -22), far=(24, 6), arm=(-104, -96), off=(8, 22), tail=((-20, 4), (-12, 4), (-6, 4)), look='shut', aim2=ST)
f('no_look_2', torso=5, near=(-16, -22), far=(24, 6), arm=(-116, -124), off=(12, 26), tail=((-34, 4), (-44, 4), (-50, 4)), look='shut', aim2=ST)
f('settle', torso=6, near=(-26, -30), far=(28, 4), arm=(46, 34), off=(-14, 8), tail=((-40, 4), (-26, 4), (-14, 4)), aim=SL, look='shut')
# Quick set: straight stabs, one hand and then the other, off a short step.
f('quick_1', torso=26, near=(-34, -42), far=(56, 0), arm=(86, 90), off=(-50, 40), x=1, tail=((-70, 4), (-76, 4), (-80, 4)), aim=R, aim2=ST, look='mean')
f('quick_2', torso=20, near=(-30, -38), far=(50, 0), arm=(20, 100), off=(-40, 50), x=1, tail=((-56, 4), (-50, 4), (-44, 4)), aim=R, aim2=ST, look='mean')
f('quick_3', torso=30, near=(-36, -46), far=(60, 0), arm=(-60, 30), off=(90, 90), x=2, tail=((-74, 4), (-82, 4), (-86, 4)), aim=DN, aim2=R, look='mean')
f('quick_4', torso=22, near=(-32, -40), far=(54, 0), arm=(-44, 44), off=(36, 104), x=2, tail=((-56, 4), (-48, 4), (-42, 4)), aim=ST, aim2=R, look='mean')
# Thrust set: coil, then the whole body behind the point.
f('thrust_1', torso=-12, near=(-22, -36), far=(56, -10), arm=(-74, 60), off=(84, 96), x=-2, tail=((-14, 4), (0, 4), (10, 4)), aim=R, look='mean')
f('thrust_2', torso=40, near=(-56, -62), far=(86, -6), arm=(66, 88), off=(-40, -60), x=5, tail=((-90, 3.5), (-92, 3.5), (-94, 3)), aim=R, look='mean')
f('thrust_3', torso=36, near=(-50, -58), far=(80, -4), arm=(60, 86), off=(-56, -60), x=4, tail=((-74, 4), (-60, 4), (-46, 4)), aim=R, look='mean')
# Firing: feet planted wide, both arms locked straight on the target. The shot kicks his arms up, his shoulders take it, and he is level again.
GUN = dict(near=(-34, -44), far=(44, 2))
f('fire_1', torso=-6, **GUN, arm=(94, 104), off=(46, 146), x=-1, tail=((-26, 4), (-40, 4), (-52, 4)), look='mean')
f('fire_2', torso=10, **GUN, arm=(84, 88), off=(34, 126), tail=((-34, 4), (-28, 4), (-22, 4)), look='mean')
f('fire_up_1', torso=-10, **GUN, arm=(114, 152), off=(118, 196), tail=((-10, 4), (0, 4), (6, 4)), look='mean', head=-8)
f('fire_up_2', torso=-4, **GUN, arm=(110, 150), off=(114, 194), tail=((-18, 4), (-10, 4), (-4, 4)), look='mean', head=-8)
f('fire_air_1', torso=-4, **AIR, arm=(94, 104), off=(46, 146), tail=((-70, 4), (-90, 4), (-104, 4)), look='mean')
f('fire_air_2', torso=12, **AIR, arm=(84, 88), off=(34, 126), tail=((-80, 4), (-96, 4), (-108, 4)), look='mean')
f('fire_down_1', torso=24, near=(62, -54), far=(86, -40), arm=(28, 14), off=(10, -18), y=14, tail=((-108, 4), (-122, 4), (-128, 4)), look='mean', foot=(30, 20))
f('fire_down_2', torso=30, near=(54, -62), far=(82, -46), arm=(22, 8), off=(4, -24), y=13, tail=((-100, 4), (-114, 4), (-124, 4)), look='mean', foot=(30, 20))
# Air dash: flat out, one arm ahead of him.
# THE DASH ON THE GROUND, two frames each. Thrown off the back foot and stretched by his own speed, one long bound with a stride in it, then gathered up into
# the first step of the run. The coat is a wave: each picture moves it on.
f('bolt_1', torso=60, near=(-62, -70), far=(98, 12), arm=(-78, -88), off=(70, 92), tail=((-116, 9), (-106, 9), (-112, 8)), look='mean', foot=(20, 0))
f('bolt_2', torso=66, near=(-72, -78), far=(92, 58), arm=(-84, -92), off=(66, 96), tail=((-110, 9), (-98, 9), (-112, 8)), look='mean', foot=(-10, -20), lift=1)
f('bolt_3', torso=64, near=(-30, -118), far=(74, 18), arm=(-70, -64), off=(34, 86), tail=((-112, 9), (-122, 8), (-100, 8)), look='mean', foot=(20, 0))
f('bolt_4', torso=62, near=(52, -76), far=(46, -46), arm=(-4, 40), off=(-20, 20), tail=((-127, 8), (-104, 8), (-126, 7)), look='mean', foot=(20, 0))
f('bolt_5', torso=54, near=(98, 18), far=(-44, -62), arm=(26, 84), off=(-70, -50), tail=((-110, 8), (-126, 7), (-104, 6)), look='mean', foot=(0, 20))
f('bolt_6', torso=45, near=(66, 24), far=(-34, -72), arm=(-30, 24), off=(20, 88), tail=((-112, 6), (-100, 6), (-116, 5)), foot=(0, 25))
# HE HOLDS ON: a sprint in the same long bounds, flat along the floor. A whole stride in eight pictures of two frames, from the reach `bolt_4` was gathering for.
SPRINT = [(92, 40), (64, 12), (10, -28), (-50, -56), (-76, -82), (-42, -124), (34, -88), (86, -16)]
for i in range(8):
    n, r = SPRINT[i], SPRINT[(i + 4) % 8]; sw = np.cos(i / 8 * 2 * np.pi); w = [15 * np.sin(i * np.pi / 2 - k * 1.3) for k in range(3)]
    f(f'blaze_{i + 1}', torso=(62, 70, 68, 62)[i % 4], near=n, far=r, arm=(-24 - 52 * sw, 30 - 62 * sw), off=(-8 + 62 * sw, 56 + 44 * sw), lift=(1, 0, 0, 2)[i % 4],
      tail=tuple((-113 + v, L) for v, L in zip(w, (9, 9, 8))), look='mean', foot=(30 if n[1] < -60 else 0, 30 if r[1] < -60 else 0))
# Back the way he came. The skid below has thrown all he wears ahead of him; he turns under it, low on a braced leg with a hand down, and waits like a
# runner on the line. Then he's thrown off that leg.
for i in range(3):
    w = [11 * np.sin(i * 2 * np.pi / 3 - k * 1.3) for k in range(3)]
    f(f'brake_{i + 1}', torso=(6, 20, 24)[i], near=(-60, (-46, -54, -56)[i]), far=((44, -60), (62, -58), (64, -60))[i], arm=((-70, -104), (-78, -112), (-80, -116))[i], off=((60, 20), (34, 2), (32, 0))[i], x=-1,
      tail=tuple(((-104, -92, -84)[i] + v, L) for v, L in zip(w, (9, 8, 7))), look='mean', foot=(-6, 0))
f('veer_1', torso=14, near=(-60, -58), far=(52, -62), arm=(-80, -108), off=(20, 40), x=-2, tail=((-96, 9), (-84, 8), (-100, 8)), look='mean', foot=(-10, 10))
f('veer_2', torso=40, near=(-66, -68), far=(84, -44), arm=(-40, -10), off=(80, 118), tail=((-112, 9), (-94, 9), (-110, 8)), look='mean', foot=(20, 0))
# Nobody holding him to it, he stops: heels in, leaning back, and the coat goes on without him.
f('skid_1', torso=-22, near=(62, -78), far=(74, 66), arm=(-70, -96), off=(96, 128), tail=((112, 7), (124, 7), (138, 6)), look='mean', foot=(-35, 0))
f('skid_2', torso=-14, near=(50, -62), far=(62, 50), arm=(-56, -74), off=(72, 104), tail=((98, 7), (108, 7), (122, 6)), look='mean', foot=(-20, 0))
f('skid_3', torso=-2, near=(24, -40), far=(44, 6), arm=(-34, -26), off=(34, 66), tail=((62, 7), (72, 7), (86, 5)), foot=(0, -10))
# THE DASH IN THE AIR: he kicks himself flat, one fist ahead, flies like a thrown knife with the coat beating, and opens out to fall.
f('dash_1', torso=60, near=(-58, -76), far=(52, -66), arm=(-76, -84), off=(82, 92), y=11, tail=((-112, 9), (-106, 9), (-112, 8)), look='mean', foot=(20, 20))
f('dash_2', torso=80, near=(-80, -84), far=(-58, -78), arm=(-66, -70), off=(92, 94), y=11, tail=((-127, 9), (-104, 9), (-124, 8)), look='mean', foot=(-30, -30))
f('dash_3', torso=84, near=(-66, -92), far=(-90, -74), arm=(-60, -78), off=(94, 92), y=11, tail=((-112, 9), (-140, 8), (-106, 8)), look='mean', foot=(-30, -30))
f('dash_4', torso=80, near=(-90, -78), far=(-62, -96), arm=(-64, -66), off=(88, 94), y=11, tail=((-128, 9), (-106, 9), (-136, 8)), look='mean', foot=(-30, -30))
f('dash_5', torso=62, near=(-50, -100), far=(-14, -84), arm=(-66, -78), off=(60, 84), y=11, tail=((-114, 8), (-136, 8), (-108, 7)), look='mean', foot=(-10, 0))
f('dash_6', torso=38, near=(-26, -78), far=(60, -36), arm=(-74, -66), off=(82, 100), y=11.5, tail=((-120, 7), (-110, 6), (-126, 6)), foot=(20, 10))
# THE JUMP OUT OF A DASH goes along, not up: legs split like a hurdler's, a fist ahead, the coat straight out. Then the back leg comes through under him.
f('leap_1', torso=56, near=(-56, -62), far=(94, -26), arm=(-70, -84), off=(84, 104), y=12, tail=((-120, 9), (-110, 9), (-116, 8)), look='mean', foot=(40, 10))
f('leap_2', torso=60, near=(-74, -84), far=(100, 74), arm=(-78, -90), off=(88, 98), y=12, tail=((-116, 9), (-100, 9), (-112, 8)), look='mean', foot=(20, 0))
f('leap_3', torso=62, near=(-80, -92), far=(98, 86), arm=(-84, -92), off=(92, 96), y=12, tail=((-106, 9), (-120, 9), (-98, 8)), look='mean', foot=(10, 0))
f('leap_4', torso=58, near=(-72, -100), far=(94, 78), arm=(-76, -80), off=(86, 100), y=12, tail=((-114, 9), (-98, 9), (-116, 8)), look='mean', foot=(10, 0))
for i in range(3):
    w = [13 * np.sin(i * 2 * np.pi / 3 - k * 1.4) for k in range(3)]
    f(f'glide_{i + 1}', torso=(46, 44, 42)[i], near=((-50, -112), (-44, -108), (-52, -104))[i], far=((84, 40), (80, 34), (82, 28))[i], arm=((-82, -100), (-88, -104), (-84, -96))[i], off=((74, 112), (70, 116), (66, 108))[i], y=12.5,
      tail=tuple((-122 + v, L) for v, L in zip(w, (9, 9, 8))), look='mean', foot=(20, 0))
# Over the top he swings both legs through to the front and sits back into it, like a long jumper, and the coat and the flame stay up where he was.
SWING = [(36, (-16, -104), (88, 24), (-86, -104), (84, 116)), (26, (30, -76), (90, 40), (-94, -118), (92, 124)), (14, (64, -16), (92, 52), (-104, -134), (98, 132)),
         (4, (80, 26), (94, 62), (-112, -146), (102, 138)), (-2, (76, 44), (90, 68), (-106, -140), (98, 132)), (0, (66, 40), (82, 58), (-98, -126), (92, 122))]
for i, (t, n, r, a, o) in enumerate(SWING):
    f(f'swing_{i + 1}', torso=t, near=n, far=r, arm=a, off=o, y=(12.5, 12.5, 12, 11.5, 11.5, 12)[i], tail=((-124 - 5 * i, 9), (-136 - 5 * i, 8), (-128 - 7 * i, 7)), look='mean', foot=(10 - 8 * i, 0 - 6 * i))
# CAUGHT: out of the dash both arms go under it, his weight drops and comes up after it, and it's over his head. A drawing each two frames.
SCOOP = [(74, SPRINT[1], SPRINT[5], (48, 74), (62, 84)), (54, SPRINT[2], SPRINT[6], (84, 112), (92, 116)), (22, SPRINT[4], SPRINT[0], (128, 152), (126, 156)), (2, SPRINT[5], SPRINT[1], (158, 176), (152, 174))]
for i, (t, n, r, a, o) in enumerate(SCOOP):
    f(f'scoop_{i + 1}', torso=t, near=n, far=r, arm=a, off=o, x=(1, 1, 0, 0)[i], tail=((-114 + 6 * i, 9), (-106 + 10 * i, 9), (-112 + 8 * i, 8)), look=('mean', 'mean', 'shut', 'up')[i], foot=(30 if n[1] < -60 else 0, 30 if r[1] < -60 else 0))
# CARRYING: his arms stay up under it whatever his legs do. Standing, his knees take the weight.
for i in range(2):
    f(f'carry_{i + 1}', torso=(4, 1)[i], near=((-24, -34), (-20, -28))[i], far=((38, -8), (34, -6))[i], arm=((164, 184), (166, 182))[i], off=((150, 178), (152, 176))[i], tail=((-16, 4), (-10 + 4 * i, 4), (-4 + 6 * i, 3)))
for i in range(8):
    sw = np.cos(i / 8 * 2 * np.pi)
    f(f'carry_run_{i + 1}', torso=(16, 20, 18, 14)[i % 4], **stride(i), arm=(160 + 6 * sw, 184 - 4 * sw), off=(148 - 6 * sw, 178 + 4 * sw), look='mean')
for i in range(4):
    n, r = SPRINT[i * 2], SPRINT[(i * 2 + 4) % 8]; w = [14 * np.sin(i * np.pi / 2 - k * 1.3) for k in range(3)]
    f(f'carry_dash_{i + 1}', torso=(44, 50, 44, 50)[i], near=n, far=r, arm=(172, 196), off=(158, 186), lift=(1, 0, 1, 0)[i],
      tail=tuple((-113 + v, L) for v, L in zip(w, (9, 9, 8))), look='mean', foot=(30 if n[1] < -60 else 0, 30 if r[1] < -60 else 0))
# In the air it presses his arms down on the way up and lifts them off his shoulders on the way down.
f('aloft_1', torso=12, near=(-14, -74), far=(98, -14), arm=(120, 204), off=(112, 196), y=12, tail=((-40, 5), (-28, 5), (-18, 5)), look='mean', foot=(35, 10))
f('aloft_2', torso=6, near=(-26, -62), far=(56, -10), arm=(166, 180), off=(156, 176), y=11.5, tail=((-106, 7), (-118, 6), (-148, 6)), foot=(45, 20))
f('aloft_3', torso=4, near=(-22, -54), far=(48, -4), arm=(170, 184), off=(160, 180), y=11.5, tail=((-98, 7), (-130, 7), (-164, 5)), foot=(45, 20))
# THE THROW: back over his shoulder until he's on his heels, then his whole body goes after it, and the coat after him.
WIND = [(-16, (184, 214), (172, 204)), (-26, (200, 238), (190, 226))]
for i, (t, a, o) in enumerate(WIND):
    f(f'heft_{i + 1}', torso=t, near=((-6, -58), (4, -66))[i], far=((58, 24), (72, 44))[i], arm=a, off=o, x=(-1, -2)[i], tail=((20 + 14 * i, 5), (34 + 16 * i, 5), (48 + 18 * i, 4)), look='mean', foot=(20, -20))
    f(f'loft_{i + 1}', torso=t, near=((-20, -80), (-34, -98))[i], far=((60, -10), (70, 4))[i], arm=a, off=o, y=12, x=(0, -1)[i], tail=((0 + 14 * i, 5), (16 + 16 * i, 5), (30 + 18 * i, 4)), look='mean', foot=(40, 0))
HURL = [(46, (118, 92), (108, 90), (-96, -84, -70), 5), (66, (70, 48), (84, 62), (-128, -146, -160), 6), (38, (20, 30), (44, 60), (-96, -120, -140), 3)]
for i, (t, a, o, w, x) in enumerate(HURL):
    f(f'hurl_{i + 1}', torso=t, near=((-58, -62), (-64, -72), (-40, -56))[i], far=((88, -6), (94, -18), (66, -8))[i], arm=a, off=o, x=x, tail=((w[0], 8), (w[1], 8), (w[2], 7)), look='mean', foot=(20, 0))
    f(f'fling_{i + 1}', torso=t, near=((-60, -80), (-72, -96), (-40, -84))[i], far=((-20, -70), (-40, -90), (36, -50))[i], arm=a, off=o, y=12, x=x - 3, tail=((w[0], 8), (w[1], 8), (w[2], 7)), look='mean', foot=(20, 10))
# Up: down into his knees with it on his chest, and off his toes after it.
f('hoist_1', torso=18, near=(6, -70), far=(76, -22), arm=(104, 176), off=(98, 172), tail=((-70, 5), (-62, 5), (-40, 4)), look='shut', foot=(30, 0))
f('hoist_2', torso=24, near=(16, -84), far=(92, -20), arm=(88, 184), off=(84, 176), tail=((-94, 5), (-88, 5), (-70, 4)), look='mean', foot=(40, 0))
f('hoist_3', torso=-4, near=(-12, -8), far=(10, 2), arm=(176, 180), off=(168, 178), tail=((-8, 7), (0, 7), (4, 6)), look='back', foot=(45, 40), lift=1)
f('hoist_4', torso=-8, near=(-18, -16), far=(24, 2), arm=(196, 208), off=(142, 152), tail=((-24, 7), (-50, 7), (-84, 6)), look='back', foot=(20, 0))
f('hoist_5', torso=2, near=(-20, -26), far=(28, -4), arm=(-60, -80), off=(80, 100), tail=((-50, 6), (-76, 6), (-96, 5)))
# Down: up as high as he reaches, then folded over it.
f('dunk_1', torso=-8, near=(-20, -28), far=(30, 0), arm=(182, 196), off=(172, 188), tail=((10, 5), (20, 5), (28, 4)), look='mean', foot=(40, 20), lift=1)
f('dunk_2', torso=74, near=(-24, -84), far=(98, -22), arm=(52, 20), off=(64, 36), x=1, tail=((-134, 8), (-156, 8), (-172, 7)), look='mean', foot=(30, 0))
f('dunk_3', torso=62, near=(-20, -80), far=(94, -20), arm=(40, 6), off=(52, 24), x=1, tail=((-108, 7), (-124, 7), (-130, 6)), look='mean', foot=(30, 0))
f('spike_1', torso=54, near=(-40, -100), far=(20, -90), arm=(50, 10), off=(66, 28), y=14, tail=((-140, 8), (-162, 8), (-176, 7)), look='mean', foot=(20, 20))
f('spike_2', torso=30, near=(20, -80), far=(70, -50), arm=(20, -10), off=(60, 40), y=13, tail=((-120, 7), (-140, 7), (-160, 6)), look='mean', foot=(20, 10))
def smear(n, k):
    """Speed pulls a picture out behind him: everything back of his hips is k times as long."""
    g = F[n]; X_ = np.arange(W) + .5 - CX; g.a = g.a[:, np.clip(np.floor(np.where(X_ < 0, X_ / k, X_) + CX), 0, W - 1).astype(int)]
smear('bolt_1', 1.35); smear('dash_1', 1.3); smear('leap_1', 1.2); smear('hurl_1', 1.2)
# THE WALL, whose face is 5 px in front of him. The catch: a hand slaps it, he swings in and squashes against it, and settles leaning out.
f('grip_1', torso=-12, near=(52, 10), far=(92, 40), arm=(-44, -24), off=(104, 124), y=12, x=-6, tail=((-84, 5), (-92, 5), (-100, 4)), look='mean', foot=(-60, -60))
f('grip_2', torso=6, near=(70, -44), far=(112, -14), arm=(96, 128), off=(136, 166), y=9.5, x=-4.5, tail=((-10, 5), (24, 5), (50, 4)), look='shut', foot=(-60, -60))
f('grip_3', torso=-12, near=(38, 36), far=(100, 28), arm=(-30, -10), off=(120, 136), y=11, x=-5, tail=((-16, 5), (-40, 5), (-60, 4)), look='away', foot=(-70, -70))
# Sliding: one hand flat above him, a leg braced low, looking out over his shoulder for where to go. The air lifts his coat.
for i in range(6):
    w = lambda late: np.sin((i - late) / 6 * 2 * np.pi)
    f(f'cling_{i + 1}', torso=-22 + 1.5 * w(0), near=(40 + 2 * w(0), 48 - 2 * w(0)), far=(90, 52), arm=(-24 - 6 * w(1), -60 - 10 * w(1.5)), off=(112, 114), y=10.5, x=-6,
      tail=((-112 - 16 * w(0), 6), (-138 - 22 * w(1.2), 6), (-146 - 26 * w(2.4), 5)), foot=(-75, -75), look='away')
# The kick, the wall now behind him: coiled on it, thrown out long with the feet still there, then a knee comes through and he's in his jump.
f('push_1', torso=26, near=(26, -84), far=(66, -62), arm=(-70, -40), off=(30, 90), y=9, x=-1.5, tail=((-120, 5), (-140, 5), (-150, 4)), look='mean', foot=(60, 60))
f('push_2', torso=36, near=(-48, -52), far=(-22, -66), arm=(-60, -70), off=(146, 160), y=13, tail=((-40, 6), (-30, 6), (-36, 5)), look='mean', foot=(60, 60))
f('push_3', torso=30, near=(-34, -58), far=(84, -20), arm=(-64, -50), off=(116, 134), y=13, tail=((-36, 6), (-24, 6), (-16, 5)), look='mean', foot=(50, 15))
f('push_4', torso=24, near=(-14, -72), far=(100, -14), arm=(-60, -44), off=(100, 124), y=12, tail=((-44, 5), (-32, 5), (-20, 5)), foot=(35, 10))
# Up onto a ledge that starts 3 px in front of him: hands on the edge, a knee over, crouched on it, up.
f('pull_1', torso=16, near=(-6, -20), far=(20, -10), arm=(118, 80), off=(112, 86), y=-5, x=-4, tail=((-16, 5), (-6, 5), (4, 4)), look='mean', foot=(20, 20))
f('pull_2', torso=52, near=(-20, -36), far=(112, -24), arm=(24, 6), off=(30, 10), y=5.5, x=-1.5, tail=((-30, 5), (-16, 5), (-10, 4)), look='mean', foot=(40, 0))
f('pull_3', torso=48, near=(10, -80), far=(92, -14), arm=(-30, 6), off=(20, 10), x=1, tail=((-72, 5), (-50, 5), (-34, 4)), look='mean', foot=(40, 0))
f('pull_4', torso=26, near=(-10, -44), far=(56, -10), arm=(-40, -20), off=(26, 60), tail=((-50, 5), (-34, 5), (-20, 4)))
# Third jump, with the wings: they beat down once, and he goes up straight as a candle.
f('wings_1', torso=16, near=(10, -60), far=(56, -40), arm=(-34, -10), off=(40, 20), y=13, tail=((-50, 5), (-30, 5), (-20, 4)), look='mean', foot=(45, 30))
f('wings_2', torso=6, near=(-18, -36), far=(10, -26), arm=(-32, -14), off=(34, 14), y=13.5, tail=((-24, 5), (-10, 5), (-4, 5)), look='mean', foot=(60, 55))
f('wings_3', torso=4, near=(-14, -18), far=(2, -8), arm=(-26, -10), off=(28, 14), y=14, tail=((-20, 5), (-6, 5), (0, 5)), look='mean', foot=(70, 70))
# Rekindling: down on one knee, both hands round the flame's light.
KNEE = dict(near=(14, -86), far=(88, 0), foot=(70, 0))
f('heal_1', torso=20, near=(-6, -60), far=(70, -10), arm=(20, 110), off=(30, 120), tail=((-30, 4), (-20, 4), (-10, 4)), look='shut', foot=(40, 0))
f('heal_2', torso=22, **KNEE, arm=(92, 158), off=(100, 166), tail=((-34, 4), (-50, 4), (-70, 4)), look='shut')
f('heal_3', torso=18, **KNEE, arm=(96, 164), off=(106, 172), tail=((-38, 4), (-60, 4), (-84, 4)), look='shut')
f('heal_4', torso=4, near=(-12, -40), far=(50, -6), arm=(-60, -50), off=(60, 70), tail=((-40, 4), (-60, 4), (-76, 4)), foot=(20, 0))
# Hit.
f('hurt_1', torso=-34, near=(30, -14), far=(62, 20), arm=(60, 90), off=(78, 104), y=11, x=-2, tail=((40, 4), (64, 4), (80, 4)), look='shut', head=-10, foot=(-20, -30))
f('hurt_2', torso=-20, near=(8, -24), far=(44, 4), arm=(30, 64), off=(50, 84), y=11, x=-1, tail=((16, 4), (30, 4), (44, 4)), look='shut', head=-6, foot=(0, -10))
# Resting at a lamp: sat on the floor, one knee up, an arm over it.
SIT = dict(near=(130, 16), far=(88, 88), y=2.8, off=(48, 80), foot=(0, -60))
f('sit_1', torso=-10, **SIT, arm=(-38, -12), tail=((-78, 3), (-86, 3), (-88, 3)), look='shut')
f('sit_2', torso=-7, **SIT, arm=(-36, -12), tail=((-78, 3), (-86, 3), (-88, 3)), look='shut', head=6)
# The end: he staggers, goes to his knees, folds, and burns down to the suit.
f('melt_1', torso=-18, near=(10, -30), far=(36, 0), arm=(20, 70), off=(30, 84), x=-1, tail=((10, 4), (16, 4), (20, 4)), look='shut', head=-6)
f('melt_2', torso=12, near=(8, -88), far=(18, -84), arm=(6, 10), off=(14, 16), tail=((-20, 4), (-30, 4), (-60, 4)), look='shut', foot=(70, 70))
f('melt_3', torso=56, near=(14, -88), far=(24, -86), arm=(20, 0), off=(30, 4), tail=((-60, 4), (-50, 4), (-40, 4)), look='shut', foot=(70, 70))
f('melt_4', torso=86, near=(-82, -90), far=(-78, -88), arm=(80, 92), off=(94, 96), y=2.8, tail=((-84, 4), (-88, 4), (-90, 4)), look='shut', foot=(-30, -30))

def lying(text, head):
    """A frame drawn by hand on the floor line."""
    g = Fig(); q = rows(text); g.a[GY - q.shape[0]:GY, CX - q.shape[1] // 2:CX - q.shape[1] // 2 + q.shape[1]] = q
    g.head = (head, 0, 0); g.look = 'out'; return g
F['melt_5'] = lying("""
..........111...........
...1111111333111111.....
.11333333333333333311...
133333333333323333333111
133333333333333333333331
""", (12, -5))
F['melt_6'] = lying("""
.....11111..111111......
..111333331133333311....
.13333333333323333331111
133333333333333333333331
""", (13, -4))
# name: flame mood, loops, [(frame, screen frames held)]
def held_for(pre, *q): return [(f'{pre}_{q[i]}', q[i + 1]) for i in range(0, len(q), 2)]
A = dict(
    idle=('calm', 1, held_for('idle', 1, 14, 2, 12, 3, 14, 4, 12)),
    tie=('calm', 0, held_for('tie', 1, 6, 2, 12, 3, 5, 2, 5, 3, 16, 1, 6)), cuff=('calm', 0, held_for('cuff', 1, 6, 2, 8, 1, 4, 2, 14, 1, 6)),
    run=('run', 1, [(f'run_{i}', 3) for i in range(1, 9)]), run_fire=('spit', 1, [(f'run_fire_{i}', 3) for i in range(1, 9)]),
    turn=('run', 0, [('turn', 4)]), take_off=('kick', 0, [('take_off', 2), ('take_off_2', 3)]), rise=('trail', 1, [('rise', 8)]), top=('float', 0, [('top', 7)]), fall=('fall', 1, held_for('fall', 1, 4, 2, 4)),
    land=('splash', 0, held_for('land', 1, 4, 2, 5, 3, 5)), roll=('roll', 0, held_for('roll', 1, 4, 2, 4, 3, 4, 4, 4, 5, 4, 6, 4)),
    slash_a=('swing', 0, held_for('slash', 'a1', 3, 'a2', 9, 'a3', 5)), slash_b=('swing', 0, held_for('slash', 'b1', 3, 'b2', 9, 'b3', 5)),
    slash_c=('flare', 0, held_for('slash', 'c1', 7, 'c2', 3, 'c3', 6, 'c4', 14, 'c5', 6)),
    air_a=('swing', 0, held_for('air', 'a1', 3, 'a2', 12)), air_b=('swing', 0, held_for('air', 'b1', 3, 'b2', 12)),
    up=('rise', 0, held_for('up', 1, 3, 2, 8, 3, 6)), down=('fall', 0, held_for('down', 1, 3, 2, 12)), bounce=('land', 0, [('bounce', 8)]),
    quick_a=('swing', 0, held_for('quick', 1, 5, 2, 6)), quick_b=('swing', 0, held_for('quick', 3, 5, 4, 6)), thrust=('swing', 0, held_for('thrust', 1, 5, 2, 9, 3, 6)),
    execute=('flare', 0, held_for('thrust', 1, 4, 2, 6) + held_for('fire', 1, 4, 2, 12)),
    fire=('spit', 1, held_for('fire', 1, 3, 2, 5)), fire_up=('spit_up', 1, held_for('fire_up', 1, 3, 2, 5)), fire_air=('spit', 1, held_for('fire_air', 1, 3, 2, 5)), fire_down=('spit_up', 1, held_for('fire_down', 1, 3, 2, 5)),
    dash=('streak', 0, [(f'dash_{i}', 2) for i in range(1, 7)]), bolt=('streak', 0, [(f'bolt_{i}', 2) for i in range(1, 7)]), skid=('spit', 0, held_for('skid', 1, 3, 2, 3, 3, 3)), grip=('grip', 0, [(f'grip_{i}', 3) for i in range(1, 4)]), cling=('slide', 1, [(f'cling_{i}', 3) for i in range(1, 7)]),
    kick_off=('push', 0, held_for('push', 1, 2, 2, 3, 3, 3, 4, 3)), pull_up=('pull', 0, held_for('pull', 1, 2, 2, 3, 3, 3, 4, 3)), wings=('rise', 0, held_for('wings', 1, 3, 2, 4, 3, 6)),
    heal=('duck', 0, held_for('heal', 1, 6, 2, 10, 3, 10, 2, 9, 3, 9)), healed=('flare', 0, [('heal_4', 10)]), hurt=('duck', 0, held_for('hurt', 1, 8, 2, 8)),
    coil=('duck', 0, [('coil', 5)]), through=('dash', 0, [('through', 9)]), no_look=('swing', 0, [('no_look_2', 3), ('no_look', 7)]), settle=('calm', 0, [('settle', 8)]),
    drive=('trail', 1, [('drive', 8)]), tuck=('lift', 1, [('tuck', 8)]), over=('float', 1, [('over', 8)]), open=('fall', 1, [('open', 8)]), flip=('flip', 0, held_for('flip', 1, 4, 2, 4, 3, 4, 4, 4)), unfurl=('float', 1, [('unfurl', 8)]), plunge=('plunge', 1, held_for('plunge', 1, 4, 2, 4)),
    skim=('splash', 0, held_for('skim', 1, 4, 2, 4, 3, 3, 4, 3)), steady=('calm', 0, [('land_3', 6)]), slam=('splash', 0, held_for('slam', 1, 6, 2, 8, 3, 6)),
    stream=('plunge', 1, held_for('stream', 1, 4, 2, 4, 3, 4)), dip=('land', 0, [('dip', 5), ('land_3', 3)]), skip=('land', 0, held_for('skim', 3, 4, 4, 4)),
    sit=('calm', 1, held_for('sit', 1, 34, 2, 34)), melt=('duck', 0, held_for('melt', 1, 12, 2, 12, 3, 10, 4, 12, 5, 10)), melted=('out', 1, [('melt_6', 24)]),
    blaze=('blaze', 1, [(f'blaze_{i}', 2) for i in range(1, 9)]), veer=('veer', 0, held_for('veer', 1, 2, 2, 2)), leap=('blaze', 0, held_for('leap', 1, 2, 2, 3, 3, 3, 4, 3)), glide=('blaze', 1, held_for('glide', 1, 3, 2, 3, 3, 3)),
    scoop=('streak', 0, [(f'scoop_{i}', 2) for i in range(1, 5)]), carry=('press', 1, held_for('carry', 1, 12, 2, 12)), carry_run=('press', 1, [(f'carry_run_{i}', 3) for i in range(1, 9)]),
    carry_dash=('streak', 1, [(f'carry_dash_{i}', 3) for i in range(1, 5)]), aloft=('duck', 1, [('aloft_1', 8)]), afloat=('press', 1, held_for('aloft', 2, 4, 3, 4)),
    hurl=('fling', 0, held_for('heft', 1, 2, 2, 2) + held_for('hurl', 1, 3, 2, 5, 3, 4)), fling=('fling', 0, held_for('loft', 1, 2, 2, 2) + held_for('fling', 1, 3, 2, 5, 3, 4)),
    hoist=('hoist', 0, held_for('hoist', 1, 2, 2, 2, 3, 3, 4, 5, 5, 4)), dunk=('hoist', 0, held_for('dunk', 1, 4, 2, 6, 3, 6)), spike=('hoist', 0, held_for('loft', 1, 4) + held_for('spike', 1, 5, 2, 7)),
    brake=('lift', 1, held_for('brake', 1, 3, 2, 3, 3, 3, 2, 3)), swing=('lift', 0, held_for('swing', 1, 3, 2, 3, 3, 3)), reach=('plunge', 0, held_for('swing', 4, 3, 5, 3, 6, 3)))

# Frames redrawn by hand where the rig's lines tangled: (left edge, picture standing on the floor line).
REDRAWN = {
    'run_2': (-9, """
...........11...........
..........1331..........
.........1333112........
........13331322........
.....111333133321.......
...113333313322331..11..
..1333333313333333113221
.1333333133313133333331.
.133333313332111333311..
..1113331333211.1111....
....133313331...........
.1111133331331..........
13333333331331..........
.1333333311331..........
..111133311331..........
......111.1331..........
..........1331..........
..........13331.........
..........13331.........
...........111..........
"""),
    'sit_1': (-9, """
.........11.............
.....1122231............
....133123231...111.....
...13331232331113331....
..1333132323333322331...
..1333133323333312331...
.13331333331111133331...
.1333133333333331331....
.13313333333333313311111
.13313333333333133333331
122113333333331333333331
.11..1111111111333311111
"""),
    'sit_2': (-9, """
.........11.............
.....1122231............
....133123231...111.....
...13331232331113331....
..1333132323333322331...
..1333133323333312331...
.13331333331111133331...
.1333133333333331331....
.13313333333333313311111
.13313333333333133333331
122113333333331333333331
.11..1111111111333311111
"""),
}
for _k, (_x, _t) in REDRAWN.items():
    _q = rows(_t); F[_k].a[:] = 0; F[_k].a[GY - _q.shape[0]:GY, CX + _x:CX + _x + _q.shape[1]] = _q
def mend(name, y, x, line):
    """Replaces part of one row: `line` starts at x, rows count from the feet."""
    F[name].a[GY + y, CX + x:CX + x + len(line)] = rows(line)[0]
mend('run_6', -12, -8, '13333133331331'); mend('run_6', -11, -7, '11131333331331')
# On the ground nothing sinks below the floor line: soles are flat.
AIRBORNE = ('rise', 'top', 'fall', 'air', 'down', 'bounce', 'fire_air', 'fire_down', 'dash', 'grip', 'cling', 'push', 'pull_1', 'pull_2', 'wings', 'hurt', 'take_off', 'drive', 'tuck', 'over', 'open', 'plunge', 'stream', 'flip', 'unfurl', 'leap', 'glide', 'aloft', 'loft', 'fling', 'spike')
for _k, _g in F.items():
    if not _k.startswith(AIRBORNE): _g.a[GY:] = 0

# --- the slashes: (picture, x, y) from the feet; the first shows on the strike frame ---
def up_side_down(p): q = Pic(p.w, p.h, 0); q.a[:] = p.a[::-1]; return q
def sweep(w, h, cx, cy, rx, ry, thick, a0, a1, broken=0):
    """An arc with speed lines cut into its tail, so that even a still frame shows which way it went."""
    p = arc(w, h, cx, cy, rx, ry, thick, a0, a1, broken)
    ang = np.degrees(np.arctan2((p.Y - cy) / ry, (p.X - cx) / rx)); d = np.sqrt(((p.X - cx) / rx) ** 2 + ((p.Y - cy) / ry) ** 2)
    t = (ang - a0) / (a1 - a0)
    if not broken:
        for back, end in ((.10, .5), (.26, .68)): p.a[(np.abs(d - (1 - back)) < .55 / rx) & (t < end)] = 0
    return p
from cuts import swing
ARCS = {'slash_a': swing('slash_a', 12), 'slash_b': swing('slash_b', 12), 'slash_c': swing('slash_c', 15, keep=(.21, .48, .74))}
STRIKE = {'slash_a': 0, 'slash_b': 0, 'slash_c': 7}      # the frame of the animation the arc starts on; each picture shows for 3

from kicks import KICKS, KICK_OF, AGAIN, risen, kick_row, dash_kicks, S as KICK_MID

# --- outfits: body, head, flame, and what the head's palette adds at the neck ---
WAXH = [(3, 1, 3), (31, 28, 20), (31, 20, 8)]
LOOKS = {'plain': ([(3, 1, 3), (30, 25, 17), (17, 7, 6)], WAXH, FIRE, None),
         'suit': ([(11, 14, 20), (30, 31, 31), (2, 2, 4)], [(2, 2, 4), (31, 30, 24), (31, 21, 9)], FIRE, None)}


# --- the ember gun: a stub of a pistol both hands close on. (picture, where the hands go) for level, up and down ---
_g = rows("..333333. .12222221 .11111111 .121..... .11......")
GUNS = {'right': (_g, (1, 3)), 'up': (np.rot90(_g), (3, 7)), 'down': (np.rot90(_g, -1), (1, 1))}
def gun_of(name): return None if 'fire' not in name else 'up' if 'up' in name else 'down' if 'down' in name else 'right'


def packs(a):
    """Ways to cover art with 8x16 sprites at any x and y: in bands from the top, or in columns that each start where their pixels do."""
    ys = np.nonzero(a.any(1))[0]; ways = []
    for shift in range(16):
        out = []; r = ys[0] - shift
        while r <= ys[-1]:
            x = -99
            for c in np.nonzero(a[max(r, 0):r + 16].any(0))[0]:
                if c >= x + 8: x = c; out.append((int(c), int(r)))
            r += 16
        ways.append(out)
    for ox in range(8):
        for late in (0, 1):                                            # each column hugs its top, or its bottom
            out = []
            for x in range(ox - 8, a.shape[1], 8):
                rs = np.nonzero(a[:, max(x, 0):x + 8].any(1))[0]
                if late:
                    y = 999
                    for r in rs[::-1]:
                        if r < y: y = r - 15; out.append((x, int(y)))
                else:
                    y = -1
                    for r in rs:
                        if r > y: out.append((x, int(r))); y = r + 15
            ways.append(out)
    return ways


# The second jump: a tucked turn, head over heels, a quarter at a time. Hand-turned pictures of one pose, so nothing in him wobbles.
CURL = """
....................
.....11111..........
...1133333111.......
..13333333333111....
.1333333333333331...
.13333333133333331..
1333333313333333331.
1333333133333333331.
1333333133333333331.
1333333122133333331.
13333333122133333 1.
.133333331133333331.
.13333333311333331..
..1333333331333331..
...113333331333331..
.111.11111111333331.
13331133111..133331.
.1333331......1111..
..11111.............
....................
""".replace(' ', '3')
HUB = (0, -15)                                                             # what he turns about, from the feet
def spin(q):
    """The curled body after q quarter turns forward, his head tucked in over his knees."""
    g = Fig(); g.a[GY + HUB[1] - 10:GY + HUB[1] + 10, CX - 10:CX + 10] = np.rot90(rows(CURL), -q)
    turn = lambda x, y: ((x, y), (-y, x), (-x, -y), (y, -x))[q]
    hx, hy = turn(4, -8); g.head = ((hx + HUB[0], hy + HUB[1]), 0, None); g.neck = g.hand = g.palm = tuple(int(v) for v in np.add(turn(1, -3), HUB)); g.look = f'spin_{q}'
    return g
for _q in range(4): HEAD[f'spin_{_q}'] = np.rot90(HEAD['shut'], -_q); F[f'flip_{_q + 1}'] = spin(_q)

# --- the flame's lag in the air: it is dragged back and down on the way up, catches up at the top, and streams on the way down ---
def tongue(pts, w, size, hot=.36):
    """A flame along a smooth line from its root at the crown of the head: (picture, x, y) from there. His health is its length and its girth."""
    from cuts import path
    k, fat = {1: (.36, .56), 2: (.64, .78), 3: (1, 1), 4: (1.42, 1.2)}[size]
    q = path(pts, 160); L = np.hypot(*np.diff(q, axis=0).T).sum()
    if k <= 1: q = q[:int(160 * k)]
    else: d = (q[-1] - q[-12]) / np.hypot(*(q[-1] - q[-12])); q = np.vstack([q, q[-1] + d * np.linspace(.2, L * (k - 1), 70)[:, None]])
    Y, X = np.mgrid[-40:40, -40:40]; dx, dy = X[..., None] + .5 - q[:, 0], Y[..., None] + .5 - q[:, 1]; e = dx * dx + dy * dy; i = e.argmin(-1); d = np.sqrt(e.min(-1)); t = i / (len(q) - 1)
    r = w * fat * np.sin(np.pi * ((t + .16) / 1.16) ** .5) ** 1.05; r = np.maximum(r, .6 * (t < .97)); a = np.zeros(X.shape, np.uint8); m = d < r
    a[m] = 1; a[m & ((d < r - .75) | (t < .12))] = 2; a[m & (d < r * .55) & (t < (hot if size < 4 else hot + .12))] = 3
    if size == 1: a[a == 3] = 2; a[-1 + 40, 40] = 3
    ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()) - 40, int(ys.min()) - 40
LINES = dict(kick=[((0, -1), (-4, -4), (-8, -1), (-10, 5)), ((0, -1), (-5, -4), (-9, 1), (-11, 9))],
             trail=[((0, -1), (-4, -5), (-9, -3), (-12, 5)), ((0, -1), (-5, -5), (-9, 0), (-10, 7))],
             lift=[((0, -1), (-3, -7), (-8, -9), (-13, -6)), ((0, -1), (-3, -6), (-9, -7), (-13, -9))],
             float=[((0, -1), (-1, -7), (-4, -11), (-7, -12)), ((0, -1), (0, -7), (2, -11), (5, -14))],
             plunge=[((0, 0), (1, -8), (-1, -15), (1, -23)), ((0, 0), (-1, -8), (1, -15), (-1, -23))],
             grip=[((0, -1), (-4, -5), (-9, -5), (-13, -3)), ((0, -1), (1, -5), (4, -8), (7, -9)), ((0, -1), (2, -6), (2, -11), (4, -16))],
             slide=[((0, -1), (-1, -7), (1, -13), (-1, -19)), ((0, -1), (1, -7), (-1, -13), (0, -20)), ((0, -1), (1, -6), (1, -13), (-2, -19)), ((0, -1), (-1, -6), (0, -13), (2, -19))],
             push=[((0, -1), (-3, -7), (-6, -9), (-10, -9)), ((0, -1), (-4, -3), (-8, 2), (-10, 8)), ((0, -1), (-5, -4), (-9, 1), (-11, 9)), ((0, -1), (-4, -5), (-9, -3), (-12, 5))],
             veer=[((0, -1), (-3, -7), (-8, -11), (-13, -12)), ((0, -1), (-4, -5), (-8, -7), (-12, -6))],
             press=[((0, 0), (-4, -2), (-8, 0), (-12, -2)), ((0, 0), (-4, -1), (-8, -3), (-12, -1)), ((0, 0), (-4, -3), (-8, -2), (-11, -5))],
             fling=[((0, -1), (3, -6), (7, -9), (12, -9)), ((0, -1), (-4, -6), (-9, -8), (-13, -7)), ((0, -1), (-5, -6), (-7, -11), (-5, -16)), ((0, -1), (0, -7), (3, -11), (7, -13)), ((0, -1), (0, -6), (2, -11), (0, -16))],
             hoist=[((0, 0), (-4, -1), (-8, 1), (-11, 5)), ((0, -1), (-4, -4), (-8, 1), (-9, 8)), ((0, 0), (1, -8), (-1, -15), (1, -22)), ((0, -1), (-2, -7), (1, -12), (-1, -17))],
             pull=[((0, -1), (-1, -5), (-3, -10), (-2, -14)), ((0, -1), (-3, -5), (-7, -7), (-11, -6)), ((0, -1), (-2, -6), (-6, -9), (-9, -12)), ((0, -1), (0, -6), (-1, -11), (0, -14))])
WHIP = [((0, -1), (-6, -4), (-13, -4), (-20, -3)), ((0, -1), (-6, -4), (-13, -5), (-20, -3)), ((0, -1), (-5, -4), (-11, -5), (-18, -6)), ((0, -1), (-4, -5), (-9, -6), (-15, -6)), ((0, -1), (-4, -5), (-8, -7), (-12, -10)), ((0, -1), (-3, -6), (-6, -9), (-9, -13))]
LEFT = [((-20, -8, 5), (-13, -9, 3), (-20, 0, 2)), ((-20, -7, 3), (-15, -10, 4), (-18, 0, 1)), ((-20, -9, 4), (-14, -10, 2), (-19, -3, 1)), ((-17, -10, 3), (-11, -11, 2), (-17, -3, 1)), ((-15, -13, 2), (-9, -14, 2), (-13, -7, 1)), ((-11, -17, 2), (-6, -17, 1), (-10, -10, 1))]
def streak(i, size):
    """The dash's flame: whipped flat behind him as he goes, longest at the start, and lifting as he slows. Pieces of it hang in the air he has gone through."""
    a, x, y = tongue(WHIP[i], (3.4, 3.4, 3.3, 3.2, 3.1, 3.1)[i] * (1 if size < 4 else 1.36), min(size, 3), .42 if size < 4 else .6); b = np.zeros((44, 40), np.uint8); b[y + 32:y + 32 + a.shape[0], x + 34:x + 34 + a.shape[1]] = a
    for px, py, w in LEFT[i][:size]:
        for r, n, c in ((0, w, 2 if w > 1 else 1), (1, w - 2, 1)):
            if n > 0: b[py + r + 32, px + 34:px + 34 + n] = c
    if size == 4: b[b == 1] = 2
    ys, xs = np.nonzero(b); return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()) - 34, int(ys.min()) - 32
def blaze(i, size):
    """The long dash's flame: as flat and longer, with a wave running back along it, and a piece torn off its end each time round."""
    a, x, y = tongue([(0, -1), *((-7.6 * k, -3.6 + .9 * k * np.sin(i * np.pi / 2 - k * 1.5)) for k in (1, 2, 3))], 3.4 * (1 if size < 4 else 1.3), min(size, 3), .5 if size < 4 else .62); b = np.zeros((44, 40), np.uint8)
    x0 = x + 34; cut = max(0, 13 - x0); b[y + 32:y + 32 + a.shape[0], x0 + cut:x0 + a.shape[1]] = a[:, cut:]
    for px, py, w in (((-21, -8, 4), (-18, -1, 3)), ((-21, -8, 3), (-20, -1, 3)), ((-19, -9, 4), (-21, -2, 2)), ((-21, -10, 3), (-17, -2, 3)))[i][:max(0, 2 * size - 4)]:
        b[py + 32, px + 34:px + 34 + w] = 2; b[py + 33, px + 35:px + 34 + w] = 1
    if size == 4: b[b == 1] = 2
    b[:, :np.nonzero(b.any(0))[0][-1] - 23] = 0                                # three sprites
    b[32:] = 0                                                              # clear of his shoulders
    ys, xs = np.nonzero(b); return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()) - 34, int(ys.min()) - 32
def wheel(i, size):
    """The flip's flame: his head goes round and it follows along the same circle."""
    hx, hy = F[f'flip_{i + 1}'].head[0]; fx, fy = flame_root(f'flip_{i + 1}'); a0 = np.arctan2(hy - HUB[1], hx - HUB[0]); R0 = np.hypot(hx - HUB[0], hy - HUB[1]) + 3
    for back in range(125 if size < 4 else 165, 60, -5):                    # as far round as three sprites reach
        b = np.radians(back); R = lambda t: R0 + 2.5 * np.sin(np.pi * t) ** .5
        t_ = tongue([(HUB[0] + np.cos(a0 - b * t) * R(t) - fx, HUB[1] + np.sin(a0 - b * t) * R(t) - fy) for t in (0, .33, .66, 1)], 3.3 if size < 4 else 4., min(size, 3), .4 if size < 4 else .56)
        if min(len(w) for w in packs(t_[0])) <= 3: return t_
def flame_root(n):
    g = F[n]
    if g.look and g.look.startswith('spin'): return g.head[0]
    _, hx, hy = head_of(g); return hx + (5 if g.head[1] > 9 else 4), hy + (3 if g.look == 'out' else 0)
GIRTH = dict(kick=3.1, trail=3., lift=3.1, float=3.2, plunge=3.1, grip=3.1, slide=3.1, push=3.1, pull=3.1, veer=3.3, press=2.9, fling=3.2, hoist=3.1)
LAG = {m: (lambda i, size, m=m: tongue(LINES[m][i], GIRTH[m], size)) for m in LINES} | {'flip': wheel, 'streak': streak, 'blaze': blaze}
for _m, _hold in dict(kick=2, trail=4, lift=4, float=4, plunge=3, grip=3, slide=3, push=3, pull=3, veer=2, press=3, fling=4, hoist=4).items(): MOODS[_m] = ([0] * len(LINES[_m]), _hold)
MOODS['splash'] = ([(0, .45, 1.6, 0), (0, .7, 1.3, 0), (-1, 1.3, .85, .3), (.6, 1.12, .95, 0), (0, .96, 1, 0)], 4)     # squashed flat, then it springs up past its height
MOODS['flip'] = ([0] * 4, 4); MOODS['streak'] = ([0] * 6, 2); MOODS['blaze'] = ([0] * 4, 2)

def parts(name, fl, look='plain', arc_=None):
    """Every sprite layer of a frame, front to back: (what, pixels, x, y from the feet, palette)."""
    g = F[name]; body, hp, fire, _ = LOOKS[look]
    b = ('body', g.a, -CX, -GY, body)
    if name in SHELL: return [b, ('fire', SHELL[name].a, -24, -16, fire)]
    ha, hx, hy = head_of(g)
    out = []
    if arc_: out.append(('arc', arc_[0].a, arc_[1], arc_[2], fire))
    out.append(('head', ha, hx, hy, hp))
    if g.aim is not None and not arc_:      # like a drawn sword: only out to fight, and hidden while the arc stands in for it
        a = np.zeros((37, 37), np.uint8)
        for (x, y), c in blade(g.aim).items():
            if g.hand[1] + y < 0 or name.startswith(('air', 'down')): a[y + 18, x + 18] = c      # the tip never sinks into the floor
        out.insert(0, ('blade', a, g.hand[0] - 18, g.hand[1] - 18, STEEL))
    if g.aim2 is not None and not arc_:
        a = np.zeros((37, 37), np.uint8)
        for (x, y), c in blade(g.aim2).items():
            if g.palm[1] + y < 0: a[y + 18, x + 18] = c
        out.insert(1, ('blade', a, g.palm[0] - 18, g.palm[1] - 18, STEEL))
    if gun_of(name):
        q, (gx, gy) = GUNS[gun_of(name)]
        out.insert(0, ('gun', q, g.hand[0] - gx, g.hand[1] - gy, STEEL))
    if name.startswith('no_look'): q = GUNS['right'][0][:, ::-1]; out.insert(0, ('iron', q, g.hand[0] - q.shape[1] + 2, g.hand[1] - 3, STEEL))
    out.append(b)
    if name.startswith('roll'): out.insert(len(out) - 1, ('flame', STREAM[name[-1] == '6'].a, hx + 3 - 16, max(hy - 1, -14), fire))
    elif fl is not None: out.append(('flame', fl.a, hx + (5 if g.head[1] > 9 else 4) - 8, hy - (12 if g.look == 'out' else 15), fire))
    return out


def draw(im, name, fl, x, y, flip=False, look='plain', arc_=None, ghost=None):
    """Draws the pose with its feet at (x, y)."""
    for _, a, ox, oy, pal in reversed(parts(name, fl, look, arc_)): paint(im, a, x - ox - a.shape[1] if flip else x + ox, y + oy, ghost or pal, flip)


def load(name, fl, look='plain', arc_=None):
    """The most sprites this frame puts on one screen line with its layers packed together, the total, and each layer's sprites."""
    layers = []
    for k, a, x, y, p in parts(name, fl, look, arc_):
        if k == 'tie': continue
        ways = []
        for w in packs(a):
            l = np.zeros(200, int)
            for _, r in w: l[r + y + 100:r + y + 116] += 1
            ways.append((l, w))
        layers.append((k, ways))
    rng = np.random.default_rng(1); best = None
    for _ in range(12):
        pick = [int(rng.integers(len(w))) for _, w in layers]
        for _ in range(4):
            for i, (_, ways) in enumerate(layers):
                rest = sum(layers[j][1][q][0] for j, q in enumerate(pick) if j != i)
                pick[i] = min(range(len(ways)), key=lambda q: (int((rest + ways[q][0]).max()), len(ways[q][1])))
        tot = sum(layers[j][1][q][0] for j, q in enumerate(pick)); n = sum(len(layers[j][1][q][1]) for j, q in enumerate(pick))
        if best is None or (int(tot.max()), n) < best[:2]: best = (int(tot.max()), n, {k: len(ways[q][1]) for (k, ways), q in zip(layers, pick)}, int(tot.argmax()) - 100)
    return best


for _n in F:
    if _n.startswith('roll'):
        for _k, _a, _, _y, _ in parts(_n, None): assert _y + np.nonzero(_a.any(1))[0][0] >= -14, (_n, _k, _y + np.nonzero(_a.any(1))[0][0])

def shape_of(n, x0, x1):
    """His silhouette with its flame, between two columns, in the kicks' own field."""
    m = np.zeros((2 * KICK_MID,) * 2, bool); mood = next(v[0] for v in A.values() if any(q == n for q, _ in v[2])); i = (int(n[-1]) - 1) % len(MOODS[mood][0])
    a, x, y = LAG[mood](i, 3); fx, fy = flame_root(n)
    for a, x, y in [(a, fx + x, fy + y)] + [(a, x, y) for w, a, x, y, _ in parts(n, None) if w in ('body', 'head')]:
        for j, k in np.argwhere(a):
            if x0 <= x + k < x1 and -KICK_MID <= y + j < -9: m[y + j + KICK_MID, x + k + KICK_MID] = 1
    return m
KICKS |= dash_kicks([(shape_of('bolt_1', 2, 18), 0, 0), (shape_of('bolt_3', 1, 17), 13, 3), (shape_of('bolt_6', -2, 14), 29, 6)],
                    [(shape_of('bolt_3', 1, 17), -21, -1), (shape_of('blaze_1', 1, 17), 2, 2), (shape_of('blaze_4', 1, 17), 22, 5), (shape_of('blaze_7', 1, 17), 40, 8)])
