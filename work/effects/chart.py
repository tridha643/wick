from pathlib import Path
import wave, hashlib, csv, numpy as np
versions=['old','new']
html="""<!doctype html><html><meta charset=utf-8><style>
body{font:14px/1.45 var(--font-sans);color:var(--foreground);margin:0} .pair{display:grid;grid-template-columns:3.5em 1fr 4em;align-items:center;gap:12px;margin:10px 0}.v{text-align:right;font-variant-numeric:tabular-nums}svg{width:100%;height:35px;display:block}.note{font-size:13px;color:var(--muted-foreground)} strong{font-weight:500} .lab{margin:18px 0 7px}.foot{border-top:1px solid var(--border);margin-top:16px;padding-top:12px}
</style><body><strong>One kill and three wax drops</strong>
<div class="note">Each mark starts an effect during the 452 ms after the kill at 2.54 s.</div>"""
def row(label,shapes,v,color):
    return f'<div class="pair"><span>{label}</span><svg viewBox="0 0 540 35" preserveAspectRatio="none" fill="var(--chart-{color})"><rect width="540" height="35" fill="var(--muted)" />{shapes}</svg><span class="v">{v}</span></div>'
counts=[]
for i,v in enumerate(versions):
    r=list(csv.DictReader(open(v+'-trace.tsv'),delimiter='\t'))[:1195]
    onset=[j for j in range(152,179) if r[j]['pulse_start'] or r[j]['noise_start']]
    html+=row(v.title(),''.join(f'<rect x="{(j-152)*20}" y="4" width="7" height="27"/>' for j in onset),str(len(onset)),i+1)
    counts.append((sum(bool(x['pulse_start'] or x['noise_start']) for x in r),sum(int(x['ch1']) for x in r),sum(int(x['ch1'])*int(x['ch4']) for x in r)))
html+='<div class="note">The old kill launches a bonus and three pickups. The new strike lands immediately, answers on the next sixteenth and groups the wax into one ping.</div>'
for n,(label,scale) in enumerate([('Frames with a new effect over 20 seconds',180),('Pulse channel occupied',1195),('Both effects channels occupied',1195)]):
    html+=f'<div class="lab"><strong>{label}</strong></div>'
    for i,v in enumerate(versions):
        a=counts[i][n];value=str(a) if not n else f'{a/scale:.1%}'
        html+=row(v.title(),f'<rect width="{540*a/scale:.2f}" height="35"/>',value,i+1)
html+='<div class="foot note">Same 197 requests over Rootwell, both mixes at −23 LUFS. Occupancy counts effect scripts with nonzero envelope settings at frame end. The music can borrow the remaining time.</div></body></html>'
Path('timing.html').write_text(html)
print('Timing summary',counts)
