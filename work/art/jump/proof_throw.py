"""Catch and throw on the real ROM: who sees stars, the scoop, what he can do with somebody over his head, and the throw.
WORK="$(git rev-parse --show-toplevel)" [JOBS=2] python proof_throw.py [name...]"""
import os,sys,re; W=os.environ['WORK']; sys.path.insert(0,W+'/work/engine/tools')
import proofs,arms,ledge
from proofs import *
SRC=open(W+'/knight_hero.blood').read(); AN=re.findall(r'Animation \{ name: "(\w+)"',SRC)
HELD,HURLED,FLUNG,DEAD=8,9,5,6; HIM='px py vy ground dash_time carry throw_time hurled hurl_n stop shake masks cut stagger anim_now dir'.split()
NAME={v:n for n,v in K.items()}; LIGHT='crawler fly hopper charger spitter shield_bearer wisp lit_wisp diver lunger dropper acolyte gunner'.split(); TOUGH='brute needle_fly tough_hopper tough_charger tough_shield_bearer tough_dropper tough_acolyte ringer'.split()
def way(s): return ('left',) if s else ('right',)
def yard(s=0,x=40,rows=None,**k):
    "flat rock, or `rows`; `s` turns it and him round. He stands on 176"
    g=ledge.bench(rows or {},s,abilities=k.pop('abilities',1),**k); g.s=s; g.w('px',ledge.side(x,s)); g.w('py',176); g.w('vy',0); g.w('dir',s); g.w('face',s); g.w('dash_rest',0); g.w('glow',0); g.w('masks',4); g.w('run_novice',0); g.calm=set(); g.step(3); return g
def foe(g,i,kind,x,hits=24,y=176,stars=0,calm=1):
    g.put(i,kind,ledge.side(x,g.s),y,hits,1-g.s,rest=250); calm and g.calm.add(i); g.step(1)
    if stars: g.w('dazed',stars,i); g.a(i,'open',stars)
def play(g,keys,safe=1):
    "one frame for each entry of `keys`, and what was so after it"
    o=[]
    for k in keys:
        g.hold(*k); safe and g.w('inv',250)
        for i in g.calm:
            if g.a(i,'state')<4: g.a(i,'rest',250)
        g.step(1); o.append({n:g.r(n) for n in HIM}); q=o[-1]; q['anim']=AN[q['anim_now']]; q['foes']=[(g.a(i,'x'),g.a(i,'y'),g.a(i,'hits'),g.a(i,'state'),g.r('dazed',i)) if g.a(i,'kind') else None for i in range(5)]
    return o
def tap(s): return [way(s)]*2+[()]*2
def held(s=0,x=40,at=70,hits=24,kind=CRAWLER,rows=None,y=176,**k):
    "he has just dashed into somebody dazed and holds them up"
    g=yard(s,x,rows,**k); foe(g,0,kind,at,hits,y,45); o=play(g,tap(s)+[way(s)]*3)
    for _ in range(12):
        if g.r('carry'): break
        o+=play(g,[()])
    assert g.r('carry') and g.a(0,'state')==HELD,(NAME[kind],s,o[-1]); return g
def flat(o,k): return [q[k] for q in o]
SLASH=[('b',),('b',),()]
def swing(g,n,gap=()):
    "presses until the blade has swung `n` times and the last has landed or gone by"
    for i in range(n):
        c=g.r('cut_id')
        for f in range(60):
            play(g,[('b',) if f%2 else gap]) ; 
            if g.r('cut_id')!=c: break
    return play(g,[()]*8)

def stars_come_with_the_second_hit():
    "one hit: none. Two: about 40 frames, and it stays where it is. Three: 50. Nobody else's count, and never a tough one"
    for s in (0,1):
        for n,want in ((1,(0,0)),(2,(30,40)),(3,(38,50))):
            g=yard(s,40); foe(g,0,CRAWLER,64,200); swing(g,n); d=g.r('dazed'); assert want[0]<=d<=want[1],(s,n,d)
            if n==1: continue
            left=0; at=None
            while g.r('dazed'):
                play(g,[()]); left+=1; at=at or g.a(0,'x') if left==12 else at
                if left>12 and g.r('dazed')>1: assert g.a(0,'x')==at and g.a(0,'open'),(left,at,g.a(0,'x'))
            assert d-1<=left<=d+1,(d,left); g.calm.clear(); g.a(0,'rest',0); play(g,[()]*50); assert g.a(0,'kind') and not g.a(0,'open')
        for t in TOUGH:
            g=yard(s,40); foe(g,0,K[t],64,240); swing(g,3); assert not g.r('dazed'),t
    print('    tough ones without stars:',*TOUGH)
