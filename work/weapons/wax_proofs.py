"""Exercise chains and the busiest frames on the joined ROM. Same setup as wax_dps.py."""
from arms import *


def clock(g, frames):
    end = []
    def wait(_):
        end.append((g.p.memory[0xff44]-144)%154)
    g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],wait,None)
    start = g.logic
    stops, shakes, blasts = [], [], []
    for t in range(frames):
        g.step()
        stops.append(g.r('stop'))
        shakes.append(g.r('shake'))
        for j in range(0,48,8):
            if g.r('shots',j)==16 and g.r('shots',j+7)&128 and j not in [a for a,_ in blasts]:
                blasts.append((j,t))
    print('peak',max(end),'lines, dropped',frames-(g.logic-start),'blasts',blasts)
    assert max(end)<149 and g.logic-start==frames
    assert max(stops)<=3 and max(shakes)<=4
    assert sum(b>a for a,b in zip([0]+shakes,shakes))<=1
    return blasts


def mines():
    g = equip(12)
    # The fourth throw lights the shortest fuse, even if its slot isn't first.
    for j,(x,life) in enumerate([(86,63),(66,26),(48,49)]):
        for k,v in enumerate([life,x,80,0,0,0,0,0]):
            g.w('shots',v,8*j+k)
    g.hold('b')
    g.step(2)
    g.hold()
    assert g.r('shots',8)==16 and g.r('shots',24)>16
    blasts = clock(g,25)
    assert len(blasts)>=3 and blasts[0][0]==8 and len(set(t for j,t in blasts))>=3
    g.p.stop(save=False)

    g = equip(12)
    g.goto(GREAT_HALL,100,176)
    g.clear()
    g.w('waves',0)
    g.w('inv',129)
    for i,x in enumerate([66,80,94,110,124,138]):
        g.put(i,CRAWLER,x,176,240,1,rest=220)
        g.a(i,'open',200)
    for i in range(8):
        for j,v in enumerate((1,100+i*3,150,1,1)):
            g.w('beads',v,i*8+j)
    for i,x in enumerate([100,73,127]):
        for j,v in enumerate([17 if not i else 50,x,176,0,0,0,0,0]):
            g.w('shots',v,i*8+j)
    assert len(clock(g,36))==3
    assert all(g.a(i,'hits')<240 for i in range(6))
    g.p.stop(save=False)


def swarm():
    g = equip(15)
    g.step(150)
    g.press('b', n=3)
    g.step(15)
    # All three moths get their own third of the ring before a target arrives.
    for _ in range(6):
        g.step()
        points = [(g.r('shots',8*j+1),g.r('shots',8*j+2)) for j in range(3)]
        for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
            assert 28**2 <= (x-u)**2+(y-v)**2 <= 34**2, points
    g.put(0,FLY,26,46,240,0,rest=180)
    g.a(0,'open',180)
    for _ in range(26):
        g.step()
        assert not g.r('stop') and not g.r('shake')
    assert 240-g.a(0,'hits')==3*Q, 'each defending moth bites once'
    g.p.stop(save=False)

    g = equip(15)
    for i,x in enumerate((48,96)):
        g.put(i,BRUTE,x,80,240,i,rest=180)
        g.a(i,'open',180)
    g.w('inv',129)
    g.step(2)
    g.press('b',n=3)
    for _ in range(46):
        g.step()
        assert not g.r('stop') and not g.r('shake')
    damage = [240-g.a(i,'hits') for i in range(2)]
    assert damage==[3*Q,3*Q], damage
    print('Orbit, dive and second bite passed')
    g.p.stop(save=False)


if __name__ == '__main__':
    mines()
    swarm()
