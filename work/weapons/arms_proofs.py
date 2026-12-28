from proofs import *
AIMS = {8: (22.5, 45), 9: (19.2, 56), 11: (20.7, 103.5), 12: (22, 45), 13: (21, 42), 14: (24, 48), 15: (20, 40)}  # Level I damage per second on one brute and on three.

# PyBoy may report a callback error as unraisable and continue ticking.
hook_errors=[]
def register(g,bank,address,callback,context):
 def guard(arg):
  try:callback(arg)
  except Exception:hook_errors.append(traceback.format_exc())
 g.p.hook_register(bank,address,guard,context)

def check_hooks():
 if hook_errors:
  errors=hook_errors[:]
  hook_errors.clear()
  raise AssertionError('\n'.join(errors))

def hit_log(g):
 log=[];r=g.p.register_file
 register(g,BANK['power_hit'],SYM['power_hit'],lambda n:log.append((n,r.C,r.B,r.E)),'power_hit')
 return log

def equip(i,d=0):
 g=arena(x=72)
 if i not in [0,8]:
  g.put(0,WEAPON,72,80,i);g.q.append((0xDD02,1));g.step(3);g.press('up',n=2);g.step(4)
  assert g.r('blade' if i in BLADES else 'ember')==i,(i,g.info())
 g.clear();g.w('layout',1);g.w('glow',9);g.w('dir',d);g.w('face',d);g.step(3)
 return g
def practice(g,i,d=0,k=BRUTE,dist=None):
 if dist is None:dist={10:51}.get(i,24)
 x=72+dist*(1-2*d)
 g.put(0,k,x,80,240,1-d)
 g.w('inv',100);g.w('pin_flash',0);g.step(2)
 return x
def bench(i,d=0,targets=1):
 # What the Match does hangs on where it takes him, so on the thumb: from the fastest there is to an easy one.
 if i==2:return sum(mash(i,d,targets,every) for every in range(4,10))/6
 return mash(i,d,targets,2)
def mash(i,d,targets,every):
 g=equip(i,d)
 xs=[practice(g,i,d)]
 # The Scatter's blast is short, one throw of the Chain spear hooks what stands close, and the Queen's moths also hunt behind him.
 for j,off in enumerate({9:(-4,20),12:(14,28),15:(18,-43)}.get(i,(18,36))[:targets-1],1):
  xs.append(xs[0]+off*(1-2*d))
  g.put(j,BRUTE,xs[j],80,240,1-d)
 if targets>1:g.step(4)
 # Strength runs out in ten seconds, so what's lost is counted and given back each frame.
 lost=[0]
 def count(_):
  for j in range(len(xs)):
   at=0xC400+16*j+F['hits'];lost[0]+=240-g.p.memory[at];g.p.memory[at]=240
 register(g,BANK['camera'],SYM['camera'],count,None)
 for f in range(600):
  # The Match spear takes him along, so with it he's free, and turns round when nobody is left in front of him.
  for n,v in [('px',72)]*(i!=2)+[('push',0),('inv',100),('glow',9)]:g.w(n,v)
  turn=[]
  if i==2 and not g.r('sp_state'):
   way=-1 if g.r('dir') else 1
   if all((x-g.r('px'))*way<=0 for x in xs):turn=['right' if way<0 else 'left']
  for j,x in enumerate(xs):
   for n,v in [('x',x),('state',0),('dir',1-d),('rest',200),('knock',0)]:g.a(j,n,v)
   if len(xs)>1:g.a(j,'open',120)
  if i in BLADES:
   g.hold('a',*turn) if f%every<min(2,every-1) else g.hold(*turn)
  else:g.hold('b')
  g.step()
 g.p.stop(False)
 return lost[0]/Q/10