def a_clash_dazes_anybody():
    for kind in (CRAWLER,BRUTE):
        g=yard(0,40); foe(g,0,kind,68,200,calm=0); g.a(0,'state',2); g.a(0,'wait',10); play(g,[('b',)]*3); play(g,[()]*8); assert 20<g.r('dazed')<=40 and g.a(0,'state')==4,(NAME[kind],g.r('dazed'),g.a(0,'state'))
def an_up_slash_dazes_who_it_lifts():
    for s in (0,1):
        g=yard(s,40); foe(g,0,FLY,46,100,y=150); play(g,[('up',),('up','b'),('up','b')]+[()]*10); assert 30<g.r('dazed')<=50,(g.r('dazed'),g.a(0,'hits'))
def _blade(a):
    b,name,s,d=a; HP=dict(crawler=24,hopper=20,charger=24); g=arms.equip(b,s); g.goto(LAST,40,176,exits=(255,255,0,0)); g.clear()
    for n,v in dict(waves=0,ambush=0,abilities=0,layout=0,glow=0,px=ledge.side(60,s),py=176,dir=s,face=s,dash_rest=0).items(): g.w(n,v)
    for y in range(1,14):
        for x in range(16): g.w('cells',0x80 if y>=12 else 0,y*16+x)
    g.s=s; g.calm=set(); g.step(4); assert g.r('blade')==b; foe(g,0,K[name],60+d,HP[name]); n=0
    while not g.r('dazed') and n<3 and g.a(0,'state')<FLUNG: swing(g,1); n+=1
    for k in tap(s)+[way(s)]*22:
        play(g,[k])
        if g.r('carry'): return a,n
    return a,0
def every_blade_can_catch_everybody_of_the_first_area():
    "ordinary health: hits until there are stars, for a crawler, a hopper and a charger"
    for b in range(8):
        got=[_blade((b,n,s,d))[1] for n in ('crawler','hopper','charger') for s in (0,1) for d in (18,26)]; print('    blade',b,'stars after',sorted(set(got))); assert 0 not in got,(b,got)
def _track(s,keys,stars,x=40,at=70,hits=200,**k):
    g=yard(s,x,**k); foe(g,0,CRAWLER,at,hits,stars=stars)
    if not stars: g.clear(); g.step(1)
    return g,play(g,keys)
def the_scoop_costs_nothing():
    "he moves exactly as he would have with nobody there, through a dash, a leap, jumps and a run, and never stops"
    for s in (0,1):
        w=way(s); j=w+('a',)
        for name,keys in dict(tap=tap(s)+[w]*3+[()]*40,hold=tap(s)+[w]*60,leap=tap(s)+[w]*4+[j]*14+[w]*40,twice=tap(s)+[w]*4+[j]*12+[w]*8+[j]*12+[w]*30,dash=tap(s)+[w]*14+[()]*4+[w]*2+[()]*2+[w]*30).items():
            a,b=(_track(s,keys,d) for d in (45,0)); assert a[1][-1]['carry'] or max(flat(a[1],'carry'))>20,name
            for n in ('px','py','dash_time'): assert flat(a[1],n)==flat(b[1],n),(s,name,n,flat(a[1],n),flat(b[1],n))
            assert not any(flat(a[1],'stop')),name
def in_the_air_too():
    for s in (0,1):
        for up in (0,1):                                                    # a dash up there, or the leap out of one
            g=yard(s,40); foe(g,0,FLY,96,40,y=146,stars=60); w=way(s)
            keys=[('a',)]*14+tap(s)+[w]*20 if up else tap(s)+[w]*6+[w+('a',)]*12+[w]*12
            if up: g.a(0,'x',ledge.side(66,s))
            o=play(g,keys); i=next((i for i,q in enumerate(o) if q['carry']),None); assert i is not None,(s,up,[(q['px'],q['py'],q['foes'][0]) for q in o]); assert not o[i]['ground'],o[i]; assert g.r('carry_air') or g.r('ground')
