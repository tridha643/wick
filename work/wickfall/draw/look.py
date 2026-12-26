"""python look.py PLACE.py OUT.png   a place's three walls, then rooms in it"""
import importlib, sys
from kit import *
import commons

if __name__ == '__main__':
    p = importlib.import_module(sys.argv[1].removesuffix('.py')).place()
    p['pal'][CRATE] = p['pal'][CRATE] or commons.WOOD
    print(p['name'], count(p), 'tiles of 128')
    R = rooms()
    empty = ['#........#'] * 9
    ims = [well(p, empty, (n, (n + 1) % 3)) for n in range(3)]
    for i, j in ((1, 0), (2, 3), (5, 13), (10, 8), (16, 4)): ims.append(well(p, R[i] + R[j][:1], (j % 3, i % 3)))
    sheet(ims, 4, 3).save(sys.argv[2])
