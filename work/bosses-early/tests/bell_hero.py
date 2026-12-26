from hero import *
class BellHero(Hero):
    fight=True; side=None
    def think(s):
        v=s.v; st=v('boss_state'); x=s.x(); bx=v('rig_x_2'); by=v('rig_y_2'); tx,ty=v('rig_parts',1),v('rig_parts',3); fl=v('rig_flags'); hurt=v('rig_hurts'); gr=v('ground'); lo,hi=26,230
        ready=v('roll_time')==0 and v('roll_wait')==0 and gr
        if v('boss_phase')!=2: return ()
        # what runs along the floor or flies at him comes first
        for i in range(8):
            q=[v('throws',i*16+j) for j in range(7)]
            if q[0]:
                vx=q[5]-256*(q[5]>127); d=q[1]+8-x
                if d*vx<0 and abs(d)<26 and gr: s.jump(12); return s.queue.pop(0)
        if not gr and any(v('throws',i*16) for i in range(8)): return ()
        fk=v('boss_ram',8)
        if not s.fight:
            for i in range(12):
                if fk and s.g.p.memory[0xC400+i*16]==fk: s.g.q.append((0xC400+i*16,0))
        for i in range(12):
            a=[s.g.p.memory[0xC400+i*16+j] for j in range(16)]
            if a[0]==fk and fk:
                d=a[1]+8-x; dy=a[2]+8-(v('py')+4)
                # Save the roll for the Bell when a swing or slam is winding up. Slash the fly instead.
                if s.fight and st not in (1,2) and not hurt and a[6]==2 and abs(d)<34 and abs(dy)<46 and ready:       # it dives: roll under it
                    s.roll('right' if d>0 else 'left'); return s.queue.pop(0)
                if s.fight and not hurt and abs(d)<26 and -40<dy<18: return s.slash(a[1]+8,up=dy<-22)
        if st==1:
            piv=v('boss_ram',4)
            if hurt:
                d=tx-x; last=getattr(s,'tx',tx); s.tx=tx; vel=tx-last
                low=by+44>134
                if low and abs(d)<40 and abs(x-piv)<86 and d*vel<0 and ready: s.roll('right' if d>0 else 'left'); return s.queue.pop(0)
                safe=[a for a in(piv-92,piv+92) if lo<=a<=hi] or [max(lo,piv-92)]
                to=min(safe,key=lambda a:abs(a-x))
                if abs(to-x)>4 and not(abs(d)<50 and low): return s.go(to)
                return ()
            if v('rig_soft') and s.fight: return s.poke()
            if v('rig_time')>0 and not v('rig_soft'):
                a=max(lo,min(hi,piv-92 if x<piv else piv+92))
                if abs(a-x)>50 and ready: s.roll('right' if a>x else 'left'); return s.queue.pop(0)
                return s.go(a)
        if st==2:
            if fl&128: s.side=None; return ()
            if v('rig_soft'): return s.poke() if s.fight else ()
            if hurt or fl&64 and by<80 and not v('rig_soft'):
                if s.side is None: s.side=1 if x<128 else -1
                if abs(x-bx)<40:
                    if ready and by<75: s.roll('right' if s.side>0 else 'left'); return s.queue.pop(0)
                    return ('right',) if s.side>0 else ('left',)
                return ()
            return ()
        if v('rig_soft') and s.fight: return s.poke()
        return ()
    def poke(s):
        v=s.v; cx,cy=v('rig_parts',25),v('rig_parts',27); x=s.x(); d=cx-x; feet=v('py')+16
        if cy+6>feet-26:                 # beside him
            if abs(d)>24: return s.go(cx,20)
            return s.slash(cx)
        if abs(d)>8: return s.go(cx,6)
        return s.slash(None,True)
