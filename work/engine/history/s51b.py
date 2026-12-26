from edk import Ed
import os
K=Ed(os.environ['WORK']+'/knight.blood')
K.r("""    p.cp(WEAPONS)
    p.when(.NC) { p => p.a(1) }
    p.store("digit")
""","""    p.cp(5)
    p.when(.NC) { p => p.a(1) }
    p.store("digit")
    p.cp(3)
    p.when(.NC) { p => p.add(FIRST_EMBER - 3) }
""")
K.save()
P=Ed('proofs.py')
P.r("0 not in k and 3 not in k","0 not in k and 8 not in k"); P.r("in(0,3)\n","in(0,8)\n")
P.r("((BRUTE,1),(NEEDLEFLY,2))","((BRUTE,2),(NEEDLEFLY,1))")
P.r("enumerate((1,4,0xFF,0xFF))","enumerate((1,9,0xFF,0xFF))"); P.r("((32,1),(128,4))","((32,1),(128,9))"); P.r("eq(g.r('near_weapon'),5)","eq(g.r('near_weapon'),10)"); P.r("eq((g.r('ember'),g.r('run_reward')),(4,0))","eq((g.r('ember'),g.r('run_reward')),(9,0))")
P.save()
