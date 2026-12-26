from hero import *
class WormHero(Hero):
    fight=True; dash=False; way=None
    def think(s):
        v=s.v; st=v('boss_state'); hx=v('rig_x_2'); hy=v('rig_y_2'); x=s.x(); fl=v('rig_flags'); pose=v('rig_hurts'); lo,hi=v('rig_min'),v('rig_max'); ready=v('roll_time')==0 and v('roll_wait')==0 and v('ground')
        safe=lambda a:max(lo,min(hi,a))
        if v('boss_phase')!=2: return ()
        if st==1:                                   # burst: leave the dust the way it won't leap
            t=v('rig_time'); left=v('rig_face')
            if fl&16:                                # it's out: keep away from where it dives back in
                land=hx+(-1 if left else 1)*20*t/16 if v('rig_vx')|v('rig_vx_2') else hx
                if abs(x-land)<28: return s.go(land+30 if (x>=land and land+30<hi) or land-30<lo else land-30,1)
                return ()
            if fl&128: s.way=None; return ()
            if s.way is None: s.way=1 if left else -1
            to=hx+44*s.way
            if to<lo-2 or to>hi+4:
                if s.way*(x-hx)<12 and t<12 and ready and 0: pass
                to=safe(to)
                if abs(to-hx)<24: to=hx-64*s.way
            return s.go(to)
        if st==2:
            if v('rig_hurts'):
                d=(hx-x) if v('rig_face') else (x-hx)
                near=(hx-x) if v('rig_face') else (x-hx)
                if 0<near<46 and ready: s.roll('right' if v('rig_face') else 'left'); return s.queue.pop(0)
                return ()
            if v('rig_soft') and v('rig_cued')==3 and v('rig_time')<14: 
                if abs(hx-x)>50 or v('rig_time')>3 or not ready: return ()
                s.roll('right' if v('rig_face') else 'left'); return s.queue.pop(0)
            if v('rig_soft') and s.fight and hy>110: return s.strike(hx)
            if s.fight and v('rig_soft') and hy>80: return s.strike(hx,up=True)
            return ()
        if st==5 and s.fight and v('rig_soft'): return s.strike(hx)
        if st==3 or any(v('throws',i*16) for i in range(8)):
            return s.dodge(lo-4,hi+6)
        if st==4: return s.go((lo+hi)//2,20)
        return ()
    def strike(s,hx,up=False):
        x=s.x(); d=abs(hx-x)
        if up:
            if d>18: return s.go(hx,10)
            return s.slash(None,True)
        if d>30:
            if d>62 and s.v('rig_cued')!=3 and s.v('roll_time')==0 and s.v('roll_wait')==0 and s.v('ground'): s.roll('right' if hx>x else 'left'); return s.queue.pop(0)
            return s.go(hx,24)
        return s.slash(hx)
    def dodge(s,lo,hi):
        """Looks 44 frames ahead at what falls, and walks where nothing lands."""
        v=s.v; T=[]
        for i in range(8):
            q=[v('throws',i*16+j) for j in range(8)]
            if q[0]: T.append([q[1]*16,q[3]*16+(q[4]>>4),q[5]-256*(q[5]>127),q[6]-256*(q[6]>127),q[7]])
        def risk(d,n):
            x=s.x(); vx=0; bad=0; t=[list(q) for q in T]
            for f in range(44):
                want=21*d if f<n else 0; vx=want if not want else max(-21,min(21,vx+3*d)); x=max(lo,min(hi,x+vx/16))
                for q in t:
                    if q[4]&1 and q[3]<60: q[3]+=2
                    q[0]+=q[2]; q[1]+=q[3]; y=q[1]/16; tx=q[0]/16+4
                    if s.v('py')-9<y+14 and y+5<s.v('py')+18 and abs(tx-x)<11: bad+=44-f
            return bad
        best=min(((risk(d,n),n,d) for d in(0,1,-1) for n in((0,) if d==0 else (8,16,24,36))))
        return () if best[2]==0 else ('right',) if best[2]>0 else ('left',)
