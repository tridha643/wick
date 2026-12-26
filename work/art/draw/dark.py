"""Zoomed frames on the darkest backgrounds of the six areas."""
from tempfile import gettempdir
import sys, importlib
from fighter import *
AR = ['crossing', 'rootwell', 'belfry', 'cistern', 'mothwood', 'snuffer']
BG = [importlib.import_module(n).area()['dark'][0] for n in AR]      # the four back-wall colours of each
def strip(names, f, cols=8, scale=6, cw=48, ch=44, look='suit', bg=None, x0=20):
    im = Image.new('RGB', (cw * cols, ch * -(-len(names) // cols)))
    for i, n in enumerate(names):
        c = Image.new('RGB', (cw, ch), to8(bg or BG[i // cols % 6][0]))
        an = next((v for v in A.values() if n in [q for q, _ in v[2]]), ('calm',))
        draw(c, n, FLAMES[(an[0] or 'calm') + '_1', 3], x0, ch - 4, look=look)
        im.paste(c, (i % cols * cw, i // cols * ch))
    im.resize((im.width * scale, im.height * scale), 0).save(f)
if __name__ == '__main__' and len(sys.argv) > 1:
    n = [k for k in F if any(k.startswith(p) for p in sys.argv[2].split(','))]
    strip(n, f'{gettempdir()}/d.png', cols=int(sys.argv[1]), scale=int(sys.argv[3]) if len(sys.argv) > 3 else 9, ch=42)
elif __name__ == '__main__':
    print(BG)
    n = list(F)
    print(len(n))
    for k in range(0, len(n), 28): strip(n[k:k + 28], f'{gettempdir()}/d{k // 28}.png', cols=7, scale=6)
