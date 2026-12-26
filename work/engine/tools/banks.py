"""Finds calls and jumps from one switchable bank straight into another: the console would run whatever sits there.
usage: python3 banks.py FOLDER   (the folder with the .blood files and build/wick-knight.sym)
Shared code (bank 0) can be reached from anywhere. Everything else needs call_far."""
import re,sys,glob,os
at=sys.argv[1] if len(sys.argv)>1 else '.'
# The main loop runs with bank 1 in place, so it may call the home bank straight.
HOME={'bar_colour','slow_thirds'}
# Written into code of bank 1 only.
HOME_HELPERS={'level'}
bank={}
for l in open(at+'/build/wick-knight.sym'):
    a,n=l.split()
    if int(a[3:],16)<0x8000: bank[n]=int(a[:2],16)
bad=[]; seen=0
for f in sorted(glob.glob(at+'/knight*.blood')):
    here=None; inside=''
    for n,l in enumerate(open(f),1):
        if re.match(r'(pub |priv )?fn ',l): here=None; inside=re.search(r'fn ([\w.]+)',l)[1]
        l=l.split('//')[0]
        m=re.search(r'\bp\.label\("([a-z0-9_]+)"\)',l)
        if m: here=m[1]
        # `run_` stubs leave bank 1 selected, so only its own code may call one. `ask_run` puts the bank back.
        for to in re.findall(r'\bp\.(?:call|jump|jump_if)\((?:\.\w+, )?"(run_[a-z_]+)"\)',l):
            if to not in ('run_tick','run_home') and f.endswith('/knight.blood') and bank.get(here)!=1 and inside not in HOME_HELPERS: bad.append((f,n,here,to,'leaves bank 1 behind it'))
        for w,to in re.findall(r'\b(p\.call|p\.jump|p\.jump_if)\((?:\.\w+, )?"([a-z0-9_]+)"\)',l):
            if to not in bank: bad.append((f,n,here,to,'no such label')); continue
            seen+=1
            if here in HOME and bank[to]==1 or here=='music_tick' and to=='mu_step': continue
            if here in bank and bank[to] and bank[to]!=bank[here]: bad.append((f,n,here,to,'bank %d to bank %d'%(bank[here],bank[to])))
for f,n,h,to,why in bad: print(f'{os.path.basename(f)}:{n}: {h} -> {to}: {why}')
print(f'{seen} calls checked, {len(bad)} wrong'); sys.exit(bool(bad))
