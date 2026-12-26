"""PyBoy proofs for the B3 ROM. Run using ./py /tmp/wick-b3/proof_power.py."""
from proofs import *
class Cart:
    def __init__(s):
        s.g=arena()
        s.p=s.g.p
        s.m=s.p.memory
        s.f=s.p.register_file
        s.m[0xdf00]=1
        s.call("reset",1)
    def r(s,n,o=0):return s.m[SYM[n]+o]
    def w(s,n,v,o=0):s.m[SYM[n]+o]=v&255
    def call(s,n,c=0,b=0,e=0,d=196):
        a=SYM[n if n.startswith("run_") else 'power_'+n]
        s.m[0xdf00:0xdf0d]=[1,c,b,e,d,a&255,a>>8,0,0,0,0,0,0]
        s.p.tick(1,False)
        for _ in range(3):
            if s.m[0xdf0c]:break
            s.p.tick(1,False)
        assert s.m[0xdf0c],(n,s.f.PC,s.f.SP)
        return tuple(s.m[0xdf08:0xdf0c])
    def reset(s,blade=0,temper=0,gun=0,oils=0,flare=255):
        for n in ['power_book','run_points','run_area_points','wax','run_fifth','run_spent','run_warded','run_flare_hits','run_hurt_here','run_blade_kills','run_ember_kills','run_met','run_streak','run_flare_kills','run_kind','waves','m_vy','m_state','m_i','face','gun_aim','speed','glow','m_dir','pw_pending','run_flare_time','frame','cut_id']:
            for i in range(4 if n=='wax' else 3 if n in ('power_book','run_points','run_area_points') else 1):s.w(n,0,i)
        s.m[0xc400:0xc4c0]=[0]*192
        s.m[0xc640:0xc680]=[0]*64
        for n,v in dict(blade=blade,run_blade_temper=temper,run_ember_temper=gun,run_oil_mask=oils,run_flare=flare,ground=1,m_hits=90,k_traits=75,masks=5,masks_max=6,glow_most=9,m_x=96,m_y=80,fx_x=96,fx_y=80,px=60,py=80).items():s.w(n,v)
        s.w('run_oil_mask',oils>>8,1)
        s.call('reset',1)
    def wax(s):return int(''.join(map(str,[s.r('wax',i) for i in range(4)])))
    def points(s,n="run_points"):return int(''.join('%02x'%s.r(n,i) for i in range(3)))
    def book(s):return sum(s.r('power_book',i)<<(8*i) for i in range(3))
    def tick(s,n=1):
        for _ in range(n):s.call('tick')
    def hit(s,k=0,c=4,id=0):
        s.w('cut_id',s.r('cut_id')+1)
        s.w('m_i',id)
        return s.call('hit',c,k,id)
    def seq(s,seq):
        for k in seq:
            if k=='!':s.call('hurt',1);continue
            s.w('frame',s.r('frame')+1)
            if k in 'RBHTJ':res=s.call('move','RBHTJ'.index(k))
            elif k=='L':res=s.call('move',7)
            else:res=s.hit('SUDGIBWF'.index(k),4,16 if k=='G' and seq.endswith('TG') or k=='I' and s.r('pw_bowl') else 0)
        return res

combos=['SSS','RS','SSU','UD','SSS','BBB','GGG','UG','STG','GGG','SSG','GGS','RSGR','HII','SGRUF','RSSS','SSSSSU','SSRS','RSS','SUG','SUD','LS','SSD']
def setup(s,i):
    s.reset(max(i-15,0))
    if i==3:s.w('m_vy',1)
    if i in (4,5,9):s.w('ground',0)
    if i==6:s.w('speed',21)
    if i==9:s.w('gun_aim',2)
def combos_test(s):
    for i,seq in enumerate(combos):
        setup(s,i)
        out=s.seq(seq)
        print(i,seq,s.r("pw_match"),s.r("pw_bonus"),s.points(),s.wax(),hex(s.book()),out,flush=True)
        eq(s.r("pw_match"),i)
        assert s.book()&(1<<i)
        if i>=15:assert out[1]
