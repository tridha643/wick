from proof_power import *
def keen(s):
    for i,(n,v) in enumerate([('pw_roll_grace',1),('streak',6),('cut_step',1),('m_x',65),('m_knock',2),('m_x',97),('m_rest',1),('m_hits',5),('m_x',88),('m_x',84),('m_y',96),('m_x',130),('m_state',1),('pw_swat',1),('m_x',5),('pw_rush_grace',1)]):
        s.reset(i if i<8 else 0,32 if i<8 else 0,32 if i>=8 else 0)
        s.w("ember",i if i>=8 else 8);s.w("k_hits",8);s.w(n,v)
        if i==8:s.hit();eq(s.m[0xdc0f],90)
        else:eq(s.hit(0 if i<8 else 3)[1],1,'Keen '+str(i))
    print('PASS Keen all 16')
def sig(s):
    for i in range(8):
        s.reset(i)
        x,y=(74,84)
        s.m[0xc410:0xc420]=[CRAWLER,x,y,0,20,0,0,0,0,0,0,0,0,0,0,0]
        a,crit,*_=s.seq(combos[i+15])
        assert crit
        if i in (0,1,4):eq(s.m[0xc414],16,i)
        if i==2:eq(s.m[0xdc1e],3)
        if i==3:eq(a,255)
        if i==5:eq(s.r('pw_thorn'),120)
        if i==6:eq(s.m[0xc41f],60)
        if i==7:eq(s.m[0xc414],0)
    print('PASS all 8 signature effects')
def pops(s):
    for n in ('kill','hurt','heal','wax','weapon','combo','break'):
        s.reset()
        if n=='kill':s.call("kill");s.call("kill");eq(s.points('pw_sum'),30)
        if n=='hurt':s.call("hurt",1)
        if n=='heal':s.w('masks',6);s.call("heal")
        if n=='wax':s.call("wax",24);s.tick(5)
        if n=='weapon':s.call("weapon",7,2)
        if n=='combo':s.seq("SSS");eq(s.r("pw_badge"),0)
        if n=='break':s.w("power_chain",4);s.w("pw_hold",1);s.tick()
        eq(s.r('power_pop'),dict(kill=3,hurt=2,heal=2,wax=1,weapon=4,combo=3,**{'break':5})[n],n)
        s.w('oam_i',160);s.call('draw');eq(s.r("oam_i"),160)
        count=0
        for i in range(61):
            s.w("oam_i",0);s.call('draw')
            if s.r('oam_i'):
                eq(s.r("oam_i"),4*s.r('pw_wide'));assert len(set(s.m[0xc000:0xc000+s.r('oam_i')][::4]))==1
                count+=1
        assert 0<count<=60,(n,count)
        eq(s.r('pw_life'),0)
    print('PASS OAM priority, one pop, lifetimes')
def fired(s):
    s.reset();s.w('run_met',255);s.w('run_flare_full',150);s.call('flare',1);s.w("px",96);s.tick();eq(s.r('power_active'),1);eq(s.r('run_flare_time'),150)
    s.w('run_ticks',0)
    for i in range(600):s.call('run_tick')
    s.tick();eq(s.r('power_active'),255);eq(s.hit()[0],4)
    s.reset();s.call('flare',3);s.tick(479);eq(s.r('pw_drop_left'),1);s.tick();eq(s.r('pw_drop_left'),0)
    print('PASS flare pickup and expiry including floor timeout')
def upgrades(s):
    s.reset()
    for i in range(8):s.w('run_up',0,i)
    s.w('run_met',255)
    s.w('run_runs',1)
    for i in range(4):s.w('run_bank',9,i)
    for i in range(8):
        assert s.call('run_upgrade',i)[1],i
        eq(s.r('run_up',i),1,i)
    eq(s.r('masks_max'),6);eq(s.r('run_glow_max'),11);eq(s.r('run_flare_full'),210)
    print('PASS 8 permanent upgrade purchases, health/glow/duration')
if __name__=='__main__':
    s=Cart()
    for f in (keen,sig,pops,fired,upgrades):
        try:f(s)
        except:traceback.print_exc()
