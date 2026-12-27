"""Playtest regressions. Same WORK and PYTHONPATH as buttons.py. Physical A and B."""
import sys

from buttons import book, game, press
from proofs import ARENA, BANK, CRAWLER, G, K, LEDGE, SYM, YARD, arena, eq


def hold(g, *keys):
    for k in g.held-set(keys):
        g.p.button_release(k)
    for k in set(keys)-g.held:
        g.p.button_press(k)
    g.held = set(keys)


def observe(g, *names):
    log = []
    for name in names:
        g.p.hook_register(BANK[name], SYM[name], log.append, name)
    return log


def sprites(g):
    m = g.p.memory
    return [tuple(m[i:i+4]) for i in range(0xfe00, 0xfea0, 4) if 0 < m[i] < 160]


def dots(g):
    row = [s for s in sprites(g) if s[3] == 12 and s[2] < 18]
    if row:
        eq([s[2] for s in row], list(range(0, g.r('pw_wide')*2, 2)))
        for y in range(row[0][0], row[0][0]+16):
            assert sum(s[0] <= y < s[0]+16 for s in sprites(g)) <= 10
    return bool(row)


def dry():
    for ember in range(8,16):
        for layout, key in enumerate(('a','b')):
            g = game(ember, [], inv=0)
            g.w('glow',0)
            g.w('layout',layout)
            g.step(65)
            log = observe(g,'fx_empty','pw_dry')
            for attempt in (1,2):
                hold(g,key)
                for _ in range(22):
                    g.step()
                    if g.r('sputter'):
                        break
                eq(log,['fx_empty','pw_dry']*attempt)
                eq((g.r('pw_trigger'),g.r('gun_ok'),g.r('want_gun')),(0,0,0))
                g.step(2)
                assert {136,138} <= {s[2] for s in sprites(g)}, (ember,layout,attempt)
                eq(g.r('power_pop'),6)
                assert dots(g)
                hold(g,key,'right' if attempt==1 else 'left')
                x = g.r('px')
                g.step(9)
                assert abs(g.r('px')-x) >= 5,(ember,layout,attempt,x,g.info(),g.r('want_gun'))
                hold(g,key)
                g.step(65)
                eq((g.r('want_gun'),g.r('power_pop'),dots(g)),(0,0,False))
                eq(log,['fx_empty','pw_dry']*attempt)
                hold(g)
                g.step(15)
            g.p.stop(False)
    print('8 embers, both layouts, two holds each, one click and puff per hold')


def crowded():
    g = game(actors=[],inv=0)
    g.w('glow',2)
    g.w('run_glow_max',15)
    g.step(65)
    # Crowd the meter above the slash. Hitting a fly would pay for the heal.
    for i in range(5):
        g.put(i,K['fly'],25+i*20,32,180,1)
        g.a(i,'open',200)
    g.step(2)
    hold(g,'down','a')
    g.step(24)
    assert g.r('sputter') and not dots(g)
    g.clear()
    g.step(6)
    assert dots(g) and g.r('pw_wide')==8
    g.step(55)
    assert not dots(g)
    g.p.stop(False)
    print('crowded line drops the entire glow row, then shows all eight sprites')


def healing():
    for layout in (0,1):
        for blade, hp, glow in [(0,2,0),(0,2,2),(0,6,9),(7,2,9)]:
            g = game(blade, [], inv=0)
            g.w('layout',layout)
            g.w('glow',glow)
            g.w('masks',hp)
            g.step(65)
            log = observe(g,'fx_refuse','fx_empty','fire')
            hold(g,'down','a')
            seen = small = 0
            for _ in range(90):
                g.step()
                if g.r('sputter') & 4:
                    at = g.r('pictures',18)+256*g.r('pictures',19)
                    small += (at-SYM['hero_flames'])//8 == g.r('mood_first')+3*g.r('mood_step')
                seen += dots(g)
            eq(log,['fx_refuse','fx_empty'])
            assert small and 58 <= seen <= 60, (small,seen)
            eq([g.r('pw_tiles',i) for i in range(5)],
               [194+max(0,min(2,glow-2*i)) for i in range(4)]+[197+(glow>8)])
            eq((g.r('masks'),g.r('glow'),g.r('power_pop')),(hp,glow,0))
            g.p.stop(False)
        for y in (80,72,58):
            g = arena(x=25)
            g.w('layout',layout)
            g.w('py',y)
            g.w('glow',3)
            g.step(2)
            log = observe(g,'fire','say_heal','say_refuse')
            hold(g,'down','a','right')
            g.step(24)
            eq(g.r('kindle'),0)
            hold(g,'down','a')
            g.step(80)
            eq(log,['say_heal'])
            eq((g.r('masks'),g.r('glow')),(5,0))
            g.p.stop(False)
    print('8 refused heals, 6 walking or landing holds, no shots')


