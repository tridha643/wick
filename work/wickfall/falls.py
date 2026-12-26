"""python falls.py [FALLS] [DEPTH] [EMULATORS]   the scripted player falls FALLS times (200) in the old game and in the bigger one, and how deep it got.

One fall is one life from the title, with its own seed. The two games deal different rooms, so only the whole crowd compares.
With a DEPTH every fall starts there, with four hearts and no gifts: how the deep part treats people who get that far."""
import random
import numpy as np
from tapes import *

MORE = ROOT / 'build/wickfall-more'
LONGEST = 12000        # pictures: three minutes and twenty seconds


def fall(job):
    rom, seed, start = job
    g = Game(rom)
    bot = Bot(g, seed)
    r = random.Random(seed)
    # A person is late: what the player decides reaches the buttons some pictures afterwards.
    late = [0] * r.randrange(5, 9)
    # Everyone starts at another moment, so everyone gets other rooms.
    for _ in range(r.randrange(1, 90)): g.step()
    g['biome'] = start - 1
    met = set()
    for i in range(LONGEST):
        late.append(late[-1] if i % 2 else bot.keys())
        g.step(late.pop(0))
        if i % 32 == 0: met |= {m[0] for m in g.monsters()}
        if g['state'] == 2: break
    score = int(''.join(map(str, g.at('score', 4))))
    out = g['biome'] + 1, score, i, 7 in met, 8 in met
    g.p.stop(save=False)
    return out


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    start = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    clock = time.time()
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as pool:
        done = pool.map(fall, [(rom, 1000 + i, start) for i in range(n) for rom in (OLD, MORE)], chunksize=4)
    for name, runs in (('old   ', done[::2]), ('bigger', done[1::2])):
        depth, score, long, anvil, gold = (np.array(q) for q in zip(*runs))
        reach = ' '.join(f'{(depth >= d).mean() * 100:.0f}%' for d in range(2, 12))
        err = depth.std() / len(runs) ** .5
        print(f'{name} {len(runs)} falls: mean depth {depth.mean():.2f} ± {err:.2f}, median {np.median(depth):.0f}, score {np.median(score):.0f} (median), {long.mean() / 60:.0f} s, '
              f'reached depth 2 to 11: {reach}; {(long >= LONGEST - 1).sum()} still alive, {anvil.sum()} met an anvil, {gold.sum()} a golden one')
    print(f'{time.time() - clock:.0f} s')


if __name__ == '__main__':
    main()
