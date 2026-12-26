"""Finds, for every pose, where his sprites go and which way his scarf and his hood bend, so that all six outfits fit the sprites the black suit needs.
Writes hero_fit.json, which export_hero.py reads. Run it again after changing a pose or an outfit: about three minutes.
A sprite may slide, but there are never more of them in a pose, nor more on a line."""
import json, re, sys
from multiprocessing import Pool
from wardrobe import *
SIDE = 160                                                                 # a field of feet coordinates, its middle at 80
TRAILS = ('beeswax', 'bell ringer')                                        # the outfits with something long enough to need bending
ONE_SHAPE = ('idle', 'run', 'run_fire', 'fall', 'stream', 'plunge', 'cling', 'dash', 'bolt', 'blaze', 'leap', 'glide', 'carry', 'carry_run', 'carry_dash', 'aloft', 'swing', 'brake', 'sit', 'heal', 'slash_a', 'slash_b', 'slash_c')      # poses that follow each other bend alike

CROWDED = ('air_b2',)                                                      # under the Thorn whip's slash, so no line may hold more of him than before


def field(a, x=-CX, y=-GY):
    m = np.zeros((SIDE, SIDE), a.dtype); m[y + 80:y + 80 + a.shape[0], x + 80:x + 80 + a.shape[1]] = a; return m
def lines(spots):
    l = np.zeros(SIDE, int)
    for _, y in spots: l[y + 80:y + 96] += 1
    return l
def cover(spots):
    c = np.zeros((SIDE, SIDE), int)
    for x, y in spots: c[y + 80:y + 96, x + 80:x + 88] += 1
    return c
def room_of(spots): return cover(spots)[80 - GY:80 - GY + H, 80 - CX:80 - CX + W] > 0
def boxes(m):
    """The sum of m under a sprite with its corner at each point."""
    s = np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0))); return s[16:, 8:] - s[:-16, 8:] - s[16:, :-8] + s[:-16, :-8]


def slide(starts, must, want, rest, limit):
    """The best places for his sprites: `must` stays covered, `want` weighs the other pixels, `rest` holds the line counts of what is drawn with him."""
    best = None; spare = np.min([limit - r for r in rest], 0)
    for w in starts:
        w = [tuple(int(v) for v in q) for q in w]; had = -1
        if (lines(w) > spare).any(): continue
        while True:
            for j in range(len(w)):
                other = w[:j] + w[j + 1:]; c = cover(other) > 0; need = must & ~c; gain = boxes(want * ~c); left = spare - lines(other)
                gain[boxes(need.astype(int)) < need.sum()] = -1
                gain[[left[y:y + 16].min() < 1 for y in range(gain.shape[0])]] = -1
                x, y = w[j]
                if gain.max() > gain[y + 80, x + 80] + 1e-6: ys, xs = np.nonzero(gain == gain.max()); k = np.argmin((ys - y - 80) ** 2 + (xs - x - 80) ** 2); w[j] = (int(xs[k]) - 80, int(ys[k]) - 80)
            got = float((want * (cover(w) > 0)).sum())
            if got <= had + 1e-6: break
            had = got
        if best is None or got > best[0]: best = (got, w)
    return best[1]


def trial(job):
    """One pose with one shape for each outfit that trails: (cost, spots)."""
    n, bends, (starts, rest, limit) = job; must = field(F[n].a > 0); want = np.zeros((SIDE, SIDE)); on = {}
    for o in DRESS: on[o] = field(np.where(shape(n, o, *bends.get(o, (0, 1.))).over > 0, 1., 0)); want += on[o] * ~must
    w = slide(starts, must, want, rest, limit); c = cover(w) > 0
    return sum(price(n, *bends[o]) + float((on[o] * ~must * ~c).sum()) for o in bends), w


def jobs_of(E):
    """What the black suit leaves open for each pose: places to start from, what is drawn with him, and today's most on a line."""
    jobs = {}
    for n in E.order:
        (limit, _), ls = E.plain[n]; body = next(l for l in ls if l[0] == 'body'); rest = [r + sum((lines(l[4]) for l in ls if l[0] != 'body'), np.zeros(SIDE, int)) for r in E.others(n)]
        if n in CROWDED: rest = [limit - lines(body[4])]
        few = [w for w in E.ways(*body[1:4]) if len(w) <= len(body[4])]; jobs[n] = ([body[4]] + few[:5], rest, limit)
    return jobs


def fit(jobs):
    groups = {}
    for n in jobs: g = re.sub(r'_?\d+$', '', n); groups.setdefault(g if g in ONE_SHAPE else n, []).append(n)
    bends = {g: {o: (0, 1.) for o in TRAILS} for g in groups}; out = {}
    with Pool(4) as pool:
        for o in TRAILS:
            todo = [(g, b, n) for g in groups for b in BENDS for n in groups[g]]; cost = {}
            for (g, b, n), (k, _) in zip(todo, pool.imap(trial, [(n, bends[g] | {o: b}, jobs[n]) for g, b, n in todo], 32)): cost[g, b] = cost.get((g, b), 0) + k
            for g in groups: bends[g][o] = min(BENDS, key=lambda b: cost[g, b])
            print(o, 'gives up', round(sum(min(cost[g, b] for b in BENDS) for g in groups)), flush=True)
        names = [(g, n) for g in groups for n in groups[g]]
        for (g, n), (_, w) in zip(names, pool.imap(trial, [(n, bends[g], jobs[n]) for g, n in names], 8)): out[n] = dict(spots=w, **{o: bends[g][o] for o in TRAILS})
    open('hero_fit.json', 'w').write('{\n' + ',\n'.join(f'{json.dumps(n)}: {json.dumps(out[n])}' for n in jobs) + '\n}\n')


if __name__ == '__main__': import export_hero; fit(jobs_of(export_hero))
