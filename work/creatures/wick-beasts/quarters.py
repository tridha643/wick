"""Build the scratch fighter ROM while the engine has only run stubs.
Use the run ROM's normal-night hardship rows and level I weapons throughout.
"""
from pathlib import Path
import shutil,subprocess

base=Path(__file__).resolve().parent
src=base/'rom'
dst=base/'quarters'
pool=base.parent/'wick-run/rom/build/pool'
bank,at,_=next(l.split() for l in pool.with_suffix('.sym').read_text().splitlines() if l.endswith(' run_hardships'))
off=int(bank)*16384 + int(at)%16384
data=pool.with_suffix('.gbc').read_bytes()
rows=[list(data[i:i+2]) for i in range(off,off+96,16)]
assert rows==[[4,1],[4,1],[6,1],[6,1],[8,1],[10,2]], rows
s=(src/'knight.blood').read_text()
stub='''    p.label("run_health")
    p.label("run_power")
    p.ret()'''
assert stub in s and 'const BODY_DAMAGE: u8 = 4' in s
s=s.replace(stub,'''    p.label("run_health")
    p.op([0x47])
    p.load("area")
    p.hl("normal_health")
    p.op([0x5F, 0x16, 0, 0x19, 0x4E, 0xAF])
    p.label("scale_hits")
    p.op([0x80])
    p.when(.C) { p => p.a(255); p.ret() }
    p.op([0x0D])
    p.jump_if(.NZ, "scale_hits")
    p.ret()
    p.data("normal_health", '''+str([h for h,_ in rows])+''')
    p.label("run_power")
    p.op([0x87, 0x87])
    p.ret()''').replace('const BODY_DAMAGE: u8 = 4','const BODY_DAMAGE: u8 = 16')
s=s.replace('    p.call("say_hurt")\n    p.dec("masks")','''    p.call("say_hurt")
    p.load("area")
    p.cp(5)
    p.when(.Z) { p => p.load("masks"); p.cp(2); p.when(.NC) { p => p.dec("masks") } }
    p.dec("masks")''')
dst.mkdir(exist_ok=True)
for f in src.glob('*.blood'): shutil.copy(f,dst)
(dst/'knight.blood').write_text(s)
for command in ('check','test','run'): subprocess.run(['blood',command],cwd=dst,check=True)
subprocess.run(['python3',base.parent/'wick-knight/banks.py',dst],check=True)
