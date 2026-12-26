"""Joins parts/ into the repo copy work/bosses-late/knight_bosses_late.blood and $WORK/knight_bosses_late.blood."""
import os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); r=lambda n: open(f'{D}/parts/{n}').read()
s=r('head.part')+'\n'+r('moth.part')+r('moth_looks.part')+'\n'+r('snuffer.part')+'\n'+r('snuffer_dusk.part')+'\n'+r('snuffer_end.part')
s=s.replace('//SNUFFER\n',r('snuffer_row')).replace('//SNUFFER_EMIT\n','    snuffer(mut p)\n')
s=re.sub(r'(?<![\w.])rig\.(?=[a-zA-Z])','pepper.knight_rig.',s)
for to in (D,os.environ['WORK']): open(to+'/knight_bosses_late.blood','w').write(s)
