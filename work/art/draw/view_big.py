from tempfile import gettempdir
from kit import np, Image, to8
from hero_round import paint
def show(ps, pal, cols=8, c=72, f=f'{gettempdir()}/big.png', s=3, bg=(2, 5, 4)):
    o = Image.new('RGB', (cols * c, -(-len(ps) // cols) * c), to8(bg))
    for i, (a, x, y) in enumerate(ps): paint(o, a, i % cols * c + c // 2 + x, i // cols * c + c // 2 + y, pal)
    o.resize((o.width * s, o.height * s), 0).save(f); print([p[0].shape[::-1] for p in ps])
