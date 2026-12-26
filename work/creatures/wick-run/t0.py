from rig import *
g=Rig()
def t():
    r=yield call('run_new_game',d=1,e=2)
    print('new',r.carry,r.cycles,'area',g.r('run_area'),'room',g.r('run_room'),'seed',hex(g.r16('run_seed')))
    r=yield call('run_tick'); print('tick',r.cycles)
    for i in range(6):
        print(g.r('run_node'),g.r('run_room'),g.rs('run_exits',4),g.rs('run_locks',4),g.r('run_arrive'))
        r=yield call('run_go',a=1); print('  go',r.carry,r.a,r.cycles)
    print('area',g.r('run_area'),'gates',g.r('run_gates'))
    r=yield call('run_depart',a=1); print('dep',r.carry,r.a,r.cycles,'canned',g.r('run_canned'))
    for n in g.nodes(): print(list(n))
    print(g.rs('run_exits',4),g.rs('run_list',16),g.r('run_list_fresh'),g.r('run_list_all'))
g.run(t())
