"""Prints frames as text with rulers, for hand edits: columns and rows are relative to the feet."""
import sys
from fighter import *
for n in sys.argv[1:]:
    a = F[n].a; ys, xs = np.nonzero(a); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    print(n, 'head', F[n].head[0], 'hand', F[n].hand, 'x from', x0 - CX)
    print('     ' + ''.join(str(abs(x - CX) % 10) for x in range(x0, x1 + 1)))
    for y in range(y0, y1 + 1): print(f'{y - GY:4} ' + ''.join('.123'[v] for v in a[y, x0:x1 + 1]))
