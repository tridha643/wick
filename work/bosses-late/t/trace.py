from late import *
boss=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); step=int(sys.argv[4]); names=sys.argv[5].split(',')
g=B(boss,god=True); g.tick(a)
for i in range(a,b):
    if i%step==0: print(i,*['%s=%s'%(n,g.c(n)) for n in names])
    g.tick(1)
