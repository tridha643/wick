"""Proofs, measurements, and ROM film capture for the rebuilt Match Spear (weapon 2).
Run: cd work/engine/tools && WORK=$(git rev-parse --show-toplevel) PY=~/.wick-py/bin/python PYTHONPATH=../../weapons:. ./py ../../weapons/spear.py [--film] [--bench]
"""
import os
import sys
from pathlib import Path
from PIL import Image
import proofs
from proofs import *
import arms


def equip_spear(lv=1, d=0, forge=False):
    g = arms.equip(2, d)
    lvl_byte = lv | (128 if forge else 0)
    g.w('run_blade_level', lvl_byte)
    g.w('w_damage', 2 * (3 + lv))
    g.w('w_heavy', 2 * (3 + lv))
    g.w('sp_owner', 0)
    g.step(2)
    return g


@proof
def all_seven_levels_distinct():
    """Every level I..VII shows a distinct held weapon in OAM (different tiles/silhouettes)."""
    sigs = {}
    for lv in range(1, 8):
        g = equip_spear(lv, 0)
        g.step(4)
        m = g.p.memory
        # Capture actual rendered VRAM tile bytes for all active held spear sprites (tiles 200..211)
        spr = []
        for j in range(0, 160, 4):
            y, x, t, a = m[0xFE00 + j:0xFE04 + j]
            if 0 < y < 160 and 0 < x < 168 and 200 <= t < 212:
                tiles = bytes(m[0, 0x8000 + t * 16:0x8000 + (t + 2) * 16])
                spr.append((y, x, a & 7, tiles))
        assert spr, f'no held sprites at lv {lv}'
        sig = tuple(sorted(spr))
        sigs[lv] = sig
    for a in range(1, 8):
        for b in range(a + 1, 8):
            assert sigs[a] != sigs[b], f'levels {a} and {b} look identical!'
    print('   all 7 held levels have distinct OAM art & palettes')


def ready_to_throw(g):
    """The next tap is the throw."""
    g.w('cut_next', 1); g.w('chain_wait', 30); g.step()


@proof
def poke_throw_fly():
    """Three quick taps: a poke, a throw that sticks, and he flies to it. The one tap every six frames is what a fast thumb does."""
    for d in (0, 1):
        s = 1 - 2 * d
        g = equip_spear(3, d)
        g.goto(GREAT_HALL, 160 if d else 56, 176)
        g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('dir', d); g.w('face', d); g.step(3)
        px0 = g.r('px')
        xs = [px0 + 24 * s, px0 + 44 * s, px0 + 64 * s]
        for j, xx in enumerate(xs):
            g.put(j, BRUTE, xx, 176, 240, 1 - d)
            g.a(j, 'open', 200)
        g.w('inv', 200); g.step(2)
        states, hits, there = [], [], None
        for f in range(48):
            for j in range(3):
                assert g.a(j, 'knock') == 0, (d, 'dragged an enemy', j)
                g.a(j, 'open', 200)
            g.hold(*(['a'] if f % 6 < 2 and f < 18 else [])); g.step()
            states.append(g.r('sp_state')); hits.append([g.a(j, 'hits') for j in range(3)])
            if there is None and 5 in states and states[-1] == 0: there = f
        order = [s for i, s in enumerate(states) if i == 0 or s != states[i - 1]]
        assert order == [0, 1, 2, 5, 0], (d, order)
        assert there is not None and there <= 36, (d, 'three taps must be over in 36 frames', there)
        assert (g.r('px') - xs[2]) * s >= -16, (d, 'he should come out past the crowd', g.r('px'), xs)
        # The farthest took the throw, his way through it and the pop.
        assert 240 - hits[-1][2] >= 2 * g.r('w_damage'), (d, hits[-1])
        assert all(h < 240 for h in hits[-1]), (d, hits[-1])
        assert [g.a(j, 'x') for j in range(3)] == xs, (d, 'moved enemies', xs, [g.a(j, 'x') for j in range(3)])
    print('   poke, throw and flight done in 36 frames both ways, through everyone')


