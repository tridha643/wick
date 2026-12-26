"""answer.py [name] : each creature beaten by its own answer, with real buttons and no protection"""
import sys; WANT=sys.argv[1:]; sys.argv=['x','0','99999']
exec(open('dodge.py').read().split("for n,side in")[0])
T=[]
def test(f): T.append(f); return f
def hits(g): return g.a(0,'hits')
def until(g,want,limit=400,safe=False,also=None):
    want=want if isinstance(want,tuple) else (want,)
    for f in range(limit):
        if safe: g.w('inv',9)
        g.step(1)
        if g.a(0,'state') in want or also and also(): return f
    raise AssertionError(f'never {want}, is {state(g)}')
def go(n,d,h=None,rest=0):
    g=start(n,abs(d),1 if d>0 else -1); 
    if h: g.a(0,'hits',h)
    if rest: g.a(0,'state',7 if 'dropper' in n else 0); g.a(0,'rest',rest); g.a(0,'open',0)
    g.step(1); return g
def roll(g,k): g.hold(k,'down','a'); g.step(3); g.hold(); 
def slash(g,*k): g.hold('b',*k); g.step(3); g.hold(*k); g.step(1); g.hold()
def chase(g,reach=26,limit=60):
    "runs up to it and slashes until its strength changes; how many frames that took"
    h=hits(g); k=g.a(0,'kind')
    for f in range(limit):
        dx=g.a(0,'x')-g.r('px'); key='right' if dx>0 else 'left'
        if abs(dx)>90 and f%40==0: g.hold(key,'down','a'); g.step(3); g.hold(key)
        if abs(dx)>reach: g.hold(key); g.step(1)
        else: g.hold(key); g.step(1); g.hold(key,'b'); g.step(3); g.hold(); g.step(5)
        if g.a(0,'kind')!=k or hits(g)!=h or g.a(0,'state') in(5,6): return f
    raise AssertionError(f'could not reach it: {state(g)} hero {g.r("px"),g.r("py")}')
def dead(g): return g.a(0,'kind')==0 or g.a(0,'state') in (5,6)
def ok(c,*w): assert c,w
def unhurt(g): ok(g.r('masks')==4,'hurt')
@test
def crawler():
    g=go('crawler',30,4); until(g,1); g.step(22); roll(g,'right'); until(g,3); chase(g); unhurt(g); return 'rolled through, struck while tired'
@test
def fly():
    g=go('fly',40,12); until(g,1); g.step(23); roll(g,'right'); until(g,3); chase(g); unhurt(g)
    return 'rolled through the dive, struck on landing'
@test
def lit_wisp():
    g=go('lit_wisp',50,12); until(g,1); g.step(19); roll(g,'right'); until(g,3); chase(g); unhurt(g)
    return 'rolled through, caught it after the rush'
@test
def hopper():
    g=go('hopper',45,4); until(g,2); g.step(8); roll(g,'right'); until(g,3); f=chase(g); unhurt(g); return f'rolled under, struck after {f}'
@test
def tough_hopper():
    g=go('tough_hopper',45,20); until(g,2); g.step(28); roll(g,'right'); until(g,3); f=chase(g); unhurt(g); return f'rolled as it fell, struck after {f}'
@test
def charger():
    g=go('charger',60,6); until(g,2); g.step(8); roll(g,'right'); until(g,4); ok(g.a(0,'open')>40,'open'); f=chase(g,limit=120); g.step(3); unhurt(g); ok(dead(g),'finisher',state(g)); return f'broke open on the wall; one slash finished it after {f} frames'
@test
def tough_charger():
    g=go('tough_charger',60,20); until(g,2); g.step(8); roll(g,'right'); until(g,1); until(g,2); 
    while abs(g.a(0,'x')-g.r('px'))>34: g.step(1)
    roll(g,'right' if g.a(0,'x')>g.r('px') else 'left'); until(g,4); f=chase(g,limit=70); unhurt(g); return f'broke on the second wall, struck after {f}, left {hits(g)}, state {g.a(0,"state")}'
