"""gif.py boss frames out.gif [flip]: every frame at true speed is 60fps; gif keeps every 2nd frame at 33ms."""
from bl import *
def save(shots,path,z=2,ms=33):
    w,h=shots[0].size; pal=shots[0].resize((w,h)).quantize(255)
    fr=[s.resize((w*z,h*z),0).quantize(255,dither=0) for s in shots]
    fr[0].save(path,save_all=True,append_images=fr[1:],duration=ms,loop=0,optimize=False)