def a_slash_goes_first():
    for s in (0,1):
        for late in range(0,4):
            g=yard(s,40); foe(g,0,CRAWLER,84,200,stars=45); o=play(g,tap(s)+[way(s)]*late+[way(s)+('b',)]*2+[()]*6); assert not any(flat(o,'carry')) and any(flat(o,'cut')),(s,late)
def only_towards_it():
    "after two hits he dashes away, or stands on it and dashes: nobody is picked up"
    for s in (0,1):
        for d in (4,8,14,20,26):
            g=yard(s,80); foe(g,0,CRAWLER,80+d,200); swing(g,2); assert g.r('dazed'); g.a(0,'x',ledge.side(80+d,s)); o=play(g,tap(1-s)+[way(1-s)]*20); assert any(flat(o,'dash_time')) and not any(flat(o,'carry')),(s,d)
        g=yard(s,60); foe(g,0,CRAWLER,80,200,stars=45); o=play(g,[way(s)]*30); assert not any(flat(o,'carry')),'a run'
def ninety_frames_then_it_flies():
    for s in (0,1):
        for jump in (0,1):
            g=held(s); n=g.r('carry'); o=play(g,[('a',)*jump if i%40<12 else () for i in range(110)]); c=flat(o,'carry'); assert 85<=max(c)<=91,max(c); i=c.index(max(c)); assert o[i+1]['hurled'] and o[i+1]['foes'][0][3]==HURLED
def his_hands_are_full():
    "no slash, no shot, no roll, no healing. The rest is as ever: run, jump, second jump, dash, wall"
    for s in (0,1):
        g=held(s,masks=2); g.w('glow',9); g.w('masks',2); n=g.r('cut_id'); play(g,[('down','a')]*3+[('down',)]*3); assert not g.r('roll_time') and g.r('carry')
        o=play(g,[('down','b')]*2+[('b',)]*40); assert g.r('cut_id')==n and g.r('embers')==0 and g.r('kindle')==0 and g.r('masks')==2 and g.r('glow')==9,(g.r('cut_id')-n,g.r('embers'),g.r('glow')); assert any(flat(o,'throw_time')) and not g.r('carry')
        g=held(s,60,90,rows={y:'............####' for y in range(1,12)},abilities=255); w=way(s); o=play(g,[w+('a',)]*14+[w]*20); seen=set(flat(o,'anim')); assert g.r('carry'),o[-1]
        o+=play(g,[w,w+('a',),w+('a',)]+[way(1-s)+('a',)]*8); assert g.r('carry') and o[-1]['vy']>127,('wall',o[-1])
        seen|=set(flat(o,'anim')); assert {'scoop','aloft'}&seen and not seen&{'rise','top','fall','flip','wings','run','idle'},seen
def it_takes_one_blow_for_him():
    for s in (0,1):
        g=held(s); play(g,[()]*24); g.calm.clear(); g.w('inv',0); g.put(1,CRAWLER,g.r('px'),176,24,0); o=play(g,[()]*30,safe=0); assert flat(o,'masks')==[4]*30 and not any(flat(o,'stagger')),flat(o,'masks'); assert not o[-1]['carry'] and not o[-1]['hurled'] and g.a(0,'state')!=HELD
        play(g,[()]*90,safe=0); g.put(1,CRAWLER,g.r('px'),176,24,0); play(g,[()]*8,safe=0); assert g.r('masks')<4,'the next one is his'
def spikes_take_it_from_him():
    for s in (0,1):
        g=held(s,40,60,rows={11:'......^^^^......',12:'######^^^^######'}); g.w('inv',0); o=play(g,[way(s)]*70,safe=0); assert g.r('masks')<4 and not g.r('carry') and any(flat(o,'carry')) and not g.r('hurled'),(flat(o,'masks'),flat(o,'carry')); play(g,[()]*60); assert g.a(0,'kind') in (0,WEAPON)
