from hero import *
ENTERS,SWEEPS,AIMS,INHALES,WATCHES,SCRAPES,SLAMS,STUNNED,CLASHED,DIES=range(10)
LOCK=12
class DrainHero(Hero):
    fight=True; lo=26; hi=230; dry=False; clash=False
    def think(s):
        v=s.v; st=v('boss_state'); x=s.x(); spot=v('rig_spot'); t=v('rig_time'); ground=v('ground')
        ready=v('roll_time')==0 and v('roll_wait')==0 and ground
        if v('boss_phase')!=2: return ()
        if st==SCRAPES:
            # Through it with a roll, or over it when he can't roll. Or a slash into it.
            left=v('rig_face')==0; hand=v('rig_parts',25); d=(hand-x) if left else (x-hand); near=v('py')>118
            if d<-14 or not near: return ()
            if s.clash and 14<d<50 and s.cool<=0: return s.slash(hand)
            if ready and not s.clash and d<34: s.roll('right' if left else 'left'); return s.queue.pop(0)
            if not ready and ground and v('roll_time')==0 and d<62: s.jump(16); return s.queue.pop(0)
            return ()
        if st==AIMS:
            if v('rig_cued')==LOCK:
                if abs(x-spot)<46 and ready and t<10: s.roll('right' if (x<128) else 'left'); return s.queue.pop(0)
                if abs(x-spot)<46: return ('right',) if x<128 else ('left',)
            return ()
        if st==SLAMS:
            if v('rig_hurts'): return ('right',) if x>spot else ('left',)
            return s.strike(v('rig_parts',17),v('rig_parts',19)) if s.fight else ()
        if st==STUNNED: return s.strike(v('rig_parts',1),v('rig_parts',3)) if s.fight and v('rig_soft') else ()
        if st==CLASHED: return s.strike(v('rig_parts',25),v('rig_parts',27)) if s.fight and v('rig_soft') else ()
        if st==INHALES:
            if v('rig_hurts') or t<26:
                # Out of the breath: away from the mouth, rolling where the water holds him.
                out='right' if x>=128 else 'left'
                if abs(x-128)>74: return (out,) if v('rig_hurts') else ()
                if ready and abs(x-128)<56: s.roll(out); return s.queue.pop(0)
                return (out,)
            return ()
        if st in(WATCHES,SWEEPS,ENTERS) and s.fight:
            # A hand on the rim, if one is in reach.
            hands=[(v('rig_parts',i+1),v('rig_parts',i+3)) for i in(16,24)]; hx,hy=max(hands,key=lambda h:h[1])
            if st==WATCHES and hy+14>v('py')-36: return s.strike(hx,hy)
        return ()
    def strike(s,cx,cy):
        v=s.v; x=s.x(); d=cx-x; feet=v('py')+16; ready=v('roll_time')==0 and v('roll_wait')==0 and v('ground')
        if cy+13>feet-27:                              # beside him
            if abs(d)>70 and ready: s.roll('right' if d>0 else 'left'); return s.queue.pop(0)
            if abs(d)>26: return s.go(cx,22)
            return s.slash(cx)
        if abs(d)>10: return s.go(cx,8)
        if cy+13>feet-50: return s.slash(None,True)
        if v('ground') and s.cool<=0: s.queue=[('a',)]*8+[('a','up')]*2+[('a','up','b')]*2; s.cool=16; return s.queue.pop(0)
        return ()
