"""Fight in each real arena, then follow its prize across doors and cold boots.
Run with WORK at the build root. Pass an older battery file to exercise Continue too.
"""
import os
import sys
from importlib import import_module
from pathlib import Path

root = Path(os.environ['WORK'])
os.environ.setdefault('OUT', str(root))
sys.path[:0] = [str(root/'work'/d) for d in ('engine/tools', 'bosses-early/tests', 'bosses-late/t')]
from bossroom import G, BOSS, K, WEAPON, SYM, ram
from proofs import die, stand_at

weapons = dict(worm=5, bell=6, drain=14, moth=15, snuffer=7)
cells = [(2,4), (7,4), (3,2), (6,2), (7,7)]


def floor(g):
    return {(g.a(i,'x'),g.a(i,'y')):g.a(i,'hits') for i in g.find(WEAPON)}


def restart(g):
    data = ram(g)
    g.p.stop(save=False)
    return G(boot=200,ram=data)


def take(g, spot, item):
    x,y = spot
    assert floor(g)[spot] == item
    hand = 'blade' if item<8 or item==17 else 'ember'
    old = g.r(hand)
    g.w('px',x); g.w('py',y); g.w('vy',0); g.step(8)
    assert g.r('near_weapon') == item+1, (item,g.info(),floor(g))
    g.press('up',n=2); g.step(20)
    assert g.r(hand)==item and floor(g)[spot]==old, (item,g.info(),floor(g))
    return old


