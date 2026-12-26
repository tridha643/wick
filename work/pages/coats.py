"""Run feats, mirror, grant, wear separately on build/wick-knight.
For 'old', pass the path to a pre-outfit build (f59f72d) without .gbc.
"""
import os
import subprocess
import sys
from PIL import Image, ImageDraw

import pages as p
from klib import AMBUSH, BANK, BOSS, REST, SYM, WEAPON
from proofs import living, ram

NAMES = ['BLACK SUIT','PLAIN WAX','BEESWAX','BELL RINGER','MOTH CLOAK','BURNT OUT']
HINTS = ['', 'AMBUSH UNHARMED!','BANK 500 WAX','BEAT BELFRY BOSS',
         'BEAT MOTHWOOD BOSS','REACH THE SNUFFER']


def node(g, kind):
    # g.nodes() would itself visit the Snuffer and bank the purse.
    return next(i for i in range(16) if g.r('run_nodes',8*i)==kind)


def copies(g, mask, worn=0):
    assert (p.read(g,'run_outfits'),p.read(g,'outfit')) == (mask,worn)
    battery = ram(g)
    for start in (0,512):
        damaged = bytearray(battery)
        damaged[start] = 0
        h = p.title(bytes(damaged))
        result = (p.read(h,'run_outfits'),p.read(h,'outfit'))
        p.finish(h)
        assert result == (mask,worn), (start,result,mask,worn)