if __name__=='__main__':
    s=Cart()
    combos_test(s)

def near(s):
    for i,seq in enumerate(combos):
        setup(s,i)
        if i>=15:s.w('blade',(i-14)%8)
        if i==1:s.w("m_dir",1)
        if i==3:s.w('m_vy',0);seq='DD'
        if i==4:s.w("ground",1)
        if i==6:s.w("speed",20)
        if i==9:s.w("gun_aim",1)
        if i==14:seq='SGGSF'
        if i==7:
            s.hit(1);s.hit(3,id=16)
        elif i==8:
            s.seq('ST');s.tick(21);s.hit(3,id=16)
        elif i==13:
            s.seq('HI');s.hit(4,id=0)
        elif i in (0,2,5,10,11,12):
            s.seq(seq[:-1]);s.tick(46);s.seq(seq[-1])
        else:s.seq(seq)
        assert not s.book()&(1<<i),(i,s.book())
    for dt in (45,46):
        s.reset();s.seq('SS');s.tick(dt);s.seq('S');eq(s.book(),int(dt==45))
    for dt in (20,21):
        s.reset();s.seq('ST');s.tick(dt);s.hit(3,id=16);eq(s.book(),256*int(dt==20))
    s.reset();s.seq('SS!S');eq(s.book(),0)
    s.reset();s.seq('SSS');eq(s.points(),20);s.seq('S');eq(s.points(),35);s.seq('S');eq(s.points(),35)
    s.seq("U");eq(s.r("pw_bonus"),20);s.seq("SSS");eq(s.r("pw_bonus"),10)
    s.reset();s.seq("SSS");eq(s.wax(),10);s.call('reset');s.seq("SSS");eq(s.wax(),10);eq(s.r("pw_new"),0)
    s.reset();s.seq("SSG");eq(s.wax(),11);s.call('reset');s.seq("SSG");eq(s.wax(),12)
    s.reset();s.w('run_met',255);s.seq('SGRUF');eq(s.r('pw_drop_left'),120)
    s.reset();s.hit(1);eq(s.r('pw_lift'),28)
    for i in range(28):eq(s.call("actor")[1],1)
    eq(s.call("actor")[1],0);eq(s.r('m_y'),64)
    s.reset();s.w('k_traits',79);s.hit(1);eq(s.r('pw_lift'),3)
    s.reset();s.hit(1,id=192);eq(sum(s.m[0xcad0:0xcae0]),0)
    print('PASS near misses 23, boundaries, repeats, book, launch')

