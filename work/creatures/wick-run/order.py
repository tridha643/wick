import re
def ed(f, subs):
    t = open(f).read()
    for a, b, n in subs:
        assert t.count(a) == n, (f, a, t.count(a)); t = t.replace(a, b)
    open(f, 'w').write(t)
W='pepper.knight_weapons.'
ed('rom/part1.txt', [
 ("The rest join once found. Numbers are the engine's: Pin, Match spear, Twin needles, Spark, Scatter.\nconst FIRST_POOL: u64 = 0x001F",
  f"The rest join once found: Pin, Twin needles, Match spear, Spark, Scatter.\nconst FIRST_POOL: u64 = 1 << {W}PIN.to_u64() | 1 << {W}NEEDLES.to_u64() | 1 << {W}MATCH.to_u64() | 1 << {W}SPARK_EMBER.to_u64() | 1 << {W}SCATTER_EMBER.to_u64()",1),
 ("What a new game has met: Pin and Spark.\nconst FIRST_FOUND: u64 = 0x0009", f"What a new game has met: Pin and Spark.\nconst FIRST_FOUND: u64 = 1 << FIRST_BLADE.to_u64() | 1 << FIRST_EMBER.to_u64()",1),
 ("FIRST_BLADE: u8 = 0\n", f"FIRST_BLADE: u8 = {W}PIN\n",1), ("FIRST_EMBER: u8 = 3\n", f"FIRST_EMBER: u8 = {W}SPARK_EMBER\n",1),
 ("LONG_NEEDLE: u8 = 11\n", f"LONG_NEEDLE: u8 = {W}NEEDLE_EMBER\n",1), ("WAX_MINES: u8 = 12\n", f"WAX_MINES: u8 = {W}MINES\n",1),
 ("Bits of the weapons that go in the blade hand.\nconst BLADE_BITS: u64 = 0x03E7", f"Bits of the weapons that go in the blade hand: the first eight.\nconst BLADE_BITS: u64 = (1 << {W}BLADES) - 1",1),
]+[(f"boss_weapon: {o},", f"boss_weapon: {W}{n},",1) for o,n in ((7,'WHIP'),(8,'HAMMER'),(14,'JET_EMBER'),(15,'MOTHS'),(9,'CAP'))])
ed('rom/part7.txt', [("            ld a,$FIRST_FOUND\n            ld [run_found],a\n", "            ld a,$first_low\n            ld [run_found],a\n            ld a,$first_high\n            ld [run_found+1],a\n",1)])
ed('rom/main.blood', [('0x001F','0x0307',2)])
ed('seeds.py', [('EMBERS = {3, 4, 10, 11, 12, 13, 14, 15}','EMBERS = set(range(8, 16)); FIRST = {0, 1, 2, 8, 9}',1),('set(range(5))','FIRST',2),('found = 31','found = 0x307',1)])
ed('saves.py', [("g.r('run_found') == 9","g.r16('run_found') == 0x101",1)])
ed('deeds.py', [('(0,1,2,5,6,7,8,9)','range(8)',1),('x not in (0, 3)]','x not in (0, 8)]',1),('((1, 7, 0), (2, 8, 3), (3, 14, 0), (4, 15, 4), (5, 9, 0))','((1, 5, 0), (2, 6, 3), (3, 14, 0), (4, 15, 4), (5, 7, 0))',1),
 ('run_found=[0x4F, 0]','run_found=[0x17, 1]',2),('<= {1, 2, 6}','<= {1, 2, 4}',1),('r.a in (0, 3)','r.a in (0, 8)',2),("g.r('ember') != 3","g.r('ember') != 8",1),("g.w('run_found', 11)","g.w16('run_found', 0x105)",2),
 ('blades = {0, 1, 2, 5, 6, 7, 8, 9}','blades = set(range(8))',1),('not in (0, 3, 255)','not in (0, 8, 255)',1)])
