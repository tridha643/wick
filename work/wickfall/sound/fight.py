"""Audio to judge by ear, in /tmp/sound: a scripted fight over a song, and a reel of every effect.
`fight.py fight SONG`, `fight.py anvil SONG` or `fight.py reel`"""
import sys
from cart import *

# Picture, effects, chain. Shots come every 8 pictures, as in the game.
SCRIPT = {
    0: 'jump', 34: 'shot', 42: 'shot', 50: 'shot chip', 58: 'shot', 66: 'shot boom', 100: 'land load',
    150: 'jump', 170: 'shot', 178: 'shot', 186: 'shot boom', 215: 'shot', 223: 'shot boom', 240: 'stomp', 270: 'shot crate',
    278: 'shot', 286: 'shot boom', 310: 'stomp', 340: 'shot', 348: 'shot', 356: 'shot boom', 372: 'boom heal',
    420: 'land load', 450: 'warn', 474: 'spit', 500: 'ouch', 540: 'jump', 560: 'crate', 575: 'empty', 583: 'empty',
    600: 'wind', 640: 'slam load', 670: 'jump', 690: 'shot', 698: 'shot', 706: 'shot', 714: 'shot boom', 730: 'boom',
    746: 'boom', 762: 'stomp', 790: 'stomp', 818: 'stomp', 850: 'land load', 900: 'near', 940: 'gift gate',
}


def fight(song='well', ticks=1100):
    c = Cart()
    c.play(song)
    c.tick(256)
    chain = 0
    for t in range(ticks):
        what = SCRIPT.get(t, '').split()
        if 'land' in what or 'slam' in what:
            chain = 0
        c['chain'] = chain
        c['heat'] = 2 if chain >= 4 else 1
        c['low'] = int(500 <= t < 900)
        c.ask(*what)
        if 'boom' in what or 'stomp' in what:
            chain = min(9, chain + 1)
        c.tick()
    save(f'fight-{song}', c.take())
    c.stop()


def anvil(song='roots'):
    """Thirty shots at an anvil, a bounce for each, then ten at a hard shell to compare."""
    c = Cart()
    c.play(song)
    c.tick(128)
    for hit in ['clink'] * 30 + ['chip'] * 10:
        c.ask('shot')
        c.tick(3)
        c.ask(hit)
        c.tick(5)
    c.tick(60)
    save('anvil', c.take())
    c.stop()


def reel():
    c = Cart()
    for name in EFFECTS:
        c['chain'] = 2
        for i in range(10 if name == 'shot' else 1):
            c.ask(name)
            c.tick(8 if name == 'shot' else 90)
        c.tick(30)
    for n in range(10):
        c['chain'] = n
        c.ask('boom')
        c.tick(30)
    save('reel', c.take())
    c.stop()


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