@test
def spitter():
    windows=[]
    for side,key in ((1,'right'),(-1,'left')):
        g=go('spitter',side*60,4); until(g,2); s=save(g); good=[]
        g.step(60); ok(g.r('masks')<4,'lob missed a stationary target')
        for at in range(40):
            load(g,s); g.step(at); slash(g,key); g.step(45)
            good.append((hits(g)<4 or dead(g)) and g.r('masks')==4)
        size,first,last=spans(good,1)
        ok(size>=12,key,size)
        windows.append(f'{key} {size} frames ({first}-{last})')
    return ', '.join(windows)
@test
def ground_spring():
    for n,warn in (('dropper',18),('tough_dropper',26)):
        g=go(n,26)
        g.a(0,'state',0); g.a(0,'y',176); g.a(0,'rest',8)
        g.q.append((0xDD0D,0))
        until(g,1)
        ok(g.a(0,'wait')==warn,n,state(g),g.a(0,'wait'))
        ok(until(g,2)+1==warn,n,'early rush')
    return '18 frames on the ground, 26 for tough'
@test
def shield_bearer():
    g=go('shield_bearer',22,6,90); g.step(2); slash(g,'right'); g.step(4); ok(hits(g)==6,'front took it'); g.step(10)
    roll(g,'right'); g.step(16); ok(g.r('px')>g.a(0,'x'),'behind'); chase(g,22); h=hits(g); ok(h==2,'crit from behind',h); unhurt(g); return 'front rings, one slash from behind does 4'
@test
def shield_heavy():
    seen=False; g=go('shield_bearer',24,6,90)
    for i in range(40):
        g.a(0,'rest',90); g.hold('b','right') if i%4==0 else g.hold('right'); g.step(3)
        if g.a(0,'open')>30: seen=True; break
    ok(seen,'the last swing opened nothing',hits(g)); return f'last swing of the chain knocks the shield away, state {g.a(0,"state")}'
@test
def tough_shield_bearer():
    g=go('tough_shield_bearer',28,18); until(g,1); g.step(20); roll(g,'right'); until(g,1,safe=False); g.step(20); 
    k='right' if g.a(0,'x')>g.r('px') else 'left'; roll(g,k) if abs(g.a(0,'x')-g.r('px'))<50 else None; until(g,3); f=chase(g); unhurt(g); return f'waited for the second stab, struck after {f}'
@test
def wisp():
    g=go('wisp',50,4,90); g.a(0,'x',134); g.step(3); x=g.a(0,'x'); slash(g,'right'); g.step(8); ok(hits(g)==4,'slipped',hits(g)); ok(g.a(0,'x')>x+12,'back',x,g.a(0,'x')); 
    g=go('wisp',50,4); until(g,2); g.step(4); roll(g,'right'); until(g,3); f=chase(g,limit=70); unhurt(g); return f'slips back from the first swing; struck {f} frames after its rush'
@test
def diver():
    g=go('diver',4,4); until(g,1); g.step(14); roll(g,'right'); until(g,3); f=chase(g); unhurt(g); return f'stuck in the floor for {56-0}, struck after {f}'
@test
def lunger():
    g=go('lunger',34,4); until(g,2); g.step(8); roll(g,'right'); until(g,3); f=chase(g); unhurt(g); return f'struck after {f}'
@test
def dropper():
    g=go('dropper',4,4,90); until(g,7,safe=True); g.step(20); 
    ok(g.a(0,'y')>112,'let itself down',state(g)); g.w('px',84); g.w('inv',0); g.a(0,'x',112); g.a(0,'rest',90); g.step(2)
    # a jump and a slash through the thread
    g.hold('a','right'); g.step(9); g.hold('a','right','b'); g.step(3); g.hold('right'); g.step(14); g.hold()
    ok(g.a(0,'state')==4 or dead(g),'cut',state(g),(g.r('px'),g.r('py'))); return f'cut down: {state(g)}'
