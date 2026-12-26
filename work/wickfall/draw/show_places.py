"""python show_places.py   out/places.png at 3x and out/places_1x.png: three real rooms in every place.

First row: the old well, the snuffer's hall. Then one row each for roots, bells, cistern and silk: the place, and its deep version."""
from kit import *
import bells, cistern, commons, hall, old_well, roots, silk

ROOMS = ((2, 3), (10, 8), (12, 6))      # each room, and the top of the one under it
OUT = HERE / 'out'


def views(place):
    place['pal'] = [c or commons.WOOD for c in place['pal']]
    R = rooms()
    return [well(place, R[a] + R[b][:1], ((k + 1) % 3, k)) for k, (a, b) in enumerate(ROOMS)]


if __name__ == '__main__':
    ims = views(old_well.place()) + views(hall.place())
    for m in (roots, bells, cistern, silk): ims += views(m.place()) + views(m.deep_place())
    for m in (old_well, roots, bells, cistern, silk, hall): print(m.__name__, count(m.place()), 'tiles of 128')
    OUT.mkdir(exist_ok=True)
    sheet(ims, 6, 3).save(OUT / 'places.png')
    sheet(ims, 6, 1).save(OUT / 'places_1x.png')
