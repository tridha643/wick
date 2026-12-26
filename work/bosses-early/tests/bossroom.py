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
