"""Can he get to a reward that stands in a room with no stand of its own, and away again? Takes some minutes. Both ways round, whatever is broken
or burnt. Reads the two spots the ROM really uses and gives them to tools/solve_rooms.py as pick-ups: ./py spots.py"""
from klib import *
from multiprocessing import Pool
sys.path.insert(0,os.environ['WORK']+'/tools')
import solve_rooms as S
def work(r): return r.name,r.flipped,S.prove(r)[0]
if __name__=='__main__':
    rom=open(ROOT+'.gbc','rb').read(); table=BANK['room_table']*0x4000+SYM['room_table']%0x4000; jobs=[]
    for i,r in enumerate(S.load()):
        # Only fights and ambushes pay without a stand
        if S.KINDS[r.kind] not in ('FIGHT','AMBUSH') or any('*' in q for q in r.g): continue
        for at in rom[table+i*16+9:table+i*16+11]:
            x,y=at%16,at//16; assert r.g[y][x]=='.' and r.g[y-1][x]=='.' and r.g[y+1][x] in '#~-',(r.name,x,y); r.g[y]=r.g[y][:x]+'*'+r.g[y][x+1:]
        f=r.flip(); f.fourth=None; jobs+=[r]+([f] if r.mirror else [])
    S.lib()
    done=failed=0
    with Pool(4) as p:
        for n,f,bad in p.imap_unordered(work,jobs):
            done+=1; failed+=bool(bad); print(f'  {done} of {len(jobs)}: {n}{" (mirrored)" if f else ""}',*(bad[:3] or ['proven']),flush=True)
    print(f'{len(jobs)} rooms with their mirrors, {failed} FAILED'); sys.exit(failed>0)