def into_the_smoke():
    "a body thrown into it, or held in it, still comes to its end"
    for how in ((),('left',)):
        g=chase(CHASES[1]); still(g); g.s=0; g.calm=set(); g.w('px',110); g.w('py',96); g.w('smoke_wait',255); g.w('smoke_x',60); g.w('dir',1); g.w('face',1); g.step(2); i=next(i for i in range(12) if not g.a(i,'kind')); g.w('abilities',1); g.put(i,CRAWLER,86,g.r('py'),24,1); g.step(1); g.w('dazed',45,i); g.a(i,'open',45); o=play(g,tap(1)+[('left',)]*3)
        while not g.r('carry') and len(o)<30: o+=play(g,[()])
        assert g.r('carry'); g.w('smoke_x',90); play(g,[how+('b',)]*2+[()]*60 if how else [()]*120); assert not g.r('carry') and not g.r('hurled') and g.a(i,'state')<HELD
def the_other_buttons():
    g=held(0); g.w('layout',1); g.step(1); o=play(g,[('a',)]*2+[()]*20); assert any(flat(o,'hurled')),'the other layout throws with its slash'
def flight(s=0,keys=(),crowd=((CRAWLER,140),(CRAWLER,156),(CRAWLER,172)),hits=200,before=(),n=60,x=40,**k):
    g=held(s,x,x+26,hits=k.pop('body',24),**k)
    for i,q in enumerate(crowd): foe(g,i+1,q[0],q[1],q[3] if len(q)>3 else hits,q[2] if len(q)>2 else 176)
    o=play(g,list(before)); o+=play(g,[tuple(keys)+('b',)]*2+[()]*n); return g,o
def straight_through_them_all():
    "each is hit once. One freeze and one shake, both on the first"
    for s in (0,1):
        g,o=flight(s); lost=[200-next((q['foes'][i][2] for q in o if q['foes'][i][2]<200),200) for i in (1,2,3)]; assert o[-1]['hurl_n']==3 or max(flat(o,'hurl_n'))==3,flat(o,'hurl_n'); assert len(set(lost))==1 and lost[0],lost
        st=flat(o,'stop'); starts=[i for i in range(1,len(st)) if st[i]>st[i-1]]; assert len(starts)==1 and max(st)<=5,st; sh=flat(o,'shake'); assert len([i for i in range(1,len(sh)) if sh[i]>sh[i-1]])==1 and max(sh)<=6,sh
        fl=[q['foes'][0][0] for q in o if q['foes'][0] and q['foes'][0][3]==HURLED and not q['stop']]; d=[abs(b-a) for a,b in zip(fl,fl[1:])]; assert set(d[1:-1])<={6,0} and d.count(6)>8,d
    a=lost[0]
    g=yard(0,40); foe(g,0,CRAWLER,64,200); swing(g,3); third=200-g.a(0,'hits')-16; print('    each loses',a,'- a third hit takes',third); assert 1.7*third<=a<=2.4*third
def out_of_the_middle_of_a_crowd():
    "two hits, a dash into the first of a tight row and a throw, pressed soon or late: nobody touches him and all of them are hit"
    for s in (0,1):
        for gap in (14,20,30):
            for late in (0,3,10):
                g=yard(s,40); [foe(g,i,CRAWLER,64+gap*i,24) for i in range(4)]; swing(g,2); g.w('inv',0); g.w('masks',4); o=play(g,tap(s)+[way(s)]*2,safe=0)
                while not g.r('carry') and len(o)<30: o+=play(g,[()],safe=0)
                o+=play(g,[()]*late+[('b',)]*2+[()]*60,safe=0); assert max(flat(o,'hurl_n'))==3 and g.r('masks')==4 and not any(g.a(i,'kind')==CRAWLER for i in range(4)),(s,gap,late,flat(o,'hurl_n'),g.r('masks'))
def it_ends_at_somebody_tough():
    for s in (0,1):
        g,o=flight(s,crowd=((CRAWLER,140),(BRUTE,160),(CRAWLER,180))); l=[200-o[-1]['foes'][i][2] for i in (1,2,3)]; assert l[0] and l[1] and not l[2],l; assert not g.r('hurled')
