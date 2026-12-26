"""The five films, played from the compiled rigs (ROM=1)."""
from tempfile import gettempdir
import sys, os
os.environ['ROM'] = '1'
from stage import gif, film; import importlib
n = sys.argv[1]; s = importlib.import_module('boss_' + n).scene(); print(type(s.rig).__name__); gif(s.frames, f'../boss_{n}.gif', 2); film(s.frames, f'{gettempdir()}/film_{n}.png', 32, 7)
