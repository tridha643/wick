"""Reach the boss node picked by this run. Only force the mirror for the other orientation."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../engine/tools'))
from klib import *
from proofs import colours_worn, node_of, ram, Q
import poolview

ROOM = dict(worm='thorn bed', bell='the bell chamber', drain='the last drain',
            moth="the moth's bed", snuffer='his room')

def enter(g, boss, flip):
    area = list(ROOM).index(boss) + 1
    g.crossing(area)
    node = node_of(g, BOSS)
    g.walk(node)
    room = poolview.number(ROOM[boss])
    assert g.r('room') == room and g.r('run_area') == area and g.r('run_node') == node
    if g.r('room_flip') != flip:
        g.goto(room, flip=flip, side=flip, kind=BOSS, reward=g.r('run_reward'),
               exits=[g.r('run_exits', i) for i in range(4)])
        g.w('dir', flip)  # facing into the room, as when he walks in
        g.w('face', flip)
    assert g.r('boss_phase') == 1 and g.r('room_flip') == flip
    assert g.r('masks') == g.r('masks_max')
    return room

def hp_is(g, n):
    g.w('boss_hp', n)
    g.w('boss_hp', n >> 8, 1)

def scaled_hp(g):
    return (g.c('bk_hits') | g.c('bk_hits_2') << 8) * g.c('run_hits')

def check_bar_colours(g, hero):
    m = g.p.memory
    # Full brightness, slot 7. Read the hardware each frame, including palette uploads.
    base = SYM['area_palettes'] + 3*64 + 7*8
    expected = m[BANK['area_palettes'], base:base+8]
    heights, lamps = set(), set()
    changes = {80: 1, 160: 0, 240: 3} if g.boss == 'snuffer' else {}
    for frame in range(11000):
        actual = colours_worn(g, 0xFF68, 7)
        assert actual == expected, (frame, actual, expected)
        assert m[1, 0x9C00:0x9C14] == [0x87]*20, frame
        if g.c('split'):
            heights.add(m[0xFF45])
        if g.c('boss_phase') != 2:
            break
        # Force the lamp changes, count only completed redraws with the bar visible.
        if frame in changes:
            g.w('snuf_lamps', changes[frame])
        if changes and m[0xFF45] == 2 and g.c('snuf_ready') and g.c('snuf_row') == 255:
            lamps.add(g.c('snuf_shown'))
        hero.frame()
        g.step()
    assert g.c('boss_phase') == 3 and g.hp() == 0
    assert {7, 2} <= heights, heights  # name, then health
    if g.boss == 'snuffer':
        assert {3, 1, 0} <= lamps, lamps

def say_triple(g):
    """Show the first combo's name the way pw_word does, for a boss who rarely stands still for three hits."""
    m = g.p.memory
    wide, low, high, split = m[BANK['pw_words'], SYM['pw_words']:SYM['pw_words']+4]
    for name, value in dict(pw_badge=0, pw_wide=wide, pw_src=low, pw_src_hi=high, pw_split=split, pw_follow=1,
                            pw_draw_at=g.c('frame'), pw_life=60, power_pop=3, pw_ink=15, pw_dirty=BANK['pw_text0']).items():
        g.w(name, value)

def combo_sprites(g, hero, part_of, say_at=None):
    """Count what each part asked for, including sprites dropped from a full OAM and frames of hit stop."""
    from collections import Counter
    m = g.p.memory
    gone = Counter()
    first = None
    longest = shown = 0
    for frame in range(3000):
        hero.frame()
        if frame == say_at:
            say_triple(g)
        g.step()
        if first is not None and frame-first > 60:
            break
        if g.c('power_pop') != 3 or g.c('pw_badge') >= 30:
            gone.clear()
            continue
        if first is None:
            first = frame
        wanted, seen = Counter(), Counter()
        for name in ('front', 'back'):
            for i in range(0, g.c(name+'_n'), 4):
                off = SYM[name]+i
                x, y, tile, attr = m[off:off+4]
                part = part_of((y,x,tile,attr))
                if part is not None and -8 < x-g.r('cam_x') < 160 and -16 < y-g.r('cam_y') < 144:
                    top = y-g.r('cam_y')
                    wanted[part] += min(144,top+16)-max(0,top)
        lines = [0]*144
        letters = cap = 0
        for i in range(0xFE00, 0xFEA0, 4):
            o = m[i:i+4]
            y, x, tile, attr = o
            rows = range(max(0,y-16),min(144,y))
            for j in rows:
                lines[j] += 1
            if not rows or not 0 < x < 168:
                continue
            if attr & 8 and tile < 18:
                letters += 1
            part = part_of(o)
            visible = sum(lines[j]<=10 for j in rows)
            seen[part] += visible
            if part == 1 and visible:
                cap += 1
        # Check all six pieces of the cap even while the name waits for slots.
        if g.boss == 'snuffer' and wanted[1]:
            assert cap == 6 and seen[1]*2 > wanted[1], (frame,cap,seen[1],wanted[1])
        if not letters:
            gone.clear()
            continue
        shown += letters == g.c('pw_wide')
        gone = Counter({k:gone[k]+1 for k,n in wanted.items() if seen[k]*2 <= n})
        longest = max([longest, *gone.values()])
    print('   first discovery',first,'frames shown',shown,'longest part missing',longest)
    assert shown and longest <= 2
