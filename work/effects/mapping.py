"""Check coverage against the frozen bank, including alternate scripts and old helpers."""
import csv,re
from pathlib import Path
src=Path('v1/knight_sfx_world.blood').read_text()
ids=re.findall('"([a-z_]+)"',src.split('] = [')[1].split(']')[0])
assert len(set(ids))==len(ids)==85
def table(file,rows):
    with open(file,'w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
groups={}
def assign(family,names,variation):
    for k in names.split():
        assert k not in groups,k
        groups[k]=family,variation
# Public IDs are the art/gameplay order. The original bank is read only by script name.
weapons='cut twins spear scissors hook whip hammer cap shot scatter gob needle mines halo jet swarm'.split()
names='PIN NEEDLES MATCH SCISSORS HOOK WHIP HAMMER CAP SPARK SCATTER GOB NEEDLE MINES HALO JET MOTHS'.split()
assert len(names)==len(weapons)==16
for i,k in enumerate(weapons):
    assign('strike',k,f'{i} {names[i]} release, see weapon table')
    assign('strike','hit_'+k,f'{i} {names[i]} contact, see weapon table')
    assign('reward','kill_'+k,f'{i} {names[i]} attack under one kill ring')
for i,name in enumerate(ids[:30]):
    kind='creature' if i<13 else 'boss'
    assign('danger',name+' trill_'+name,kind+' alarm, '+['short','long','clipped'][i%3]+' second rasp, leave noise for strikes')
assign('danger','phase ambush smoke_near rear','alarm before threat, extra gap for phase')
assign('danger','chain_low flicker heartbeat','low-level single rasp, rate limited')
assign('strike','full_hit thud burst finish boss_hit stagger crack echo','crack into body, heavier for stagger, echo softer')
assign('strike','clink clash ting','metal edge on contact, no reward interval')
assign('loss','hurt death loss expired','descending coarse buzz, duration by severity')
assign('loss','empty fizzle drip','dry mechanism, wet hiss or spent glow with low stop')
assign('spend','bag_0 bag_1 bag_2 bag_3 bag_4 bag_5','three sizes, alternating metal scatter')
assign('reward','kill_note chain_note tough_note cadence finisher boss_death','instant kit strike, chord reply or hook on grid')
assign('reward','wax_note wax_top','one quiet degree 2 per collection group')
assign('reward','rekindled smoke_back rest great great_lamp ability weapon clear temper oil upgrade','one current-chord ring, ritual hook when safe')
assign('reward','wildfire white_heat hard_wax quicksilver magnet','one ring with weapon texture')
assign('reward','combo_s combo_m combo_l cross_cut fire_line spin snip catch thorns stun black_cap discovery','chord answer, signature uses hook with weapon edge')
assign('reward','warm lit burning blazing wicked chain_up_note style_note','accent the chord answer or quote the hook')
assign('reward','count_note settled grade payout','one restrained tally group, longer final stamp')
assign('world','jump land roll dash wings cling bounce','air and surface contact')
assign('world','slam open wall bell lever splash surface web burn forge smoke','material texture, one mechanical motion')
assign('world','move choose page title_start outfit ready rush drop flare_appear flare_fade','short dry cue, no gain yet')
assign('world','kindle','quiet action during healing')
assign('world','kick hat snare','music-only, yield to any effect')
for hz in [330,392,440,523,587,659,784,880,1047]:assign('reward','burst_'+str(hz),'legacy ring by step')
scripts={r['script'] for r in csv.DictReader(open('inventory.tsv'),delimiter='\t')}
assert groups.keys()==scripts,(scripts-groups.keys(),groups.keys()-scripts)
aliases={'wax':'wax_note','low':'heartbeat','full':'rekindled','buy':'bag_3','flare_low':'flicker','flare_end':'expired','refuse':'empty'}
rows=[['kind','id','name','family','proposed variation']]
for i,name in enumerate(ids):
    f,v=groups[aliases.get(name,name)]
    if name=='refuse':v='two low blocked knocks, no trigger'
    rows.append(['world',i,name,f,v])
for name,(f,v) in sorted(groups.items()):rows.append(['script','',name,f,v])
rewards='combo_s combo_m combo_l cross_cut fire_line spin snip catch thorns stun black_cap discovery warm lit burning blazing wicked grade payout'.split()
for i,name in enumerate(rewards):
    f,v=groups[name]
    rows.append(['reward',i,name,f,v])
for i,name in enumerate(names):
    k=weapons[i]
    rows.append(['weapon',i,name,'strike',f'{k} / hit_{k} / kill_{k} (reward)'])
table('families.tsv',rows)
