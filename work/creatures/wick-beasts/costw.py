"""What each creature's think costs, in machine cycles, over the pool rooms it lives in. cost.py part parts [secs]"""
from lab import *
import re,random,collections
part,parts=int(sys.argv[1]),int(sys.argv[2]); SECS=int(sys.argv[3]) if len(sys.argv)>3 else 15
NAME={v:k for k,v in K.items()}
order=re.findall(r'^\s+room\(\w+, \w+, "([^"]+)"',open(S+'/wick-beasts/rom/knight_pool.blood').read(),re.M)
g=lab(1,60,80); p=g.p; cur={}; worst=collections.defaultdict(lambda:(0,)); many=collections.defaultdict(list); fr=[]; room=['']
def enter(_):
    k=p.memory[SYM['m_kind']]
    if k>=K['smoke'] or not k: return
    sp=p.register_file.SP; ret=p.memory[sp]|p.memory[sp+1]<<8
    if ret not in hooked: hooked.add(ret); p.hook_register(0 if ret<0x4000 else 26,ret,leave,None)
    trail.clear(); cur['t']=p._cycles(); cur['k']=k; cur['ret']=ret; cur['s']=p.memory[SYM['m_state']]
def leave(_):
    if 't' not in cur: return
    c=p._cycles()-cur.pop('t'); k=NAME[cur['k']]; many[k].append(c)
    if c/m*35112>1100: print('OVER',k,round(c/m*35112),cur['s'],room[0],list(trail))
    if c>worst[k][0]: worst[k]=(c,cur['s'],room[0],p.memory[SYM['m_x']],p.memory[SYM['m_y']])
hooked=set(); trail=[]
def note(n): trail.append((n,round((p._cycles()-cur['t'])/m*35112))) if 't' in cur else None
for n in 'smash tear beast_guard beast_below arc go_step beast_breaks wants may_attack beast_sees beast_aim beast_steps_up beast_walk throw say_world beast_flies leap'.split(): p.hook_register(BANK[n],SYM[n],note,n)
for n in 'hopper charger spitter shield wisp diver lunger dropper acolyte gunner ringer dummy creeper brute needle_fly'.split(): p.hook_register(BANK['think_'+n],SYM['think_'+n],enter,None)
c0=p._cycles(); p.tick(60,False); m=(p._cycles()-c0)/60
R=random.Random(part)
todo=[(n,f) for n in order for f in(0,1)][part::parts]
for name,flip in todo:
    room[0]=name; g.goto(1,60,80); g.w('flip_next',flip); g.step(1); g.goto(12+order.index(name)); hx,hy=g.r('px'),g.r('py')
    for f in range(SECS*60):
        g.w('masks',4); g.w('inv',9)
        if f%150==149: g.w('px',R.randrange(16,max(17,g.r('room_right')-8))); g.w('py',R.randrange(16,max(17,g.r('room_bottom')-32))); g.w('vy',0)
        p.tick(1,False); g.t+=1
for k,v in sorted(worst.items()): print(k,round(v[0]/m*35112),v[1:],'mean',round(sum(many[k])/len(many[k])/m*35112),'n',len(many[k]))
