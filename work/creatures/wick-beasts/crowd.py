"""Measure all 38 fight rooms. Use the real entry and walk through each crowd swinging."""
import os
os.environ["WICK_AUDIO"]="1"
from lab import *
import json
from collections import Counter

def rooms():
    folder = S+'/wick-run/rom/build/'
    with open(folder+'grids.txt') as grids, open(folder+'pool.rooms') as meta:
        for number,(row,params) in enumerate(zip(grids,meta,strict=True),12):
            area,kind,name,grid,*_ = row.split('\t')
            if kind=='0':
                yield number,int(area),name,int(params.split()[2]),grid.split()

def enter(room):
    number,area,name,side,_ = room
    if "g" not in CACHE: lab()  # Always take the same saved-state path, even for the first fight.
    g = lab()
    # The slice stub shuts every pool door. Open the declared entrance before
    # the engine finds the floor, or it puts the hero inside the left wall.
    def arrival(_):
        g.p.memory[SYM['run_exits']+side]=1
        g.p.memory[SYM['run_locks']+side]=0
    g.p.hook_register(BANK['set_doors'],SYM['set_doors'],arrival,None)
    g.w('masks_max',5)
    g.w('masks',5)
    g.w('run_exits',number,side^1)
    g.w('leave',(side^1)+1)
    g.step(28)
    g.p.hook_deregister(BANK['set_doors'],SYM['set_doors'])
    # No run graph in this build. Disable return travel after the entry.
    g.w('run_exits',255,side)
    g.step()
    assert (g.r('room'),g.r('area'),g.r('run_arrive'))==(number,area,side), (name,g.info())
    return g

def scan(g):
    # All Y matches count toward the limit, even an X-clipped sprite.
    oam = g.p.memory[0xFE00:0xFEA0]
    lines = [0]*144
    requested,seen = set(),set()
    for y,x,tile in zip(oam[::4],oam[1::4],oam[2::4]):
        if not 0<y<160: continue
        indices = range(max(0,y-16),min(144,y))
        if 0<x<168 and tile<56:
            requested.add(tile//8)
            if any(lines[j]<10 for j in indices): seen.add(tile//8)
        for j in indices: lines[j]+=1
    return max(lines),requested-seen

class Measure:
    def __init__(self,g):
        self.drops=self.hidden=self.peak=self.over=self.ly=self.audio=0
        self.missing=Counter()
        self.logic=g.logic
        def end(_):
            self.ly=max(self.ly,(g.p.memory[0xFF44]-144)%154)
        def tick(_): self.audio+=1
        for label,fn in (('wait_frame',end),('music_tick',tick),('say_tick',tick)):
            g.p.hook_register(BANK[label],SYM[label],fn,None)
    def frame(self,g):
        self.drops+=int(self.logic==g.logic)
        self.logic=g.logic
        count,missing=scan(g)
        self.peak=max(self.peak,count)
        self.over+=int(count>10)
        self.missing=Counter({i:self.missing[i]+1 for i in missing})
        self.hidden=max([self.hidden,*self.missing.values()])
    def result(self,g):
        for n in ('wait_frame','music_tick','say_tick'):
            g.p.hook_deregister(BANK[n],SYM[n])
        return dict(drops=self.drops,lines=self.ly,peak=self.peak,over=self.over,hidden=self.hidden,audio=self.audio)

def stress(room):
    g=enter(room)
    count=sum(0<g.a(i,'kind')<K['smoke'] for i in range(12))
    assert count
    meter=Measure(g)
    for f in range(600):
        g.w('inv',9)
        g.w('glow',9)
        keys=['right' if (f//150)%2==0 else 'left']
        if f%72<18: keys.append('a')
        if f%16<4 or f%120>=66: keys.append('b')
        g.hold(*keys)
        g.step()
        meter.frame(g)
        assert g.r('room')==room[0], room[2]
    info=meter.result(g)
    print(json.dumps(dict(area=room[1],room=room[2],count=count,**info)),flush=True)

if __name__=='__main__':
    for room in list(rooms())[int(sys.argv[1])::int(sys.argv[2])]: stress(room)
