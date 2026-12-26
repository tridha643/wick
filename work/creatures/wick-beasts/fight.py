"""Level I Pin and Spark. After the door opens the fighter only sends buttons."""
import os,sys,json
from pathlib import Path
os.environ.setdefault('ROM',str(Path(__file__).resolve().parent/'quarters/build/wick-knight'))
from crowd import rooms,enter,K,SYM,BANK

names={v:k for k,v in K.items()}
areas=['','rootwell','belfry','cistern','mothwood','hall']
reel=['the woodpile','two holes','the spillway','fallen log','the audience']
fps=4194304/70224

def save_fight(g,room):
    from PIL import Image,ImageSequence
    # Sample every two VBlanks. Round cumulative time so GIF centiseconds never drift.
    for i in range(42):
        g.step()
        if i%2==0: g.shot()
    end=[round(i*200/fps)*10 for i in range(len(g.shots)+1)]
    out=Path('../art')/('fight_'+areas[room[1]]+'.gif')
    out.parent.mkdir(exist_ok=True)
    g.shots[0].save(out,save_all=True,append_images=g.shots[1:],loop=0,disposal=1,
                    duration=[b-a for a,b in zip(end,end[1:])])
    with Image.open(out) as im:
        elapsed=sum(t.info['duration'] for t in ImageSequence.Iterator(im))
        assert im.size==(160,144) and elapsed==end[-1] and out.stat().st_size<2000000
    print(out,elapsed,'ms',out.stat().st_size,'bytes',flush=True)


def actors(g):
    return [(g.a(i,'x'),g.a(i,'y'),names[k],g.a(i,'state'),g.a(i,'wait'),i)
            for i in range(12) if 0<(k:=g.a(i,'kind'))<K['smoke'] and g.a(i,'state') not in (5,6)]

