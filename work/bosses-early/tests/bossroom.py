"""Reach the boss node picked by this run. Only force the mirror for the other orientation."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../engine/tools'))
from klib import *
from proofs import node_of, ram, Q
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