def it_ends_at_a_wall():
    for s in (0,1):
        g,o=flight(s,crowd=(),rows={y:'..........######' for y in range(1,12)}); assert not g.r('hurled'); xs=[ledge.side(q['foes'][0][0],s) for q in o if q['foes'][0] and q['foes'][0][3]==HURLED]; assert 130<=max(xs)<=162,max(xs)
def up_down_and_at_his_feet():
    for s in (0,1):
        g,o=flight(s,('up',),crowd=((FLY,66,110,200),),x=40); xy=[q['foes'][0][:2] for q in o if q['foes'][0] and q['foes'][0][3]==HURLED]; assert len({x for x,_ in xy})==1 and min(y for _,y in xy)<100,xy
        g,o=flight(s,('down',),before=[('a',)]*16,crowd=((CRAWLER,66),)); xy=[q['foes'][0][:2] for q in o if q['foes'][0] and q['foes'][0][3]==HURLED]; assert len({x for x,_ in xy})==1 and max(y for _,y in xy)>140,xy; assert g.a(1,'hits')<200,'who is under him'
        g=held(s,60,86); play(g,[()]*24); p=ledge.side(g.r('px'),s); foe(g,1,CRAWLER,p+30,200); foe(g,2,CRAWLER,p-26,200); foe(g,3,CRAWLER,p+90,200); a=[g.a(i,'x') for i in (1,2,3)]; o=play(g,[('down','b')]*2+[()]*40); b=[g.a(i,'x') for i in (1,2,3)]; h=[200-g.a(i,'hits') for i in (1,2,3)]
        assert h[0] and h[1] and not h[2] and (b[0]>a[0])!=bool(s) and (b[1]<a[1])!=bool(s),(s,a,b,h); assert not any(q['foes'][0] and q['foes'][0][3]==HURLED for q in o[10:])
def from_the_air_it_comes_down_to_them():
    for s in (0,1):
        for rise in (8,14,18):
            g,o=flight(s,before=[('a',)]*rise,crowd=((CRAWLER,160),(CRAWLER,176),(CRAWLER,192)),n=70); assert max(flat(o,'hurl_n'))>=2,(s,rise,flat(o,'hurl_n'))
def alone_it_costs_little():
    "nobody there: the body loses about a plain hit, lives if it had more, and stands on rock again"
    for s in (0,1):
        for keys in ((),('up',),('down',)):
            for hits in (100,8):
                g,o=flight(s,keys,crowd=(),body=hits,n=120); alive=g.a(0,'kind')==CRAWLER
                if hits==100: assert alive and 100-g.a(0,'hits')<=16 and g.a(0,'state')<4 and g.a(0,'y')==176,(s,keys,g.a(0,'hits'),g.a(0,'state'),g.a(0,'y'))
                else: assert not alive,(s,keys,hits,g.a(0,'hits'))
def everybody_can_be_caught():
    "every light creature: held, carried, thrown into two others, and gone"
    for i,n in enumerate(LIGHT):
        s=i&1; g=held(s,kind=K[n],hits=12); play(g,[()]*20); p=ledge.side(g.r('px'),s); foe(g,1,CRAWLER,p+50,200); foe(g,2,CRAWLER,p+66,200); o=play(g,SLASH+[()]*110); assert max(flat(o,'hurl_n'))==2,(n,flat(o,'hurl_n')); assert g.a(0,'kind') in (0,WEAPON) and not g.r('hurled') and not g.r('carry'),(n,g.a(0,'kind'),g.a(0,'state'))
    for n in TOUGH[:1]+TOUGH[2:3]:
        g=held(0,kind=K[n],hits=12); o=play(g,SLASH+[()]*100); assert not g.r('hurled'),n
    print('    ',*LIGHT)
def the_last_of_a_fight():
    "the doors wait for the one in his hands, and open once it's gone. The next wave comes too"
    for waves in (1,2):
        for how in ('throw','wait'):
            g=held(0,hits=8); g.w('ambush',1); g.w('waves',waves); play(g,[()]*30); assert g.r('ambush') and g.r('waves')==waves,'open too early'
            play(g,SLASH if how=='throw' else [()]*100); play(g,[()]*160); w=g.r('waves'); assert (w<waves) and not g.r('hurled'),(waves,how,w,g.r('ambush'))
