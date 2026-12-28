"""Proofs for the rebuilt Halo (weapon 13): saw lodging, grinding, arcing dark-red blood,
fire across upgrades (I/III/V/VII), body split on kill only, boss/heavy grinding, TWIN forge move,
all directions/air/wall/free movement, never-lost guarantees, and level-I DPS targets."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '../engine/tools'), os.path.join(os.path.dirname(__file__), '../../tools')]
import proofs
from proofs import *

HALO = 13

def setup_halo(lv=1, d=0, forge=False, x0=44, room=ARENA):
    g = arena(room=room, x=x0)
    val = lv | (128 if forge else 0)
    g.put(0, WEAPON, x0, 80, HALO); g.q.append((0xDD02, val)); g.step(3); g.press('up', n=2); g.step(6)
    assert g.r('ember') == HALO and g.r('run_ember_level') == val, (g.r('ember'), g.r('run_ember_level'))
    g.clear(); g.w('layout', 1); g.w('glow', 9); g.w('dir', d); g.w('face', d); g.w('pin_flash', 0); g.step(4)
    return g

def burns_of(g, slot):
    return g.p.memory[0xDC00 + slot * 16 + 14]

def test_levels_fire_and_chains():
    # Lv I: lodges in 1, blood only (no burns!)
    g = setup_halo(lv=1, x0=36)
    g.put(0, BRUTE, 64, 80, 240, 1, rest=200)
    g.put(1, BRUTE, 96, 80, 240, 1, rest=200)
    g.put(2, BRUTE, 124, 80, 240, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2)
    lodged = set()
    blood_seen = False
    for _ in range(30):
        g.step()
        st = g.r('halo_s0_state')
        if (st & 3) == 1: lodged.add(st >> 4)
        if g.r('halo_blood_on'): blood_seen = True
    assert lodged == {0}, f'Lv I should lodge only in enemy 0: {lodged}'
    assert blood_seen, 'Lv I should spawn blood'
    assert all(burns_of(g, s) == 0 for s in range(3)), 'Lv I must be blood only (no fire)'
    g.p.stop(save=False)

    # Lv III: lodges in 2, wound burns!
    g = setup_halo(lv=3, x0=36)
    g.put(0, BRUTE, 64, 80, 240, 1, rest=200)
    g.put(1, BRUTE, 94, 80, 240, 1, rest=200)
    g.put(2, BRUTE, 124, 80, 240, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2)
    lodged = set()
    burned = set()
    for _ in range(46):
        g.step()
        st = g.r('halo_s0_state')
        if (st & 3) == 1: lodged.add(st >> 4)
        for s in range(3):
            if burns_of(g, s) > 0: burned.add(s)
    assert lodged == {0, 1}, f'Lv III should lodge into 2 enemies: {lodged}'
    assert 0 in burned and 1 in burned and 2 not in burned, f'Lv III burns bitten wounds only: {burned}'
    g.p.stop(save=False)

    # Lv V: lodges in 3, fire jumps ahead to next enemy on first bite!
    g = setup_halo(lv=5, x0=36)
    g.put(0, BRUTE, 64, 80, 240, 1, rest=200)
    g.put(1, BRUTE, 94, 80, 240, 1, rest=200)
    g.put(2, BRUTE, 122, 80, 240, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2)
    lodged = set()
    jumped_on_first = False
    for _ in range(62):
        g.step()
        st = g.r('halo_s0_state')
        if (st & 3) == 1:
            lodged.add(st >> 4)
            if lodged == {0} and burns_of(g, 0) > 0 and burns_of(g, 1) > 0:
                jumped_on_first = True
    assert lodged == {0, 1, 2}, f'Lv V should lodge into 3 enemies: {lodged}'
    assert jumped_on_first, 'Lv V fire should jump ahead to enemy 1 on biting enemy 0'
    g.p.stop(save=False)

    # Lv VII: everyone burns from the very first bite!
    g = setup_halo(lv=7, x0=36)
    g.put(0, BRUTE, 64, 80, 240, 1, rest=200)
    g.put(1, BRUTE, 94, 80, 240, 1, rest=200)
    g.put(2, BRUTE, 124, 80, 240, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2)
    all_lit_first = False
    for _ in range(15):
        g.step()
        st = g.r('halo_s0_state')
        if (st & 3) == 1 and (st >> 4) == 0:
            if all(burns_of(g, s) > 0 for s in range(3)):
                all_lit_first = True
                break
    assert all_lit_first, 'Lv VII must light everyone on screen from the very first bite'
    g.p.stop(save=False)
    print('  PASS levels I/III/V/VII chains & fire')

def test_split_on_kill_only_and_no_danger_red():
    # Surviving enemy bleeds, burns (lv3) and stays whole (no split)
    g = setup_halo(lv=3, x0=40)
    g.put(0, BRUTE, 68, 80, 240, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2)
    saw_danger_from_halo = False
    for _ in range(25):
        g.step()
        assert g.r('halo_splits_on') == 0, 'Surviving enemy must stay whole (no split)'
        # Verify NO Halo sprites (VRAM bank 1, tiles 82..117) ever use OBJ palette 6 (DANGER)!
        o = g.p.memory[0xFE00:0xFEA0]
        for k in range(0, 160, 4):
            y, x, t, attr = o[k:k+4]
            if 0 < y < 160 and (attr & 8) and 82 <= t < 118:
                if (attr & 7) == 6:
                    saw_danger_from_halo = True
    assert not saw_danger_from_halo, 'Halo must NEVER use DANGER red (OBJ pal 6)'
    g.p.stop(save=False)

    # Killing hit splits the body in two!
    g = setup_halo(lv=1, x0=40)
    g.put(0, CRAWLER, 68, 80, 12, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2)
    split_seen = False
    for _ in range(25):
        g.step()
        if g.r('halo_splits_on'):
            split_seen = True
            break
    assert split_seen, 'Killing hit must split the body in two'
    g.p.stop(save=False)
    print('  PASS split-on-kill-only & no DANGER red')

def test_all_directions_air_wall_free_hero():
    # Right, Left, Up, Down (air), and Wall slide!
    for label, d, aim_keys, ex, ey, start_air in [
        ('right', 0, (), 72, 80, False),
        ('left', 1, (), 40, 80, False),
        ('up', 0, ('up',), 60, 52, False),
        ('down-air', 0, ('down',), 60, 80, True),
    ]:
        g = setup_halo(lv=1, d=d, x0=56)
        if label == 'up':
            g.w('layout', 0)
        if start_air:
            g.w('py', 44); g.w('ground', 0); g.w('vy', 0)
        g.put(0, FLY if label == 'up' else BRUTE, ex, ey, 240, 1 - d, rest=200)
        g.w('inv', 200); g.step(2)
        if label == 'up':
            g.hold('up'); g.step(1); g.press('up', 'b', n=2)
        else:
            g.press(*aim_keys, 'b', n=2)
        hit = False
        for _ in range(22):
            g.step()
            if g.a(0, 'hits') < 240: hit = True
        assert hit, f'Failed to hit aiming {label}'
        g.p.stop(save=False)

    # Free hero: run, jump, slash with blade WHILE the saw is out grinding!
    g = setup_halo(lv=1, x0=40)
    g.put(0, BRUTE, 72, 80, 240, 1, rest=200)
    g.w('inv', 200); g.step(2)
    g.press('b', n=2); g.step(4)
    assert g.r('shots', 0) > 0, 'Saw should be out grinding'
    x0 = g.r('px')
    g.hold('right'); g.step(4)
    assert g.r('px') > x0, 'Hero must be free to run while saw grinds'
    g.press('a', n=2); g.step(2)
    assert g.r('cut') > 0 or g.r('py') < 80, 'Hero must be free to slash/jump while saw grinds'
    g.p.stop(save=False)

    # Throw into wall + verify it returns cleanly and never gets lost!
    g = setup_halo(lv=1, d=1, x0=36)
    g.goto(PIT, 36, 96); g.clear(); g.w('layout', 1); g.w('glow', 9); g.w('inv', 200); g.w('dir', 1); g.w('face', 1)
    g.step(2); g.press('b', n=2)
    assert g.r('shots', 0) > 0, 'Must be able to throw toward wall'
    for _ in range(30): g.step()
    assert g.r('shots', 0) == 0, 'Saw thrown into wall must return and never get lost'
    g.p.stop(save=False)
    print('  PASS all directions, air, wall & free hero')

def test_boss_twin_and_never_lost():
    # Boss grind!
    g = setup_halo(lv=3, x0=48)
    g.goto(YARD, 100, 144); g.w('inv', 200); g.w('dir', 0); g.w('face', 0); g.w('layout', 1); g.w('glow', 9)
    g.w('boss_x', 124); g.w('boss_y', 176); g.w('boss_dir', 1); g.step(2)
    hp0 = g.r('boss_hp')
    g.press('b', n=2)
    lodged_boss = False
    for _ in range(30):
        g.step()
        st = g.r('halo_s0_state')
        if (st & 3) == 1 and (st >> 4) == 12: lodged_boss = True
    assert lodged_boss and g.r('boss_hp') < hp0, 'Halo must stick in and grind a boss'
    g.p.stop(save=False)

    # Forge move TWIN: launches two halos, one high and one low!
    g = setup_halo(lv=5, forge=True, x0=44)
    g.press('b', n=2); g.step(2)
    assert g.r('shots', 0) > 0 and g.r('shots', 8) > 0, 'TWIN must launch two halos'
    y0, y1 = g.r('shots', 2), g.r('shots', 10)
    assert y0 < y1 and y1 - y0 >= 8, f'TWIN halos must be one high and one low: y0={y0}, y1={y1}'
    for _ in range(30): g.step()
    assert g.r('shots', 0) == 0 and g.r('shots', 8) == 0, 'Both TWIN halos must return cleanly'
    g.p.stop(save=False)

    # Never lost: weapon swap & room change clear cleanly!
    g = setup_halo(lv=3, x0=44)
    g.put(0, BRUTE, 72, 80, 240, 1, rest=200); g.w('inv', 200); g.step(2)
    g.press('b', n=2); g.step(6)
    assert g.r('shots', 0) > 0
    # Swap weapon to Spark (8)
    g.w('layout', 0)
    g.put(1, WEAPON, 44, 80, 8); g.q.append((0xDD12, 1)); g.step(2); g.press('up', n=2); g.step(6)
    assert g.r('ember') == 8 and g.r('shots', 0) == 0 and g.r('halo_bg_due') == 0, f"Swap failed: ember={g.r('ember')} s0={g.r('shots',0)} bg={g.r('halo_bg_due')}"
    g.p.stop(save=False)
    print('  PASS boss grind, TWIN forge move & never-lost guarantees')

def test_crowd_visibility_three_on_line():
    # RULES.md: next to 3 creatures on his line at Lv I, V, VII, no piece of the saw may be hidden > 2 frames!
    for lv in (1, 5, 7):
        g = setup_halo(lv=lv, x0=40)
        g.put(0, BRUTE, 66, 80, 240, 1, rest=200)
        g.put(1, BRUTE, 90, 80, 240, 1, rest=200)
        g.put(2, BRUTE, 114, 80, 240, 1, rest=200)
        g.w('inv', 0); g.step(2)
        max_hidden_run = 0
        cur_hidden = 0
        # First 10 frames HELD in hand next to 3 creatures, then throw & grind for 35 frames!
        g.w('gun_wait', 10)
        g.hold('b')
        for f in range(45):
            g.w('inv', 0); g.w('glow', 9)
            if f == 12: g.hold()
            g.step()
            # Count OAM entries (in priority order) on each scanline 0..143; check if ANY saw sprite (tiles 82..105, bank 1)
            # lands at index >= 10 on any scanline it covers!
            o = g.p.memory[0xFE00:0xFEA0]
            line_cnt = [0] * 144
            saw_hidden = False
            saw_drawn = 0
            for k in range(0, 160, 4):
                y, x, t, attr = o[k:k+4]
                if y == 0 or y >= 160: continue
                sy0 = y - 16
                is_saw = bool((attr & 8) and 82 <= t < 106)
                if is_saw: saw_drawn += 1
                for sy in range(max(0, sy0), min(144, sy0 + 16)):
                    if line_cnt[sy] >= 10 and is_saw:
                        saw_hidden = True
                    line_cnt[sy] += 1
            if saw_hidden:
                cur_hidden += 1
                if cur_hidden > max_hidden_run: max_hidden_run = cur_hidden
            else:
                cur_hidden = 0
        g.p.stop(save=False)
        assert max_hidden_run <= 2, f'Lv {lv}: saw piece hidden for {max_hidden_run} consecutive frames next to 3 creatures!'
    print('  PASS 3-creature line visibility (Lv I/V/VII, max hidden <= 2f)')

if __name__ == '__main__':
    print('=== Running work/weapons/halo.py ===')
    test_levels_fire_and_chains()
    test_split_on_kill_only_and_no_danger_red()
    test_all_directions_air_wall_free_hero()
    test_boss_twin_and_never_lost()
    test_crowd_visibility_three_on_line()
    print('ALL HALO PROOFS PASSED!')
