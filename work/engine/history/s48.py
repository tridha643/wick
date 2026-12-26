from edk import Ed
import os
K=Ed(os.environ['WORK']+'/knight.blood')
K.r("""    p.load("wound_by")
    p.cp(SPARK)
    p.when(.NC) { p => p.op([0xCB, 0xC9]) }
    p.load("blow")
    p.op([0x47])
""","""    p.load("blow")
    p.op([0x47])
    for shot in [BLOW_SHOT, BLOW_BACK] {
        p.cp(shot)
        p.when(.Z) { p => p.op([0xCB, 0xC9]) }
    }
""")
K.save()