def nobody_goes_through_a_door():
    "one of the run's own doors: a body in his hands is thrown before he gets there, both ways"
    for a in (0,1,2):
        g=G(boot=150); g.walk(a); g.clear(); g.w('waves',0); g.w('ambush',0); g.w('abilities',1); g.w('inv',255); g.step(2); rr,b,r=g.r('room_right'),g.r('room_bottom'),g.r('room'); y=next(y for y in range(b,0,-16) if g.p.memory[0xC700+(y&0xF0)+(rr>>4)]<0x80)
        g.s=0; g.calm=set(); g.w('px',rr-20); g.w('py',y); g.w('vy',0); g.step(4); g.put(0,CRAWLER,rr-10,y,24,1); g.step(1); g.w('dazed',45); g.a(0,'open',45); g.w('carry',0); o=play(g,tap(0)+[('right',)]*60)
        assert any(flat(o,'carry')) and g.r('room')!=r,(a,g.r('room'),r,flat(o,'px')); assert not g.r('carry') and not g.r('hurled') and not g.r('throw_time') and not any(g.r('dazed',i) for i in range(12))
def dying_and_the_pause():
    g=held(0); play(g,[('start',)]*2+[()]*20); c=g.r('carry'); play(g,[()]*20); assert g.r('carry')==c,'the pause holds it'; play(g,[('start',)]*2+[()]*30); assert g.r('carry')>c; o=play(g,SLASH+[()]*40); assert any(flat(o,'hurled')) and not g.r('hurled')
    g=held(0); g.w('masks',1); g.w('inv',0); g.w('smoulder',0); play(g,[()]*24); g.w('inv',0); g.calm.clear(); g.put(1,CRAWLER,g.r('px'),176,24,0); play(g,[()]*20,safe=0); assert g.r('masks')==1 and not g.r('carry') and not g.r('asleep')
def the_two_names():
    "STRIKE for two in one throw, ALLEY OOP for a catch and a throw that lands before he does"
    has=lambda g:((g.r('power_book',2)>>7),(g.r('run_version')>>3)&1)
    g,o=flight(crowd=((CRAWLER,150),)); assert has(g)==(0,0),has(g)
    g,o=flight(); assert has(g)==(1,0),has(g)
    g=yard(0,40); foe(g,0,FLY,66,24,y=146,stars=60); foe(g,1,FLY,120,200,y=140); o=play(g,[('a',)]*14+tap(0)+[('right',)]*3)
    while not g.r('carry') and len(o)<40: o+=play(g,[('right',)])
    o+=play(g,[('right','b')]*2+[()]*50); assert g.r('hurl_n')>=1 and has(g)[1]==1,(has(g),flat(o,'carry'),flat(o,'hurl_n'),[(q['px'],q['py'],q['foes']) for q in o[20:44]])
def _boss(hp,x=190):
    "Rootwell's, with somebody in his hands in front of it"
    g=G(boot=150); g.crossing(1); g.goto(YARD,20,144)
    for n,v in dict(run_novice=0,masks=4,px=60,py=144,abilities=1).items(): g.w(n,v)
    g.step(4); assert g.r('boss_phase')==2; g.w('boss_hp',hp); g.s=0; g.calm=set(); g.w('px',x-50); g.w('py',144); g.w('inv',250); g.step(1); i=next(i for i in range(12) if not g.a(i,'kind')); g.put(i,CRAWLER,x-26,144,24,1); g.step(1); g.w('dazed',45,i); g.a(i,'open',45)
    o=play(g,tap(0)+[('right',)]*3)
    while not g.r('carry') and len(o)<30: o+=play(g,[()])
    assert g.r('carry'); play(g,[()]*8); return g,i
