from proofs import *
import inspect
s=inspect.getsource(speed).replace('@proof','').replace('    drops=0','''    trace=[];t0=[]
    def h(n):
        t0.append((n,(g.p.memory[0xFF44]-144)%154))
        if n=='hide_rest':
            trace.append((t0[-1][1],g.logic,*[g.p.memory[SYM[a]] for a in ['px','cut','hit_on','arm_arc' if 'arm_arc' in SYM else 'cut_step','shots_n','stop','oam_i']],list(t0)));t0.clear()
    for n in ('player','shots_update','actors_update','boss_update','camera','draw_sprites','draw_cut','draw_actors','draw_beads','hide_rest'):
        g.p.hook_register(BANK[n],SYM[n],h,n)
    drops=0''').replace('    worst[0]+=','    for t in sorted(trace,reverse=True)[:4]:print(t)\n    worst[0]+=')
exec(s)
speed()