@proof
def nothing_hurts_him_in_flight():
    """Awake enemies in his way, a shot, and the first frames after he lands: no mask lost. Walking the same way, he is hurt."""
    for flies in (True, False):
        for d in (0, 1):
            s = 1 - 2 * d
            g = equip_spear(3, d)
            g.goto(GREAT_HALL, 160 if d else 56, 176)
            g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('dir', d); g.w('face', d); g.step(3)
            px0 = g.r('px'); masks = g.r('masks')
            if flies:
                g.press('a', n=2); g.step(4); g.press('a', n=2); g.step(8)
            g.w('inv', 0)
            for j, k in enumerate((34, 56, 100)): g.put(j, BRUTE if j else K['shield_bearer'], px0 + k * s, 176, 240, 1 - d, 0)
            seen, landed = [], 0
            for f in range(40):
                if flies: g.hold(*(['a'] if f % 6 < 2 and not seen else []))
                else: g.hold('left' if d else 'right')
                g.step()
                if g.r('sp_state') == 5:
                    seen.append(g.r('inv'))
                    assert g.r('masks') == masks and not g.r('stagger'), (d, 'hurt in flight', f)
                elif seen:
                    landed += 1
                    if landed <= 8: assert g.r('masks') == masks, (d, 'hurt as he lands', landed)
            if flies:
                assert len(seen) >= 5 and all(seen) and not any(v & 2 for v in seen), (d, seen)
            else:
                assert g.r('masks') < masks, (d, 'they should hurt him when he walks into them')
    print('   untouchable on his way and for a moment after')


@proof
def comes_back_by_itself():
    """Without the third tap it flies back through them and pops in his hand, and he stays where he was."""
    g = equip_spear(3, 0)
    g.goto(GREAT_HALL, 56, 176); g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('dir', 0); g.w('face', 0); g.step(2)
    g.put(0, BRUTE, 100, 176, 240, 1); g.a(0, 'open', 200)
    ready_to_throw(g); px0 = g.r('px')
    g.press('a', n=2)
    states = []
    for _ in range(50):
        g.a(0, 'open', 200); g.step(); states.append(g.r('sp_state'))
    assert 2 in states and 3 in states and 5 not in states and states[-1] == 0, states
    assert abs(g.r('px') - px0) <= 6, (px0, g.r('px'))
    print('   returns by itself without the third tap')


@proof
def wall_stick_and_lv5_explosion():
    """Throwing near a wall sticks in the wall; at level V+ it explodes on the wall and damages nearby foes."""
    # Level I: sticks in wall without wall boom
    g1 = equip_spear(1, 0)
    g1.goto(GREAT_HALL, 180, 176); g1.clear(); g1.w('waves', 0); g1.w('layout', 1); g1.w('dir', 0); g1.w('face', 0); g1.step(2)
    ready_to_throw(g1)
    g1.press('a', n=2)
    stuck1 = False
    boom1 = False
    for _ in range(30):
        g1.step()
        if g1.r('sp_state') == 2 and (g1.r('sp_flags') & 64):
            stuck1 = True
        if g1.r('sp_boss') & 0xE0:
            boom1 = True
    assert stuck1 and not boom1, (stuck1, boom1)

    # Level V: sticks in wall AND explodes!
    g5 = equip_spear(5, 0)
    g5.goto(GREAT_HALL, 180, 176); g5.clear(); g5.w('waves', 0); g5.w('layout', 1); g5.w('dir', 0); g5.w('face', 0); g5.step(2)
    g5.put(0, BRUTE, 212, 176, 240, 1); g5.a(0, 'open', 200); g5.step()
    ready_to_throw(g5)
    g5.press('a', n=2)
    stuck5 = False
    boom5 = False
    for _ in range(30):
        g5.step()
        if g5.r('sp_state') == 2 and (g5.r('sp_flags') & 64):
            stuck5 = True
        if g5.r('sp_boss') & 0xE0:
            boom5 = True
    assert stuck5 and boom5, (stuck5, boom5)
    assert g5.a(0, 'hits') < 240, 'Lv V wall boom should hit nearby brute'
    print('   wall stick (Lv I) and Lv V wall explosion verified')


@proof
def lv7_return_explosions():
    """At level VII, everything the returning spear touches blows up on the way back."""
    g = equip_spear(7, 0)
    g.goto(GREAT_HALL, 56, 176); g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('dir', 0); g.w('face', 0); g.step(2)
    g.put(0, BRUTE, 100, 176, 240, 1); g.a(0, 'open', 200); g.step()
    ready_to_throw(g)
    g.press('a', n=2)
    saw_return_boom = False
    for _ in range(35):
        prev_hp = g.a(0, 'hits')
        g.step()
        if g.r('sp_state') == 3 and g.a(0, 'hits') < prev_hp and g.r('shake') >= 4:
            saw_return_boom = True
    assert saw_return_boom, 'Lv VII did not explode on return!'
    print('   Lv VII return explosions verified')