def ambush(opening, hurt):
    g = p.game(None if opening else 1)
    n = 4 if opening else node(g,AMBUSH)
    g.walk(n)
    g.w('px',60 if opening else (g.r('room_right')+16)//2)
    if opening:
        g.w('py',176)
    g.w('run_hurt_here',int(hurt))
    waves = set()
    for f in range(1200):
        g.w('inv',50)
        if g.r('ambush'):
            waves.add(g.r('waves'))
            assert g.r('run_outfits') == 1
        if waves and not g.r('ambush'):
            break
        if f%40==39:
            for i in living(g):
                g.a(i,'hits',0)
        g.step()
    assert waves and not g.r('ambush') and g.r('run_state',n)&2
    g.step(10)
    copies(g,1 if hurt else 3)
    p.finish(g)


def bank(g, wax):
    for i, digit in enumerate('0499'):
        g.w('run_banked',int(digit),i)
    g.w('wax',wax,3)


def feats():
    for opening in (False,True):
        for hurt in (False,True):
            ambush(opening,hurt)
    print('opening and regular ambush, clean and hurt')
    for extra in (0,1):
        g = p.game(1)
        bank(g,extra)
        g.walk(node(g,REST))
        assert g.wax('run_banked')==499+extra
        copies(g,5 if extra else 1)
        p.finish(g)
    print('banked 499 and 500')
    for area in range(1,6):
        g = p.game(area)
        assert g.r('run_outfits') == 1
        g.walk(node(g,BOSS))
        copies(g,33 if area==5 else 1)
        if area!=5:
            # End the death animation through the ordinary boss_over path.
            g.w('boss_phase',3)
            g.w('boss_wait',1)
            g.step(40)
            assert not g.r('boss_phase')
            copies(g,{2:9,4:17}.get(area,1))
        p.finish(g)
    print('five boss entries, four victories')
    g = p.game(1)
    bank(g,2)
    g.w('run_up',1,4)
    g.w('lost',1)
    p.wait_for(g,p.DEATH)
    g.step(18)
    copies(g,5)
    assert 'BEESWAX' in p.line(g,14), p.line(g,14)
    p.tap(g,'a',55)
    copies(g,5)
    p.finish(g)
    print('last deposit on death')


def saved(g):
    return bytes(g.p.memory[SYM['run_saved']:SYM['run_saved_end']] +
                 [p.read(g,'masks'),p.read(g,'glow')])


def old():
    # Give the old ROM its own symbol table and make a save with real inputs.
    env = dict(os.environ,ROM=os.path.abspath(sys.argv[2]),PYTHONPATH=str(p.ROOT/'work/engine/tools'))
    data = subprocess.check_output([sys.executable,'-c',"""
from klib import G
from proofs import ram
import sys
g=G(boot=160)
g.w('layout',1)
g.w('wax',7,3)
g.crossing(1)
sys.stdout.buffer.write(ram(g))
g.p.stop(False)
"""],env=env)
    g = p.title(data)
    assert p.read(g,'outfit') == 0 and p.read(g,'run_outfits') == 1
    p.tap(g,'a',64)
    assert (g.r('run_area'),g.r('layout'),g.wax(),g.r('outfit')) == (1,1,7,0)
    p.finish(g)
    print('pre-outfit Continue, Rootwell, layout 2, 7 wax, black suit')


def power(wear):
    g = p.game(None if wear else 5)
    if wear:
        g.w('run_outfits',9)
        g.crossing()
        p.visit(g,7)
        assert p.read(g,'pg_choice')==3
    cuts = []
    def write(_):
        cuts.append(bytes(g.p.memory[0xa000:0xc000]))
    g.p.hook_register(BANK['rx_poke'],SYM['rx_poke'],write,None)
    if wear:
        p.tap(g,'a',30)
    else:
        g.walk(node(g,BOSS))
    cuts.append(ram(g))
    p.finish(g)
    writes = SYM['run_save_bytes']+1
    assert len(cuts)==writes*2+1, len(cuts)

    def boot(data):
        h = p.title(data)
        state = saved(h)
        flags = tuple(p.read(h,k) for k in ('run_outfits','outfit','run_opened'))
        p.finish(h)
        return flags,state

    before,after,last = (boot(cuts[i]) for i in (0,writes,-1))
    assert before[0]==((9,0,1) if wear else (1,0,1)), before[0]
    assert after[0]==last[0]==((9,3,9) if wear else (33,0,1)), (after[0],last[0])
    for i,data in enumerate(cuts[1:-1],1):
        if i!=writes:
            assert boot(data)==(before if i<writes else after), i
    print(len(cuts)-1,'writes,',len(cuts),'boots',before[0],after[0])


def glass(g):
    p.beside(g,7)
    p.tap(g,'up',20)
    p.shot(g,p.MIRROR)


def colours(g, coat):
    pal = p.video(g)['colors'][64:]
    if p.page(g) is None:
        # BODY, HEAD, FIRE are in slots 0, 7, 3 on the play screen.
        pal = pal[:8]+pal[56:64]+pal[24:32]
    label = 'pg_title_'+str(coat)
    a = SYM[label]+64
    assert pal[:24] == bytes(g.p.memory[BANK[label],a:a+24]), (coat,pal.hex())


def change(g, key):
    # The flame animates independently. All pixels below it, including
    # the jacket and the text, must switch together in a single frame.
    def portrait():
        return g.p.screen.image.crop((0,40,160,144)).tobytes()
    before = portrait()
    seen = []
    g.p.button(key)
    for _ in range(6):
        g.step()
        seen.append(portrait())
    after = seen[-1]
    assert before!=after and seen.index(after)<=3
    assert seen==[before]*seen.index(after)+[after]*seen.count(after)


def check_glass(g, new):
    i, = p.gifts(g,7)
    tile = g.p.memory[0xdc04+16*i]
    a = 0x8000+16*tile
    source = SYM['pg_glass']
    m = g.p.memory
    assert tile < g.r('slot_end')
    assert m[0,a:a+64] == m[BANK['pg_glass'],source:source+64]
    # The glint is thirteen pixels to the right of the mirror.
    x = g.a(i,'x')+8
    sprites = [(m[k+1],m[k+2]) for k in range(0xfe00,0xfea0,4) if m[k]]
    assert (x,tile) in sprites and (x+8,tile+2) in sprites
    assert any(sx==x+13 for sx,_ in sprites)==new


def locked(layout):
    g = p.game()
    g.w('layout',layout)
    g.crossing()
    glass(g)
    for i in range(1,6):
        change(g,'right')
        p.centered_text(g,14,NAMES[i])
        p.centered_text(g,16,HINTS[i])
        assert p.line(g,11)[15:19]=='    '
        assert g.p.memory[1,0x9c00+14*32+(20-len(NAMES[i]))//2]==3
        if i==2:
            # The actual locked coat is dimmed in the glass.
            p.art_match(g,'mirror_2.png',(0,0,160,144),[(48,8,120,96)])
        assert not p.read(g,'pg_can_wear')
        p.shot(g,p.MIRROR,'Locked' if i==3 else None)
        p.tap(g,'a')
        p.shot(g,p.MIRROR)
        assert not p.read(g,'outfit') and p.read(g,'pg_choice')==i
    change(g,'right')
    assert p.read(g,'pg_choice')==0
    p.tap(g,'start',22)
    p.shot(g,None)
    assert g.r('run_outfits')==1 and not g.r('outfit')
    p.finish(g)


def unlocked(layout):
    g = p.game()
    g.w('layout',layout)
    g.w('run_outfits',63)
    g.w('run_up',1,7)
    g.w('run_up',1,2)
    g.w('run_found',255)
    g.w('run_found',255,1)
    g.crossing()
    g.w('run_opened',63)
    g.step(3)
    assert len(p.gifts(g,4))==2
    glass(g)
    change(g,'left')
    assert p.read(g,'pg_choice')==5
    p.tap(g,'b',20)
    p.shot(g,None)
    assert g.r('outfit')==0 and len(p.gifts(g,4))==2
    p.visit(g,4,1)
    p.tap(g,'b' if layout else 'a',20)
    assert len(g.find(WEAPON))==2 and len(p.gifts(g,7))==1
    choices = [g.a(i,'hits') for i in g.find(WEAPON)]
    assert choices==[g.r('run_offer',k) for k in range(2)]
    for i in range(6):
        glass(g)
        if i:
            change(g,'right')
        assert p.read(g,'pg_choice')==i and p.read(g,'pg_can_wear')==1<<i
        p.centered_text(g,14,NAMES[i])
        assert not p.line(g,16).strip()
        assert p.line(g,11)[15:19]==('WEAR' if i else '    ')
        assert g.p.memory[1,0x9c00+14*32+(20-len(NAMES[i]))//2]==1
        p.shot(g,p.MIRROR,NAMES[i])
        p.tap(g,'a',32)
        p.shot(g,None)
        assert [g.a(k,'hits') for k in g.find(WEAPON)]==choices
        assert g.r('outfit')==i
        colours(g,i)
        if i==1:
            glass(g)
            change(g,'left')
            p.art_match(g,'mirror.png',(0,0,160,144),[(73,8,88,36)])
            p.tap(g,'b',24)
        if i==3:
            copies(g,63,i)
    assert len({p.pictures[k].crop((48,30,112,100)).tobytes() for k in NAMES})==6
    p.visit(g,7) # also Select in the second layout
    change(g,'right')
    p.tap(g,'b',24)
    assert g.r('outfit')==5
    colours(g,5)
    data = ram(g)
    p.finish(g)
    g = p.title(data)
    colours(g,5)
    p.shot(g,p.TITLE)
    p.tap(g,'a',66)
    assert g.r('outfit')==5 and g.r('layout')==layout
    colours(g,5)
    g.w('lost',1)
    p.wait_for(g,p.DEATH)
    g.step(18)
    assert 'NEW' not in p.line(g,16)
    p.tap(g,'a',66)
    assert g.r('outfit')==5 and g.r('run_outfits')==63
    colours(g,5)
    p.finish(g)


def crossing():
    palettes = set()
    for lit in (0,2,6,14,30):
        g = p.game()
        g.w('lit',lit)
        g.w('run_nights',2)
        g.w('run_outfits',9)
        g.crossing()
        g.step(4)
        check_glass(g,True)
        palettes.add(p.video(g)['colors'][:64])
        glass(g)
        p.tap(g,'a',28)
        colours(g,3)
        p.tap(g,'start')
        p.shot(g,p.MAP)
        assert 'NORMAL NIGHT' in p.line(g,12)
        p.tap(g,'a')
        assert 'COLDER NIGHT' in p.line(g,12)
        p.tap(g,'b',12)
        assert (g.r('run_night'),g.r('outfit'),g.r('run_opened'))==(1,3,9)
        colours(g,3)
        p.finish(g)
    assert len(palettes)==5
    print('all five Crossing palettes and Colder night after changing coats')


def notices():
    g = p.game(2)
    g.walk(node(g,BOSS))
    g.w('boss_phase',3)
    g.w('boss_wait',1)
    g.step(40)
    g.w('lost',1)
    p.wait_for(g,p.DEATH)
    g.step(18)
    assert p.line(g,14).strip()=='NEW: BELL RINGER', p.line(g,14)
    p.shot(g,p.DEATH,'Death')
    p.tap(g,'a',66)
    check_glass(g,True)
    p.shot(g,None,'Crossing')
    glass(g)
    p.shot(g,p.MIRROR,'New')
    p.centered_text(g,14,'BELL RINGER')
    assert g.p.memory[1,0x9c00+14*32+4]==2
    p.tap(g,'b',24)
    assert g.r('run_opened')==9 and g.r('outfit')==0
    data = ram(g)
    p.finish(g)
    g = p.title(data)
    p.tap(g,'a',66)
    check_glass(g,False)
    p.shot(g,None,'Seen')
    glass(g)
    assert 'BLACK SUIT' in p.line(g,14)
    p.tap(g,'b',22)
    p.finish(g)

    g = p.win(4)
    p.wait_for(g,p.ENDING,3000)
    g.step(18)
    p.shot(g,p.ENDING,'Dawn')
    colours(g,4)
    assert p.line(g,14).strip()=='NEW      BURNT OUT', p.line(g,14)
    p.tap(g,'a',20)
    p.shot(g,p.CREDITS)
    p.tap(g,'start',120)
    assert g.r('outfit')==4
    colours(g,4)
    p.finish(g)


def mirror():
    for layout in range(2):
        locked(layout)
        unlocked(layout)
        print('layout',layout+1,'six choices, five locks, A, B, Start, both starting offers')
    crossing()
    notices()
    names = ['BELL RINGER','Locked','New','Crossing','Seen','Death',
             'BLACK SUIT','PLAIN WAX','BEESWAX','MOTH CLOAK','BURNT OUT','Dawn']
    sheet = Image.new('RGB',(516,680),'#181820')
    pen = ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        x,y = (i%3)*172+6,(i//3)*170+4
        pen.text((x,y),'Earned' if i==0 else name,fill='#f3d499')
        sheet.paste(p.pictures[name],(x,y+16))
    sheet.save(p.HERE/'mirror.png')


if __name__ == '__main__':
    {'mirror':mirror, 'feats':feats, 'old':old, 'grant':lambda:power(False), 'wear':lambda:power(True)}[sys.argv[1]]()
    print('stack',max(p.stacks,default=0),'VBlank lines',round(max(p.flips),3))
    assert max(p.stacks,default=0)<=24 and max(p.flips)<10