@test
def dropper_shot():
    g=go('dropper',4,4,90); until(g,7,safe=True); g.step(20); g.w('px',60); g.w('dir',0); g.w('face',0); g.a(0,'rest',90); g.a(0,'y',150); g.w('glow',9); g.w('embers',5); g.step(2); 
    ok(state(g)[0]==7,state(g))
    g.hold('a','b')
    until(g,4,36)
    ok(g.r('shots_n') and g.a(0,'open')==100,'no Spark cut',state(g))
    unhurt(g)
    return 'jumped and fired, cut down for 100 frames'
@test
def tough_dropper():
    g=go('tough_dropper',4,16); until(g,1); g.step(16); roll(g,'right'); until(g,3); f=chase(g); unhurt(g); until(g,7,300,safe=True); return f'struck after {f}, then climbs back up'
@test
def acolyte():
    g=go('acolyte',26,6,90); g.step(2); slash(g,'right'); until(g,7,12); ok(hits(g)==6,'rolled'); until(g,1,60); ok(g.a(0,'x')<g.r('px'),'the other side',state(g),g.r('px')); g.step(4); slash(g,'left'); g.step(3); ok(hits(g)<=2,'crit in its wind-up',hits(g)); unhurt(g); return f'rolled through, the held-back slash took {6-hits(g)}'
@test
def tough_acolyte():
    g=go('tough_acolyte',26,18,90); g.step(2); slash(g,'right'); until(g,7,12); until(g,1,80); side='right' if g.a(0,'x')>g.r('px') else 'left'; g.step(4); slash(g,side); g.step(3); h=hits(g); ok(h<=14,'crit',h); unhurt(g); return f'rolls twice, back {side}, took {18-h}'
@test
def gunner():
    g=go('gunner',50,40); until(g,1); g.step(30); g.hold('right','a'); g.step(20); g.hold('right'); until(g,3,80); h=hits(g); f=chase(g); unhurt(g); ok(h-hits(g)==4,'crit',h-hits(g)); return f'jumped the line, {h-hits(g)} a slash while it reloads'
@test
def gunner_slashed():
    g=go('gunner',60,40); until(g,1)
    returns=[]
    g.p.hook_register(BANK['throw_back'],SYM['throw_back'],lambda _:returns.append(f),None)
    for f in range(110):
        near=[1 for a in SHOTS if g.p.memory[a] and abs(g.p.memory[a+1]-g.r('px'))<34]
        if near and f%6<3: g.hold('right','b')
        else: g.hold()
        g.step(1)
    g.p.hook_deregister(BANK['throw_back'],SYM['throw_back'])
    ok(len(returns)>=2 and hits(g)<40,'returned bolts',returns,hits(g))
    unhurt(g); return f'{len(returns)} bolts returned, took {40-hits(g)}'
@test
def ringer():
    g=go('ringer',60,24); until(g,1); until(g,2); 
    for f in range(60):
        n=[1 for a in SHOTS if g.p.memory[a] and abs(g.p.memory[a+1]-g.r('px'))<30]
        if n: break
        g.step(1)
    g.hold('a','right'); g.step(16); g.hold('right'); g.step(12); f=chase(g,limit=80); unhurt(g); return f'jumped the wave, struck {f} later in state {g.a(0,"state")}'
@test
def brute():
    g=go('brute',30,20); until(g,1); g.step(22); roll(g,'right'); until(g,3); f=chase(g); unhurt(g); return f'through it, struck after {f}'
@test
def needle_fly():
    g=go('needle_fly',40,20); until(g,1); g.step(20); roll(g,'right'); until(g,1,120); g.step(20); k='right' if g.a(0,'x')>g.r('px') else 'left'; roll(g,k); until(g,3); f=chase(g,limit=90); unhurt(g); return f'after the second dart, struck after {f}'
failed=0
for f in T:
    if WANT and f.__name__ not in WANT: continue
    try: print('ok  ',f.__name__,'-',f())
    except AssertionError as x: failed+=1; print('FAIL',f.__name__,x)
if failed: sys.exit(1)
