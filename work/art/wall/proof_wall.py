"""The wall moves' drawings on the real ROM. WORK="$(git rev-parse --show-toplevel)" python proof_wall.py"""
from film import *
from collections import Counter
# two bare walls, so that every move can be played both ways round
SHAFT={y:'#..............#' for y in range(1,12)}
BARE=dict(slide=(196,70,0,[(R,60),(RA,14),(L,40)]),climb=(34,90,2,[(L,30),(LA,14),(L,22),(LA,14),(L,22)]))
ROW=int(re.search(r'name: "scrape", first: (\d+)',open(os.environ['WORK']+'/knight_hero.blood').read())[1])
def play(g,keys,look=lambda g: None):
    out=[]
    for hold,n in keys:
        g.hold(*hold)
        for _ in range(n): g.w('inv',0); g.step(1); out.append((AN[g.r('anim_now')],g.r('anim_at')+g.r('anim_at',1)*256,look(g)))
    return out
def on_wall(left=False,slide=30):
    g=room(SHAFT,34 if left else 196,70); side=('left',) if left else ('right',); play(g,[(side,24)])
    while not g.r('grip'): play(g,[(side,1)])
    play(g,[(side,slide)]); return g,side
def spots(g): return [(g.p.memory[0xFE00+i*4],g.p.memory[0xFE01+i*4]) for i in range(40)]
def most_on_a_line(g):
    l=Counter(q for y,x in spots(g) if 0<x<168 for q in range(max(0,y-16),min(144,y))); return max(l.values(),default=0)
def no_picture_stays():
    "a new drawing at least every three frames, whichever way he goes"
    for left in (0,1):
        for m,(x,y,gifts,keys) in BARE.items():
            turn=lambda k: tuple({'left':'right','right':'left'}.get(b,b) for b in k)
            log=play(room(SHAFT,240-x if left else x,y,gifts),[(turn(k) if left else k,n) for k,n in keys]); run=Counter(); last=None; n=0; seen={}
            for a,at,_ in log:
                n=n+1 if at==last else 1; last=at
                if a in ('grip','cling','kick_off','pull_up'): run[a]=max(run[a],n); seen.setdefault(a,set()).add(at)
            print('   ',m,'mirrored' if left else '',dict(run),'drawings',{a:len(s) for a,s in seen.items()}); assert max(run.values())<=3
def the_kick_shows_at_once():
    for left in (0,1):
        for slide in (1,5,30):
            g,side=on_wall(left,slide); y=g.r('py'); log=play(g,[((side[0],'a'),4)],lambda g: g.r('py')); i=[a for a,_,_ in log].index('kick_off'); print('   ',side[0],'after',slide,'frames: shown on frame',i,'heights',[q for _,_,q in log]); assert log[i][2]<=log[max(0,i-1)][2] and i<=1
def dust_ends_with_the_slide():
    "what he scrapes off goes round while he slides, and stops on the frame he does anything else"
    for left in (0,1):
        for name,keys in dict(kick=lambda s:[((s[0],'a'),6)],let_go=lambda s:[(N,6)],slash=lambda s:[((s[0],'b'),6)]).items():
            g,side=on_wall(left,50); assert ROW<=g.r('kick_row')<ROW+6 and g.r('kick_left')
            for a,_,(row,left_) in play(g,keys(side),lambda g:(g.r('kick_row'),g.r('kick_left'))): assert a=='cling' or not (left_ and ROW<=row<ROW+6),(name,a,row)
            print('   ',side[0],name,a)
def anything_cuts_the_pull_up():
    for name,k in dict(jump=('right','a'),slash=('b',),roll=('down','a')).items():
        rows,x,y,gifts,keys=MOVES['up']; g=room(rows,x,y,gifts); play(g,keys[:2])
        while AN[g.r('anim_now')]!='pull_up': play(g,[(R,1)])
        play(g,[(R,2)]); log=[a for a,_,_ in play(g,[(k,4)])]; print('   ',name,log); assert log[1]!='pull_up',log
def few_enough_sprites():
    worst=Counter(); all_=0
    for m,(rows,x,y,gifts,keys) in MOVES.items():
        for a,_,(n,k) in play(room(rows,x,y,gifts),keys,lambda g:(most_on_a_line(g),sum(0<y<160 for y,_ in spots(g)))): worst[a]=max(worst[a],n); all_=max(all_,k)
    print('    most on a line',{k:v for k,v in worst.most_common() if k in ('grip','cling','kick_off','pull_up')},'on the screen',all_); assert max(worst.values())<=8 and all_<=40
bad=0
for f in (no_picture_stays,the_kick_shows_at_once,dust_ends_with_the_slide,anything_cuts_the_pull_up,few_enough_sprites):
    try: f(); print('PASS',f.__name__)
    except Exception as e: bad+=1; print('FAIL',f.__name__,repr(e))
print('failed:',bad)
