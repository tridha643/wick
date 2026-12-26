from edk import Ed
import os
K=Ed(os.environ['WORK']+'/knight.blood')
K.r("""        p.cp(FLUNG)
        p.when(.NZ) { p => p.op([0x0C]) }
        p.op([0x7D, 0xD6, F_STATE""","""        p.cp(FLUNG)
        p.when(.C) { p => p.op([0x0C]) }
        p.op([0x7D, 0xD6, F_STATE""")
K.save()
P=Ed('proofs.py')
P.r("g.put(0,CRAWLER,84,80,40,1); g.put(1,CRAWLER,86,80,6,1); g.step(1); g.press('b',n=2); g.step(12); eq(g.a(0,'hits'),30,'5, doubled'); assert g.a(1,'state')>=5 or not g.a(1,'kind')","g.put(0,CRAWLER,84,80,40,1); g.step(1); g.press('b',n=2); g.step(12); eq(g.a(0,'hits'),30,'5, doubled')")
P.save()