def effects(s):
    s.reset(flare=0);eq(s.call('shot',9)[::2],(5,0));eq(s.call('shot',8)[::2],(4,0))
    s.reset(flare=1);eq(s.hit()[0],8);eq(s.hit(3)[0],4)
    s.reset(flare=2)
    for i in range(3):s.call('hurt',1);eq(s.r('masks'),5)
    eq(s.r('run_flare'),255);s.call('hurt',1);eq(s.r('masks'),4)
    s.reset(flare=3);s.w('roll_wait',22);s.tick();eq(s.r('roll_wait'),0);eq(s.r('power_rest'),0);assert s.r('haste')
    s.reset(flare=4);s.call("kill");eq(s.r("glow"),1);eq(s.r("beads"),15);s.call("flush");eq(s.wax(),2)
    s.reset(temper=1);s.m[0xdc0e]=0;s.hit();eq(s.m[0xdc0e],0);s.hit(128);eq(s.m[0xdc0e],3)
    s.reset(temper=2);s.call("kill");s.call("flush");eq(s.wax(),2)
    s.reset(temper=4)
    for i in range(10):s.call("kill");eq(s.r("masks"),5+(i==9))
    s.reset(temper=8);s.w('m_knock',10);s.hit();eq(s.r('m_knock'),20)
    s.reset(temper=16,gun=16)
    for i in range(6):
        s.hit();eq(s.r('glow'),(i+1)//2);eq(s.call('shot',12)[2],int(i%3!=2))
    s.reset(temper=64);s.hit(128,7)
    for i in range(12):s.call("actor");eq(s.r('m_hits'),90-7*(i==11))
    s.reset(temper=128);eq(s.hit(0,10)[0],20);s.call('hurt',1);eq(s.r('smoulder'),0)
    s.reset(oils=1);s.call("kill");eq(s.r('haste'),90)
    s.reset(oils=2)
    for i in range(5):s.call("kill");eq(s.r('glow'),9*(i==4))
    s.reset(oils=4);s.call("hurt",1);eq(s.r("masks"),5);s.call("hurt",1);eq(s.r("masks"),4)
    s.reset(oils=8);s.hit(7);eq(s.r('masks'),6)
    s.reset(oils=16);eq(s.call("shot",8)[3],1)
    s.reset(oils=32);s.call("move",0);eq(s.r('m_hits'),86)
    s.reset(oils=64);s.call('hurt',1);eq(s.r('smoulder'),240)
    s.reset(oils=128);s.call('hurt',1);eq(s.r('masks'),3);s.call('wax',4);eq(s.wax(),8)
    s.reset(oils=256);s.call('hurt',5);eq(s.r('masks'),1);s.call('hurt',1);eq(s.r('masks'),0)
    print("PASS 5 flares, 7 tempers, 9 oils")

def sums(s):
    for mult in range(1,10):
        for flag,pay in [(0,10),(1,50),(8,1000),(16,100)]:
            for kind in range(10):
                s.reset();s.w('power_chain',mult);s.call('kill',flag,kind)
                eq(s.points(),mult*pay*(1+(kind in [4,5,6,7,9])),f'{mult} {flag} {kind}')
                eq(s.points(),s.points("run_area_points"))
    s.reset(temper=128,flare=1)
    for amount in range(256):eq(s.hit(128,amount)[:2],(min(255,amount*4),1))
    s.reset(oils=128,flare=4)
    for i in range(12):s.call('wax',255)
    eq(s.wax(),9999)
    s.w("power_chain",9)
    for _ in range(60):s.call("kill",8,7)
    eq(s.points(),999999);eq(s.points("run_area_points"),999999);eq(s.points('pw_sum'),999999)
    for n in range(1,256):
        s.w("masks",6);s.call("hurt",n);eq(s.r('masks'),max(0,6-2*n))
    print("PASS all 360 score cases, 256 damage doses, 255 Greed doses, limits")
def chain(s):
    s.reset()
    for i in range(18):s.call("kill");eq(s.r("power_chain"),min(9,1+(i+1)//2))
    s.tick(119);eq(s.r("pw_hold"),1);s.hit();eq(s.r("pw_hold"),30);s.tick(30)
    eq(s.r("power_chain"),1);eq(s.r("pw_crack"),9);eq(s.r("power_best"),9)
    for x,bonus in [(2,0),(3,0),(4,3),(5,3),(6,6),(7,6),(8,10),(9,15)]:
        for hurt in (False,True):
            s.reset();s.w('pw_peak',x)
            if hurt:s.call('hurt',1)
            s.call('grade');s.call('grade');s.call("flush")
            eq(s.wax(),bonus if hurt else bonus*2)
    s.reset();s.w('px',0);s.w('py',0);s.w('m_x',235);s.w('m_y',230);s.call('drop',30)
    for i in range(50):
        s.tick()
        if s.wax()==30:break
    eq(s.wax(),30)
    print("PASS chain, extension, timeout, grade payouts, max-distance wax",i+1)
def balance(s):
    def play(seq):
        s.reset()
        for j in range(3):s.w('power_book',255,j)
        for i,turn in enumerate(seq):
            s.seq(turn)
            s.call('kill',int(i==5)+4*int(i==5),0)
            s.call('move',2);s.tick(13)
        s.call("flush")
        return s.wax(),s.points(),s.r("power_chain")
    print('balance',play(['SSS']*6),play(['SSU','SSG','GGS']*2))
