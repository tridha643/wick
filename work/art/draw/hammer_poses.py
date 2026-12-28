"""Wick with the rocket hammer over his shoulder and both hands on it: a twin for every pose in which his hands are free.

    python3 hammer_poses.py --write        puts them into knight_hammer_poses.blood at the root

A twin has the legs, the coat and the lean of its pose. Only his arms are new: they reach for two places on the haft, which
passes behind his head. The haft's own picture has gaps there, so his fists are on top of it. In a blow his arms follow the
haft too, one pose for each place it has. Their steps go into knight_hero.blood."""
import math,os,re,sys
from multiprocessing import Pool
import blade_moves,blade_write,fit,wardrobe
from fighter import F,HOW,WICK,HEAD,CX,GY,head_of,flame_root
from rig import np
import rocket_hammer as hammer
CLEAR=6                                                    # from the middle of his head to the haft
FOOT=11                                                    # from there on to its foot
ELBOW,WRIST=WICK.upper,WICK.fore+1.7
UP,LEVEL,BACK=0,1,2                                        # rocket_hammer's CARRY

# The twin, the pose it's drawn from, how the haft leans, and which poses it stands in for.
TWINS=[('idle_1','idle_1',LEVEL,'idle_1 tie_1 tie_2 tie_3 cuff_1 cuff_2 settle'),('idle_2','idle_2',LEVEL,'idle_2 idle_4'),('idle_3','idle_3',LEVEL,'idle_3'),
 *[('run_%d'%i,'run_%d'%i,LEVEL if i<5 else BACK,'run_%d'%i) for i in range(1,9)],
 ('turn','turn',UP,'turn'),('take_off','take_off',BACK,'take_off take_off_2'),('drive','drive',BACK,'drive'),('rise','rise',BACK,'rise'),('tuck','tuck',BACK,'tuck'),
 ('top','top',LEVEL,'top'),('over','over',LEVEL,'over'),('open','open',UP,'open'),('fall_1','fall_1',UP,'fall_1'),('fall_2','fall_2',UP,'fall_2'),
 ('stream_1','stream_1',UP,'stream_1'),('stream_2','stream_2',UP,'stream_2 stream_3'),('plunge','plunge_1',UP,'plunge_1 plunge_2'),('unfurl','unfurl',UP,'unfurl'),
 ('wings_1','wings_1',BACK,'wings_1'),('wings_2','wings_2',BACK,'wings_2'),('wings_3','wings_3',LEVEL,'wings_3'),
 ('land_1','land_1',BACK,'land_1 slam_1 slam_2'),('land_2','land_2',LEVEL,'land_2 slam_3'),('land_3','land_3',LEVEL,'land_3'),('dip','dip',BACK,'dip'),
 ('skim_1','skim_1',BACK,'skim_1'),('skim_2','skim_2',BACK,'skim_2'),('skim_3','skim_3',LEVEL,'skim_3'),('skim_4','skim_4',LEVEL,'skim_4'),
 *[('dash_%d'%i,'carry_dash_%d'%i,BACK,' '.join('%s_%d'%(n,k) for n,last in(('dash',6),('bolt',6),('blaze',8)) for k in range(1,last+1) if ((k-1)//(2 if n=='blaze' else 1))%4==i-1)) for i in range(1,5)],
 ('skid_1','skid_1',LEVEL,'skid_1'),('skid_2','skid_2',LEVEL,'skid_2'),('skid_3','skid_3',LEVEL,'skid_3'),
 ('brake_1','brake_1',LEVEL,'brake_1'),('brake_2','brake_2',LEVEL,'brake_2'),('brake_3','brake_3',LEVEL,'brake_3'),
 ('veer','veer_1',LEVEL,'veer_1 veer_2'),('hurt','hurt_1',UP,'hurt_1 hurt_2')]

# The blows, in rocket_hammer's order: which body he has from which frame on, up to where he shoulders it, then the twin that
# ends it on the ground and in the air. How high his hand is in a scoop's first frames depends on the level, by two or three pixels: this is the middle.
BLOWS=[(('hammer_a','hammer_air_a'),((0,'ham_a1'),(1,'ham_b1'),(3,'ham_b2')),'idle_1',5),(('hammer_b','hammer_air_b'),((0,'ham_b1'),(1,'ham_a1'),(5,'ham_a2')),'idle_1',5),
 (('hammer_c','hammer_air_c'),((0,'flip_1'),(1,'flip_2'),(2,'flip_3'),(3,'ham_c1'),(8,'ham_c2')),'land_2',3),(('hammer_up',),((0,'ham_b1'),(9,'up_3')),'fall_1',4),
 (('hammer_down',),((0,'ham_air_a'),(5,'ham_c1')),'land_2',2)]
RIDE=('ride','ham_a1')
SCOOP=-20

def bend(shoulder,to,ahead):
    "the two angles of an arm whose fist is there, its elbow down or, if `ahead` is less than 0, behind him"
    d=to-shoulder;l=min(ELBOW+WRIST-.05,max(WRIST-ELBOW+.05,np.hypot(*d)));turn=math.atan2(d[1],d[0]);open_=math.acos((ELBOW**2+l*l-WRIST**2)/(2*ELBOW*l));ways=[]
    for s in(1,-1):
        e=ELBOW*np.array([math.cos(turn+s*open_),math.sin(turn+s*open_)]);w=to-shoulder-e
        ways.append((-e[1]-e[0]*ahead,math.degrees(math.atan2(e[0],e[1])),math.degrees(math.atan2(w[0],w[1]))))
    return min(ways)[1:]
def clench(a,foot,th,s):
    "his fists on the haft, over whatever he wears"
    for n,(x,y) in enumerate(hammer.grips(th,s)[::-1]):
        x+=foot[0]+CX;y+=foot[1]+GY;ring=a[y-2:y+3,x-2:x+3]
        for j in range(5):
            for i in range(5):
                if max(abs(i-2),abs(j-2))==2 and abs(i-2)+abs(j-2)<4 and ring[j,i]!=2:ring[j,i]=1
        a[y-1:y+2,x-1:x+2]=2
        if n==0:a[y+1,x+1]=1                               # the upper hand turns under
    return a
def twin(base,th,s=1,foot=None):
    how={k:v for k,v in (HOW.get(base) or blade_moves.POSES[base]).items() if k!='behind'};b=WICK.pose(**how).bones;neck,up,fwd=b['neck'],b['up'],b['fwd']
    if foot is None:
        d=np.array([math.cos(math.radians(th)),math.sin(math.radians(th))]);foot=np.round(neck+up*WICK.neck+np.array([d[1],-d[0]])*CLEAR-d*FOOT).astype(int)
    low,high=(np.array(foot)+q for q in hammer.grips(th,s))
    how.update(arm=bend(neck-up*WICK.drop-fwd*WICK.back,high,-1),off=bend(neck-up*WICK.drop+fwd*WICK.reach,low,.3),cross=True)
    f=WICK.pose(**how);clench(f.a,foot,th,s);f.hand=tuple(int(v) for v in high);f.palm=tuple(int(v) for v in foot);return f,how
def blows():
    "the poses of the blows, {name: (body, angle, turn, hand)}, and the steps of each animation"
    poses={};steps={}
    def pose(body,m):
        th,s,x,y,_=m
        if not hammer.open_hands(th) or body.startswith('flip'):return body
        for n,q in poses.items():
            if q==(body,th,s,(x,y)):return n
        n='blow_%d'%(len(poses)+1);poses[n]=(body,th,s,(x,y));return n
    table=hammer.moves(7)
    for (names,bodies,ends,long),move in zip(BLOWS,table):
        out=[];last=next(i for i,m in enumerate(move) if m[2:4]==hammer.REST[1][2:4])
        for i,m in enumerate(move[:last]):
            if m[0]==22.5:m=(*m[:3],SCOOP,m[4])
            n=pose([b for k,b in bodies if k<=i][-1],m)
            if out and out[-1][0]==n:out[-1][1]+=1
            else:out.append([n,1])
        for n in names:steps[n]=out+[['hold_'+('fall_1' if '_air_' in n else ends),long]]
    steps['sweep_ham_b1']=[[pose(RIDE[1],table[5][0]),3]];return poses,steps

def hammer_lines(foot,th,memo={}):
    "th: angle and turn. The most sprites the hammer takes of each line, whatever its level"
    if th not in memo:memo[th]=[hammer.cover(hammer.hammer(lv,*th,0,0,lit=False),11,low=True) for lv in(4,6,7)]
    return np.max([blade_write.in_twos([(x,y+foot[1]) for x,y in q]) for q in memo[th]],0)
crop=blade_write.crop
def ink(a):return '\n'.join('    '+''.join('.123'[c] for c in r) for r in a)
def spots(w):return '['+', '.join('(%d, %d)'%tuple(q) for q in w)+']'
def write():
    names=[];at={};struck,steps=blows()
    for n,base,*where in [('hold_'+n,base,hammer.CARRY[lean]) for n,base,lean,_ in TWINS]+[(n,*q) for n,q in struck.items()]:
        F[n],HOW[n]=twin(base,*where);names.append(n);at[n]=(where[0],where[1] if len(where)>1 else 1)
        if base.startswith(wardrobe.AIRBORNE):wardrobe.AIRBORNE+=(n,)
    fit.AIRBORNE=wardrobe.AIRBORNE
    others={n:blade_write.flame_line(n)+hammer_lines(F[n].palm,at[n]) for n in names}
    with Pool(4) as pool:laid=dict(zip(names,pool.imap(blade_write.lay_out,[(n,[int(v) for v in blade_write.their_lines()+others[n]]) for n in names],1)))
    out=['/// Drawn by work/art/draw/hammer_poses.py. Change it there.\n/// Wick with the rocket hammer over his shoulder and both hands on it, in every outfit. `knight_hero` puts these after its own poses.\nnamespace pepper.knight_hammer_poses\n']
    out.append('''pub struct Pose { pub name: str, pub spots: Vec<(i64, i64)>, pub head_spots: Vec<(i64, i64)>, pub flame: (i64, i64), pub hand: (i64, i64), pub foot: (i64, i64), pub neck: (i64, i64), pub waits: u64 }

fn pose(name: str, move spots: Vec<(i64, i64)>, move head_spots: Vec<(i64, i64)>, flame: (i64, i64), hand: (i64, i64), foot: (i64, i64), neck: (i64, i64), waits: u64) -> Pose {
    Pose { name: name.clone(), spots: move spots, head_spots: move head_spots, flame: flame, hand: hand, foot: foot, neck: neck, waits: waits }
}
fn look(body: str, x: i64, y: i64, head: str, head_x: i64, head_y: i64) -> pepper.knight_outfits.Look {
    pepper.knight_outfits.Look { body: body.clone(), x: x, y: y, head: head.clone(), head_x: head_x, head_y: head_y }
}
''')
    art={};consts=[]
    def const(name,a):
        t=ink(a)
        if t not in art:art[t]=name;consts.append('const %s: str = """\n%s\n    """\n'%(name,t))
        return art[t]
    looks=[];sprites=0
    for o in('black suit',*wardrobe.DRESS):
        rows=[];tag=o.upper().replace(' ','_')
        for n in names:
            w=laid[n]
            if o=='black suit':body=F[n].a;h,hx,hy=head_of(F[n])
            else:
                room=fit.room_of([tuple(q) for q in w['spots']]);body,(h,hx,hy)=wardrobe.dressed(n,o,tuple(w.get(o,(0,1.))),room);body=np.where(room,clench(body.copy(),F[n].palm,*at[n]),0)
            b,x,y=crop(body);h,dx,dy=crop(h);rows.append('        look(%s, %d, %d, %s, %d, %d),\n'%(const('%s_%s'%(tag,n.upper()),b),x-CX,y-GY,const('%s_%s_HEAD'%(tag,n.upper()),h),hx+dx,hy+dy))
        looks.append('fn %s() -> Vec<pepper.knight_outfits.Look> {\n    [\n%s    ]\n}\n'%(tag.lower(),''.join(rows)))
    poses=[]
    for n in names:
        g=F[n];w=laid[n];body,waits=blade_write.coat_that_waits(w,others[n]);sprites+=len(body)+len(w['head'])
        poses.append('        pose("%s", %s, %s, %s, %s, %s, %s, %d),\n'%(n,spots(body),spots(w['head']),'(%d, %d)'%tuple(flame_root(n)),'(%d, %d)'%g.hand,'(%d, %d)'%g.palm,'(%d, %d)'%tuple(g.neck),waits))
    out+=consts;out.append('pub fn poses() -> Vec<Pose> {\n    [\n%s    ]\n}\n'%''.join(poses));out+=looks
    out.append('''/// By the number of the outfit. 0 is the black suit.
pub fn looks(outfit: u64) -> Vec<pepper.knight_outfits.Look> {
    assert outfit < pepper.knight_hero.OUTFITS
    if outfit == 0 { black_suit() } else if outfit == 1 { plain_wax() } else if outfit == 2 { beeswax() } else if outfit == 3 { bell_ringer() } else if outfit == 4 { moth_cloak() } else { burnt_out() }
}
''')
    out.append('/// How the haft leans in those that carry it, which come first: up, level or back. After them come the blows.\npub const LEANS: [u8; %d] = [%s]\n'%(len(TWINS),', '.join(str(t[2]) for t in TWINS)))
    out.append('/// The one in which the hammer stands on its face.\npub const SLAM: str = "%s"\n'%steps['hammer_c'][3][0])
    pairs=[(old,i) for i,t in enumerate(TWINS) for old in t[3].split()];assert len({p for p,_ in pairs})==len(pairs)
    out.append('/// Each pose with his hands free, and which of these stands in for it.\npub const TWINS: [(str, u8); %d] = [\n%s]\n'%(len(pairs),''.join('    ("%s", %d),\n'%p for p in pairs)))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../knight_hammer_poses.blood'),'w').write('\n'.join(out))
    path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../knight_hero.blood');s=open(path).read()
    for n,q in steps.items():
        s,k=re.subn(r'(name: "%s", .*?steps: \[).*?(\] \})'%n,lambda m:m[1]+', '.join('("%s", %d)'%tuple(v) for v in q)+m[2],s);assert k==1,n
    open(path,'w').write(s)
    print(len(names),'poses for',len(pairs),'of his own,',sprites,'sprites,',sprites*32,'bytes an outfit')
if __name__=='__main__' and '--write' in sys.argv:write()
