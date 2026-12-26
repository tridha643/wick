import sys,os,io
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ROM',S+'/wick-beasts/rom/build/wick-knight'); sys.path.insert(0,S+'/wick-knight')
from klib import *
NAMES='hopper tough_hopper charger tough_charger spitter shield_bearer tough_shield_bearer wisp lit_wisp diver lunger dropper tough_dropper acolyte tough_acolyte gunner ringer'.split()
CACHE={}
def lab(room=1,x=60,y=80,clear=True):
    "a fresh game in this room, from a saved state so it takes no time"
    k=(room,x,y,clear); g=CACHE.get('g')
    if g is None: g=CACHE['g']=G(boot=150); b=io.BytesIO(); g.p.save_state(b); CACHE[0]=b.getvalue()
    g.held=set(); g.q=[]; g.shots=[]
    if k in CACHE: g.p.load_state(io.BytesIO(CACHE[k])); g.step(1); return g
    g.p.load_state(io.BytesIO(CACHE[0])); g.step(1); g.goto(room,x,y)
    if clear: g.clear(); g.step(3)
    b=io.BytesIO(); g.p.save_state(b); CACHE[k]=b.getvalue(); return g
ST='calm REAR RUSH tired BROKEN flung burst special'.split()
def state(g,i=0): return g.a(i,'state'),g.a(i,'x'),g.a(i,'y'),g.a(i,'open')