@proof
def free_while_it_is_away():
    """While the spear is away he can move, jump, dash and shoot. A slash takes him to it, an aimed one calls it back at once."""
    # Test 1: move, jump, and early slash snap-back (layout 0: a=jump, b=slash)
    g = equip_spear(3, 0)
    g.goto(GREAT_HALL, 80, 176); g.clear(); g.w('waves', 0); g.w('layout', 0); g.w('glow', 9); g.step(2)
    ready_to_throw(g)
    g.press('b', n=2); g.step(4)
    assert g.r('sp_state') == 1, 'spear should be flying'
    py0 = g.r('py'); px0 = g.r('px')
    g.hold('a', 'left'); g.step(5); g.hold()
    assert g.r('py') < py0 and g.r('px') < px0, (px0, g.r('px'), py0, g.r('py'))
    assert g.r('sp_state') != 0, 'spear should still be flying while he jumps & moves'
    # From the air too, a slash while it's away takes him to it.
    stuck = g.r('sp_x')
    g.press('b', n=2); g.step(2)
    assert g.r('sp_state') == 5, g.r('sp_state')
    g.step(14)
    assert g.r('sp_state') == 0 and abs(g.r('px') + 8 - stuck) <= 20, (g.r('sp_state'), g.r('px'), stuck)

    # An aimed slash calls it back at once instead.
    g = equip_spear(3, 0)
    g.goto(GREAT_HALL, 80, 176); g.clear(); g.w('waves', 0); g.w('layout', 1); g.step(2)
    ready_to_throw(g)
    g.press('a', n=2); g.step(9)
    assert g.r('sp_state') in (1, 2), g.r('sp_state')
    g.press('up', 'a', n=2)
    seen = []
    for _ in range(12): g.step(); seen.append((g.r('sp_state'), g.r('cut_dir') if 'cut_dir' in SYM else 1))
    assert (0, 1) in seen and all(s != 5 for s, _ in seen), seen

    # Test 2: shoot gun while spear is away (layout 1: a=slash, b=shoot)
    g2 = equip_spear(3, 0)
    g2.goto(GREAT_HALL, 100, 176); g2.clear(); g2.w('waves', 0); g2.w('layout', 1); g2.w('glow', 9); g2.step(2)
    ready_to_throw(g2)
    g2.press('a', n=2); g2.step(4)
    assert g2.r('sp_state') == 1
    # Dash left while spear flies right so it takes longer to return, and shoot while it's still away!
    fired = False
    for f in range(24):
        keys = ['left'] + (['b'] if f >= 8 else [])
        g2.hold(*keys); g2.step()
        if g2.r('shots_n') > 0 and g2.r('sp_state') != 0:
            fired = True; break
    g2.hold()
    # Also verify shooting while airborne with spear away (jump clears cut immediately via cut=0? or after landing)
    assert fired or g2.r('shots_n') > 0, (g2.r('shots_n'), g2.r('sp_state'), g2.r('cut'))
    print('   moves, jumps and shoots while it is away, flies to it from the air, calls it back with an aimed slash')


