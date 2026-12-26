"""Isolate one lunger in the baked water of two Cistern rooms, both orientations."""
from lab import *
import re

def flooded(name, flip):
    order = re.findall(r'^\s+room\(\w+, \w+, "([^"]+)"', open('rom/knight_pool.blood').read(), re.M)
    g = lab()
    g.w('flip_next', flip)
    g.step()
    g.goto(12 + order.index(name))
    # Keep the pool geometry intact. Start at a flooded spawn at the bottom.
    width = g.r('room_w')
    x, y = (1, 12) if name == 'the sump' else (4, 8)
    x = width-1-x if flip else x
    assert g.p.memory[0xC700+y*16+x] == 4
    g.clear()
    dx = (32 if name == 'the sump' else -32) * (-1 if flip else 1)
    g.put(0, K['lunger'], x*16, y*16, 16, int(dx<0), rest=32)
    for k,v in dict(px=x*16+dx,py=y*16,vy=0,masks=4,inv=0,stagger=0,quiet=0).items():
        g.w(k,v)
    g.step(4)
    assert g.a(0,'state') == 7 and g.r('masks') == 4, state(g)
    return g

def answer(name, flip):
    g = flooded(name,flip)
    while g.a(0,'state') == 7:
        g.step()
        assert g.a(0,'timer') < 90
    assert g.a(0,'state') == 1 and g.a(0,'wait') == 24
    assert g.a(0,'flash') and g.r('masks') == 4
    b = io.BytesIO()
    g.p.save_state(b)
    g.step(23)
    assert g.r('masks') == 4 and g.a(0,'state') == 1
    g.step()
    assert g.a(0,'state') == 2
    g.step(60)
    assert g.r('masks') < 4, ('no threat', state(g), g.info())
    for move in ('roll','jump'):
        good = []
        for at in range(0,48):
            g.p.load_state(io.BytesIO(b.getvalue()))
            g.hold()
            g.step(at+1)
            if move == 'roll':
                g.press('down','a','left' if g.r('px')>g.a(0,'x') else 'right', n=3)
            else:
                g.press('a','right' if g.r('px')>g.a(0,'x') else 'left',n=18)
            for f in range(110):
                dx = g.a(0,'x') - g.r('px')
                keys = ['right' if dx>0 else 'left']
                if g.a(0,'state') == 3 and abs(dx) <= 27 and f%6 < 3:
                    if g.r('py')+12<g.a(0,'y') and not g.r('ground'): keys.append('down')
                    keys.append('b')
                g.hold(*keys)
                g.step()
                if g.r('masks')<4: break
                if g.a(0,'hits')<16:
                    good.append(at+1)
                    break
        print(name,flip,move,len(good),'unhurt counters',flush=True)
        assert good, (name,flip,move)

if __name__ == '__main__':
    for name in ('the sump','the spillway'):
        for flip in (0,1): answer(name,flip)
