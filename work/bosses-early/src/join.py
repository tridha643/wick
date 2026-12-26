import os,re
D=os.path.dirname(os.path.abspath(__file__))+'/'
WORK=os.environ.get('WORK',os.path.expanduser('~/.cache/wick/bosswork'))
old=open(D+'husk_original.blood').read()
hrow=old[old.index('        pepper.knight.Boss {'):old.index('    ]\n}')]
husk=old[old.index('// ---- the husk ----'):]
head=open(D+'head.blood').read()
rows=hrow; em='    husk(mut p)\n'; body=''
for n in('worm','bell','drain'):
    if os.path.exists(D+n+'.blood'):
        row,t=open(D+n+'.blood').read().split('//ROW\n')
        rows+=row; body+=t; em+=f'    {n}(mut p)\n'
out=head.replace('//BOSSES\n',rows).replace('//EMIT\n',em)+body+'\n'+husk
out=re.sub(r'(?<![\w.$"/])rig\.(?=[A-Za-z])','pepper.knight_rig.',out)
open(WORK+'/knight_bosses.blood','w').write(out)
open(WORK+'/knight_rig.blood','w').write(open(D+'rig.blood').read())
