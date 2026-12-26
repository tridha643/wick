from tempfile import gettempdir
from bl import *
g=B(sys.argv[1],flip=int(sys.argv[3]) if len(sys.argv)>3 else 0,god=True); n=int(sys.argv[2])
end=[]; g.p.hook_register(0,SYM['wait_frame'],lambda _: end.append((g.p.memory[0xFF44]-144)%154),None)
g.tick(n,shot=12); print(g.hp(),g.st(),'busiest',max(end[60:]),'phase',g.r('boss_phase'),g.r('px'),g.r('py'))
g.shots=g.shots[:64]; g.sheet(f'{gettempdir()}/t1.png',8,1)
