"""Both guns that formerly shared the wax sheet under pressure."""
from arms import *
from chain import crowded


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
    crowded()
    swarm()