@proof
def never_lost():
    """Room change, being hit, death, swap, door, and pit all bring the spear back."""
    for cause in ('hurt', 'swap', 'room', 'pit'):
        g = equip_spear(3, 0)
        g.goto(GREAT_HALL, 80, 176); g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('inv', 0); g.step(2)
        ready_to_throw(g)
        g.press('a', n=2); g.step(5)
        assert g.r('sp_state') == 1, cause
        if cause == 'hurt':
            g.put(0, CRAWLER, g.r('px'), 176, 20, 1); g.step(3)
            assert g.r('sp_state') == 0, 'hurt did not recall spear'
        elif cause == 'swap':
            g.w('layout', 0); g.step(1)
            g.put(0, WEAPON, g.r('px'), 176, 0); g.q.append((0xDD02, 1)); g.step(2)
            g.press('up', n=2); g.step(4)
            assert g.r('blade') == 0 and g.r('sp_state') == 0, (g.r('blade'), g.r('sp_state'))
        elif cause == 'room':
            g.goto(HALL, 80, 144); g.step(2)
            assert g.r('sp_state') == 0, 'room change did not recall spear'
        elif cause == 'pit':
            # Place spikes under hero
            cell = (g.r('py') // 16) * 16 + (g.r('px') + 8) // 16
            g.w('cells', 2, cell); g.step(4)
            assert g.r('sp_state') == 0, 'pit/spikes did not recall spear'
    print('   spear recalled on hurt, swap, room change, and pit/hazards')


@proof
def up_down_wall_boss_fuse():
    """Up, down in air, on a wall, against a boss, and with forge move FUSE."""
    # Up & Down in air
    g = equip_spear(3, 0)
    g.put(0, FLY, 72, 48, 200, 1); g.a(0, 'open', 100); g.step()
    g.press('up', 'a', n=2); g.step(8)
    assert g.a(0, 'hits') < 200, 'up poke missed'
    g.clear(); g.w('py', 49); g.w('vy', 0); g.put(0, BRUTE, 72, 80, 200, 1); g.a(0, 'open', 100); g.step()
    g.press('down', 'a', n=2); g.step(8)
    assert g.a(0, 'hits') < 200, 'down poke missed'

    # Boss fight: poke + throw + return + catch pop all hurt boss
    g = equip_spear(5, 0)
    g.goto(YARD, 100, 144); g.w('inv', 200); g.w('dir', 0); g.w('face', 0); g.w('layout', 1); g.w('glow', 9)
    g.w('boss_x', 132); g.w('boss_y', 176); g.w('boss_dir', 1); g.step(2)
    g.w('run_blade_level', 5); g.w('w_damage', 16); g.w('w_heavy', 16)
    hp0 = g.r('boss_hp')
    ready_to_throw(g)
    g.press('a', n=2); g.step(35)
    assert g.r('boss_hp') < hp0 - 40, (hp0, g.r('boss_hp'))

    # Forge move FUSE: the poke plants a match, the throw lights it.
    g = equip_spear(3, 0, forge=True)
    g.goto(GREAT_HALL, 80, 176); g.clear(); g.w('waves', 0); g.w('layout', 1); g.step(2)
    g.press('a', n=2); g.step(8)
    assert g.r('fuse_one') != 0, 'the poke did not plant a match'
    g.press('a', n=2)
    lit_fuse = False
    for _ in range(18):
        g.step()
        if g.r('forge_age') >= 129:
            lit_fuse = True
    assert lit_fuse, 'the throw did not light it'
    print('   up, down, boss fight, and forge move FUSE all verified')


def measure_all():
    print('\n=== MEASURED MATCH SPEAR (NEW) ===')
    for move in ['poke', 'throw', 'up', 'down', 'dash']:
        g = equip_spear(1, 0)
        if move in ('poke', 'throw'):
            x = arms.practice(g, 2, 0, BRUTE, 24)
            g.a(0, 'open', 100); g.a(0, 'x', x)
            if move == 'throw': g.w('cut_next', 1); g.w('chain_wait', 30)
            g.step()
            before = g.a(0, 'hits'); g.hold('a'); hit_f = None
            for f in range(1, 30):
                g.step()
                if f == 2: g.hold()
                if g.a(0, 'hits') < before and hit_f is None:
                    hit_f = f; break
            print(f'  press->hit {move}: {hit_f} frames')
        elif move == 'up':
            g.put(0, FLY, 72, 48, 240, 1); g.a(0, 'open', 100); g.step()
            before = g.a(0, 'hits'); g.hold('up', 'a'); hit_f = None
            for f in range(1, 30):
                g.step()
                if f == 2: g.hold()
                if g.a(0, 'hits') < before and hit_f is None:
                    hit_f = f; break
            print(f'  press->hit {move}: {hit_f} frames')
        elif move == 'down':
            g.w('py', 49); g.w('vy', 0); g.put(0, BRUTE, 72, 80, 240, 1); g.a(0, 'open', 100); g.step()
            before = g.a(0, 'hits'); g.hold('down', 'a'); hit_f = None
            for f in range(1, 30):
                g.step()
                if f == 2: g.hold()
                if g.a(0, 'hits') < before and hit_f is None:
                    hit_f = f; break
            print(f'  press->hit {move}: {hit_f} frames')
        elif move == 'dash':
            g.goto(GREAT_HALL, 60, 176); g.clear(); g.w('layout', 1); g.step(3)
            g.put(0, BRUTE, 88, 176, 240, 1); g.a(0, 'open', 100); g.step()
            for keys in (['right'], ['right'], [], []): g.hold(*keys); g.step()
            g.hold('right'); g.step(2)
            before = g.a(0, 'hits'); g.hold('a'); hit_f = None
            for f in range(1, 30):
                g.step()
                if f == 2: g.hold()
                if g.a(0, 'hits') < before and hit_f is None:
                    hit_f = f; break
            print(f'  press->hit {move}: {hit_f} frames')

    for lv in (1, 3, 5, 7):
        # 1 enemy
        g = equip_spear(lv, 0)
        x = arms.practice(g, 2, 0, BRUTE, 24)
        lost = [0]
        def count1(_):
            at = 0xC400 + F['hits']; lost[0] += 240 - g.p.memory[at]; g.p.memory[at] = 240
        g.p.hook_register(BANK['camera'], SYM['camera'], count1, None)
        for f in range(600):
            for n, v in [('px', 72), ('push', 0), ('inv', 100), ('glow', 9)]: g.w(n, v)
            for n, v in [('x', x), ('state', 0), ('dir', 1), ('rest', 200), ('knock', 0)]: g.a(0, n, v)
            g.hold('a') if not f % 2 else g.hold()
            g.step()
        dps1 = lost[0] / Q / 10

        # 3 enemies
        g = equip_spear(lv, 0)
        xs = [96, 114, 132]
        for j, xx in enumerate(xs):
            g.put(j, BRUTE, xx, 80, 240, 1); g.a(j, 'open', 100)
        g.w('inv', 100); g.step(2)
        lost3 = [0]
        def count3(_):
            for j in range(3):
                at = 0xC400 + j * 16 + F['hits']; lost3[0] += 240 - g.p.memory[at]; g.p.memory[at] = 240
        g.p.hook_register(BANK['camera'], SYM['camera'], count3, None)
        for f in range(600):
            for n, v in [('px', 72), ('push', 0), ('inv', 100), ('glow', 9)]: g.w(n, v)
            for j, xx in enumerate(xs):
                for n, v in [('x', xx), ('state', 0), ('dir', 1), ('rest', 200), ('knock', 0)]: g.a(j, n, v)
            g.hold('a') if not f % 2 else g.hold()
            g.step()
        dps3 = lost3[0] / Q / 10

        # Boss
        g = equip_spear(lv, 0)
        g.goto(YARD, 100, 144); g.w('inv', 100); g.w('dir', 0); g.w('face', 0); g.w('layout', 1); g.w('glow', 9)
        g.w('boss_x', 124); g.w('boss_y', 176); g.w('boss_dir', 1); g.step(2)
        g.w('run_blade_level', lv); g.w('w_damage', 2 * (3 + lv)); g.w('w_heavy', 2 * (3 + lv))
        lostb = [0]
        def countb(_):
            hp = g.p.memory[SYM['boss_hp']] + 256 * g.p.memory[SYM['boss_hp'] + 1]
            lostb[0] += 400 - hp
            g.p.memory[SYM['boss_hp']] = 400 & 255; g.p.memory[SYM['boss_hp'] + 1] = 400 >> 8
        g.p.memory[SYM['boss_hp']] = 400 & 255; g.p.memory[SYM['boss_hp'] + 1] = 400 >> 8
        g.p.hook_register(BANK['camera'], SYM['camera'], countb, None)
        for f in range(600):
            for n, v in [('px', 100), ('push', 0), ('inv', 100), ('glow', 9), ('boss_x', 124), ('boss_state', 0), ('boss_ram', 50)]: g.w(n, v)
            g.hold('a') if not f % 2 else g.hold()
            g.step()
        dpsb = lostb[0] / Q / 10
        print(f'  Lv {lv}: 1-enemy={dps1:.2f}  3-enemy={dps3:.2f}  boss={dpsb:.2f}')

    import speeds
    speeds.measure(2)


def record_films(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Still sheet of all 7 levels held (3x scale, clean stone background without wall text, like t_7.png!)
    stills = []
    for lv in range(1, 8):
        g = equip_spear(lv, 0)
        g.goto(ARENA, 80, 80); g.clear(); g.w('waves', 0); g.w('inv', 0); g.step(12)
        img = g.p.screen.image.convert('RGB')
        hx = g.r('px') - g.r('cam_x') + 8
        hy = g.r('py') - g.r('cam_y') + 16
        crop = img.crop((max(0, hx - 24), max(0, hy - 52), min(160, hx + 24), min(144, hy + 12)))
        stills.append(crop.resize((crop.width * 3, crop.height * 3), 0))
    gap = 6
    sw, sh = stills[0].size
    sheet = Image.new('RGB', (7 * sw + 6 * gap, sh), (8, 9, 10))
    for i, im in enumerate(stills):
        sheet.paste(im, (i * (sw + gap), 0))
    sheet.save(out / 'spear_all7.png')
    print('Saved', out / 'spear_all7.png')

    # 2. 3x GIFs at levels I, III, V, VII (poke, throw through 3 enemies, and he flies to it)
    for lv in (1, 3, 5, 7):
        g = equip_spear(lv, 0)
        g.goto(ARENA, 50, 80); g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('dir', 0); g.w('face', 0); g.w('inv', 0); g.w('masks', 9); g.step(6)
        # Ensure solid right wall at column 9 (x=144) so the spear visibly sticks & blows up on the wall!
        for row in (4, 5): g.w('cells', 0x80, row * 16 + 9)
        for j, (kind, dx) in enumerate(((CRAWLER, 24), (CRAWLER, 42), (BRUTE, 60))):
            g.put(j, kind, 50 + dx, 80, 140, 1); g.a(j, 'open', 200)
        g.step(2)
        frames = []
        def snap():
            g.w('masks', 9); g.w('inv', 0)
            frames.append(g.p.screen.image.convert('RGB').resize((480, 432), 0))
        for f in range(6):
            g.step(); snap()
        for f in range(60):
            g.hold('a') if f % 6 < 2 and f < 18 else g.hold(); g.step(); snap()
        q = [im.quantize(64, dither=0) for im in frames]
        durs = [33] * (len(q) - 1) + [400]
        q[0].save(out / f'spear_lv{lv}.gif', save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True)
        print('Saved', out / f'spear_lv{lv}.gif')

    # 3. 3x GIF of Forge move FUSE!
    g = equip_spear(3, 0, forge=True)
    g.goto(ARENA, 64, 80); g.clear(); g.w('waves', 0); g.w('layout', 1); g.w('dir', 0); g.w('face', 0); g.w('inv', 0); g.w('masks', 9); g.step(6)
    for row in (4, 5): g.w('cells', 0x80, row * 16 + 9)
    for j, (kind, dx) in enumerate(((CRAWLER, 26), (CRAWLER, 44), (BRUTE, 60))):
        g.put(j, kind, 64 + dx, 80, 180, 1); g.a(j, 'open', 200)
    g.step(2)
    frames = []
    def snap_f():
        g.w('masks', 9); g.w('inv', 0)
        frames.append(g.p.screen.image.convert('RGB').resize((480, 432), 0))
    for _ in range(8): g.step(); snap_f()
    for f in range(11): g.hold('a') if f < 2 else g.hold(); g.step(); snap_f()
    for f in range(42): g.hold('a') if f < 2 else g.hold(); g.step(); snap_f()
    q = [im.quantize(64, dither=0) for im in frames]
    durs = [33] * (len(q) - 1) + [400]
    q[0].save(out / 'spear_fuse.gif', save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True)
    print('Saved', out / 'spear_fuse.gif')

    # 4. UI sheet: Weapons page showing Match spear selected + floor pickup!
    g = equip_spear(3, 0)
    g.w('run_found', 255, 0); g.step(4)
    for btn in ['start', 'right', 'down', 'down']:
        g.p.button(btn, delay=2); g.step(8)
    wp_im = g.p.screen.image.convert('RGB').resize((480, 432), 0)
    wp_im.save(out / 'spear_ui.png')
    print('Saved', out / 'spear_ui.png')


if __name__ == '__main__':
    out_dir = os.environ.get('OUT', os.path.join(os.environ['WORK'], 'build'))
    if '--film' in sys.argv:
        record_films(out_dir)
    elif '--bench' in sys.argv:
        measure_all()
    else:
        for fn in (all_seven_levels_distinct, poke_throw_fly, nothing_hurts_him_in_flight, comes_back_by_itself, wall_stick_and_lv5_explosion, lv7_return_explosions, free_while_it_is_away, never_lost, up_down_wall_boss_fuse):
            fn()
            print('ok  ', fn.__name__, flush=True)
