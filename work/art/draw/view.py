from tempfile import gettempdir
import sys, importlib
from kit import *
def view(name, scale=3):
    a = importlib.import_module(name).area()
    print(name, count(a))
    ims = [room(a, g, pr, lit, c) for lit in (0, 1) for g, pr, c in a['rooms']]
    sheet(ims, len(a['rooms']), scale).save(f'{gettempdir()}/wick_{name}.png')
view(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3)
