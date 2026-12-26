from proof_power import *
import traceback
s=Cart()
for f in (combos_test,near,effects,sums,chain,balance):
    try:f(s)
    except:traceback.print_exc()
