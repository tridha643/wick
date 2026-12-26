"weapon numbers in knight_weapons' order"
from edk import Ed
import os
import re
K=Ed(os.environ['WORK']+'/knight.blood'); A=Ed(os.environ['WORK']+'/knight_art.blood')
K.r("""/// Weapon numbers, shared with `pepper.knight_sfx`: 0 Pin, 1 Match spear, 2 Twin needles, 3 Spark, 4 Scatter.
/// Kept for later: 5 Scissors, 6 Fishhook, 7 Thorn whip, 8 Bell hammer, 9 Snuffer's cap, 10 Gob, 11 Long needle,
/// 12 Wax mines, 13 Halo, 14 Drain jet, 15 Moth swarm.
""","""/// Weapon numbers are `pepper.knight_weapons`'. Below `FIRST_EMBER` is a blade.
""")
K.r('            id: 0, name: "Pin"','            id: pepper.knight_weapons.PIN, name: "Pin"')
K.r('            id: 1, name: "Match spear"','            id: pepper.knight_weapons.MATCH, name: "Match spear"')
K.r('            id: 2, name: "Twin needles"','            id: pepper.knight_weapons.NEEDLES, name: "Twin needles"')
K.r('Ember { id: 3, name','Ember { id: pepper.knight_weapons.SPARK_EMBER, name'); K.r('Ember { id: 4, name','Ember { id: pepper.knight_weapons.SCATTER_EMBER, name')
K.r("const WEAPONS: u8 = 5\n","""const WEAPONS: u8 = 16
const FIRST_EMBER: u8 = pepper.knight_weapons.BLADES.to_u8()
/// Those with rows here, a bit each. Nothing else is ever offered.
const READY_WEAPONS: u64 = 0x0307
""")
# rows for the ones that don't work yet
K.within('emit_tables',"""    for id in 0..WEAPONS {
        let start = p.rom.len()""","""    for id in 0..WEAPONS {
        // One that doesn't work yet has the first of its hand's row.
        let known = READY_WEAPONS >> id.to_u64() & 1 == 1
        let id = if known { id } else if id < FIRST_EMBER { pepper.knight_weapons.PIN } else { pepper.knight_weapons.SPARK_EMBER }
        let start = p.rom.len()""")
K.within('emit_tables',"""    for id in 0..WEAPONS {
        for w in blades() {""","""    for n in 0..WEAPONS {
        let known = READY_WEAPONS >> n.to_u64() & 1 == 1
        let id = if known { n } else if n < FIRST_EMBER { pepper.knight_weapons.PIN } else { pepper.knight_weapons.SPARK_EMBER }
        for w in blades() {""")
# pictures: five of them so far
K.r("""    p.load("m_hits")
    p.op([0x87, 0x87, 0xC6, pepper.knight_art.sprite("weapons"), 0x57])""","""    p.load("m_hits")
    weapon_picture(mut p)
    p.op([0x87, 0x87, 0xC6, pepper.knight_art.sprite("weapons"), 0x57])""")
K.r("""        p.load(slot.0)
        p.op([0x87, 0x87, 0xC6, pepper.knight_art.ICONS])""","""        p.load(slot.0)
        weapon_picture(mut p)
        p.op([0x87, 0x87, 0xC6, pepper.knight_art.ICONS])""")
K.r("""/// A name that isn't there means nothing drops.
""","""/// A = which of `pepper.knight_art`'s weapon pictures weapon A has. There are three blades and then the embers.
priv fn weapon_picture(mut p: pepper.sm83.Asm) {
    p.cp(FIRST_EMBER)
    p.when(.NC) { p => p.sub(FIRST_EMBER - 3) }
}

/// A name that isn't there means nothing drops.
""")
# the sounds still have the old order
K.r("""    for name in SOUNDS {
        p.label("say_$name")
""","""    // Those that ask which weapon it was. The sounds number weapons in an order of their own.
    for name in WEAPON_SOUNDS {
        p.label("say_$name")
        p.hl("weapon_voices")
        p.op([0x85, 0x6F])
        p.when(.C) { p => p.op([0x24]) }
        p.op([0x56])
        p.hl("bank_now")
        p.op([0x4E, 0x7A])
        p.jump("sfx_$name")
    }
    p.data("weapon_voices", [0, 2, 1, 5, 6, 7, 8, 9, 3, 4, 10, 11, 12, 13, 14, 15])
    for name in SOUNDS {
        p.label("say_$name")
""")
m=re.search(r'const SOUNDS: \[str; 18\] = \[(.*?)\]',K.t,re.S); names=re.findall(r'"(\w+)"',m[1]); keep=[n for n in names if n not in('attack','hit','kill','tough')]
K.t=K.t.replace(m[0],'const SOUNDS: [str; %d] = [%s]\nconst WEAPON_SOUNDS: [str; 4] = ["attack", "hit", "kill", "tough"]'%(len(keep),', '.join('"%s"'%n for n in keep)))
K.save()
A.r("[PIN_ICON, SPEAR_ICON, NEEDLES_ICON, SPARK_ICON, SCATTER_ICON]","[PIN_ICON, NEEDLES_ICON, SPEAR_ICON, SPARK_ICON, SCATTER_ICON]")
A.r("/// Weapon pictures by weapon number.","/// Weapon pictures: the three blades that work, by weapon number, then the embers.")
A.save()