def shelves():
    for layout in (0,1):
        for side in ((),('right',)):
            for first in ((),('down',),('b',)):
                g = arena()
                g.w('layout',layout)
                for x in range(1,8):
                    g.w('cells',LEDGE,0x40+x)
                    g.w('cells',LEDGE,0x50+x)
                g.w('py',40)
                g.step(16)
                eq((g.r('on_ledge'),g.r('py')),(1,48))
                hold(g,*first,*side)
                g.step(4)
                hold(g,'down','b',*side)
                g.step(3)
                hold(g)
                g.step(25)
                eq((g.r('py'),g.r('roll_wait')),(64,0),(layout,side,first))
                g.p.stop(False)
        g = arena()
        g.w('layout',layout)
        g.step(2)
        hold(g,'down','b')
        g.step(4)
        assert g.r('roll_time')
        g.p.stop(False)
    print('12 shelf drops to the very next shelf, 2 solid rolls')


def props():
    for kind in ('wax_cache','lantern','great_lamp','bell'):
        g = game(actors=[(81,80,K[kind],240)])
        press(g,'a 15 a 15 a 18 b 12')
        eq((book(g),g.r('pw_juggle'),g.r('pw_len'),g.r('run_kills')),(0,0,0,0),kind)
        g.p.stop(False)
    g = game(actors=[(80,80,K['wax_cache'],4)])
    press(g,'a 120')
    eq((book(g),g.wax(),g.r('run_kills')),(0,4,0))
    g.p.stop(False)
    print('scenery awards no moves or kills, cache still pays 4 per strike')


def danger():
    for command in ('wait','slash','shoot','boss'):
        g = G(boot=150)
        g.door(YARD if command=='boss' else ARENA)
        for _ in range(45):
            g.step()
            if 0 < g.r('arrival') <= 40 and not g.r('leave'):
                break
        eq(g.r('arrival'),40)
        g.clear()
        g.w('layout',1)
        g.w('px',60)
        g.w('py',144 if command=='boss' else 80)
        g.w('vy',0)
        g.w('glow',1)
        if command=='boss':
            g.step(6)
            eq((g.r('boss_phase'),g.r('arrival')),(2,0))
        else:
            g.put(0,CRAWLER,60,80,200,1)
            g.step(6)
            assert g.r('arrival') >= 32
            eq((g.r('masks'),g.r('inv')),(6,0))
            if command=='wait':
                while g.r('arrival'):
                    eq((g.r('masks'),g.r('inv')),(6,0))
                    assert any(s[2]==240 and s[3]&7 != 2 for s in sprites(g))
                    g.step()
                eq(g.r('masks'),5)
                visible = []
                for i in range(85):
                    g.step()
                    visible.append(next(s[3]&7 for s in sprites(g) if s[2]==240))
                assert 2 in visible and any(a!=2 for a in visible), visible
                print('hero visible on all',len(visible),'frames, pale on',visible.count(2))
            else:
                hold(g,'a' if command=='slash' else 'b')
                g.step(3)
                eq(g.r('arrival'),0)
                assert g.r('cut_id' if command=='slash' else 'pw_trigger')
        g.p.stop(False)
    g = arena()
    g.w('masks',1)
    g.step(10)
    assert g.r('power_pop')==2
    g.put(0,CRAWLER,60,80,200,1)
    g.step(4)
    eq(g.r('masks'),0)
    for _ in range(30):
        g.step()
        assert g.r('power_pop')!=2 and not any(s[2]<18 and s[3]&8 for s in sprites(g))
    g.p.stop(False)
    print('40 protected ticks, slash, shot and closed boss doors cancel, no death flames')


if __name__ == '__main__':
    checks = {f.__name__:f for f in (dry,healing,crowded,shelves,props,danger)}
    for name in sys.argv[1:] or checks:
        checks[name]()