def play(g,room,targets,f,idle):
    x,y=g.r('px'),g.r('py')
    ground=g.r('ground')
    if f<18 and room[3] in (0,3): return ['right']
    if room[2]=='the audience' and f<42:
        # Vault onto the balcony before the acolytes can surround the entrance.
        return ['right']+(['a'] if f>=24 else [])+(['b'] if f==30 else [])
    if room[2]=='one lever' and g.find(K['lever']) and 134 in g.snap[0x700:0x800]:
        i=g.find(K['lever'])[0]
        targets=targets+[(g.a(i,'x'),g.a(i,'y'),'lever',0,0,i)]
    def distance(t):
        return abs(t[0]-x)+1.6*abs(t[1]-y)-(60 if t[2]=='lever' else 0)
    tx,ty,n,state,wait,i=min(targets,key=distance)
    dx,dy=tx-x,ty-y
    d=abs(dx)
    side='right' if dx>0 else 'left'
    if g.r('roll_time')>8: return []
    if ground and not g.r('roll_wait') and not g.r('inv'):
        for ex,ey,k,st,w,_ in targets:
            if abs(ex-x)<50 and abs(ey-y)<32 and (st==2 or st==1 and w<10 or 'shield' in k and st==0 and abs(ex-x)<28):
                return ['down','a','right' if ex>x else 'left']
    if dy>=28 and g.r('on_ledge') and ground and d<40:
        return ['down','a'] if 'a' not in g.held else []
    keys=[side] if d>16 or (dx<0)!=bool(g.r('dir')) else []
    ahead=x+(17 if dx>0 else -2)
    def cell(a,b):
        return g.m(0xC700+16*(b//16)+a//16) if 0<=a<256 and 0<=b<256 else 128
    if dy>32:
        if room[2]=='low burrow' and y==96 and x>=85:
            return ['left','down','a'] if not g.r('roll_wait') else []
        if room[2]=='sinkhole' and y==80 and x<145:
            return ['left','down','a'] if ground and not g.r('roll_wait') else ['left']
        # Break a weak floor with a short hop and a downstroke.
        if cell(x+8,y+16)==129 and ground: return ['a']
        if not ground and any(cell(x+8,y+b)==129 for b in (18,26,34,42,50)):
            return ['down','b'] if 0<g.r('vy')<128 and cell(x+8,y+23)==129 else []
        if ground:
            exits=[a for a in range(16,g.r('room_right'),8)
                   if cell(a+8,y+16) in (0,1,4,129) and cell(a+8,y+8)<128]
            if exits:
                a=min(exits,key=lambda a:abs(a-x)+abs(a-tx)/3)
                return ['right' if a>x else 'left']
    if dy < -46:
        # Climb the nearest reachable ledge, then pick the next one.
        if ground:
            ledges=[(abs(a-x)+abs(a-tx)/3,a) for a in range(16,g.r('room_right'),8)
                     if any(cell(a+8,y+b)==1 for b in (-16,0))]
            g.ledge=min(ledges)[1] if ledges else tx
        a=getattr(g,'ledge',tx)
        keys=['right' if a>x else 'left'] if abs(a-x)>4 else []
        if ground and abs(a-x)<40 and 'a' not in g.held or not ground and g.r('vy')>=128: keys.append('a')
        if not ground and abs(dx)<16 and dy>=-80:
            keys.extend(['up','b'])
        return keys
    wall=cell(ahead,y+8)
    gap=cell(ahead,y+16)<128 and cell(ahead,y+16)!=1
    if ground and ('a' not in g.held) and (dy < -28 or (d>24 and (wall>=128 and wall!=129 or gap and dy<14))):
        keys.append('a')
    if not ground and 'a' in g.held and g.r('vy')>=128: keys.append('a')
    if d<36 and -42<=dy<=17 or wall==129 or g.r('held'):
        if -44<=dy<-16 and d<=16: keys.append('up')
        if dy>=10 and not ground and d<=16: keys.append('down')
        if 'b' not in g.held: keys.append('b')
    elif d<104 and abs(dy)<=10 and g.r('glow') and not g.r('wet') and 'shield' not in n:
        keys.append('b')
    if idle>160 and f%120<60 and -46<=dy<=32:
        keys=['right' if x<g.r('room_right')//2 else 'left']
        if f%120<24: keys.append('a')
        if f%12<6: keys.append('b')
    return keys

def fight(room,record=False):
    g=enter(room)
    assert [g.r(k) for k in ('blade','ember','w_damage','w_heavy','e_damage')]==[0,8,8,16,8]
    assert (g.r('masks'),g.r('glow'))==(5,0)
    g.ledge=g.r('px')
    foes=actors(g)
    initial=len(foes)
    assert initial
    # Count unblocked, non-critical Pin contacts using actual spawn health.
    health={t[2]:g.a(t[-1],'hits') for t in foes}
    for name,hits in health.items():
        tough=name.startswith('tough_') or name in ('ringer','needle_fly','brute')
        low,high=(8,10) if tough else (2,3)
        chain=[8,8,16]*4
        assert sum(chain[:low-1])<hits<=sum(chain[:high]), (room[2],name,hits)
    quiet=longest=0
    start=g.logic
    paid=[]
    def killed(_): paid.append(g.p.memory[SYM['m_i']]//16)
    g.p.hook_register(BANK['tell_kill'],SYM['tell_kill'],killed,None)
    hp=5
    hurt=0
    last=0
    remaining=sum(g.a(t[-1],'hits') for t in foes)
    first=None
    for f in range(3600):
        foes=actors(g)
        if not foes or not hp or g.r('room')!=room[0]: break
        nearby=any(abs(t[0]-g.r('px'))<=36 and abs(t[1]-g.r('py'))<=32 or t[3] in (1,2) for t in foes)
        quiet=0 if nearby or g.r('throws_n') else quiet+1
        longest=max(longest,quiet)
        if f%6==0 or room[2]=='rotten floor' and g.r('py')<65 and g.r('vy') in range(1,128):
            keys=play(g,room,foes,f,f-last)
            if g.r('near_weapon') and 'up' in keys: keys.remove('up')
            if os.getenv('TRACE') and f%30==0: print(f,g.r('px'),g.r('py'),hp,keys,foes,flush=True)
            g.hold(*keys)
        g.p.tick(1,record)
        assert (g.r('blade'),g.r('ember'))==(0,8), (room[2],f)
        if record and f%2==0: g.shot()
        hurt+=max(0,hp-g.r('masks'))
        hp=g.r('masks')
        next_hp=sum(g.a(t[-1],'hits') for t in foes if g.a(t[-1],'state') not in (5,6))
        if next_hp<remaining:
            last=f
            if first is None: first=f
        remaining=next_hp
    g.hold()
    g.p.hook_deregister(BANK['tell_kill'],SYM['tell_kill'])
    status='death' if not hp else 'exit' if g.r('room')!=room[0] else 'timeout' if foes else 'clear' if len(set(paid))==initial else 'lost'
    result=dict(area=room[1],room=room[2],status=status,frames=f,hurt=hurt,hp=hp,first=first,paid=len(set(paid)),duplicates=len(paid)-len(set(paid)),initial=initial,
                health=health,quiet=longest,drops=f-(g.logic-start))
    if status!='clear': result.update(left=foes,at=[g.r('px'),g.r('py')])
    print(json.dumps(result),flush=True)
    return g,result

if __name__=='__main__':
    i,n=map(int,sys.argv[1:3])
    record=sys.argv[3:]==['--gif']
    selected=reel if record else sys.argv[3:]
    for room in list(rooms())[i::n]:
        if selected and room[2] not in selected: continue
        g,result=fight(room,record)
        assert result['status']=='clear' and not result['duplicates'],result
        if record: save_fight(g,room)