def victory(boss,flip=0):
    # Use the boss proofs' opening-seeking players. The gate fixture pre-lights
    # shortcuts to reach later areas. Undo that before earning this one.
    early = boss in ('worm','bell','drain')
    player = import_module(boss+'_hero' if early else 'fight')
    g = player.B(boss,flip,x={'worm':30,'bell':60,'drain':60}.get(boss,100),ram=bytes(8192))
    g.w('lit',30 if boss=='snuffer' else 0)
    h = getattr(player,boss.capitalize()+'Hero')(g)
    h.fight=True; h.plan=None; h.clash=False
    most = g.r('boss_most') + 256*g.r('boss_most',1)
    widths = set()
    ending = set()
    for _ in range(11000):
        h.frame(); g.step()
        if g.c('boss_phase')!=2: break
        # Sample a whole logic update. A stopped frame can defer the redraw,
        # and the first 54 frames borrow the row for the name.
        hp = g.r('boss_hp') + 256*g.r('boss_hp',1)
        assert g.r('boss_low') == (2*hp<=most), (boss,hp,most)
        if not g.r('pw_intro') and not g.r('bar_late'):
            width = sum(min(8,g.r('boss_bar',j)-64) for j in range(20))
            units = max(1,128*hp//most)
            assert width==units+units//4, (boss,hp,width)
            widths.add(width)
        if boss=='snuffer' and g.r('snuf_end'):
            if not ending: assert hp==most//16+most//32, (hp,most)
            ending.add(g.r('snuf_end'))
    assert min(widths)<80<max(widths)
    if boss=='snuffer': assert {1,2,3}<=ending
    assert g.c('boss_phase')==3 and g.hp()==0 and g.c('masks'), (boss,g.info())
    g.hold()
    return g


def fight(boss):
    g = victory(boss)
    for _ in range(1200):
        g.step()
        ready = g.r('run_wins') if boss=='snuffer' else not g.r('boss_phase')
        if ready: break
    g.step(70)
    return g


def rain():
    g = victory('worm')
    paid = g.wax() + 60
    for _ in range(1200):
        g.step()
        if not g.r('boss_phase'): break
    g.step(70)
    assert 0 < g.r('rain') < 60 and g.wax() < paid
    victory_save = ram(g)
    take(g, next(iter(floor(g))), weapons['worm'])
    assert g.r('rain') and g.wax() < paid
    g.step(400)
    assert g.wax() == paid
    pickup_save = ram(g)
    blade = g.r('blade')
    g.p.stop(False)
    for image, claimed in [(victory_save, False), (pickup_save, True)]:
        g = G(boot=200, ram=image)
        g.step(400)
        assert (g.r('blade') == blade) == claimed
        assert g.wax() == paid and not g.r('rain'), g.info()
        g.p.stop(False)
    print('ok victory and mid-shower pickup each save the whole payout once')


def unclaimed(g, item):
    # Cross back to the lamp and back again before doing anything with the prize.
    assert g.r('run_kind')==BOSS and list(floor(g).values())==[item],(item,g.info(),floor(g))
    node = g.r('run_node')
    g.walk(node-1); g.walk(node)
    assert list(floor(g).values())==[item] and not g.r('boss_phase')
    g = restart(g)
    assert list(floor(g).values())==[item] and not g.r('boss_phase')
    data = ram(g)
    spot = next(iter(floor(g)))
    take(g,spot,item)
    g = restart(g)
    assert item not in floor(g).values()
    g.p.stop(save=False)
    # The other branch never picks it up.
    return G(boot=200,ram=data)


def earned(boss):
    g = fight(boss)
    item = weapons[boss]
    if boss=='snuffer':
        g = restart(g)
        assert g.r('run_wins') and not g.r('run_area')
        g.walk(0x81,3)
    else:
        g = unclaimed(g,item)
        g.walk(g.r('run_node')-1)
    die(g)
    g = restart(g)
    assert not g.r('run_area') and g.r('run_exits',1)==1, g.info()
    g.walk(1)
    expected = list(weapons.values()) if boss=='snuffer' else [item]
    assert sorted(floor(g).values())==sorted(expected), (boss,g.info(),floor(g))
    spot = next(k for k,v in floor(g).items() if v==item)
    hand = 'blade' if item<8 else 'ember'
    old = take(g,spot,item)
    assert (g.r('run_'+hand+'_level'),g.r('run_'+hand+'_temper'))==(1,0)
    g = restart(g)
    assert g.r(hand)==item and floor(g)[spot]==old
    take(g,spot,old)
    g.walk(0); g.walk(1)
    assert g.r(hand)==old and floor(g)[spot]==item
    take(g,spot,item)
    g = restart(g)
    assert g.r(hand)==item and floor(g)[spot]==old
    g.p.stop(save=False)
    print('ok',boss,'victory, next candle, free swap both ways, battery Continue',flush=True)


def empty():
    g=G(boot=150,ram=bytes(8192))
    g.crossing(1); die(g); g=restart(g); g.walk(1)
    assert not g.r('lit') & 30 and not g.r('run_wins') and not floor(g)
    g.p.stop(save=False)
    print('ok no rewards before a victory',flush=True)


def together():
    for choice in (96,128):
        g = G(boot=150,ram=bytes(8192))
        g.w('lit',158); g.w('run_wins',1); g.w('run_met',255)
        g.w('run_up',1,2); g.w('run_up',1,7)
        g.w('run_found',255); g.w('run_found',255,1)
        g.crossing()
        assert g.r('run_reward')==7
        stand_at(g,next(i for i in g.find(K['gift']) if g.a(i,'x')==96))
        assert g.r('run_oils')!=255 and g.r('run_reward')==8
        oil=g.r('run_oils')
        starter=(choice,64)
        old=take(g,starter,floor(g)[starter])
        bow=(56,112)
        gun=take(g,bow,16)
        g.walk(1)
        assert len(g.find(K['gift']))==1 and len(floor(g))==5
        assert g.r('run_exits',2)==0x85 and g.r('run_exits',1)==2
        take(g,(48,32),14)
        take(g,(32,64),5)
        g=restart(g)
        assert g.r('ember')==14 and g.r('blade')==5 and floor(g)[48,32]==16
        g.walk(0)
        assert floor(g)=={bow:gun,starter:old},(floor(g),old,gun)
        assert g.r('run_exits',2)==0x82 and g.r('run_exits',3)==0x81
        g.walk(1)
        take(g,(48,32),16)
        g.walk(2)
        assert g.r('run_exits',1)==0x84 and g.r('run_exits',3)==0x83
        g.walk(1); g.walk(0x85,2)
        assert (g.r('run_area'),g.r('ember'),g.r('blade'),g.r('run_blade_level'),g.r('run_ember_level'))==(5,16,5,5,5)
        assert oil in [g.r('run_oils',i) for i in range(3)]
        g.p.stop(save=False)
    print('ok oil, both starting stands, cabinet, Dawn Bow and five shortcuts',flush=True)


def landings():
    # Replay the death at every legal horizontal position of the Moth.
    from io import BytesIO
    for flip in (0,1):
        g=victory('moth',flip)
        for _ in range(500):
            g.step()
            if not g.c('rig_left') and g.c('rig_time')==5: break
        assert g.c('boss_phase')==3 and g.c('boss_y')==144
        data=BytesIO()
        g.p.save_state(data)
        for x in range(88,153):
            data.seek(0)
            g.p.load_state(data)
            g.p.memory[SYM['boss_x']]=x
            g.step(20)
            assert floor(g)=={(x,144):15}, (x,flip,g.info(),floor(g))
            take(g,(x,144),15)
        g.p.stop(save=False)
    print('ok Moth swarm taken from all 65 landing positions, both ways',flush=True)


def climb():
    g=G(boot=150,ram=bytes(8192))
    g.w('lit',30); g.w('run_wins',1); g.crossing()
    g.walk(1,wait=45)
    g.w('abilities',0)
    def walk(x):
        for _ in range(110):
            if abs(g.r('px')-x)<3: break
            g.hold('left' if g.r('px')>x else 'right')
            g.step()
        g.hold();g.step(6)
    def near(weapon):
        assert g.r('ground') and g.r('near_weapon')==weapon+1, (weapon,g.info(),floor(g))
    walk(32); g.press('a',n=16); g.step(3); g.press('a',n=19); g.step(25)
    near(5)
    g.press('right','a',n=18); g.step(20)
    near(14)
    walk(96); near(15)
    walk(112); g.step(28); near(6)
    g.press('down','a',n=3); g.step(36); near(7)
    g.p.stop(save=False)
    print('ok all five in reach without abilities',flush=True)


if __name__=='__main__':
    checks = {f.__name__: f for f in (empty, climb, together, landings, rain)}
    for name in sys.argv[1:] or [*checks,*weapons]:
        if name in weapons: earned(name)
        elif name in checks: checks[name]()
        else:
            g=G(boot=200,ram=Path(name).read_bytes())
            assert g.r('run_wins') and g.r('lit')&30==30
            g.walk(1)
            assert floor(g)=={(16*x,16*y):w for (x,y),w in zip(cells,weapons.values())},floor(g)
            g.p.stop(save=False)
            print('ok old winning battery')