def a_boss_takes_it_like_a_strong_hit():
    "it bursts on a soft part for two finishers, an eighth of the first one's health, and may be the last blow like any other"
    for hp,left in ((60*Q,52*Q),(34*Q,26*Q),(20,0)):
        g,i=_boss(hp); o=play(g,[('a',)]*10+[('b',)]*2+[()]*60); assert g.r('boss_hp')==left and not g.r('hurled') and g.r('boss_phase')==(2 if left else 3),(hp,g.r('boss_hp'),g.r('boss_phase')); assert g.r('boss_low')==(left<=30*Q and left>0) or not left
        if not left:
            for _ in range(400):
                play(g,[()])
                if g.r('boss_phase')==0: break
            assert g.r('boss_phase')==0 and g.find(WEAPON)
    # Its end, with somebody still in his hands.
    g,i=_boss(8); c=g.r('carry'); g.w('boss_hp',0); play(g,[()]*300); assert not g.r('carry') and not g.r('hurled') and g.r('boss_phase') in (0,2,3)
def _lines(g):
    oam=[bytes(g.p.memory[0xFE00+i*4:0xFE04+i*4]) for i in range(40)]; line=[0]*144; part={}
    for y,x,t,c in oam:
        if not 0<y<160: continue
        who=t//8 if t<96 and not c&8 else None
        for q in range(max(0,y-16),min(144,y)):
            line[q]+=1
            if who is not None and 0<x<168: p=part.setdefault(who,[0,0]); p[1]+=1; p[0]+=line[q]<=10
    return {w for w,p in part.items() if p[0]<p[1]}
def a_crowd_stays_whole_and_on_time():
    "through five of them, both sides, on the ground and out of the air: no late frame, and nobody cut for more than two in a row"
    for s in (0,1):
        for jump in (0,12):
            g=held(s,40,66,abilities=255); foes=[foe(g,i,CRAWLER,110+i*16,200) for i in range(1,6)]; worst=[0]
            def end(_): worst[0]=max(worst[0],(g.p.memory[0xFF44]-144)%154)
            g.p.hook_register(BANK['wait_frame'],SYM['wait_frame'],end,None); l,t=g.logic,g.t; run={}; most=0; at=[]
            for f,k in enumerate([('a',)]*jump+[way(s)]*8+[way(s)+('b',)]*2+[way(s)]*50):
                play(g,[k]); cut=_lines(g); run={w:run.get(w,0)+1 for w in cut}; at.append(max(run.values(),default=0)); most=max(most,at[-1])
            late=(g.t-t)-(g.logic-l); print('    ',s,jump,'late',late,'ends at line',worst[0],'cut in a row',most,''.join(str(min(a,9)) for a in at)); assert late==0 and worst[0]<150 and most<=2
def the_stack_has_room():
    deep=[]
    for aim in ((),('up',),('down',)):
        g=held(0,40,66)
        for a in range(0xFF8C,0xFFC8): g.p.memory[a]=0xA5
        [foe(g,i,CRAWLER,110+i*14,24) for i in range(1,5)]; play(g,[aim+('b',)]*2+[()]*90); deep.append(next(a for a in range(0xFF8C,0xFFFE) if g.p.memory[a]!=0xA5)-0xFF8C)
    print('    bytes to spare',deep); assert min(deep)>16
def no_accidents():
    "a body that is dead already isn't caught, nor is anybody while one is up or flying"
    g=yard(0,40); foe(g,0,CRAWLER,64,8); swing(g,1); o=play(g,tap(0)+[('right',)]*20); assert not any(flat(o,'carry'))
    g=held(0); foe(g,1,CRAWLER,110,24,stars=50); o=play(g,tap(0)+[('right',)]*14); assert g.a(1,'state')<HELD and g.a(0,'state')==HELD
T=[f for n,f in list(globals().items()) if callable(f) and getattr(f,'__module__','')==__name__ and f.__code__.co_argcount==0]
def go(i):
    import io,contextlib,traceback; o=io.StringIO()
    with contextlib.redirect_stdout(o):
        try: T[i](); r='PASS'
        except Exception: r='FAIL '+traceback.format_exc()[-700:]
    return T[i].__name__,r,o.getvalue()
if __name__=='__main__':
    from multiprocessing import Pool
    only=[i for i,t in enumerate(T) if t.__name__ in sys.argv[1:]] or range(len(T)); bad=0
    with Pool(int(os.environ.get('JOBS',2))) as p:
        for n,r,o in p.imap(go,only): print(r[:4],n,r[5:]); print(o,end='',flush=True); bad+=r!='PASS'
    print('failed:',bad); sys.exit(bad>0)
