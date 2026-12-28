"""PyBoy checks on the joined wick-knight ROM. Run each group separately."""
import io
import os
from pathlib import Path
import sys
from collections import Counter
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'work/engine/tools'))
os.environ.setdefault("WORK", str(ROOT))
from klib import G, BANK, SYM, REST, CHANDLER, BOSS, WEAPON, K, CRAWLER, BLADES
from proofs import node_of, ram

(MAP, ARMS, OILS, BOOK, CONTROLS, CARD, SHOP, FORGE, CHOOSE, CABINET, PRIZES,
 MIRROR, TITLE, DEATH, ENDING, TEMPER, SWAP, CREDITS) = range(18)
ALPHABET = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ,.'!?+-:/%()x<>"
pictures = {}
counts = Counter()
stacks, flips, turns = [], [], []


def read(g, key, offset=0):
    # The engine's end-of-frame cache doesn't advance inside a page.
    return g.p.memory[SYM[key] + offset]


def page(g):
    return read(g, 'pg_id') if read(g, 'page_up') else None


def line(g, y):
    a = 0x9C00 + y*32
    return ''.join(ALPHABET[v] if v < len(ALPHABET) else '_' for v in g.p.memory[0, a:a+20])


def centered_text(g, y, word):
    """Compare the visible tile bits to the font, including half-cell starts."""
    m = g.p.memory
    tiles = m[0,0x9c00+y*32:0x9c00+y*32+20]
    first = (160-len(word)*8)//2
    for i,c in enumerate(word):
        font = 0x9000+ALPHABET.index(c)*16
        x = first+i*8
        for r in range(8):
            bits = 0
            for t in tiles[x//8:x//8+2]:
                a = 0x9000 + (t if t<128 else t-256)*16
                bits = bits*256 + m[0,a+r*2+1]
            assert (bits >> (8-x%8)) & 255 == m[0,font+2*r+1], (word,i,y,r)


def gap(img, top, next_top, left=8, right=152):
    """Count clean scanlines, including the space inside the glyph cells."""
    def occupied(y):
        return any(img.getpixel((x,y))!=(0,8,16) for x in range(left,right))
    last = max(y for y in range(top,next_top) if occupied(y))
    first = min(y for y in range(next_top,next_top+8) if occupied(y))
    assert first-last-1>=3, (top,next_top,last,first)
    return first-last-1


def alignment(g, n, name):
    """Measure ROM pixels. Full-width paintings, ledges and arrows may bleed."""
    img = g.p.screen.image.convert('RGB')
    bg = (0,8,16)
    def bounds(y, x=0, end=20, rows=1):
        ink = [i for i in range(x*8,end*8)
               if any(img.getpixel((i,j)) != bg for j in range(y*8,(y+rows)*8))]
        return (min(ink),max(ink)) if ink else None

    def centered(y, x=1, end=19, rows=1):
        lo,hi = bounds(y,x,end,rows)
        # A five-pixel glyph on an eight-pixel grid has an odd ink width.
        assert abs(lo+hi-(8*(x+end)-1))<=2, (name,y,lo,hi)

    def edges(y,x=1,end=19):
        lo,hi = bounds(y,x,end)
        assert lo<=8*x+2 and hi>=8*end-4, (name,y,lo,hi)

    if n!=CREDITS:
        assert bounds(17) is None, (name,'bottom margin')
    start = {SHOP:6, TITLE:13, MIRROR:13, DEATH:11, ENDING:12,
             PRIZES:3}.get(n,3)
    if n!=CREDITS:
        for y in range(start,17):
            for x in (0,19):
                if n==ARMS and x==0 and 3<=y<=13 and read(g,'pg_choice')<4:
                    # Only a bracket sprite may extend into the left margin.
                    edge = bounds(y,0,1)
                    assert line(g,y)[0]==' ' and (not edge or edge[0]>=4)
                    continue
                if n==ARMS and x==19 and 10<=y<=13 and read(g,'pg_choice')==17:
                    edge = bounds(y,19)
                    assert line(g,y)[19]==' ' and (not edge or edge[1]<=155)
                    continue
                if n==SHOP and 5<=y<=8 and x==(0 if read(g,'pg_choice')==0 else 19):
                    assert line(g,y)[x]==' '
                    continue
                if n==CARD and y in (10,12) and x==0 and ' ' not in line(g,10)[:9]+line(g,10)[10:19]:
                    # Two names of nine letters need the margin to stay apart.
                    continue
                if bounds(y,x,x+1):
                    assert line(g,y)[x] in '<>', (name,'margin',x,y)
    if n in (MAP,ARMS,OILS,BOOK,CONTROLS,SHOP,CABINET,PRIZES,CHOOSE,SWAP,FORGE,TEMPER):
        edge = 6 if n in (CABINET,SHOP,ARMS,BOOK,CONTROLS) else 1
        centered(0,edge,20-edge,2)
    if n in (MAP,ARMS,OILS,BOOK,CONTROLS):
        count = 5 if read(g,'run_met')&1 else 4
        centers = list(range(80-(count-1)*8,81+(count-1)*8,16))
        active = n-int(count==4 and n>OILS)
        for i,x in enumerate(centers):
            assert bounds(2,x//8-1,x//8+1)==(x-2,x+1), (name,x)
            assert (img.getpixel((x,19))==(248,232,160))==(active==i), (name,x,i)
    if n in (BOOK,CONTROLS):
        gap(img,16,24)
    if n==BOOK:
        gap(img,0,8,8,48)
    if n==MAP:
        for r in (14,16):
            edges(r)
        if read(g,'pg_max')>=5:
            for x in range(1,17,3):
                assert bounds(3,x,x+2,10)==(8*x,8*x+15), (name,x)
        # The map ends on row 11 or, for a side room under a fork, 12.
        assert bounds(13) is None, (name,'map meets readout')
        gap(img, 112, 128, 8, 48)
        gap(img, 112, 128, 96, 152)
    if n==CARD:
        for r in (10,14,16):
            edges(r)
        assert bounds(1,1,7,6)==(8,55) and bounds(1,13,19,6)==(104,151)
        gap(img,48,80)
        if line(g,12).strip():
            gap(img,80,96)
            gap(img,96,112)
        gap(img,112,128)
    if n==CONTROLS:
        assert not bounds(4) and not bounds(5)
        assert gap(img,24,48,8,48)==17
        for r in range(6,17,2):
            edges(r,1,10)
            edges(r,11,19)
            if r!=16:
                for x in (8,88):
                    assert gap(img,r*8,(r+2)*8,x,x+32)==9
    if n==ARMS:
        assert bounds(14)[0]<=10, name
        gap(img,88,112)
        if read(g,'pg_item')!=255:
            assert bounds(16)[0]<=10, name
            gap(img,112,128)
            if read(g,'pg_item') in (read(g,'blade'),read(g,'ember')):
                assert 148<=bounds(14)[1]<=149, (name,bounds(14))
    if n in (OILS,CHOOSE,SWAP,FORGE,TEMPER):
        assert bounds(12)[0]<=10
        gap(img,72,96)
        if read(g,'pg_item')!=33:
            assert bounds(14)[0]<=10
            gap(img,96,112)
        if n==FORGE:
            edges(14)
        if n==SWAP:
            assert line(g,16)[1:5]=='TAKE'
            edges(16)
            gap(img,112,128)
    if n in (SHOP,CABINET,PRIZES,CHOOSE,FORGE,TEMPER):
        take,back = ('B','A') if read(g,'layout') else ('A','B')
        action = 'BUY' if n in (SHOP,CABINET) else 'PICK' if n==FORGE else 'TAKE'
        unavailable = n==CABINET and (line(g,12).endswith('MAX ') or line(g,14).strip()=='LOCKED')
        prompt = [] if unavailable else [take,action]
        assert line(g,16)[1:14].split()==prompt+[back,'BACK'], (name,line(g,16))
        gap(img,112,128)
    if n in (PRIZES,CABINET):
        assert bounds(12)[0]<=10 and bounds(14)[0]<=10
        gap(img,96,112)
    if n==MIRROR:
        assert not bounds(13) and line(g,11)[1:5]=='BACK'
        centered(14)
        gap(img,96,112)
        if bounds(16):
            gap(img,112,128)
            centered(16)
    if n==CABINET:
        assert bounds(1,14,19)[1]>=148
        assert bounds(3,1,19,9)==(8,151)
    if n==SHOP:
        assert bounds(12)[0]<=10 and bounds(14)[0]<=10 and bounds(1)[1]>=148
        assert line(g,1)[1:4]=='WAX' and not bounds(4)
        assert line(g,1)[15:19]==''.join(str(read(g,'wax',i)) for i in range(4))
        assert not bounds(6,9,11,2) and not bounds(10,9,11)
        for row in (8,10,12,14):
            gap(img,8*row,8*row+16)
        for x in range(1,18,4):
            if bounds(10,x,x+2):
                centered(10,x,x+2)
    if n==BOOK and read(g,'pg_choice')>=10:
        for r in range(3,14,2):
            edges(r)
            gap(img,8*r,8*r+16)
    elif n==BOOK:
        for r in (3,8,13):
            if not line(g,r).strip():
                continue
            assert bounds(r)[0]<=10
            if '+' in line(g,r):
                edges(r)
            gap(img,8*r,8*r+8)
            if r<13 and line(g,r+5).strip():
                gap(img,8*r+8,8*r+40)
    if n==TITLE:
        if not read(g,'pg_arg') or not read(g,'pg_choice'):
            centered(13,5,15,2)
            gap(img,96,104,48,112)
        if read(g,'pg_arg'):
            assert bounds(16,3,6)[0]==25 and bounds(16,12,17)[0]==97
            gap(img,104,128,96,136)
    if n==DEATH:
        for r in (12,14,16):
            assert bounds(r)[0]<=10
        assert bounds(16,18,19)
        assert 'FELL TO' in line(g,12)
        gap(img,80,96)
        assert gap(img,96,112,8,48)==gap(img,112,128,8,48)
    if n==ENDING:
        for r in (12,14,16):
            edges(r)
        gap(img,88,96)
        assert gap(img,96,112)==gap(img,112,128)
    if n==CREDITS:
        # Between the animated lamps, below the last pixel of the logo.
        gap(img,48,56,48,112)
        assert {gap(img,y,y+16,48,112) for y in range(56,120,16)}=={9}


def tap(g, key, frames=7):
    # klib swaps gameplay buttons for old movement tests. Menus use raw keys.
    g.p.button(key,delay=2)
    g.step(frames)


def through_black(g, key, frames, hold=2):
    """Check each LCD frame from confirmation to the first new picture."""
    source = page(g)
    g.p.button(key,delay=hold)
    if hold>2:
        g.step(hold-1)
        assert read(g,'pg_hold')==hold-1
    # +1 and +2 still show the page. Check every RGB pixel until the
    # first fade step, or the first frame of credits or the room behind the mirror.
    first = {TITLE:22,DEATH:23,CREDITS:24,ENDING:9,MIRROR:9}[source]
    for t in range(1,first+1):
        g.step()
        lit = g.p.screen.image.convert('RGB').getbbox()
        assert bool(lit)==(t<=2 or t==first), (source,t,lit)
    if source in (TITLE,DEATH,CREDITS):
        assert read(g,'room')==read(g,'run_room') and not read(g,'send_map')
        assert read(g,'shade_to')==3 and read(g,'shade_bg')==read(g,'shade_obj')==1
    g.step(frames-first)


def shot(g, expected, name=None):
    assert page(g) == expected, (page(g), expected, g.t)
    if name and expected is not None and __name__=='__main__':
        alignment(g,expected,name)
    if name:
        pictures[name] = g.p.screen.image.convert('RGB').copy()


def video(g):
    m = g.p.memory
    colors = []
    for port in (0xff68, 0xff6a):
        old = m[port]
        for i in range(64):
            m[port] = i
            colors.append(m[port+1])
        m[port] = old
    return {
        **{f'VRAM {i}': bytes(m[i,0x8000:0x9fff] + [m[i,0x9fff]]) for i in range(2)},
        'OAM': bytes(m[0xfe00:0xfea0]), 'colors': bytes(colors),
        'room': bytes(m[0xd000:0xe000]), 'cells': bytes(m[0xc700:0xc800]),
        'actors': bytes(m[0xc400:0xc4c0]), 'split': bytes([read(g,'split'),m[0xff70]]),
    }


def instrument(g):
    # Record errors here and assert outside the emulator callback.
    before = {}
    g.errors = []
    g.closed = 0
    start = flip = None
    blocks = 0

    def watch(label):
        nonlocal start, flip, blocks
        m = g.p.memory
        now = g.p._cycles()
        sp = g.p.register_file.SP
        if label == 'pg_enter':
            # As if the gun in hand had tiles of its own behind the health bar.
            m[0,0x94a0:0x9520] = list(range(1,129))
            before.update(video(g))
            for i in range(0xffbc, sp):
                m[i] = 0xda
        if label in ('pg_redraw','pg_close'):
            start = now
        if label in ('pg_flip','pg_light','pg_reflect'):
            flip = now
            blocks = 88 if read(g,'pg_extra') else 72
            if label == 'pg_light':
                blocks = 64 if page(g)==MIRROR else 4
            if label == 'pg_reflect':
                blocks = 64+12+2*(1+2+6)
            if not read(g,'pg_film'):
                turns.append((now-start)/140448)
            if m[0xff44] != 144:
                g.errors.append(('late flip',page(g),m[0xff44]))
        if label in ('pg_check','pg_return') and flip is not None:
            # Double speed, 912 clocks per line. Charge GDMA time separately.
            flips.append((now-flip + 64*blocks)/912)
            flip = None
        if label == 'pg_return':
            g.closed += 1
            counts[read(g,'pg_id')] += 1
            stacks.append(sp-next((i for i in range(0xffbc,sp) if m[i]!=0xda),sp))
            if read(g,'pg_id') in (TITLE,DEATH,CREDITS):
                before['colors'] = bytes(128)
            for key, data in video(g).items():
                if before[key] != data:
                    bad = [(hex(i),x,y) for i,(x,y) in enumerate(zip(before[key],data)) if x!=y]
                    g.errors.append((read(g,'pg_id'),key,len(bad),bad[:3]))
    for name in ('pg_enter','pg_redraw','pg_close','pg_flip','pg_light','pg_reflect','pg_check','pg_return'):
        g.p.hook_register(BANK[name], SYM[name], watch, name)


def finish(g):
    g.p.stop(False)
    assert not g.errors, g.errors[:8]


def title(save=None):
    g = G(boot=1, ram=save)
    instrument(g)
    g.step(99)
    shot(g, TITLE)
    assert read(g,'pg_arg') == int(save is not None)
    return g


def game(area=None):
    g = title()
    tap(g,'start',60)
    shot(g,None)
    assert not g.errors, g.errors
    # Fix the run's dice, independent of how long we waited on the title.
    g.w('run_seed',205)
    g.w('run_seed',212,1)
    g.w('run_met',255)
    if area:
        g.crossing(area)
    return g


def gifts(g, hook):
    return [i for i in g.find(K['gift']) if g.p.memory[0xdd02+i*16] == hook]


def beside(g, hook, index=0):
    i = gifts(g,hook)[index]
    g.w('px',g.a(i,'x'))
    g.w('py',g.a(i,'y'))
    g.w('vy',0)
    g.step(6)
    return 'select' if g.r('layout') else 'up'


def visit(g, hook, index=0):
    tap(g,beside(g,hook,index),16)
    shot(g,hook+4)


def rest(full=False):
    g = game(1)
    n = node_of(g,REST)
    for i, digit in enumerate((1, 0, 0, 0)):
        g.w('run_bank', digit, i)
    g.w('run_prize',3)
    if full:
        for i in range(3):
            g.w('run_oils',6+i,i)
    g.walk(n)
    return g


def shop():
    g = game(2)
    g.walk(node_of(g,CHANDLER))
    for i,weapon in enumerate((1,9)):  # whatever the pool holds
        g.w('run_offer',weapon,i)
    return g


def forge(g):
    visit(g,3)
    tap(g,'a')
    shot(g,TEMPER)
    tap(g,'a',12)
    shot(g,None)
    assert g.r('run_blade_temper')


def power():
    g = rest()
    forge(g)
    visit(g,5)
    cuts = []
    def write(_):
        cuts.append(bytes(g.p.memory[0xa000:0xc000]))
    g.p.hook_register(BANK['rx_poke'],SYM['rx_poke'],write,None)
    tap(g,'a',12)
    assert read(g,'pg_note') == 4
    assert len(cuts) == SYM['run_save_bytes']+1, len(cuts)
    writes = len(cuts)
    tap(g,'b',12)
    # Leaving a changed stand also writes the engine's normal room save.
    assert len(cuts) == 2*writes
    cuts.append(ram(g))
    finish(g)

    def reboot(data):
        h = title(data)
        m = h.p.memory
        saved = bytes(m[SYM['run_saved']:SYM['run_saved_end']]+[read(h,'masks'),read(h,'glow')])
        pair = (int(''.join(str(read(h,'run_bank',i)) for i in range(4))), read(h,'run_up'))
        finish(h)
        return pair,saved

    old,new,closed = (reboot(cuts[i]) for i in (0,writes,-1))
    assert closed[0]==new[0]
    assert (old[0],new[0]) == ((1000,0),(860,1)), (old[0],new[0])
    for i, data in enumerate(cuts[1:-1],1):
        if i!=writes:
            assert reboot(data) == (old if i<writes else new), i
    print(len(cuts)-1,'battery writes,',len(cuts),'cold boots',old[0],new[0])


def weapon(g, item=2):
    g.put(0,WEAPON,g.r('px'),g.r('py'),item)
    g.q.extend(((0xdd02,3),(0xdd03,5)))
    g.step(5)
    assert g.r('near_weapon') == item+1


def boss(area=5):
    g = game(area)
    g.walk(node_of(g,BOSS))
    g.hold('right' if g.r('px')<100 else 'left')
    for _ in range(90):
        g.w('inv',255)
        g.step()
        if g.r('boss_phase') == 2:
            break
    g.hold()
    g.step(6)
    assert g.r('boss_phase') == 2 and g.r('split')
    return g


def win(outfit=0):
    g = boss()
    if outfit:
        g.w('outfit',outfit)
        g.w('run_outfits',g.r('run_outfits') | (1<<outfit))
        g.w('run_opened',1 | (1<<outfit))
    g.step(194)
    for key,value in [('snuf_end',3),('boss_hp',1),('boss_low',1),('run_time',242),('run_points',0x53)]:
        g.w(key,value)
    g.w('run_time',2,1)
    g.w('boss_hp',0,1)
    g.step(3)
    for _ in range(60):
        if g.r('boss_phase') != 2:
            break
        g.w('px',g.r('rig_x_2')-14)
        g.w('dir',0)
        g.w('face',0)
        g.w('inv',99)
        tap(g,'a',15)
    for _ in range(1500):
        if read(g,'run_wins'):
            return g
        g.step()
    raise AssertionError('last blow')


def wait_for(g, expected, limit=120):
    for _ in range(limit):
        if page(g) == expected:
            return
        g.step()
    raise AssertionError((page(g),expected))


def save_state(g):
    assert not g.q and not g.held
    buf = io.BytesIO()
    g.p.save_state(buf)
    return buf.getvalue()


def load_state(g, data):
    g.p.load_state(io.BytesIO(data))
    g.held.clear()
    g.q.clear()
    g.snap = g.p.memory[0xc000:0xca00]


def frames(g, key):
    g.p.button(key)
    out = []
    for _ in range(6):
        g.step()
        out.append(g.p.screen.image.tobytes())
    return out


def ordinary(g, keys, expected, close):
    # tick() returns at line zero. Two frozen room frames, then the new
    # window all at once. Compare the first room frame back, before motion.
    opening = frames(g,keys[0])
    assert opening[1]==opening[2] and opening[3]==opening[4]==opening[5], expected
    for key in keys[1:]:
        turn(g,key)
    shot(g,expected)
    last = g.p.screen.image.tobytes()
    closing = frames(g,close)
    assert closing[:3] == [last]*3 and closing[3] == opening[2], (expected,'room pixels')


def repeat(g, expected, keys, n=50):
    state = save_state(g)
    before = g.closed
    for i in range(n):
        load_state(g,state)
        close = 'start' if expected==TEMPER else ('b','start')[i%2]
        if expected in (MIRROR,DEATH,CREDITS):
            for key in keys:
                if isinstance(key,int):
                    g.step(key)
                else:
                    tap(g,key,18)
            shot(g,expected)
            through_black(g,close if expected!=CREDITS else 'start',28)
        else:
            ordinary(g,keys,expected,close)
        shot(g,None)
        assert g.closed == before+i+1 and not g.errors, (g.closed,g.errors[:3])
    load_state(g,state)
    print('restored',expected,n,'max stack',max(stacks),'max turn',round(max(turns,default=0),3),flush=True)


def rooms():
    g = game(1)
    g.step(3)
    for n,keys in enumerate([[],['right'],['right','a'],['left','left'],['left']]):
        repeat(g,n,['start']+keys)
    weapon(g)
    repeat(g,CARD,['start'])
    finish(g)
    g = game()
    g.crossing()
    repeat(g,MIRROR,[beside(g,7)])
    finish(g)
    g = shop()
    repeat(g,SHOP,[beside(g,2)])
    finish(g)
    g = rest(True)
    for hook,expected in [(6,PRIZES),(4,CHOOSE),(3,FORGE)]:
        key = beside(g,hook)
        repeat(g,expected,[key])
        if hook!=6:
            repeat(g,TEMPER if hook==3 else SWAP,[key,'a'])
    forge(g)
    repeat(g,CABINET,[beside(g,5)])
    finish(g)


def fight():
    for area,name in enumerate(('THORN WORM','GREAT BELL','THE DRAIN','GREAT MOTH','THE SNUFFER'),1):
        g = boss(area)
        assert ' '.join(line(g,0).split())==name and g.p.memory[0xff45]==7
        start = g.logic
        g.step(54)
        assert g.logic-start==54 and g.p.memory[0xff45]==2
        assert not read(g,'pw_intro') and line(g,0)=='_'*20
        img = g.p.screen.image.convert('RGB')
        assert img.getpixel((8,0))!=img.getpixel((8,1))==img.getpixel((8,2))
        finish(g)

    # A hit during the name wins the window immediately, even in hitstop.
    g = boss(1)
    g.w('boss_hp',1)
    g.w('boss_hp',0,1)
    g.w('bar_late',1)
    g.w('stop',2)
    g.step(4)
    assert not read(g,'pw_intro') and g.p.memory[0xff45]==2
    assert [read(g,'boss_bar',i) for i in range(20)]==[65]+[64]*19
    finish(g)

    g = boss()
    for i in range(50):
        g.w('inv',255)
        g.step(3)
        assert g.r('boss_phase') == 2 and g.r('split')
        ordinary(g,['start']+['right','a','right','right'],CONTROLS,'start' if i%2 else 'b')
        assert g.closed == i+2 and not g.errors, g.errors[:3]
    finish(g)
    g = game(1)
    g.step(3)
    g.w('lost',1)
    g.step(42)
    repeat(g,DEATH,[22])
    finish(g)
    g = win()
    # Start just before the ending actually opens.
    state = save_state(g)
    start = g.t
    wait_for(g,ENDING,3000)
    delay = g.t-start
    load_state(g,state)
    g.step(max(0,delay-3))
    repeat(g,CREDITS,[18,'a'])
    finish(g)
    for _ in range(50):
        g = title()
        through_black(g,'start',28)
        assert g.closed == 1
        finish(g)


def check_ending():
    g = win()
    g.w('run_found',0x82,2)  # the fists and their combo, which count for nothing in how much is done
    g.step(1)
    state = save_state(g)
    wait_for(g,ENDING,3000)
    g.step(18)
    shot(g,ENDING,'New coat at dawn')
    art_match(g,'dawn_2.png',(0,0,160,144))
    # Replay the last blow with the coat already acknowledged.
    load_state(g,state)
    g.p.memory[SYM['run_opened']] |= 32
    wait_for(g,ENDING,3000)
    g.step(18)
    shot(g,ENDING,'Dawn')
    # This run earns 32%, the design shows 31%.
    art_match(g,'dawn.png',(0,0,160,144),[(136,112,144,120)])
    elapsed = read(g,'run_last_time') + 256*read(g,'run_last_time',1)
    assert elapsed>=754 and f'{elapsed//60}:{elapsed%60:02}' in line(g,12), (elapsed,line(g,12))
    pct = (5*((read(g,'lit') & 30).bit_count() + (read(g,'abilities') & 15).bit_count())
           + 2*sum(read(g,'run_found',i).bit_count() for i in range(2))
           + (read(g,'run_outfits') & 62).bit_count() + sum(read(g,'run_up',i) for i in range(8))
           + 2 + read(g,'run_nights')*3)
    assert f'{pct}%' in line(g,14), (pct,line(g,14))
    print(line(g,12),line(g,14),line(g,16))
    through_black(g,'a',16)
    shot(g,CREDITS,'Credits')
    for i,word in enumerate(('EVERY LAMP BURNS','MADE IN BLOOD','FOR THE','GAME BOY COLOR')):
        centered_text(g,7+2*i,word)
    centered_text(g,15,'PRESS START')
    through_black(g,'start',120)
    assert g.r('run_area') == 0 and g.r('boss_phase') == 0
    finish(g)


def check_death():
    g = game(1)
    g.step(6)
    state = save_state(g)
    g.w('run_runs',254)
    g.w('run_runs',254,1)
    g.w('killer',K['tough_shield_bearer'])
    g.w('lost',1)
    wait_for(g,DEATH)
    g.step(15)
    assert line(g,16)[1:18].strip()=='LIGHT NO. 65280'
    assert line(g,12).split()==['FELL','TO','_0060'] and line(g,14).strip()=='TOUGH SHIELD GUARD'
    shot(g,DEATH,'Long name')
    tap(g,'a',40)
    load_state(g,state)
    g.w('run_outfits',9)
    g.w('killer',K['tough_shield_bearer'])
    g.w('lost',1)
    wait_for(g,DEATH)
    g.step(15)
    assert line(g,14).strip()=='TOUGH SHIELD GUARD' and line(g,16)[1:18].strip()=='NEW: BELL RINGER'
    tap(g,'a',40)
    load_state(g,state)
    g.w('masks',1)
    g.w('inv',0)
    g.w('smoulder',0)
    g.w('px',60)
    g.step()
    g.put(5,CRAWLER,60,g.r('py'),30,1)
    start = g.t
    wait_for(g,DEATH)
    g.step(13)
    shot(g,DEATH,'Death')
    assert line(g,16)[1:18].strip()=='LIGHT CANDLE 2' and line(g,12).split()==['FELL','TO','CRAWLER']
    through_black(g,'a',28)
    x = g.r('px')
    g.hold('left')
    while g.t-start<120 and g.r('px')>=x:
        g.step()
    print('death to moving',g.t-start)
    assert g.r('run_area') == 0 and g.r('px')<x and g.t-start<120
    finish(g)


def turn(g, key):
    # No intermediate scanlines from a different tab, even on the busiest page.
    old = g.p.screen.image.tobytes()
    seen = frames(g,key)
    new = seen[-1]
    assert all(frame in (old,new) for frame in seen), (page(g),key,'torn')
    if new != old:
        assert seen.index(new) <= 3 and old not in seen[seen.index(new):]


def maps():
    # Enter through the opening with a fresh battery. The right-hand
    # rooms appear at the same milestones as their walkable doors.
    for met,lit,count in ((0,0,1),(2,0,2),(0,8,3),(0,16,3)):
        g = game()
        g.w('run_met',met)
        g.w('lit',lit)
        g.crossing()
        g.w('run_bank',6,2)
        g.step(3)
        tap(g,'start')
        shot(g,MAP,'Crossing' if count==2 else None)
        assert read(g,'pg_max')==count-1
        art_match(g,'map_crossing.png',(0,104,160,144))
        assert line(g,16)[9:19]=='BANK _0060' and line(g,14)[15:19]=='0000'
        assert not line(g,5)[3*count:].strip()
        assert 'NORMAL NIGHT' in line(g,12) and not read(g,'run_nights')
        tap(g,'a')
        assert 'COLDER NIGHT 1' in line(g,12) and read(g,'run_night')==1
        tap(g,'a')
        assert 'NORMAL NIGHT' in line(g,12) and not read(g,'run_night')
        tap(g,'b')
        finish(g)
    for area in range(1,6):
        g = game(area)
        g.w('inv',255)
        for k in range(4):
            g.w('run_state',3,k)
        g.w('power_best',7)
        g.w('run_flare',area-1)
        g.w('run_flare_time',135)
        g.w('run_points',0x31,1)
        g.step(3)
        tap(g,'start')
        shot(g,MAP,'Full map' if area==4 else None)
        alignment(g,MAP,f'Area {area}')
        if area==4:
            art_match(g,'map_full.png',(0,104,160,144))
        assert line(g,14)[8:10]=='x7' and line(g,16)[10]=='9'
        assert line(g,16)[13:19]=='003100'
        m = g.p.memory
        assert m[1,0x9c00+5*32+3]==4  # both rooms visited
        assert m[0xfe04:0xfe0c]==[138,72,196,1,138,80,198,1]
        frames = []
        for _ in range(32):
            frames.append(m[0xfe02])
            g.step()
        assert frames.count(128)==frames.count(130)==16
        turn(g,'right')
        turn(g,'left')
        tap(g,'start',14)
        finish(g)
    print('Crossing 1/2/3 rooms, five area maps, five flares, two candle frames')


def brackets(img, x, y, width=16, height=16, phase=0):
    """Match every opaque pixel of each corner against the approved shop."""
    with Image.open(ROOT/'work/art/menus/new/shop.png') as art:
        ref = art.convert('RGB').point(lambda v:v&248)
    for dx in range(8):
        for dy in range(8):
            if dx>=3 and dy>=3:
                continue
            for i in range(4):
                xx = x+width+2+phase-dx if i&1 else x-3-phase+dx
                yy = y+height+2+phase-dy if i&2 else y-3-phase+dy
                a = 58-dx if i&1 else 37+dx
                b = 66-dy if i&2 else 45+dy
                assert img.getpixel((xx,yy))==ref.getpixel((a,b)), (x,y,i,xx,yy)


def stall():
    g = shop()
    g.w('run_offer',3,2)
    visit(g,2)
    with Image.open(ROOT/'work/art/menus/new/shop.png') as art:
        ref = art.convert('RGB').point(lambda v:v&248)
    for i in range(5):
        assert read(g,'pg_choice')==i
        for phase in (0,1):
            img = g.p.screen.image.convert('RGB')
            assert img.crop((0,16,160,32)).tobytes()==ref.crop((0,16,160,32)).tobytes()
            x = 8+32*i
            brackets(img,x,48,phase=phase)
            # The unobscured shelf repeats the same plank in columns 1 to 18.
            for col in range(160):
                for row in range(64,72):
                    if x-4<=col<=x+19 and row<68:
                        continue
                    src = 8+col%8 if 8<=col<152 else col
                    assert img.getpixel((col,row))==ref.getpixel((src,row)), (i,col,row)
            g.step(16)
        turn(g,'right')
    tap(g,'b',14)
    finish(g)


def revised(g, ref, art):
    """Lay the revised labels and key silhouettes over the original drawings."""
    bg, cream, gold = (0,8,16), (240,224,184), (248,232,160)
    grey, blue = (136,136,152), (96,152,176)
    up = [16,56,124,254,56,56,56,0]
    down = up[::-1]
    side = [8,12,254,254,254,12,8,0]

    def mark(x,y,rows,color=cream):
        for j,bits in enumerate(rows):
            for i in range(8):
                art.putpixel((x+i,y+j),color if bits & (128>>i) else bg)

    def write(x,y,label,color=cream):
        for i,c in enumerate(label):
            a = SYM['ui_base']+ALPHABET.index(c)*16
            font = g.p.memory[BANK['ui_base'],a:a+16]
            mark(x+8*i,y,font[1::2],color)

    def compact(y,label,color):
        for j,c in enumerate(label):
            at = SYM['ui_base']+ALPHABET.index(c)*16
            rows = g.p.memory[BANK['ui_base'],at:at+16][1::2]
            for k,bits in enumerate(rows):
                for x in range(6):
                    if bits & (64>>x):
                        art.putpixel((8+6*j+x,y+k),color)

    if ref in ('prizes.png','cabinet.png'):
        if ref=='cabinet.png':
            art.paste(art.crop((8,91,152,96)),(8,88))
            art.paste(bg,(8,93,152,96))
        art.paste(art.crop((0,104,160,128)),(0,96))
        art.paste(bg,(0,120,160,128))
    if ref=='death_2.png':
        purse = art.crop((112,112,152,120))
        art.paste(art.crop((8,96,152,104)),(8,112))
        art.paste(bg,(8,96,152,104))
        write(8,96,'FELL TO',grey)
        art.paste(purse,(112,96))
    if ref in ('prizes.png','cabinet.png','forge.png','temper.png','choose.png'):
        write(8,128,'A',gold)
        write(24,128,{'forge.png':'PICK','cabinet.png':'BUY'}.get(ref,'TAKE'))
        write(64,128,'B',gold)
        write(80,128,'BACK',grey)
        if ref=='forge.png':
            write(120,96,'FREE',gold)
        if ref=='temper.png':
            write(8,24,'CABINET OPENS HERE',grey)
    if ref.startswith(('controls','combos','weapons')):
        # The drawings predate the five live tabs.
        art.paste(bg,(40,16,120,24))
        for i,x in enumerate(range(48,113,16)):
            color = gold if i==page(g) else (200,144,48)
            for j,w in enumerate((1,2,2,1)):
                art.paste(color,(x-w,17+j,x+w,18+j))
    if ref.startswith('controls'):
        classic = ref=='controls_2.png'
        original = art.copy()
        art.paste(bg,(120,8,152,16))
        art.paste(bg,(0,24,160,144))
        # Compact hold legend on the left, clear of the tab arrows.
        for i in range(4):
            x = 89+8*i
            art.paste(original.crop((x,120,x+6,128)),(8+6*i,8))
        art.paste(original.crop((144,120,152,128)),(32,8))
        write(8,24,'CLASSIC' if classic else 'STANDARD',gold)
        art.paste(original.crop((120,8,128,16)),(88,24))
        write(104,24,'SWITCH')
        # Keep both columns on the same grid. Jump shows one or two presses.
        for row,old in enumerate((24,56,72,88,104,120)):
            art.paste(original.crop((8,old,80,old+8)),(8,48+16*row))
        for row,old in enumerate((24,40,56,72,104,88)):
            art.paste(original.crop((88,old,152,old+8)),(88,48+16*row))
        art.paste(original.crop((72,24,80,32)),(48,48))
        write(56,48,'/',blue)
        art.paste(original.crop((64,40,80,48)),(64,48))
        art.paste(bg,(8,112,72,136))
        art.paste(bg,(128,112,136,120))
        compact(112,'WALL SLIDE',cream)
        compact(128,'WALL KICK',cream)
        for x,y in ((64,64),(64,80),(128,80),(136,112)):
            mark(x,y,down)
        for x,y in ((64,96),(72,96),(72,112)):
            mark(x,y,side)
        for x,y in ([(48,48),(64,48),(72,48),(72,128)] if classic else [(144,96)]):
            mark(x,y,up)
    elif ref.startswith('weapons'):
        if ref=='weapons.png':
            for x in (104,136):  # two extras take the tempers' place, and those go up onto the board
                art.paste(art.crop((x,88,x+16,104)),(x,72))
        art.paste(bg,(48,0,112,16))
        art.paste(bg,(8,8,48,16))
        art.paste(bg,(112,8,152,16))
        for i,c in enumerate("ARMS"):
            a = SYM['ui_tall'] + (ALPHABET.index(c)-1)*32
            font = g.p.memory[BANK['ui_tall'],a:a+32]
            mark(64+i*8,0,font[1::2][:9],gold)
            mark(64+i*8,9,font[1::2][9:],(200,144,48))
        write(8,8,'LIGHT',gold)
        write(112,8,'A',gold)
        write(128,8,'TAB')
        for y in range(32,96,2):
            art.putpixel((51,y),(24,40,72))
    elif ref.startswith('combos'):
        mark(16,0,[16,56,124,16,16,0,0,0])
        mark(32,0,[16,16,124,56,16,0,0,0])
        write(8,8,'FOUND',grey)
        leaf = read(g,'pg_choice')+1
        found = sum(read(g,'pg_book_bits',i).bit_count() for i in range(3))
        found += (read(g,'run_version')&248).bit_count() + (read(g,'run_found',2)>>7)
        write(112,8,f'{found:2}/30')
        if leaf<11:
            return
        art.paste(bg,(0,24,160,144))
        if leaf==11:
            write(8,24,'CHAIN')
            write(96,24,'BEST')
            write(136,24,'x1',gold)
            pairs = [('WARM','x2'),('LIT','x4'),('BURNING','x6'),('BLAZING','x8'),('WICKED','x9')]
            write(8,120,'2 KILLS OR A COMBO',blue)
        else:
            write(8,24,'STYLE KILLS')
            write(136,24,'x2',gold)
            pairs = [('FLUNG','THROWN FOE'),('BELL','BELL STUN'),('WALL','WALL STUN'),
                     ('CLASH','FINISHER'),('BACK','RETURN SHOT')]
            write(8,120,'DOUBLE THE POINTS',blue)
        for i,(name,meaning) in enumerate(pairs):
            write(8,40+16*i,name,gold)
            write(152-8*len(meaning),40+16*i,meaning)
    elif ref=='compare.png':
        art.paste(bg,(72,16,88,24))
        mark(76,16,up)
    elif ref.startswith('mirror'):
        with Image.open(ROOT/'work/art/menus/new/controls.png') as keys:
            keys = keys.convert('RGB').point(lambda t:t&248)
        b = keys.crop((72,24,80,32))
        b.putdata([{(24,48,112):(48,64,104),(80,160,240):(112,144,184),
                    (224,248,248):cream}.get(c,c) for c in b.getdata()])
        art.paste(b,(20,72))
        write(8,88,'BACK')
        art.paste(bg,(0,112,160,144))
        if ref=='mirror.png':
            art.paste(keys.crop((144,24,152,32)),(132,72))
            write(120,88,'WEAR')
            write(40,112,'BLACK SUIT')
        else:
            write(52,112,'BEESWAX',grey)
            write(32,128,'BANK 500 WAX')
    elif ref.startswith('map'):
        original = art.copy()
        write(16,112,'6/6')
        write(88,112,'WAX',grey)
        write(8,128,'GLOW ',grey)
        art.paste(original.crop((96,112,104,120)),(112,112))
        write(120,112,'0000',gold)
        if ref=='map_crossing.png':
            write(48,128,'0')
            write(72,128,'BANK',grey)
            write(120,128,'0060',gold)
            art.paste(bg,(104,128,112,136))
            art.paste(original.crop((96,128,104,136)),(112,128))
        else:
            mark(56,112,[14,17,21,42,84,168,136,112])
            art.paste(bg,(48,120,88,136))
            write(48,128,'9')
            # Keep the original compressed flare above the bottom margin.
            art.paste(original.crop((54,124,70,128)),(64,124))
            art.paste(original.crop((54,129,70,135)),(64,128))
            write(80,128,'9')
            write(104,128,'003100',gold)


def art_match(g, ref, box=(0,24,160,144), omit=()):
    """Match RGB555 artwork. Specify any dynamic fields separately."""
    with Image.open(ROOT/'work/art/menus/new'/ref) as art:
        expected = art.convert('RGB').point(lambda t:t&248)
    revised(g,ref,expected)
    if ref.startswith(('controls','weapons','combos')):
        box = (0,0,160,144)
    actual = g.p.screen.image.convert('RGB')
    for rect in omit:
        expected.paste(actual.crop(rect),rect)
    bad = ImageChops.difference(actual.crop(box),expected.crop(box)).getbbox()
    assert not bad, (ref,bad)


def shelf(g):
    count = read(g,'pg_count')
    for i in range(count):
        choice = read(g,'pg_choice')
        x = ((),(64,),(32,96),(16,64,112))[count][choice]
        brackets(g.p.screen.image.convert('RGB'),x,40,32,32)
        turn(g,'right' if page(g)!=OILS else 'down')


def doors():
    for prize in (2,7):
        g = rest()
        g.w('run_prize',prize)
        visit(g,6)
        art_match(g,'prizes.png',(0,0,160,144))
        for slot in range(2):
            for phase in (0,1):
                brackets(g.p.screen.image.convert('RGB'),24+64*slot,26,48,62,phase)
                g.step(16)
            if slot==0:
                turn(g,'right')
        assert line(g,12).strip()=='NO HITS'
        assert g.p.memory[1,0x9c00+12*32+1]==3
        tap(g,'a')
        shot(g,PRIZES)
        assert read(g,'run_prize')==prize
        assert line(g,12).strip()==('NOT EARNED' if prize==2 else 'ALREADY TAKEN')
        tap(g,'b',14)
        finish(g)


def smith():
    g = rest()
    g.w('run_blade_level',2)
    g.w('run_seed',29)  # Deal Echo and Keen, as in the drawing.
    visit(g,3)
    art_match(g,'forge.png',(0,16,160,144))
    shelf(g)
    tap(g,'down')
    assert read(g,'pg_choice')==0
    tap(g,'a')
    shot(g,TEMPER)
    art_match(g,'temper.png',(0,0,160,144))
    shelf(g)
    tap(g,'b',14)
    shot(g,FORGE)
    tap(g,'b',14)
    g.w('layout',1)
    visit(g,3)
    assert line(g,16).split()==['B','PICK','A','BACK']
    turn(g,'right')
    tap(g,'b')
    shot(g,TEMPER)
    tap(g,'a')
    shot(g,FORGE)
    assert read(g,'pg_choice')==1 and not read(g,'run_ember_temper')
    tap(g,'a',14)
    shot(g,None)
    finish(g)
    for level,change in enumerate(('I>II','II>III','III>IV','IV>V','V>VI','VI>VII','VII'),1):
        g = rest()
        g.w('run_ember_level',level)
        g.w('run_up',1,6)
        visit(g,3)
        turn(g,'right')
        assert line(g,14)[1:19]=='LEVEL'+change.rjust(13), line(g,14)
        tap(g,'a')
        shot(g,TEMPER)
        assert read(g,'pg_count')==3
        shelf(g)
        tap(g,'a',14)
        shot(g,None)
        assert g.r('run_ember_level')==min(level+1,7)
        finish(g)
    g = rest()
    g.w('run_blade_temper',3)
    visit(g,3)
    tap(g,'a')
    shot(g,FORGE)
    assert line(g,12)[1:5]=='FULL', line(g,12)
    tap(g,'b',14)
    finish(g)


def oil_rack():
    g = game(1)
    for i,v in enumerate((0,1,255)):
        g.w('run_oils',v,i)
    g.step(3)
    tap(g,'start')
    turn(g,'right')
    turn(g,'a')
    turn(g,'down')
    art_match(g,'oils.png')
    shelf(g)
    assert read(g,'pg_choice')==0  # Skip the empty slot.
    tap(g,'b',14)
    for i in range(3):
        g.w('run_oils',255,i)
    tap(g,'start')
    turn(g,'right')
    turn(g,'a')
    shot(g,OILS,'Empty oil slot')
    assert line(g,12).strip()=='EMPTY SLOT' and not line(g,14).strip()
    tap(g,'b',14)
    finish(g)
    g = rest(True)
    for i,v in enumerate((0,1,2)):
        g.w('run_offer',v,i)
    for i,v in enumerate((6,7,4)):
        g.w('run_oils',v,i)
    visit(g,4,1)
    art_match(g,'choose.png',(0,0,160,144))
    shelf(g)
    tap(g,'up')
    assert read(g,'pg_choice')==1
    turn(g,'left')
    tap(g,'a')
    art_match(g,'replace.png',(0,16,160,144))
    shelf(g)
    tap(g,'start',14)
    finish(g)
    for count in (1,2):
        g = rest()
        for i in range(count,3):
            g.w('run_offer',255,i)
        visit(g,4)
        assert read(g,'pg_count')==count
        shelf(g)
        tap(g,'b',14)
        finish(g)


def upgrade_colors():
    prices = ((140,220,320),(60,120,180),(120,),(100,),(60,),(140,),(150,),(200,))
    colors = (4,2,1,4,4,2,1,5)
    def check(bank, have):
        for i,row in enumerate(prices):
            ink = colors[i] if have[i]==len(row) or bank>=row[have[i]] else 3
            start = 0x9c00+(4+i//4*4)*32+3+i%4*4
            for off in (0,1,32,33):
                assert g.p.memory[1,start+off]==ink,(bank,i,have,ink)
    g = rest()
    forge(g)
    state = save_state(g)
    tests = [(0,[0]*8),(1000,[0]*8),(0,[3]+[0]*7)]
    for i,row in enumerate(prices):
        for step,cost in enumerate(row):
            have = [0]*8
            have[i] = step
            tests.extend(((cost-1,have),(cost,have)))
    for bank,have in tests:
        load_state(g,state)
        for j,digit in enumerate(f'{bank:04}'):
            g.w('run_bank',int(digit),j)
        for j,n in enumerate(have):
            g.w('run_up',n,j)
        visit(g,5)
        check(bank,have)
        if bank==140 and not any(have):
            tap(g,'a',12)
            check(0,[1]+[0]*7)
        tap(g,'b',14)
    print('Cabinet',len(tests),'balances and step counts, plus repaint after purchase')
    finish(g)


def accounts():
    g = rest()
    forge(g)
    for i,value in enumerate((2,1,1,0,0,0,0,0)):
        g.w('run_up',value,i)
    for i,v in enumerate('0940'):
        g.w('run_bank',int(v),i)
    g.w('run_shards',2)
    visit(g,5)
    shot(g,CABINET,'Cupboard')
    # The centred heading, three steps and 320 quote supersede the mockup.
    changed = [(48,0,112,16),(24,48,40,56),(128,96,152,104)]
    # The original drawing greyed unbought items, including affordable ones.
    for i in range(3,8):
        x,y = 24+32*(i%4),32+32*(i//4)
        changed.append((x,y,x+16,y+16))
    art_match(g,'cabinet.png',(0,0,160,144),changed)
    assert line(g,12)[16:19]=='320'
    for i in range(8):
        if i==2:
            assert line(g,12).strip().endswith('MAX') and line(g,16).split()==['B','BACK']
        assert read(g,'pg_choice')==i
        brackets(g.p.screen.image.convert('RGB'),24+32*(i%4),32+32*(i//4))
        turn(g,'right')
    tap(g,'b',14)
    finish(g)
    for count,killer,bank,ref in ((14,CRAWLER,'0148','death.png'),
                                  (9,K['tough_shield_bearer'],'1480','death_2.png')):
        g = game(1)
        for j,d in enumerate(bank):
            g.w('run_bank',int(d),j)
        g.w('run_runs',count-1)
        g.w('killer',killer)
        g.w('lost',1)
        wait_for(g,DEATH)
        g.step(16)
        art_match(g,ref,(0,0,160,144))
        tap(g,'a',40)
        finish(g)


def leaves():
    g = game(1)
    g.w('pg_book_bits',7)
    g.w('pg_book_bits',0xd0,1)
    g.w('pg_book_bits',2,2)
    g.w('pg_read0',7)
    g.w('pg_read0',0x90,1)
    g.w('pg_read0',2,2)
    g.step(3)
    tap(g,'start')
    turn(g,'left')
    turn(g,'left')
    assert 'FOUND' in line(g,1) and '7/30' in line(g,1)
    art_match(g,'combos.png')
    for _ in range(4):
        turn(g,'down')
    shot(g,BOOK,'New combo')
    art_match(g,'combos_2.png')
    turn(g,'down')
    shot(g,BOOK,'Signatures')
    art_match(g,'combos_3.png')
    turn(g,'up')
    assert g.p.memory[1,0x9c00+13*32+1]==1
    tap(g,'start',14)
    finish(g)


def rack():
    g = game(1)
    for i,mask in enumerate((0x77,0x2b)):
        g.w('run_found',mask,i)
    g.w('blade',2)
    g.w('marks_due',1)  # closing the pages brings its marks back
    g.w('ember',11)
    g.w('run_blade_level',3)
    g.w('run_blade_temper',33)
    g.step(3)
    tap(g,'start')
    turn(g,'right')
    for ref in ('weapons_2.png','weapons.png'):
        turn(g,'down')
        # Omit the bow, the fists, and the rebuilt Match spear's rack/big pictures (old reference PNGs show the giant match).
        omit = [(104,88,120,104),(136,88,152,104),(8,64,24,88)] + ([(112,40,144,72)] if ref=='weapons.png' else [])
        art_match(g,ref,omit=omit)
    shot(g,ARMS,'In hand')
    marks = []
    for _ in range(32):
        marks.append(g.p.memory[0xfe01])
        g.step()
    assert marks.count(13)==marks.count(12)==16
    turn(g,'down')
    shot(g,ARMS,'Not found')
    assert line(g,14).strip()=='NOT FOUND' and not line(g,16).strip()
    turn(g,'right')
    turn(g,'a')
    shot(g,OILS)
    turn(g,'left')
    assert read(g,'pg_choice')==12
    turn(g,'right')
    shot(g,OILS)
    tap(g,'b',14)
    g.w('run_found',2,2)  # Fists found before the bow.
    tap(g,'start')
    turn(g,'right')
    turn(g,'up')
    assert read(g,'pg_choice')==17
    turn(g,'up')
    assert read(g,'pg_choice')==15
    turn(g,'right')
    assert read(g,'pg_choice')==17
    tap(g,'b',14)
    finish(g)


def menus():
    if 'power_book' in SYM:
        assert SYM['pg_book_bits'] == SYM['power_book']
    g = game(1)
    for key,n in [('run_found',2),('pg_book_bits',3)]:
        for i in range(n):
            g.w(key,255,i)
    g.w('run_version',0xf8|read(g,'run_version'))                         # five of the last six combos
    for i in range(3):
        g.w('run_oils',i,i)
    g.w('lit',g.r('lit')|0x80)  # the bow is his
    g.w('run_found',0x82,2)  # and the fists, with their combo
    g.step(3)
    tap(g,'start')
    shot(g,MAP,'Map')
    assert len(g.p.screen.image.crop((8,0,152,2)).getcolors())==1
    assert line(g,14)[2:5]=='6/6' and line(g,14)[15:19]=='0000'
    assert line(g,16)[1:7]=='GLOW 9' and line(g,16)[13:19]=='000000'
    turn(g,'right')
    shot(g,ARMS,'Weapons')
    for i in range(18):
        assert read(g,'pg_choice') == read(g,'pg_item') == i
        x,y = (8+24*(i//4),28+20*(i%4)) if i<16 else (104+32*(i-16),88)
        brackets(g.p.screen.image.convert("RGB"),x,y)
        for j in range(4):
            assert g.p.memory[0xfe00+4*j:0xfe04+4*j]==[y+13+6*(j//2),x+5+14*(j%2),128,32*j]
        assert line(g,14).strip() and line(g,16).strip(), i
        alignment(g,ARMS,f'Weapon {i}')
        turn(g,'down')
    for row in range(4):
        for col in range(4):
            assert read(g,'pg_choice')==row+4*col
            assert line(g,1)[14:19]=='A TAB'
            if col<3:
                turn(g,'right')
        for col in (2,1,0):
            turn(g,'left')
            assert read(g,'pg_choice')==row+4*col
        if row<3:
            turn(g,'down')
    turn(g,'left')
    shot(g,MAP)
    turn(g,'right')
    turn(g,'a')
    shot(g,OILS)
    for i in (17,16,12,8,4,0):
        turn(g,'left')
        assert page(g)==ARMS and read(g,'pg_choice')==i
    turn(g,'up')
    assert read(g,'pg_choice')==17
    turn(g,'right')
    shot(g,OILS,'Oils')
    turn(g,'up')
    assert read(g,'pg_choice') == 2
    turn(g,'right')
    entries = []
    for i in range(10):
        assert read(g,'pg_choice') == i
        assert '30/30' in line(g,1)
        alignment(g,BOOK,f'Leaf {i+1}')
        shot(g,BOOK,'Book' if i==0 else None)
        for row in (3,8,13):
            name = line(g,row)[1:14].strip()
            if name:
                entries.append(name)

        turn(g,'down')
    assert len(set(entries))==30, entries
    for i,name in enumerate(('Chain','Style kills'),11):
        assert '30/30' in line(g,1)
        shot(g,BOOK,name)
        art_match(g,'combos.png')
        turn(g,'down')
    assert read(g,'pg_choice')==0
    turn(g,'right')
    shot(g,CONTROLS,'Controls 1')
    def controls(layout):
        assert read(g,'layout')==layout
        assert line(g,3)[1:9].strip()==('STANDARD','CLASSIC')[layout]
        assert line(g,3)[13:19]=='SWITCH'
        art_match(g,('controls.png','controls_2.png')[layout])
    for key in ('up','down'):
        turn(g,key)
        controls(0)
    turn(g,'a')
    shot(g,CONTROLS,'Controls 2')
    controls(1)
    tap(g,'b')
    assert g.r('layout') == 1
    save = ram(g)
    finish(g)
    g = title(save)
    shot(g,TITLE,'Continue')
    title_match(g,'title.png',123)
    for key,want in (('left',2),('right',0),('right',1),('left',0)):
        tap(g,key)
        assert read(g,'pg_choice')==want
    assert read(g,'layout') == 1
    through_black(g,'a',60)
    assert g.r('run_area') == 1 and g.r('layout') == 1
    finish(g)
    for key,result in [('down',2),('up',3)]:
        g = title(save)
        tap(g,key)
        tap(g,'start',3)
        shot(g,TITLE)
        g.p.button_press('a')
        g.step(26)
        if result==3:
            art_match(g,'title_2.png',(0,101,160,144))
        shot(g,TITLE,'Hold to erase' if result==3 else 'Hold for new')
        g.step(33)
        assert read(g,'pg_hold') == 59
        g.p.button_release('a')
        g.step(5)
        assert not read(g,'pg_hold') and ram(g)==save
        through_black(g,'a',61,hold=60)
        assert page(g) is None and read(g,'pg_result') == result
        assert g.r('layout')==0 and g.r('room')==92
        finish(g)


def title_match(g, ref, y):
    # The logo and the figure above the menu have independent animations.
    art_match(g,ref,(0,101,160,144))
    frames = []
    for _ in range(32):
        a,b = [g.p.memory[i] for i in (0xfe98,0xfe9c)]
        assert a==b
        frames.append(a)
        g.step()
    assert frames.count(y)==frames.count(y-1)==16


def hints():
    g = title()
    shot(g,TITLE,'New game')
    title_match(g,'title_3.png',123)
    tap(g,'up')
    assert read(g,'pg_choice')==1
    through_black(g,'a',60)
    tap(g,'start')
    turn(g,'right')
    turn(g,'a')
    shot(g,BOOK)
    for key in ['right','right','right','a']:
        turn(g,key)
        alignment(g,page(g),'Four tabs')
    shot(g,BOOK)
    tap(g,'b')
    signs = [
        [(3,3,'B JUMP','UP JUMP'),(3,5,'B AGAIN','UP AGAIN'),(12,10,'A SLASH')],
        [(3,3,'DOWN B ROLL'),(3,5,'TAP SIDE TWICE'),(3,7,'TO DASH')],
        [(3,8,'HOLD'),(3,10,'INTO WALL'),(3,12,'TO SLIDE'),(3,14,'B KICK','UP KICK'),
         (20,8,'HOLD A','B SHOOT'),(20,10,'SHOOT','     ')],
        [(3,4,'IN AIR'),(3,6,'DOWN A TO'),(3,8,'BOUNCE ON'),(3,10,'LANTERN')],
        [(9,15,'HOLD DOWN A'),(9,17,'TO HEAL')],
    ]
    for i,words in enumerate(signs):
        if i:
            g.walk(i)
        for j in range(2):
            g.step(4)
            layout = g.r('layout')
            assert layout == (i+j)%2
            for x,y,*lines in words:
                text = lines[layout%len(lines)].ljust(max(map(len,lines)))
                tiles = [{' ':0,'+':186}.get(c,170+ord(c)-65) for c in text]
                for key,expected in [('map_tiles',tiles),('map_colours',[11]*len(text))]:
                    start = SYM[key]+32*y+x
                    assert g.p.memory[start:start+len(text)]==expected,(i,layout,text,key)
            shot(g,None,f'Opening {i+1} / keys {layout+1}')
            if i==2:
                state = save_state(g)
                g.w('px',150)
                g.w('inv',255)
                g.step(28)
                shot(g,None,f'Shoot / keys {layout+1}')
                load_state(g,state)
            if not j:
                for key in ('start','left','a','start'):
                    tap(g,key,14)
    finish(g)


def first_tips():
    # The first use has its own battery flag beyond the two run records.
    def seen(g):
        return {i for i,b in enumerate(ram(g)[0x400:0x417]) if b==0x5a}

    uploads = []
    def watch_tips(g):
        m = g.p.memory
        start = None
        def begin(_):
            nonlocal start
            if read(g,'pw_dirty')!=BANK['pg_tip_0']:
                return
            assert m[0xff44]==144
            for key in ('send_n','send_map','send_tiles','send_rows','bgq_n','palette_dirty','split'):
                assert not read(g,key),key
            blocks = 2*read(g,'pw_wide')+sum(read(g,'pictures',6*i+2) for i in range(5))
            start = g.p._cycles(),blocks

        def end(_):
            nonlocal start
            if start:
                then,blocks = start
                uploads.append((g.p._cycles()-then+64*blocks)/912)
                start = None
            g.flush()

        g.p.hook_register(BANK['vblank'],SYM['vblank'],begin,None)
        g.p.hook_deregister(0,SYM['after_vblank'])
        g.p.hook_register(0,SYM['after_vblank'],end,None)

    rows = []
    durations = []
    def wait(g, item, label=None):
        m = g.p.memory
        name = f'pg_tip_{item}'
        count = 0
        for i in range(162):
            before = g.logic
            g.step()
            assert g.logic==before+1,(item,count,i)
            if g.r('power_pop')!=6 or g.r('pw_badge')!=128+item:
                if count:
                    break
                continue
            if g.r('pw_dirty'):
                continue
            oam = m[0xfe00:0xfea0]
            sprites = [(y,t) for y,x,t,a in zip(*[oam[j::4] for j in range(4)])
                       if y and a&8 and t<18]
            if not sprites:
                continue
            y = sprites[0][0]
            n = g.r('pw_wide')
            assert sprites==[(y,2*k) for k in range(n)]
            rows.extend(sum(top<=line<top+16 for top in oam[::4])
                        for line in range(y,y+16))
            if not count:
                at = SYM[name]
                assert m[1,0x8000:0x8000+32*n]==m[BANK[name],at:at+32*n]
                assert item in seen(g)
            count += 1
            if count==8 and label:
                shot(g,None,label)
        assert 50<=count<=60 and not g.r('power_pop'),(item,count,g.t,g.info())
        durations.append(count)

    def flare(g,i):
        for key,val in [('pw_drop_left',120),('pw_drop_x',g.r('px')),
                        ('pw_drop_y',g.r('py')),('pw_flare_id',i)]:
            g.w(key,val)
        g.step(3)
        assert g.r('run_flare')==i

    for layout,key in enumerate(('up','select')):
        g = game(1)
        watch_tips(g)
        g.clear()
        g.w('layout',layout)
        g.step(12)
        weapon(g,7)
        g.step(6)
        shot(g,None,f'Floor / keys {layout+1}')
        wait(g,21,f'Compare hint / keys {layout+1}')
        assert seen(g)=={21}
        tap(g,key)
        assert g.r('blade')==7
        wait(g,7,'Snuffer’s cap' if not layout else None)
        assert seen(g)=={7,21}
        data = ram(g)
        finish(g)
        g = title(data)
        tap(g,'start',65)
        g.clear()
        g.step(8)
        weapon(g,7)
        g.step(75)
        assert not g.r('power_pop')
        tap(g,key)
        g.step(15)
        assert not g.r('power_pop') and seen(g)=={7,21}
        finish(g)
        g = title(data)
        tap(g,'down')
        g.p.button('a',delay=62)
        g.step(130)
        assert not seen(g)
        finish(g)

    g = game(1)
    watch_tips(g)
    g.clear()
    g.step(12)
    weapon(g,1)
    tap(g,'start')
    shot(g,CARD)
    tap(g,'b',12)
    g.step(80)
    assert not g.r('power_pop') and seen(g)=={21}
    for i in range(16):
        g.clear()
        g.step(4)
        weapon(g,i)
        tap(g,'up')
        assert g.r('blade' if i in BLADES else 'ember')==i
        wait(g,i)
    g.clear()
    g.step(4)
    for i in range(5):
        flare(g,i)
        wait(g,16+i,'Hard wax' if i==2 else None)
    assert seen(g)==set(range(22))
    flare(g,0)
    g.step(24)
    assert not g.r('power_pop')
    finish(g)
    # First a name occupies the pop, then ten extra weapons fill OAM.
    # The flare must wait for both to clear before consuming its flag.
    g = game(1)
    watch_tips(g)
    g.clear()
    g.step(12)
    for j in range(1,11):
        g.put(j,WEAPON,g.r('px')+20+8*j,g.r('py'),j)
    weapon(g,7)
    flare(g,1)
    for tick in range(97):
        g.step()
        assert g.r('pw_badge')<128
        if tick==11:
            assert g.r('power_pop')==4
        if tick>=62:
            assert g.r('oam_i')>=100
    assert not seen(g)
    g.clear()
    wait(g,17)
    weapon(g,4)
    g.clear()
    g.step(100)
    assert seen(g)=={17}  # walking away before START leaves it available
    finish(g)
    assert max(rows)<=10 and len(uploads)==len(durations) and max(uploads)<10,(max(rows),uploads)
    print('16 weapons, 5 flares, START, two layouts, visible frames',min(durations),max(durations),
          'peak sprites per hint line',max(rows),'VBlank lines',round(max(uploads),3))


def payments():
    g = shop()
    g.w('blade',7)
    g.w('masks',2)
    g.w('wax',1)
    visit(g,2,-2)
    tap(g,'a')
    assert read(g,'pg_note') == 2 and not read(g,'run_sold')
    tap(g,'b')
    assert g.wax()==1000 and g.r('masks')==2
    finish(g)
    g = shop()
    visit(g,2)
    shot(g,SHOP,'Stall')
    tap(g,'a')
    shot(g,SHOP,'Too dear')
    assert read(g,'pg_note') == 1 and not read(g,'run_sold')
    turn(g,'right')
    turn(g,'right')
    assert read(g,'pg_choice') == 3  # no third weapon
    tap(g,'a')
    shot(g,SHOP,'Full health')
    assert read(g,'pg_note') == 3 and not read(g,'run_sold')
    tap(g,'b')
    def cost(slot):
        hi,lo = (g.r('run_prices',2*slot+i) for i in (0,1))
        return int(f'{hi:02x}{lo:02x}')
    purse = 1000-cost(0)
    g.w('wax',1)
    visit(g,2)
    tap(g,'a',16)
    assert (g.wax(),g.r('run_sold'),g.r('blade')) == (purse,1,1)
    assert [g.a(i,'hits') for i in g.find(WEAPON)] == [0]
    for layout in range(2):
        g.w('layout',layout)
        g.step(3)
        tap(g,'start')
        shot(g,CARD,'Comparison' if not layout else 'Comparison 2')
        assert line(g,10).split()==['TWIN','PIN'] and line(g,12).strip()=='NEEDLES'
        before = g.p.screen.image.tobytes()
        turn(g,'right')
        shot(g,MAP)
        assert line(g,14)[2:5]=='6/6' and line(g,14)[15:19]==f'{purse:04}'
        assert line(g,16)[13:19]==''.join(f"{read(g,'run_points',i):02x}" for i in range(3))
        turn(g,'up')
        shot(g,MAP)
        turn(g,'left')
        assert page(g)==CARD and before==g.p.screen.image.tobytes()
        turn(g,'left')
        shot(g,CONTROLS)
        turn(g,'right')
        assert page(g)==CARD and before==g.p.screen.image.tobytes()
        tap(g,'start')
    g.w('masks',4)
    visit(g,2,-2)
    assert read(g,'pg_choice')==3
    assert line(g,16).split()==['B','BUY','A','BACK']
    tap(g,'b',12)
    purse -= cost(3)
    assert g.wax()==purse and g.r('masks')==5
    for i in range(3):
        g.w('run_oils',i,i)
    visit(g,2,-1)
    offered = read(g,'run_offer',3)
    assert offered not in [read(g,'run_oils',i) for i in range(3)]
    assert read(g,'pg_item') == 16+offered and int(line(g,10)[17:19]) == cost(4)
    purse -= cost(4)
    tap(g,'b')
    shot(g,SWAP)
    assert read(g,'run_sold')==9
    tap(g,'right')
    tap(g,'b',12)
    assert g.wax()==purse and [g.r('run_oils',i) for i in range(3)]==[0,offered,2]
    finish(g)

    g = rest(True)
    visit(g,4,1)
    shot(g,CHOOSE,'Choose an oil')
    assert read(g,'pg_choice')==1
    tap(g,'a')
    shot(g,SWAP,'Replace an oil')
    tap(g,'left')
    tap(g,'a',12)
    assert g.r('run_oils',2)==1
    visit(g,6)
    shot(g,PRIZES,'Prize doors')
    tap(g,'right')
    tap(g,'a',12)
    assert g.r('run_prize') & 4
    visit(g,6)
    tap(g,'a',12)
    assert g.r('run_prize') & 8
    visit(g,3)
    shot(g,FORGE,'Forge')
    tap(g,'right')
    tap(g,'a')
    shot(g,TEMPER,'Pick a temper')
    tap(g,'right')
    chosen = read(g,'run_cards',1)
    tap(g,'a',12)
    assert g.r('run_ember_temper') == 1<<chosen
    visit(g,5)
    shot(g,CABINET,'Cabinet')
    assert line(g,12)[16:19]=='140'
    tap(g,'down')
    assert read(g,'pg_choice')==4
    tap(g,'up')
    tap(g,'a')
    shot(g,CABINET,'Upgrade')
    assert line(g,12)[16:19]=='220' and line(g,1)[15:19]=='0860'
    tap(g,'b',12)
    assert g.r('run_up')==1 and g.wax('run_bank')==860
    finish(g)

    g = rest()
    g.w('run_offer',255,1)
    g.w('run_offer',255,2)
    visit(g,4)
    turn(g,'right')
    assert read(g,'pg_count')==1 and not read(g,'pg_choice')
    oil = read(g,'run_offer')
    tap(g,'a',12)
    assert g.r('run_oils')==oil
    g.w('run_blade_temper',3)
    visit(g,3)
    tap(g,'a')
    assert read(g,'pg_note')==3
    tap(g,'b')
    finish(g)

    g = game()
    g.crossing()
    visit(g,7)
    shot(g,MIRROR,'Mirror')
    for key,choice in [('up',0),('down',0),('right',1),('a',1),('left',0)]:
        tap(g,key)
        shot(g,MIRROR)
        assert read(g,'pg_choice')==choice and not read(g,'outfit')
    tap(g,'a',15)
    assert not g.r('outfit')
    finish(g)


def take():
    for layout,(held,floor,level,bits,held_level,held_bits) in enumerate(((2,7,1,0,3,33),(9,12,2,8,2,0))):
        g = game(1)
        g.step(10)
        g.clear()
        hand = ('blade','ember')[layout]
        g.w(hand,held)
        g.w('marks_due',1)  # closing the pages brings its marks back
        g.w('layout',layout)
        g.w('run_'+hand+'_level',held_level)
        g.w('run_'+hand+'_temper',held_bits)
        weapon(g,floor)
        g.q.extend(((0xdd02,level),(0xdd03,bits)))
        g.step(4)
        tap(g,'start')
        shot(g,CARD,('Compare blades','Compare embers')[layout])
        before = g.p.screen.image.convert('RGB')
        # The rolled power and the side arrows are dynamic. Compare layout 0 shows the rebuilt Match spear at (16,8,48,48).
        art_match(g,('compare.png','compare_2.png')[layout],(0,8,160,128),omit=[(16,8,48,48)] if layout==0 else ())
        for key in ['right','right','a','right','right','right']:
            turn(g,key)
        assert page(g)==CARD and before.tobytes()==g.p.screen.image.convert('RGB').tobytes()
        if layout:
            turn(g,'up')
            shot(g,CARD)
        tap(g,('up','select')[layout],14)
        shot(g,None)
        assert g.r(hand)==floor and g.r('run_'+hand+'_level')==level
        assert g.r('run_'+hand+'_temper')==bits
        finish(g)


def stock():
    g = game(1)
    g.step(10)
    names = set()
    for item in range(16):
        g.clear()
        weapon(g,item)
        tap(g,'start')
        shot(g,CARD)
        load = 'MEDIUM' if item in (6,10,14) else 'LIGHT'  # level III beside the Pin or fork
        assert line(g,0)[1:19]==f'LIGHT  LOAD {load:>6}', (item,line(g,0))
        assert line(g,10)[:10].strip()==('PIN' if item<8 else 'LIGHTNING')
        if item>=8: assert line(g,12)[:10].strip()=='FORK'
        assert line(g,14)[16:19]=='III' and line(g,4)[8:12]=='TAKE'
        for x in (13,17):
            assert line(g,7)[x:x+2]=='__'
        alignment(g,CARD,f'Comparison {item}')
        names.add((line(g,10)[10:],line(g,12)[10:]))
        tap(g,'b')
    assert len(names)==16
    finish(g)
    g = rest()
    forge(g)
    g.w('run_shards',2)
    visit(g,5)
    for i,cost in enumerate((140,220,320)):
        assert line(g,12)[16:19]==str(cost)
        tap(g,'a',12)
        assert read(g,'run_up')==i+1
    assert line(g,12)[16:19]=='MAX' and line(g,1)[1:5]=='____'
    shot(g,CABINET,'Three steps')
    tap(g,'b',12)
    for i in range(4):
        g.w('run_bank',0,i)
    g.w('run_up',3)
    visit(g,5)
    assert read(g,'pg_choice')==1
    tap(g,'a')
    assert read(g,'pg_note')==1 and not read(g,'run_up',1)
    tap(g,'start')
    g.w('run_met',255-32)  # No visit to the chandler yet.
    visit(g,5)
    turn(g,'right')
    turn(g,'right')
    assert read(g,'pg_choice')==3 and line(g,14).strip()=='LOCKED'
    assert line(g,16).split()==['B','BACK']
    tap(g,'b',14)
    g.w('run_met',255)
    for i,steps in enumerate((3,3,1,1,1,1,1,1)):
        g.w('run_up',steps,i)
    visit(g,5)
    tap(g,'right')
    tap(g,'a')
    assert read(g,'pg_note')==2
    tap(g,'b')
    finish(g)


def meters():
    g = game()
    for room,x,y,pop in ((1,1,112,2),(2,0,144,2),(3,54,112,6)):
        g.walk(room)
        g.w('px',x)
        g.w('py',y)
        g.w('inv',220)
        g.w('glow',0)
        g.step(12)
        if pop==2:
            g.w('masks',3+room)
        else:
            g.p.button_press('a')
        for _ in range(30):
            g.step()
            if g.r('power_pop')==pop:
                break
        g.step(4)
        assert g.r('power_pop')==pop
        # The ink is on rows 4..10 of each 8x16 sprite. Leave the entire sign clear.
        m = g.p.memory
        row = [m[j:j+4] for j in range(0xfe00,0xfea0,4)
               if m[j] and m[j+2]<18 and m[j+3]==g.r('pw_ink')]
        assert len(row)==g.r('pw_wide') and all(12<=s[1]<=156 for s in row)
        top = row[0][0]-12
        first,last = ((3,7),(8,14),(4,10))[room-1]
        assert 0<=top<=144-7
        world = top+g.r('cam_y')
        assert world+7<=first*8-3 or world>=(last+1)*8+3
        shot(g,None,('Health below sign','Health','Empty Glow')[room-1])
    finish(g)


def spark():
    g = game(2)
    g.w('run_seed',219)  # Deal Last Spark on the fifth stand.
    g.step(2)
    g.walk(node_of(g,CHANDLER))
    g.w('wax',1)
    visit(g,2,-1)
    assert line(g,12).strip()=='LAST SPARK'
    tap(g,'a',18)
    assert g.wax()==990 and g.r('run_sold')==16
    assert all(g.p.memory[0xdd03+i*16]!=4 for i in gifts(g,2))
    visit(g,2)
    assert not line(g,6)[17:19].strip() and not line(g,10)[17:19].strip()
    tap(g,'start',15)
    # Walk into a spike and then hot wax with a single flame left.
    for kind in (2,3):
        g.w('cells',kind,7*16+4)
        g.w('px',64)
        g.w('py',112)
        g.w('masks',1)
        g.w('inv',0)
        g.w('arrival',0)
        g.step(90)
        if kind==2:
            assert g.r('masks')==1 and g.r('run_spent')==1
            tap(g,'start')
            turn(g,'right')
            turn(g,'a')
            for _ in range(2):
                if line(g,12).strip()=='LAST SPARK':
                    break
                turn(g,'down')
            shot(g,OILS,'Spent oil')
            assert line(g,14).strip()=='ALREADY SPENT'
            tap(g,'start',16)
    shot(g,DEATH,'Hot wax')
    assert line(g,12).split()==['FELL','TO','HOT','WAX']
    finish(g)


def play():
    doors()
    smith()
    oil_rack()
    upgrade_colors()
    accounts()
    stall()
    stock()
    take()
    menus()
    rack()
    leaves()
    maps()
    hints()
    first_tips()
    payments()
    check_death()
    check_ending()
    spark()
    meters()
    sheet = Image.new('RGB',(4*172,((len(pictures)+3)//4)*170),'#181820')
    pen = ImageDraw.Draw(sheet)
    for i,(name,img) in enumerate(pictures.items()):
        x,y = (i%4)*172+6, (i//4)*170+4
        pen.text((x,y),name,fill='#f3d499')
        sheet.paste(img,(x,y+16))
    sheet.save(HERE/'pages.png')
    if os.getenv('SHEET_3X'):
        sheet.resize((sheet.width*3,sheet.height*3),Image.Resampling.NEAREST).save(os.environ['SHEET_3X'])


if __name__ == '__main__':
    {'play':play, 'rooms':rooms, 'fight':fight, 'power':power}[sys.argv[1]]()
    print('returns',dict(counts),'stack',max(stacks),'VBlank lines',round(max(flips),3),
          'longest ordinary turn',round(max(turns,default=0),3))
    assert max(stacks)<=24 and max(flips)<10 and max(turns,default=0)<=2.01
