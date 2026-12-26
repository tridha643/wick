"""python saves.py   a cartridge that already holds a best score keeps it, shows it, and only calls a better one new."""
from tapes import *

HEAD = 0x9C46       # the headline's second letter on the card


def fall(rom, best):
    """Lets him die on the first run: the best score at the start, at the end, and in the save, his score, the headline's tile."""
    save = bytearray(131072)
    save[:6] = b'WF' + bytes(best)
    g = Game(rom, save=bytes(save))
    was = g.at('best', 4)
    bot = Bot(g, 5)
    for i in range(20000):
        if g['state'] == 1 and g['hearts'] > 1 and i > 200: g['hearts'] = 1
        if g['state'] == 2: break
        g.step(bot.keys())
    for _ in range(60): g.step()
    out = was, g.at('best', 4), g.m[0, 0xA002:0xA006], g.at('score', 4), g.m[0, HEAD]
    g.p.stop(save=False)
    return out


if __name__ == '__main__':
    heads = []
    for best in ([9, 8, 7, 6], [0, 0, 0, 3]):
        was, now, kept, score, head = fall(NEW, best)
        want = max(best, score)
        assert was == best and now == want and kept == want, (best, was, now, kept, score)
        heads.append(head)
        print('best', best, 'score', score, 'afterwards', now, 'headline tile', head)
    assert heads[0] != heads[1], 'both headlines are the same'
    print('saves are kept')
