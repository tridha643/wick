"""Writes ../knight_toys.blood from the toy drawings."""
from toys import *
from export_hero_art import art, nl
out = [open('toy_head.blood.txt').read()]; tf = lambda b: 'true' if b else 'false'
for n, (a, _, _) in PICS.items(): out.append(art(n.upper(), a))
out.append(f'const PICTURES: str = "{" ".join(PICS)}"\nconst MOVES: str = "{" ".join(TOYS)}"\n')
out.append('fn pictures() -> Vec<Pic> {\n    [\n' + ''.join(f'        pic({p}, {tf(f)}, {n.upper()}),\n' for n, (a, p, f) in PICS.items()) + '    ]\n}\n')
out.append('/// Whether it loops, then picture, frames to hold it, mirrored.\nfn moves() -> Vec<(bool, Vec<(u8, u8, u8)>)> {\n    [\n' + ''.join(f'        ({tf(l)}, [{", ".join(f"({names.index(p)}, {h}, {f})" for p, h, f in v)}]),   // {k}\n' for k, (v, l) in TOYS.items()) + '    ]\n}\n')
word = lambda c: c[0] | c[1] << 5 | c[2] << 10; hexes = lambda s: ', '.join(f'0x{word(c):04X}' for q in s for c in q)
out.append('fn colours() -> Vec<u64> {\n    [' + hexes(COLOURS) + ']\n}\n')
out.append('fn warmth() -> Vec<u64> {\n    [\n' + ''.join(f'        {hexes(s[i:i + 4])},\n' for s in WARMTH for i in (0, 4)) + '    ]\n}\n')
out.append(open('toy_tail.blood.txt').read())
if __name__ == '__main__': open('../knight_toys.blood', 'w').write('\n'.join(out)); print(len(PICS), 'pictures', len(TOYS), 'moves')
