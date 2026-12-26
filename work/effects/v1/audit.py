from test import *
from collections import defaultdict,Counter
import csv,hashlib
B=0x8000
def word(v):return v.to_bytes(2,'little')
def hz(pair):return round(131072/(2048-(int.from_bytes(pair,'little')&2047)),1)
def read(k):
    pulse=k.startswith('pulse_')
    a=begin=B+s[k]
    rows=[]
    while rom[a]:
        d=rom[a]&127
        if pulse:
            env=rom[a+2];lo,hi=rom[a+3:a+5];duty=rom[a+1]>>6
            if hi==0:
                code=lo if lo<32 else {32:16,33:17,34:18,35:19,36:16,37:17,38:16}[lo]
                ptr=B+s['fx_keys']+64+2*code
            else:ptr=a+(7 if hi==1 else 3)
            rows.append((d,hz(rom[ptr:ptr+2]) if env>>4 else 0,duty,env))
            a+=11 if hi==1 else 5
        else:
            rows.append((d,rom[a+2],rom[a+1]));a+=3
    return rows,rom[begin:a+1]
def table(filename,rows):
    with open(filename,'w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
def inventory():
    scripts={k:read(k) for k in s if k.startswith(('pulse_','noise_'))}
    keys=sorted({k[6:] for k in scripts})
    exact=defaultdict(list); dupe=defaultdict(list)
    report=[['script','frames','pulse Hz by step, 0=gap','pulse frames','noise NR43 by step (hex)','noise frames','byte-identical pair ID']]
    for k in keys:
        p,pb=scripts.get('pulse_'+k,([],b'')); n,nb=scripts.get('noise_'+k,([],b''))
        length=max(sum(x[0] for x in a) for a in (p,n))
        exact[pb,nb].append(k)
        if nb:dupe[nb].append(k)
        report.append([k,length,' '.join(str(x[1]) for x in p),' '.join(str(x[0]) for x in p),' '.join('%02x'%x[1] for x in n),' '.join(str(x[0]) for x in n),hashlib.sha256(pb+b'|'+nb).hexdigest()[:10]])
    table('inventory.tsv',report)
    print('scripts',len(scripts),'named',len(keys),'unique pairs',len(exact),'pulse',sum(k.startswith('pulse') for k in scripts))
    print('duplicates',[v for v in exact.values() if len(v)>1]);print('same noise',[v for v in dupe.values() if len(v)>1])
    print('counts',Counter('alt' if k.startswith('trill_') else 'weapon' if k.startswith(('hit_','kill_')) and k!='kill_note' else 'other' for k in keys))
    for label,ks in [('warn',ids[:30]),('attacks','cut spear twins shot scatter scissors hook whip hammer cap gob needle mines halo jet swarm'.split()),('rewards','combo_s combo_m combo_l cross_cut fire_line spin snip catch thorns stun black_cap discovery warm lit burning blazing wicked grade payout'.split()),('all',keys)]:
        pp=[[x[1] for x in scripts.get('pulse_'+k,([],))[0] if x[1]] for k in ks]
        f=sum(pp,[]); lengths=[row[1] for row in report if row[0] in ks]
        print(label,len(ks),min(f),max(f),min(lengths),max(lengths),'in kill band',sum(any(1048<=v<=2342 for v in l) for l in pp),'3+ distinct',sum(len(set(l))>=3 for l in pp))
    print('both voices',sum(bool(r[2] and r[4]) for r in report[1:]))
if __name__=='__main__':inventory()