def dash_bench(i,d):
 # As in bench(), hit a replenished brute 24 pixels away for 600 LCD frames.
 # Reverse as soon as the move allows. Reset spacing only between passes,
 # keeping hit stop, stun, dash cooldown and the target's last hit intact.
 g=equip(i,d)
 g.goto(GREAT_HALL,120-24*(1-2*d),176)
 g.clear();g.w('waves',0);g.w('layout',1);g.step(5)
 g.put(0,BRUTE,120,176,240,1-d);g.step(2)
 lost=0
 def count(_):
  nonlocal lost
  at=0xC400+F['hits']
  lost+=240-g.p.memory[at]
  g.p.memory[at]=240
 register(g,BANK['camera'],SYM['camera'],count,None)
 t=0;passes=set()
 for f in range(600):
  if g.r('dash_time'):t=-1
  elif t<0 and not g.r('stop') and (not g.r('cut') or g.r('arm_arc')>=197):
   d=1-d;t=0;g.w('px',120-24*(1-2*d))
  if t>=0:t+=1
  for k,v in dict(x=120,state=0,dir=1-d,rest=200,knock=0).items():g.a(0,k,v)
  g.w('inv',200);g.w('glow',9)
  side='left' if d else 'right'
  g.hold(*([side] if t in (1,3,4) else [])+(['a'] if t==4 else []));g.step()
  if g.r('cut'):
   assert g.r('arm_arc')>=130,(i,f,g.r('arm_arc'))
   if g.r('dash_time'):passes.add(g.r('dash_n'))
 check_hooks()
 assert len(passes)>=10,(i,len(passes))
 g.p.stop(save=False)
 return lost/Q/10

def dash_damage(blades):
 for i in blades:
  dash=[dash_bench(i,d) for d in (0,1)]
  chain=[bench(i,d) for d in (0,1)]
  check_hooks()
  print('blade',i,'dash DPS',dash,'chain',chain,flush=True)
  assert all(0<dash[d]<chain[d] for d in (0,1)),(i,dash,chain)

def lines(g):
 # What didn't fit is after the end, where it only shows on lines with room.
 rows=[g.m(0xc000+j) for j in range(0,g.r('arm_ends'),4) if g.m(0xc000+j)]
 return max([sum(1 for y in rows if t<=y<t+16) for t in rows] or [0])
def shoot(g,i,steps=18):
 g.press('a' if i in BLADES else 'b',n=2);g.step(steps)
def both_targets(i,d):
 for k in (CRAWLER,BRUTE,'boss'):
  g=equip(i,d)
  dist={10:53}.get(i,24)
  sign=1-2*d
  if k=='boss':
   g.goto(YARD,100,144);g.w('inv',100);g.w('dir',d);g.w('face',d);g.w('layout',1);g.w('glow',9)
   g.w('boss_x',100+dist*sign);g.w('boss_y',176);g.w('boss_dir',1-d);g.step(2)
  else:
   x=practice(g,i,d,k,dist)
   g.a(0,'open',100);g.a(0,'x',x);g.step()
  log=hit_log(g);shoot(g,i,24)
  damage=60*Q-g.r('boss_hp') if k=='boss' else 240-g.a(0,'hits')
  assert damage>0,(i,d,k,damage,calls(log,'power_hit'),g.info(),g.r('arm_arc'),g.r('arm_delay'))
