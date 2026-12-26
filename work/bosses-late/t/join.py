import os
D='/tmp/late/parts/'; r=lambda n: open(D+n+'.part').read()
s=r('head')+'\n'+r('moth')+r('moth_looks')
landed=os.path.exists('./knight_rig.blood')
s=s.replace('//RIGMEMORY\n','    rig_memory(mut p)\n')
if os.path.exists(D+'snuffer.part'):
    s+='\n'+r('snuffer')+'\n'+r('snuffer_dusk')+'\n'+r('snuffer_end'); s=s.replace('//SNUFFER\n',open(D+'snuffer_row').read()).replace('//SNUFFER_EMIT\n','    snuffer(mut p)\n')
else: s=s.replace('//SNUFFER\n','').replace('//SNUFFER_EMIT\n','')
import re
s=re.sub(r'(?<![\w.])rig\.(?=[a-zA-Z])','pepper.knight_rig.',s)
open('/tmp/late/knight_bosses_late.blood','w').write(s)
