"""Draw the two electric guns. Run with Python and Pillow from anywhere."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
RAY = ROOT / "knight_gun_ray.blood"
MARK = "// Drawn by work/art/draw/gun_ray.py"


def strand(draw, grade, phase, length, vertical=False, centre=4):
    """Round each fork of the braid over the other, with an unbroken white core."""
    def stroke(x, y, width, ink):
        lo = y - width//2
        hi = lo + width - 1
        draw.line((lo,x,hi,x) if vertical else (x,lo,x,hi), ink)

    for x in range(length):
        u = (x + phase*2) % 8
        if grade == 1:
            twist = (-2,-2,-1,0,1,2,2,2)[u]
            for i, offset in enumerate((twist,-twist)):
                stroke(x,centre+offset,4,1)
                stroke(x,centre+offset,2,3 if phase and i else 2)
        else:
            bend = (0,0,-1,-2,1,1,0,0)[u]
            width = (4,0,10,9)[grade]
            if not phase:
                width -= 2
            y = centre+bend
            stroke(x,y,width,1)
            stroke(x,y,width-2,2 if width > 2 else 1)
            if phase:
                stroke(x,y,max(2,width-5),3)


def lightning(stage, grade):
    """74/75 alternate across a branch. V borrows tile 81 for its upper edge."""
    result = []
    for i in range(8):
        tile = Image.new("L",(8,8))
        d = ImageDraw.Draw(tile)
        if i in (2,3) and grade >= 2:
            # The vertical cross and the storm columns keep their own silhouette.
            for y in range(8):
                x = 4 if grade == 2 else 4+(0,1,0,-1,0,1,-1,0)[(y+stage*2)%8]
                r = 1 if grade == 2 else 2
                d.line((x-r,y,x+r,y),2 if stage else 1)
                if stage:
                    d.line((x-r+1,y,x+r-1,y),3)
            if i == 3:
                tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        elif i < 4 or i == 7:
            middle = 10 if i == 7 else 2 if grade == 2 else 4
            strand(d, grade, stage, 8, i>=2 and i<4, middle)
            if i&1 and i != 7:
                tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT if i<2 else Image.Transpose.FLIP_TOP_BOTTOM)
        elif i < 6:
            path = [(0,4),(4,2),(3,6),(4,7)] if i==4 else [(4,0),(2,5),(5,3),(7,4)]
            d.line(path,1,4+grade)
            d.line(path,3 if stage else 2,2+grade)
        else:
            strand(d,grade,stage,8)
            r = min(4,stage+grade)
            d.polygon([(4,4-r),(4+r,4),(4,4+r),(4-r,4)],3 if stage else 2)
            if grade>=2:
                d.line((4,0,4,7),3 if stage else 2,2)
        result.append(tile)
    return result


def lance(stage, grade, vertical):
    """Three shared ember frames, then four brightnesses for each of four gauges."""
    pic = Image.new("L", (32, 16))
    draw = ImageDraw.Draw(pic)
    # Four stages of separation, fall and extinction. The body repeats
    # every three tiles, with a fourth tile reserved for the exit plume.
    if stage < 3:
        for x, y, size in ((1, 7, 4), (9, 5, 3), (15, 8, 5), (22, 6, 2)):
            y += (6, 2, 0)[stage] + (size % 3 - 1) * (3 - stage)
            x += stage
            r = max(1, size + stage - 3)
            draw.polygon([(x-r, y), (x-r+1, y-r), (x+1, y-r+1), (x+r, y-1),
                          (x+r-1, y+1), (x-1, y+r)], 1)
            if stage:
                draw.polygon([(x-r+1, y), (x+1, y-r+1), (x+r-1, y-1), (x, y+r-1)], 2)
                if stage == 2:
                    draw.line((x, y, x+1, y-1), 3, 2)
    else:
        # The first hit lights the core. A skewer takes it up one more step.
        radius = ((2,2,2,3),(2,3,3,4),(3,4,5,6),(4,5,6,8))[grade][stage-3]
        for x in range(24):
            r = radius + (radius < 8 and (x+stage*3)%12 in (0,1,2))
            for j in range(r):
                ink = 1 if j == r-1 else 2 if j >= r-2 and j else 3
                for y in (7-j,8+j):
                    pic.putpixel((x,y),ink)
        # A wire crosses in front of the white core, then ducks behind it.
        # Wrap around the three-tile repeat so there is no seam as it turns.
        if grade >= 2:
            pitch = 24 if grade == 2 else 12
            for y in range(max(0,6-radius), min(16,10+radius)):
                for start in range(0,24,pitch):
                    x = start + y + (stage-3)*3
                    for k,ink in enumerate((2,1,1,3,2)):
                        pic.putpixel(((x+k)%24,y),ink)
    tiles = [pic.crop((x, y, x + 8, y + 8)) for y in (8, 0) for x in range(0, 32, 8)]
    # A lance bursts out of each struck body, across its path.
    for tile, sign in ((3, 1), (7, -1)):
        t = Image.new("L", (8, 8))
        if stage >= 2:
            d = ImageDraw.Draw(t)
            tip = 7 if stage >= 5 else 6
            d.polygon([(0,0),(2,1),(5,tip),(5,2),(7,3),(6,0)],1)
            d.polygon([(1,0),(4,tip-1),(4,1),(6,0)],2)
            d.line((2,0,4,tip-3),3,2)
            if sign < 0:
                t = t.transpose(Image.Transpose.ROTATE_180)
        tiles[tile] = t
    return [t.transpose(Image.Transpose.TRANSPOSE) if vertical else t for t in tiles]


def planes(tile):
    for y in range(8):
        for bit in (1, 2):
            yield sum((128 >> x) for x in range(8) if tile.getpixel((x, y)) & bit)


def bolt(i):
    pic = Image.new("L", (8,16))
    d = ImageDraw.Draw(pic)
    if i<16:
        grade, lane = divmod(i,4)
        strand(d,grade,3 if lane<2 else 1,16 if lane&1 else 8,lane&1,4 if lane&1 else 8)
    elif i==16:
        d.line((7,15,2,9,6,10,2,4),2,3)
        d.line((7,15,2,9,6,10,2,4),3)
    else:
        d.point([(1,3),(5,7),(3,11)],3)
    return pic


def coil(i):
    pic = Image.new("L", (16,32))
    draw = ImageDraw.Draw(pic)
    if not i:
        draw.polygon([(8,5),(10,13),(15,16),(10,18),(8,27),(6,18),(0,16),(6,13)],1)
        draw.ellipse((3,11,12,20),2)
        draw.ellipse((5,13,10,18),3)
        draw.line((8,9,8,22),3,2)
    else:
        x,y = 3-i,7-3*(i-1)
        draw.ellipse((x,y,15-x,31-y), outline=1,width=4)
        draw.ellipse((x+1,y+1,14-x,30-y),outline=2,width=3)
        draw.ellipse((x+2,y+2,13-x,29-y),outline=3,width=2 if i==1 else 1)
        if i==3:
            draw.rectangle((5,0,10,31),0)
        else:
            draw.polygon([(0,14),(15,12),(15,19),(0,17)],3)
    return pic


FORK = """
................................ ................................ ............................1222 ............................1222 ..................aaaaaaaaa..... ..................aaaaaaaaaaaaa. .....................111111.....
................................ ................................ ...aaaaaaa........11111111112332 ...aaaaaaa........11111111112332 ...aaaaaaaa......acccccccccc.... ...aaaaaaaa......acccccccccccccc ...2222222.........113333331111.
................................ ................................ ..abbcccbba......133333333332332 ..abbcccbba......133333333332332 ..acccccccca.....cbbbbbbbbbb.... ..acccccccca.....cbbbbbbbbbbbbbb .22111111122......13333333333331
................................ ........................aaa..... .abccccbba.......322222222222222 .abccccbba.......322222222212223 .acccccccccca...abaaaaaaaaa..... .acccccccccca...abaaaaaaaaaaaaa. .211333111122....133322222222311
....aaaaaaa....aaaaaaa.......... ....aaaaaaa....aaaaaaaaabcca.... .abccaaaaaaa....1211111111111222 .abccaaaaaaa....1211331133111223 .accaaaaaaacaaaaca.............. .accaaaaaaacaaaaca......ccaa.... 2113311111111222133221111211111.
...aaaaaaaaa..abbbbbbb.......... ...aaaaaaaaa..abbbbbbbbabcca.... abccbaaaaaaaaaa.31.............. abccbaaaaaaaaaa.31..31..31..1123 acccaaaaaaaacccab..........aa... acccaaaaaaaacccab.......ccccaa.. 211312121212113313221.3..2..3...
..abbbbaaabbaabaaaaaaa.......... ..abbbbaaabbaabaaaaaaaaabbba.... abcbbaaaaaaabbca2............... abcbbaaaaaaabbca2............113 acccaaaaaaaacccaaaaaaaaaaaaccaaa acccaaaaaaaacccaaaaaaaaaccccccaa 21311212121211321221...23332....
..abbaabaababaaaaaaaaa.......... ..abbababababaaaaaaaaaaaaaa..... abbbbaaaaaaabbca1............... abbbbaaaaaaabbca1............... acccaaaaaaaacccacccccccccccccccc acccaaaaaaaacccacccccccccccccccc 2131121212121132121....33333....
.abbaaabaaaabaa................. .abbaababaaabaa................. abbbbaaaaaaabbca1............... abbbbaaaaaaabbca1............... acccaaaaaaaacccabbbbbbbbbbbccccc acccaaaaaaaacccabbbbbbbbcccccccc 2111121212121132121..223333322..
.aaaaaabaaaaaabaaaaaaa.......... .aaaaababaaaaabaaaaaaaaaaaa..... abbbbaaaaaaabbba3............... abbbbaaaaaaabbba3............113 abbcaaaaaaaabcbaaaaaaaaaaaaccaaa abbcaaaaaaaabcbaaaaaaaaaccccccaa 21111212121211321221...33333....
..aaaaabaaaaaaabbbbbbb.......... ..aaaababaaaaaabbbbbbbbabcca.... .abbbaaaaaaaaaa.21.............. .abbbaaaaaaaaaa.21..31..31..1123 .abbaaaaaaabaaaac..........aa... .abbaaaaaaabaaaac.......ccccaa.. .21111111111122212221..23332....
..aaaaaaaaaa..aaaaaaaa.......... ..aaaaaaaaaa..aaaaaaaaaabcca.... ..aabbaaaaaa....1311111111111111 ..aabbaaaaaa....1311331133111223 .abbbbbbbbbba...ba.............. .abbbbbbbbbba...ba......ccaa.... .21111111111122.132221311211311.
..aaaaaaaaa....aaaaaaa.......... ..aaaaaaaaa....aaaaaaaaabbba.... ..abbbaaaaaa.....233333333332332 ..abbbaaaaaa.....233333333312223 ..aabbbbbbba....acaaaaaaaaa..... ..aabbbbbbba....acaaaaaaaaaaaaa. ..2211111122.....132222222222311
.aaaaa.......................... .aaaaa..................aaa..... ..abbba..........122222222222332 ..abbba..........122222222222332 ..abbbaaaaa......bcccccccccc.... ..abbbaaaaa......bcccccccccccccc ..211122222.......13333333333331
.aaaa........................... .aaaa........................... .abbba............11111111112222 .abbba............11111111112222 .abbba...........abbbbbbbbbb.... .abbba...........abbbbbbbbbbbbbb .21112.............112222221111.
.aaaa........................... .aaaa........................... .aaaa.......................1222 .aaaa.......................1222 .aaaaa............aaaaaaaaa..... .aaaaa............aaaaaaaaaaaaa. .22222...............111111.....
""".splitlines()[1:]

NEEDLE = """
..abbbbb........................ ..abbbbb........................ ..abbbbb........................ ..abbbbb...........b............
.abcbaaa........................ .abcbaaa........................ .abcbaaa........................ .abcbaaa.......a..bbb..a........
abcba........................... abcba........................... abcba.................aa........ abcba...........b..bbb..b.......
acbaaaaa11...................... acbaaaaa11...................... acbaaaaaaa...........ca....aa... acbaaaaaaa.....bba.aababbb..a...
acbaaccc311..................... acbaaccc311..................... acbaaccccaa.......aa.caaa..ca... acbaaccccaa....aacaccacaaab..b..
.acbcccc33311111................ .acbcccc33311111.......bbb...... .acbcccccccaaaaaaabbcaabbaca.... .acbcccccccaaaacccccccccccaabcb.
.acbaaaa13331331111111.......... .acbaaaa13331331aaaaaa..bbb..... .acbaaaaacccaccbbbcccbbccbcaa... .acbaaaaacccacccccccccccccccaa..
aabccba..123122133333311111..... aabccba..1231221ccccccaaaba..... aabccba..abcabbccccccccccccbbaa. aabccba..abcabbccccccccccccccca.
acaabcb...1212213333333333333333 acaabcb...121221cccccccccccccccc acaabcb...ababbccccccccccccccccc acaabcb...ababbccccccccccccccccc
acbbcba...1212212222222222211111 acbbcba...121221bbbbbbbbbbbaaaaa acbbcba...ababbccccccccccccbbaa. acbbcba...ababbccccccccccccccca.
bbbaaa...122122122222222111..... bbbaaa...1221221bbbbbbbbaaa..... bbbaaa...abbabbbbbcccbbccbcaa... bbbaaa...abbabbcccccccccccccaa..
baabaaaa12221221111111.......... baabaaaa12221221aaaaaa.......... baabaaaaabbbabbaaabbcaabbaca.... baabaaaaabbbabbcccccccccccaabcb.
a.abbbbb22211111................ a.abbbbb22211111................ a.abbbbbbbbaaaaa..aa.caaa..ca... a.abbbbbbbbaaaaaacaccacaaab..b..
...aabbb211..................... ...aabbb211..................... ...aabbbbaa..........ca....aa... ...aabbbbaa....bba.aababbb..a...
....aaaa11...................... ....aaaa11...................... ....aaaaaa............aa........ ....aaaaaa......b..bbb..b.......
................................ ................................ ................................ ...............a..bbb..a........
""".splitlines()[1:]

AIM = """
........31...... ...12211a..aaa..
........31...... ....1233aaaccba.
........31...... ...11221bccbbcba
........31...... ..122121cbbaabcb
........31...... .1121132cacaaabb
.......1321..... .1221123bacca.ab
.......1321..... .1221.12aacca.ab
.......1321..... .1221....acca.ab
.......1322..... .1221....acca...
.......1322..... .11221..accaa...
......133221.... ..122211bcca....
......133221.... ...12222cca.....
......133221.... ...11111aaa.....
......133221.... ...12222bca.....
......133221.... ...12222bca.....
......133221.... ...11111aaa.....
.....aaa11111... ....122331......
.....acb22221... ....122331......
.....acb22221... ....122331......
.....aaa11111... ....122331......
.....acc22221... ....122331......
....accb112221.. ....122331......
...aacca..12211. .....2231.......
...acca....1221. .....2231.......
ba.acca....1221. .....1231.......
ba.accaa21.1221. .....1231.......
ba.accab3211221. .....1231.......
bbaaacac2311211. ......13........
bcbaabbc121221.. ......13........
abcbbccb12211... ......13........
.abccaaa3321.... ......13........
..aaa..a11221... ......13........
""".splitlines()[1:]

def fork(level, step):
    # The discharge occupies frames 0 and 1. The next arc starts on 4.
    pic = [list(row.split()[level-1]) for row in FORK]
    lit = (3,3,2,1,1,1,2,3)[step]
    coils = [(7,), (6,8), (6,8,10), (6,8,10), (5,7,9), (5,7,9), (5,7,9)][level-1]
    for x in coils[:(lit*len(coils)+2)//3]:
        for y in range(6 if level <= 2 else 5, 11 if level < 5 else 10):
            pic[y][x] = '3' if level == 7 else 'c'
    if level == 7:
        if step & 1 or step < 2:
            for y in range(5,11):
                for x in range(21,30):
                    r = (x-25)**2 + (y-8)**2
                    pic[y][x] = '3' if r < (19 if step < 2 else 10) else '2' if r < 16 else '.'
        if step < 2:
            for y in range(6,10):
                pic[y][26:] = list(('2' if y in (6,9) else '3')*6)
    else:
        steel = level in (3,4)
        start = 15 if level < 3 else 17
        tip = (22,26,32,32,32,32)[level-1]
        white = '3' if steel else 'c'
        if step < 3:
            for row in pic:
                for x in range(start-1,32):
                    if row[x] == ('2' if steel else 'b'):
                        row[x] = white
        gaps = [(8,9)] if level < 3 else [(5,10)] if steel else [(4,5),(10,11)]
        for top,bottom in gaps:
            if step < 2:
                for x in range(start,tip):
                    z = (0,1,2,1)[(x//2+step)%4] if steel else (x+step)//2%2
                    for y in range(top,bottom+1):
                        pic[y][x] = white if 0 <= y-top-z < (3 if steel else 1) else '2' if steel else 'a'
            elif step >= 4:
                width = 3 if steel and step >= 6 else 2
                x = start + round((step-4)*(tip-start-width-1-2*steel)/3)
                for y in range(top,bottom+1):
                    z = (0,1,2,1,0,1,2)[(y-top+2*(step-3))%7] if steel else (y-top+step-3)%2
                    for k in range(width):
                        pic[y][x+z+k] = white
    return pic


def needle(level, flash):
    pic = [list(row.split()[(level-1)//2]) for row in NEEDLE]
    if level == 2:
        # A steel collar and a diamond point.
        for y in range(4,13):
            w = (4-abs(y-8))//2
            pic[y][23-w:25+w] = '1'+'3'*(2*w)+'1'
    elif level == 4:
        # A pair of swept hooks at the foot of the hot point.
        for s in (-1,1):
            for k in range(6):
                pic[8+s*(k+1)][21-k:24-k] = 'aca'
    elif level == 6:
        # Leave air on both sides of the shaft, even at full flash.
        for y in range(16):
            r = abs(y-8)
            pic[y][15:] = '.'*17
            if r <= 2:
                pic[y][15:25] = ('a' if r==2 else 'b' if r else 'c')*10
            if 1 <= r <= 7:
                x = 21-r
                pic[y][x:x+4] = 'abca' if r < 7 else 'ba..'
            if r <= 6:
                w = 9-r
                pic[y][23:23+w] = 'b' + ('c' if flash or r < 3 else 'b')*(w-2) + 'a'
    if flash:
        for y in range(6):
            pic[y][:8] = ['c' if c=='b' else c for c in pic[y][:8]]
        for y in range(3,14):
            x = 25 if level == 6 else 23
            w = 3 if y==8 else 1 if abs(y-8)<3 else 0
            pic[y][x-w:x+w+1] = ('3' if level<=2 else 'c')*(2*w+1)
    return pic


def upright(pic, aim):
    return list(zip(*pic))[::-1] if aim == 1 else list(zip(*pic[::-1]))


def held_art():
    """The hand streams one drawing. Downward forks reuse the up tiles flipped vertically."""
    tiles, poses, rows = {}, {}, []
    for is_fork in (True, False):
        for level in range(1,8):
            for aim in range(3):
                for step in range(8 if is_fork else 2):
                    pic = fork(level,step) if is_fork else needle(level,step and not aim)
                    x0,y0 = (3,12) if is_fork else (3,7)
                    flip = is_fork and aim == 2
                    if aim:
                        pic = upright(pic,1 if flip else aim)
                        x0,y0 = (2,28) if aim==1 else (5,3)
                        if not is_fork:
                            for y,line in enumerate(AIM):
                                if (y>=16) == (aim==1):
                                    grip = line.split()[aim-1]
                                    pic[y] = grip if level<5 else grip.translate(str.maketrans('123','abc'))
                    data,pose = [],[]
                    for y in range(0,len(pic),16):
                        for x in range(0,len(pic[0]),8):
                            block = [row[x:x+8] for row in pic[y:y+16]]
                            inks = set(c for row in block for c in row)-{'.'}
                            if not inks:
                                continue
                            assert inks <= set('123') or inks <= set('abc'),(level,aim,x,y,inks)
                            paint = 3 if inks <= set('abc') else 4
                            pose.extend([((16-y if flip else y)-y0)%256,(x-x0)%256,len(data)//16,paint+64*flip])
                            for line in block:
                                for bit in (1,2):
                                    data.append(sum(128>>i for i,c in enumerate(line) if '.123.abc'.index(c)&bit))
                    assert len(data)<=128
                    tile = tiles.setdefault(bytes(data),len(tiles))
                    arrangement = poses.setdefault(tuple(pose),len(poses))
                    rows.append((tile,arrangement,len(pose)//4))
        if is_fork:
            split = len(tiles)
    out = ['fn held(mut p: pepper.sm83.Asm) {','    let bank = p.rom.len() / pepper.sm83.BANK_SIZE']
    for pose,i in poses.items():
        out.append(f'    p.data("ray_pose_{i}",[{",".join(map(str,pose))}])')
    out.append('    while p.rom.len()%16 != 0 { p.op([0]) }')
    # The tile pointers use the next bank for forks, this one for needles.
    for data,i in list(tiles.items())[split:]:
        out.append(f'    p.data("ray_frame_{i}",[{",".join(map(str,data))}])')
    out.append('    p.align_page()')
    out.append('    p.label("ray_rows")')
    for tile,pose,n in rows:
        out.append(f'    p.addr((bank+{int(tile<split)}).to_u8(),"ray_frame_{tile}",0); p.addr({n},"ray_pose_{pose}",0)')
    out.append('    assert p.rom.len() <= (bank+1)*pepper.sm83.BANK_SIZE')
    out.append('    p.bank(bank+1)')
    for data,i in list(tiles.items())[:split]:
        out.append(f'    p.data("ray_frame_{i}",[{",".join(map(str,data))}])')
    out.append('    assert p.rom.len() <= (bank+2)*pepper.sm83.BANK_SIZE')
    return '\n'.join(out)+'\n}\n'


def sheet(name, images):
    rows = []
    for y in range(images[0].height):
        rows.append("    " + " ".join("".join(".123abc"[im.getpixel((x,y))] for x in range(im.width)) for im in images))
    return 'pub const '+name+': str = """\n'+'\n'.join(rows)+'\n    """\n'


def write():
    frames = [lightning(t, h) for h in range(4) for t in range(4)]
    for vertical in (False, True):
        frames += [lance(t, 0, vertical) for t in range(3)]
        frames += [lance(t, grade, vertical) for grade in range(4) for t in range(3,7)]
    source = RAY.read_text().split(MARK)[0] + MARK + """
fn art(mut p: pepper.sm83.Asm) {
    p.align_page()
    p.label("ray_art")
"""
    for frame in frames:
        source += "    p.op([" + ",".join(str(b) for tile in frame for b in planes(tile)) + "])\n"
    source += "}\n\n"
    rings = [coil(i) for i in range(4)]
    rings += [p.transpose(Image.Transpose.ROTATE_90).crop((0,0,32,32)) for p in rings]
    source += sheet("COIL", rings)
    source += sheet("BOLTS", [bolt(i) for i in range(18)])
    RAY.write_text(source + held_art())


if __name__ == "__main__":
    write()
