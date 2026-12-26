from tempfile import gettempdir
from bl import *
# crop.py boss start count step cols [flip]
a=sys.argv; g=B(a[1],flip=int(a[6]) if len(a)>6 else 0,god=True); g.tick(int(a[2])); 
for i in range(int(a[3])): g.tick(int(a[4])); g.shot()
g.sheet(f'{gettempdir()}/crop.png',int(a[5]),2)
