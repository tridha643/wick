from arms_proofs import *
import inspect
def measure(i):
 s=inspect.getsource(speed).replace('@proof','').replace('def speed():','def simulate(weapon):').replace("g=arena(room=4,x=100,y=176);","g=equip(weapon);g.goto(4,100,176);g.clear();g.w('layout',0);g.step(2);").replace("print('   worst logic","print(weapon,'   worst logic")
 ns=globals().copy();exec(s,ns);ns['simulate'](i)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as p:p.map(measure,list(range(16)))