def rule(i,d,yes):
 g=equip(i,d);s=1-2*d
 dist={4:34,5:51 if yes else 32,9:15 if yes else 24,10:52 if yes else 20,13:35}.get(i,24)
 x=practice(g,i,d,CRAWLER if i==4 else BRUTE,dist)
 g.a(0,'x',x);g.a(0,'open',100 if i!=6 or yes else 0);g.a(0,'dir',1-d)
 if i==0:g.w('after_roll',15 if yes else 0)
 if i==1:g.w('streak',8 if yes else 0)
 if i==2:g.w('cut_next',1 if yes else 0);g.w('chain_wait',30)
 if i==3:g.a(0,'dir',d if yes else 1-d)
 if i==7:g.a(0,'hits',119 if yes else 120)
 if i==8:g.q.append((0xdc0f,55 if yes else 0))
 if i==11 and yes:g.put(1,BRUTE,72+51*s,80,200,1-d);g.a(1,'open',30)
 if i==12 and yes:
  # Catch it mid-rush, beyond the reach of the sword.
  g.a(0,'x',72+52*s);g.a(0,'state',2);g.a(0,'wait',20)
 if i==13 and yes:
  for j,v in enumerate([90,72+18*s,0,72,0,0,0,0,56,1]):g.q.append((0xda80+j,v))
 if i==14 and yes:g.w('cells',128,80+((x+16 if not d else x-1)//16))
 if i==15:g.w('haste',30 if yes else 0)
 g.step()
 if i in BLADES:palette(g,i,d,yes and i!=4)
 log=hit_log(g)
 if i==1:
  # Only what the threads end in can be critical: the string's last blow, when they all meet.
  t=0
  while len(calls(log,'power_hit'))<6 and t<70:g.hold(*(['a'] if t%2==0 else []));g.step();t+=1
  hits=[b for _,b,_ in calls(log,'power_hit') if b&127<4]
  assert len(hits)==6 and [bool(b&128) for b in hits]==[False]*5+[yes],(i,d,yes,hits,g.r('streak'))
  return
 shoot(g,i)
 if i==4 and yes:
  assert g.a(0,'x')!=x,(i,d,x,'no drag')
  palette(g,i,d,True)
  shoot(g,i)
 hits=[b for _,b,_ in calls(log,'power_hit') if b&127<4]
 want=[False,True] if i in (4,11) and yes else [yes]
 assert hits and [bool(b&128) for b in hits]==want*int(len(hits)/len(want)),(i,d,yes,hits,want,g.r('arm_halo'),g.a(0,'x'),g.r('arm_dy'),g.r('arm_full'),g.a(0,'hits'))
 if i==7 and yes:assert g.a(0,'kind')==0 or g.a(0,'state') in (5,6)
def frame(i,d):
 g=equip(i,d);g.step(20);log=[];m=g.p.memory
 def h(_):
  log.append(tuple(m[SYM[n]] for n in ['keys','cut','shots_n','roll_time','anim_now']))
 register(g,BANK['draw_cut'],SYM['draw_cut'],h,None)
 g.hold('a' if i in BLADES else 'b');g.step(3)
 k=16 if i in BLADES else 32
 t=next(j for j,r in enumerate(log) if r[0]&k)
 assert log[t][1 if i in BLADES else 2],(i,d,log)
 if i in BLADES:
  g.hold('down','b','left' if d else 'right');g.step(3)
  assert next(r[1:4] for r in log if r[0]&32)[::2]==(0,23),(i,d,log)
def pair(i,d):
 g=equip(i,d);g.step(25)
 for j,x in enumerate((48,96)):g.put(j,BRUTE,x,80,220,j);g.a(j,'open',100)
 g.w('inv',129);g.step(2)
 for t in range(70):
  g.w('inv',129)  # Keep the hero visible throughout the attack.
  if i in BLADES:
   g.hold('a') if not t%2 else g.hold()
  else:g.hold('b')
  g.step()
  assert lines(g)<=10,(i,d,t,lines(g),g.r('oam_i'))
  o=g.p.memory[0xFE00:0xFEA0]
  actors={o[k+2]//8 for k in range(0,160,4) if 0<o[k]<160 and 0<o[k+1]<168 and o[k+2]<56 and not o[k+3]&8}
  eq(actors,{0,1},f'both neighbours {i}/{d} frame {t}')
def pixels(i,d):
 g=equip(i,d);g.step(24);m=g.p.memory;seen=set()
 g.p.hook_deregister(0,SYM['after_vblank'])
 def check(_):
  g.flush()
  if i==2:g.w('words',1)    # words on the screen put the Match spear in sprites; the background has it otherwise
  if not g.r('hit_on') or not g.r('cut'):return
  pts=[]
  for j in range(0,g.r('oam_i'),4):
   y,x,t,c=m[0xc000+j:0xc004+j]
   if not 218<=t<240 or not y:continue
   for v in range(16):
    a=0x8000+t*16+2*(15-v if c&64 else v);bits=m[0,a]|m[0,a+1]
    for u in range(8):
     if bits&(128>>u):pts.append((x-8+(7-u if c&32 else u)+g.r('cam_x'),y-16+v+g.r('cam_y')))
  assert pts,(i,d,g.r('cut'),g.r('arm_arc'))
  box=[g.r('hit_x'),g.r('hit_y')];box.extend((box[0]+g.r('hit_w')-1,box[1]+g.r('hit_h')-1))
  got=[f(axis) for f in (min,max) for axis in zip(*pts)]
  # Around what hurts, they leave faint silver and fire in the air: nothing may hit where there's nothing to see. That the
  # solid part keeps to the box is up to blade_moves.py, which won't write art that doesn't.
  err=[max(0,got[0]-box[0]),max(0,got[1]-box[1]),max(0,box[2]-got[2]),max(0,box[3]-got[3])]
  # The Match is held against his side: its box starts at his middle, behind the ink.
  if i==2 and not g.r('cut_aim'):near=2*d;assert err[near]<=20;err[near]=0
  assert max(err)<=4,(i,d,g.r('arm_arc'),g.r('cut'),box,got,err)
  seen.add(g.r('arm_arc')//3)
 register(g,0,SYM['after_vblank'],check,None)
 for j in range(g.r('w_steps')):
  g.press('a',n=2);g.step((g.r('w_every') if j+1<g.r('w_steps') else g.r('w_pause'))-2)
 g.step(4);g.w('layout',0);g.step(2);g.press('up','b',n=2);g.step(34)
 g.w('py',49);g.w('vy',0);g.step(2);g.press('down','b',n=2);g.step(18)
 check_hooks()
 # The needles' third and fourth stab have rows of their own.
 eq(seen,{i*5+j for j in ([0,2,3,4] if i==4 else range(5))}-({11} if i==2 else set())|({40,41} if i==1 else set()),f'poses {i}/{d}')
def palette(g,i,d,ready):
 # Read the palette in actual handheld OAM on both halves of the pulse.
 colours=set();pilots={}
 for t in range(10):
  g.w('inv',129)
  g.step();fire=[];art=b''
  for j in range(0,160,4):
   y,x,tile,attr=g.p.memory[0xFE00+j:0xFE04+j]
   if 0<y<160 and 0<x<168 and 200<=tile<212:
    colours.add(attr&7)
    fire.append(y);art+=bytes(g.p.memory[attr>>3&1,0x8000+tile*16:0x8020+tile*16])
   if i==6 and 0<y<160 and 0<x<168 and 218<=tile<240:
    assert attr&7!=2, 'white steel flash'
  # A few pictures of its fire take turns. Ready, one and the same picture jumps.
  if i==6:pilots.setdefault(art,set()).add(fire[0])
 # The Match's head burns in FIRE over a shaft in STEEL.
 if i==6:
  eq(colours,{3},'pilot stays FIRE')
  eq(max(map(len,pilots.values())),2 if ready else 1,'pilot flares when ready')
  return
 own={3,4} if i==2 else {4}
 eq(colours,own|{2} if ready else own,f'held blade {i}/{d} ready={ready}')

def crowd(i,slots):
 g=equip(i);g.goto(HALL,100,144);g.clear();g.step()
 actors=list(zip(slots,(40,58,76,126,144,162)))
 for n,(j,x) in enumerate(actors):
  g.put(j,CRAWLER,x,144,240,1,rest=250)
  g.a(j,'open',250)
  g.q.append((0xDC00+j*16+4,n*8))
 g.w('layout',1);g.step(20)
 missing=[0]*6;peak=0
 for f in range(96):
  if i>=8:g.hold('b')
  elif f%2:g.hold()
  else:g.hold('a')
  g.w('px',100);g.w('inv',129);g.w('glow',9)
  for j,x in actors:
   g.a(j,'x',x);g.a(j,'knock',0);g.a(j,'open',200);g.a(j,'hits',240)
  g.step()
  # Follow the same scanline up with any crawler the rocket has lifted.
  o=g.p.memory[0xFE00:0xFEA0]
  for n,(j,x) in enumerate(actors):
   y=108+g.a(j,"y")-144 if i==6 else 108
   line=[o[k:k+4] for k in range(0,160,4) if o[k]-16<=y<o[k]]
   seen=any(0<x<168 and tile//8==n and not attr&8 for _,x,tile,attr in line[:10])
   missing[n]=0 if seen else missing[n]+1
   assert missing[n]<=2,(i,slots,f,n,missing,line)
   peak=max(peak,missing[n])
 return peak

def path(i,d):
 g=equip(i,d);s=1-2*d
 if i==9:
  # Rebuilt Scatter fires a solid BG+OBJ cone blast instead of 3 pellets in `shots`.
  g.step(15);g.press('b',n=2)
  seen_cone=False;seen_bg=False;max_len=0
  for _ in range(20):
   g.step()
   if g.r('sc_mode'):
    seen_cone=True;max_len=max(max_len,g.r('sc_len'))
    if g.r('sc_bg_on')&1:seen_bg=True
  assert seen_cone and seen_bg and max_len>=48,(i,d,seen_cone,seen_bg,max_len)
  assert not g.r('sc_mode') and not (g.r('sc_bg_on')&1),(i,d,g.r('sc_mode'),g.r('sc_bg_on'))
  return
 if i==15:
  g.put(0,FLY,72+48*s,52,200,1-d);g.a(0,'open',100)
 g.step(15);g.press('b',n=2)
 frames=[]
 for _ in range(30):
  shots=[tuple(g.r('shots',at+j) for j in range(8)) for at in range(0,48,8) if g.r('shots',at)]
  if shots:frames.append(shots)
  g.step()
 assert frames,(i,d,'no shot')
 first=frames[0]
 eq(len(first),3 if i in (9,15) else 1)
 x=[((a[0][1]-76)*s+128)%256-128 for a in frames]
 y=[a[0][2] for a in frames]
 if i==11:
  # Two charge frames, then a stationary hit across the row.
  eq([(a[0][0],u,v) for a,u,v in zip(frames,x,y)],[(123,12,72),(122,12,72),(121,12,72)])
 if i in (8,9,14):
  speed={8:5,9:4,14:3}[i]
  assert len(x)>=5 and all(b-a==speed for a,b in zip(x,x[1:])) and set(y)=={72},(i,d,x,y)
 if i in (9,15):
  eq(sorted(a[4] for a in first),[0,2,254],'the fan opens')
  assert frames[2][1][2]>frames[2][0][2]>frames[2][2][2]
 if i==10:
  assert min(y)<y[0]<y[-1] and frames[-1][0][7]&128,(i,d,x,y,frames[-1])
 if i==12:
  turn=x.index(max(x))
  assert 0<x[0]<x[turn] and x[turn]>=40 and len(x)<23,(i,d,x,y)
  assert all(b-a==10 for a,b in zip(x,x[1:turn+1])) and len(set(y))==1,(i,d,x,y)
  assert 0<=x[-1]<=10 and all(a>=b for a,b in zip(x[turn:],x[turn+1:])),(i,d,x)
  assert not g.r('shots') and not g.r('wax_first'), 'the chain and its shadow retract'
 if i==13:
  assert x[0]<max(x) and x[-1]<=4 and len(x)<30 and y[-1]==80,(i,d,x,y)
 if i==15:
  assert min(y)<y[0] and g.a(0,'hits')<200,(i,d,x,y,g.a(0,'hits'))

def stun(i,d):
 g=equip(i,d);practice(g,i,d,CRAWLER)
 g.a(0,'rest',240);g.step()
 # Observe the actor at the end of the first damaging tick, before its next countdown.
 g.hold('b')
 for _ in range(25):
  g.step()
  if g.a(0,'hits')<240:break
 assert g.a(0,'hits')<240,(i,d,'miss')
 eq(g.a(0,'open'),14,f'ember stagger {i}/{d}')

def healing():
 for layout,button in enumerate(('b','a')):
  g=equip(7);g.w('layout',layout);g.w('masks',2);g.step(4)
  g.hold('down',button);g.step(80)
  eq(fields(g,'masks','glow','kindle'),(2,9,0),'Cap blocks spending glow on healing')
 g=equip(7);x=practice(g,7)
 g.w('masks',2);g.w('smoulder',120);g.w('relight',3);g.step()
 log=hit_log(g)
 for _ in range(3):
  g.a(0,'x',x);g.a(0,'knock',0);g.w('px',72);g.step()
  shoot(g,7,24)
 assert len(calls(log,'power_hit'))==3
 eq(fields(g,'masks','relight'),(2,3),'Cap blocks smoulder recovery')
 g.goto(LAMP_ROOM,70,112);g.w('layout',0);g.w('masks',2);g.step(4)
 assert g.r('near_lamp') and g.r('blade')==7
 g.press('up',n=2);g.step(30)
 eq(fields(g,'masks','resting'),(2,1),'nor does a lamp')
 for blade in (7,0):
  g=rootwell();rest=node_of(g,REST);g.w('blade',blade);g.w('masks',2);g.walk(rest)
  eq(fields(g,'run_kind','masks'),(REST,2 if blade==7 else g.r('masks_max')),f'rest room with blade {blade}')

def icons(i):
 g=arena()
 m=g.p.memory
 g.w('run_found',255,i//8)
 hand='blade' if i in BLADES else 'ember'
 def picture(x,y,w,h,label,offset,further=0):
  # Follow the visible window cells, including their VRAM bank.
  for j in range(w*h):
   cell=0x9c00+(y+j//w)*32+x+j%w
   tile=m[0,cell]
   dest=0x9000+16*(tile if tile<128 else tile-256)
   source=SYM[label]+offset+j*16
   eq(m[(m[1,cell]>>3)&1,dest:dest+16],[m[BANK[label]+further,source+k] for k in range(16)],f'pause icon {i} {label} tile {j}')
 for equipped in (i,i^1):
  g.w(hand,equipped)
  g.step(4)
  for button in ['start','right']+['down']*i:
   g.p.button(button,delay=2)
   g.step(7)
  assert m[SYM['page_up']] and m[SYM['pg_id']]==1
  eq(m[SYM['pg_item']],i)
  x,y=1+3*(i//4),28+20*(i%4)
  if i%2:picture(x,y//8,2,2,'ui_slots',64*i)
  else:picture(x,y//8,2,3,'ui_rack',96*(i//2))
  row=m[BANK['portrait_rows'],SYM['portrait_rows']+i]
  if row==255:picture(14,5,4,4,'ui_big',256*i)
  else:
   # The weapon in hand shows its own level, any other the first. 64 pictures fill a bank.
   n=row+max(g.r(f'run_{hand}_level')&127,1)-1 if equipped==i else row
   picture(14,5,4,4,'portrait_tiles',n%64*256,n//64)
  flame=0xfe10+4*(i//8)
  eq(m[flame:flame+2]==[y+24,x*8+17],equipped==i,f'in hand {i}')
  g.p.button('b',delay=2)
  g.step(14)
  assert not m[SYM['page_up']]
 g.p.stop(save=False)

def one_test(i):
 for d in (0,1):
  frame(i,d)
  rule(i,d,False)
  rule(i,d,True)
  both_targets(i,d)
  pair(i,d)
  if i in BLADES:pixels(i,d)
  else:
   path(i,d)
   stun(i,d)
  check_hooks()
 if i==7:healing()
 icons(i)
 peak=max(crowd(i,slots) for slots in ((0,1,3,6,9,11),range(6)))
 rates=[bench(i,d) for d in (0,1)]
 if i in AIMS:
  for d,one in enumerate(rates):
   three=bench(i,d,3)
   print('gun',i,'direction',d,'DPS on one and three',one,three,flush=True)
   for actual,aim in zip((one,three),AIMS[i]):
    assert abs(actual-aim)<=aim*0.05,(i,d,actual,aim)
 check_hooks()
 print('PASS',i,'DPS',*rates,'max consecutive misses',peak,flush=True)
 return rates

if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as p:rates=p.map(one_test,range(16))
 # The rebuilt Match spear targets ~20 single-target DPS (up from 12.8) while keeping 53 on three enemies.
 middle=sorted(v for pair in rates[:2]+rates[3:8] for v in pair)[7]
 print('the Match against the middle blade',max(rates[2])/middle)
 assert max(rates[2])<=2.2*middle
 for name,group in [('blades',rates[:2]+rates[3:8]),('embers',[rates[i] for i in range(8,16) if i not in AIMS])]:
  values=[v for pair in group for v in pair]
  ratio=max(values)/min(values)
  print(name,'max/min',ratio)
  assert ratio<1.25
 for i,(one,three) in AIMS.items():
  assert all(one*0.95<=v<=one*1.05 for v in rates[i]),(i,rates[i],one)
  three_rates=[bench(i,d,3) for d in (0,1)]
  print('aim',i,'one',rates[i],'three',three_rates)
  assert all(three*0.95<=v<=three*1.05 for v in three_rates),(i,three_rates,three)
