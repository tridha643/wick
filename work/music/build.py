from pathlib import Path
from audit import load
import math
def getdeadpan():
 r,s=load("approved")
 a=s['mu_order_1']+0x4000
 rows=[]
 while r[a] not in (0,255):
  b=int.from_bytes(r[a+1:a+3],'little')+0x4000
  for i in range(b,b+4*r[a],4):rows.append(tuple(r[i:i+4]))
  a+=3
 return rows
chords='Dm G Dm Am F C G Am Dm G Dm Am G Am Dm Dm Bb F C G Bb C Dm A Dm G Dm Am Dm G Bb A'.split()
deadpan=[(c,getdeadpan()[i*16:i*16+16]) for i,c in enumerate(chords)]
roots='C C# D Eb E F F# G Ab A Bb B'.split()
def chordid(c):return roots.index(c.rstrip('m'))+12*c.endswith('m')
def values(x):return ', '.join(map(str,x))
def table():
 notes=[]
 for i in range(24):
  root=80+((i-8)%12)
  for k in [0,3 if i>=12 else 4,7,12]:
   hz=440*2**((root+k-69)/12)
   f=2048-round(131072/hz)
   notes.extend([f%256,128+f//256])
 return values(notes)
def generate(songs):
 s=Path('approved/knight_music.blood').read_text()
 s=s[:s.index('/// A dot sustains')]
 s=s.replace('on scored Rootwell rows','on scored rows')
 s=s.replace('pub const TITLE: u8 = 11','''pub const TITLE: u8 = 11
pub const HALL: u8 = 12
pub const BELL: u8 = 13
pub const DRAIN: u8 = 14
pub const MOTH: u8 = 15
pub const ENDING: u8 = 16
pub const CREDITS: u8 = 17
pub const BLACKOUT: u8 = 18''')
 s=s.replace('p.vars("mu_comp mu_kit")','''p.vars("mu_comp mu_kit mu_chord mu_step mu_bar mu_hook mu_heat mu_heat_now")
    p.vars("mu_duck mu_hi mu_level mu_lamps mu_stride")''')
 s=s.replace('    p.store("mu_rows")','''    p.store("mu_rows")
    p.store("mu_lamps")
    p.store("mu_chord")
    p.set("mu_heat", 1)
    p.set("mu_bar", 15)
    p.op([0x78, 0x87, 0x87])
    p.store("mu_hook")''',1)
 s=s.replace('    p.store("mu_speed")','''    p.store("mu_stride")
    p.and(127)
    p.store("mu_speed")''')
 s=s.replace('    p.store("mu_wait")','''    p.store("mu_wait")
    p.store("mu_step")
    p.store("mu_duck")
    p.store("mu_level")''',1)
 s=s.replace('    p.dec("mu_wait")','''    p.load("mu_duck")
    p.test_a()
    p.when(.NZ) { p =>
        p.dec("mu_duck")
        p.when(.Z) { p => p.call("mu_relevel") }
    }
    p.dec("mu_wait")''')
 s=s.replace('p.call("mu_step")','p.call("mu_row")')
 s=s.replace('    // Soften the attack','''    p.load("mu_wait")
    p.cp_var("mu_speed")
    p.when(.Z) { p => p.op([0xAF]) }
    p.store("mu_step")
    // Soften the attack''')
 # A held lead cannot be attenuated in-place on the CGB. Re-trigger only at its estimated decayed volume.
 a=s.index('    for song in [');b=s.index('    ] {',a)
 s=s[:a]+'    for song in [\n'+''.join(f'        ({v[0]}u8, {v[1]}u8, {v[2]}u8), // {v[3]}\n' for v in songs)+s[b:]
 s=s.replace('\n}\n\npriv fn read_ptr','''

    // Reward pitches in fixed ROM. Caller supplies a chord degree in A.
    p.label("music_ping")
    p.and(3)
    p.op([0x87, 0x5F])
    p.load("mu_chord")
    p.op([0x87, 0x87, 0x87, 0x83, 0x5F, 0x16, 0])
    p.hl("mu_pings")
    p.op([0x19, 0x46, 0x23, 0x4E])
    p.ret()

    // Crossing. A is a count, not a bit mask.
    p.label("music_lamps")
    p.cp(5)
    p.ret_if(.NC)
    p.store("mu_lamps")
    p.cp(4)
    p.when_else(.Z, { p => p.a(1) }, { p => p.a(0) })
    p.store("mu_light")
    p.ret()

    // Begin with silence, then one short reply from each Great Lamp.
    p.label("music_blackout")
    p.a(18)
    p.jump("music_start")

    // A = lamp index 0..3. Each earlier entry is one bar plus a stop.
    // Loading the order address doesn't switch banks. The next tick does.
    p.label("music_answer")
    p.cp(4)
    p.ret_if(.NC)
    p.op([0x3C, 0x87, 0x87, 0xF5])
    p.call("music_blackout")
    p.op([0xF1, 0x5F, 0x16, 0])
    p.hl("mu_order_18")
    p.op([0x19])
    save_ptr(mut p, "mu_order")
    p.ret()

    p.label("music_duck")
    p.load("mu_duck")
    p.test_a()
    p.when(.NZ) { p => p.set("mu_duck", 5); p.ret() }
    p.set("mu_duck", 5)
    p.label("mu_relevel")
    p.load("mu_level")
    p.test_a()
    p.ret_if(.Z)
    p.op([0xC5, 0x47])
    // A five-frame envelope step on the main lead, two on the short echo.
    p.and(7)
    p.op([0x4F, 0x3E, 53, 0xF5])
    p.load("mu_age")
    p.op([0xF1, 0xE5])
    p.hl("mu_age")
    p.op([0x96, 0xE1])
    p.label("mu_age_loop")
    p.op([0xB9])
    p.jump_if(.C, "mu_age_done")
    p.op([0x91, 0xF5, 0x78])
    p.sub(16)
    p.op([0x47])
    p.and(0xF0)
    p.when(.Z) { p =>
        p.op([0xF1, 0xC1])
        p.ret()
    }
    p.op([0xF1])
    p.jump("mu_age_loop")
    p.label("mu_age_done")
    p.op([0x78])
    p.and(0xF0)
    p.when(.NZ) { p =>
        p.op([0x78])
        p.cp(0x80)
        p.when(.C) { p =>
            p.load("mu_duck")
            p.test_a()
            p.op([0x78])
            p.when(.NZ) { p => p.sub(16) }
            p.op([0xE0, 0x17])
            p.load("mu_hi")
            p.op([0xE0, 0x19])
        }
    }
    p.op([0xC1])
    p.ret()
    p.data("mu_hooks", ['''+values([int(x) for v in songs for x in v[4]])+'''])
    p.data("mu_pings", ['''+table()+'''])
}

priv fn read_ptr''')
 s=s.replace('p.set("mu_duck", 5); p.ret()','p.set("mu_duck", 5)\n        p.ret()').replace('0x3E, 53, 0xF5])\n    p.load("mu_age")\n    p.op([0xF1, 0xE5','0x3E, 53, 0xE5')
 s=s.replace('    p.assign("mu_wait", "mu_speed")','''    // High flag means alternating sixteenth lengths, short then long.
    p.load("mu_stride")
    p.op([0xCB, 0x7F])
    p.when(.NZ) { p =>
        p.and(127)
        p.op([0x47])
        p.load("mu_bar")
        p.and(1)
        p.op([0x78])
        p.when(.Z) { p => p.op([0x3C]) }
        p.store("mu_speed")
    }
    p.assign("mu_wait", "mu_speed")''')
 s=s.replace('p.label("mu_step")' ,'p.label("mu_row")')
 a=s.index('    p.dec("mu_rows")');b=s.index('    save_ptr(mut p, "mu_notes")',a)
 s=s[:a]+'''    p.dec("mu_rows")
    read_ptr(mut p, "mu_notes")
    p.load("mu_bar")
    p.op([0x3C])
    p.and(15)
    p.store("mu_bar")
    p.when(.Z) { p =>
        p.assign("mu_heat_now", "mu_heat")
        p.op([0x2A])
        p.store("mu_chord")
    }
    // Mask bits 3..5 carry lead, bass, comp. Kit lives in the bottom three bits.
    p.op([0x2A, 0x57, 0xAF, 0x47, 0x4F, 0xCB, 0x5A])
    p.when(.NZ) { p => p.op([0x2A, 0x47]) }
    p.op([0xCB, 0x62])
    p.when(.NZ) { p => p.op([0x2A, 0x4F]) }
    p.op([0xAF, 0xCB, 0x6A])
    p.when(.NZ) { p => p.op([0x2A]) }
    p.store("mu_comp")
    p.op([0x7A])
    p.and(7)
    p.op([0x5F])
    p.load("mu_heat_now")
    p.test_a()
    p.when(.Z) { p =>
        p.op([0x7B])
        p.cp(3)
        p.when(.NC) { p => p.op([0x1E, 0]) }
    }
    p.op([0x7B])
    p.cp(5)
    p.when(.Z) { p =>
        p.load("mu_heat_now")
        p.cp(3)
        p.when(.C) { p =>
            p.op([0x1E, 0])
            p.cp(2)
            p.when(.Z) { p =>
                p.load("mu_bar")
                p.and(8)
                p.when(.NZ) { p => p.op([0x1E, 3]) }
            }
        }
    }
    p.op([0x7B])
    p.store("mu_kit")
    p.load("mu_song")
    p.test_a()
    p.when(.Z) { p =>
        p.load("mu_lamps")
        p.test_a()
        p.when(.NZ) { p => p.op([0xCB, 0xB9]) }
        p.cp(2)
        p.when(.C) { p => p.set("mu_comp", 0) }
        p.load("mu_lamps")
        p.cp(3)
        p.when(.C) { p => p.set("mu_kit", 0) }
    }
''' +s[b:]
 s=s.replace('                p.io(0x17, 8)','                p.set("mu_level", 0)\n                p.io(0x17, 8)')
 s=s.replace('            p.op([0xE0, 0x17, 0x2A])','''            p.store("mu_level")
            p.load("mu_duck")
            p.test_a()
            p.load("mu_level")
            p.when(.NZ) { p => p.sub(16) }
            p.op([0xE0, 0x17, 0x2A])''').replace('0x7E, 0xE0, 0x19])','0x7E, 0xE0, 0x19])\n            p.store("mu_hi")')
 s+='''/// One bank for all music. Orders reference deduplicated bars.
pub fn data(mut p: pepper.sm83.Asm) {
    let start = p.rom.len()
    p.label("mu_score")
    sequencer(mut p)
'''
 cache={}
 for i,(speed,duty,env,name,hook,bars,loop) in enumerate(songs):
  labels=[]
  for j,(c,rows) in enumerate(bars):
   assert len(rows)==16,(name,j,len(rows))
   data=[chordid(c)]
   for lead,bass,comp,drum in rows:
    assert drum<6 and (bass&63)<52 and (comp==0 or 16<=(comp&63)<40)
    data.append(drum+8*bool(lead)+16*bool(bass)+32*bool(comp))
    data.extend(x for x in [lead,bass,comp] if x)
   label=f'mu_phrase_{i}_{j}'
   if tuple(data) not in cache:
    cache[tuple(data)]=label
    s+=f'    p.data("{label}", [{values(data)}]) // {name} {j+1} {c}\n'
   labels.append(cache[tuple(data)])
  s+=f'    p.label("mu_order_{i}")\n'
  for j,label in enumerate(labels):
   s+=f'    p.addr(16, "{label}", 0)\n'
   if i==18 and j<4:s+='    p.op([0])\n'
  s+=f'    p.addr(255, "mu_order_{i}", 0)\n' if loop else '    p.op([0])\n'
 s+='    assert p.rom.len() - start <= pepper.sm83.BANK_SIZE\n}\n'
 Path('knight_music.blood').write_text(s)
