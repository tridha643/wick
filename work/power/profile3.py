from proofs import *
g=arena(room=4,x=100,y=176); g.w('waves',0); events=[]; frames=[]
def stamp(n):
    w=(g.p.memory[0xFF44]-144)%154
    if n=='wait_frame':
        frames.append((w,len(frames),events.copy()))
        events.clear()
    else:events.append((n,w))
for n in 'wait_frame pw_hit pw_move pw_win pw_tick pw_step pw_score pw_kill pw_run_kill pw_run_earn pw_beads pw_draw pw_number pw_wax pw_run_score pw_run_hurt power_vblank pw_oam pw_purse actors_update draw_sprites'.split():
    if n in SYM:g.p.hook_register(BANK[n],SYM[n],stamp,n)
for rnd in range(6):
    for i,(k,x) in enumerate([(CRAWLER,70),(CRAWLER,120),(FLY,80),(NEEDLEFLY,130),(BRUTE,140),(CRAWLER,60)]): g.put(i,k,x,176 if k in(CRAWLER,BRUTE) else 140,30,1,rest=1)
    g.w('masks',4); g.w('inv',100); g.w('glow',9); g.w('px',100); g.w('py',176)
    for i in range(8): 
        for j,v in enumerate((1,100+i*3,150,1,1)): g.w('beads',v,i*8+j)
    for i in range(4):
        for j,v in enumerate((40,110,100+i*8,0,0)): g.w('shots',v,i*8+j)
    g.step(1); l=g.logic; t=g.t
    for f in range(40):
        if f%13==0: g.hold('b','right')
        if f%13==5: g.hold('right')
        g.step(1)
        if f==14 and rnd==2: g.shots.append(g.p.screen.image.convert('RGB').copy())
for row in sorted(frames,reverse=True)[:8]:print(row)
