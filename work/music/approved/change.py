from pathlib import Path
s=Path('baseline/knight_music.blood').read_text()
s=s.replace('Leave 1 and 4 for effects.', 'Borrow idle 1 and 4 on scored Rootwell rows.')
s=s.replace('    p.array("mu_notes", 2)','''    p.array("mu_notes", 2)
    p.vars("mu_comp mu_kit")''')
s=s.replace('    p.label("music_tick")','    p.label("music_tick")')
s=s.replace('    p.op([0xE0, 0x1C])\n    p.io(0x17, 8)','''    p.op([0xE0, 0x1C])
    // Cut a borrowed note on stop, never a warning or other live script. Preserve B.
    for pair in [("pulse", 0x12u8), ("noise", 0x21)] {
        p.load(pair.0)
        p.test_a()
        p.when(.Z) { p =>
            p.io(pair.1, 8)
            p.io(pair.1 + 2, 0x80)
        }
    }
    p.io(0x17, 8)''',1)
s=s.replace('(13, 0x00, 0x64)', '(6, 0x40, 0x55)')
s=s.replace('    save_ptr(mut p, "mu_notes")','''    // Only the replacement song has two extra bytes per row.
    p.load("mu_song")
    p.cp(1)
    p.when(.Z) { p =>
        p.op([0x2A])
        p.store("mu_comp")
        p.op([0x2A])
        p.store("mu_kit")
    }
    save_ptr(mut p, "mu_notes")''')
a=s.index('    // Rootwell.'); b=s.index('    // Belfry.')
s=s[:a]+'    rootwell(mut p)\n\n'+s[b:]
s+="""

/// Each row adds a short chord tone and a kit index. Write + only for ornamental notes.
/// K = kick, S = snare, h = hat, g = ghost snare, w = WICKED extra hat.
priv fn rootwell(mut p: pepper.sm83.Asm) {
    let start = p.rom.len()
    let order = "ABACDEAAF"
    let n: u8 = 0
    for phrase in [
"""+Path('score.txt').read_text()+"""
    ] {
        let lead = line(phrase.0)
        let bass = line(phrase.1)
        let comp = line(phrase.2)
        let kit = phrase.3
        let rows: u64 = if n == 5 { 32 } else { 64 }
        assert lead.len() == rows && bass.len() == rows && comp.len() == rows && kit.len() == rows
        p.label("mu_phrase_1_$n")
        for i in 0..rows {
            let note = comp[i] & 63
            assert note == 0 || (note >= 16 && note < 40)
            assert (bass[i] & 63) < 52
            let drum: u8 = match kit.byte(i) {
                '.' => 0, 'K' => 1, 'S' => 2, 'h' => 3, 'g' => 4, 'w' => 5, _ => 255,
            }
            assert drum < 6
            p.op([lead[i], bass[i], comp[i], drum])
        }
        n += 1
    }
    p.label("mu_order_1")
    for i in 0..order.len() {
        let index = order.byte(i) - 'A'
        p.addr(if i >= 7 { 32u8 } else { 64 }, "mu_phrase_1_$index", 0)
    }
    p.addr(255, "mu_order_1", 0)
    assert p.rom.len() - start <= 1536
}
"""
Path('knight_music.blood').write_text(s)
s=Path('baseline/knight_sfx.blood').read_text()
s=s.replace('    // music_tick has just reloaded', '''    // Let effects expire or start first. Borrow only the rows and voices still free.
    p.load("mu_song")
    p.cp(1)
    p.jump_if(.Z, "mu_borrow")
    // music_tick has just reloaded''')
s=s.replace('    pitches(mut p)','''    p.label("mu_borrow")
    p.load("mu_wait")
    p.cp_var("mu_speed")
    p.ret_if(.NZ)
    p.load("quiet_wait")
    p.test_a()
    p.ret_if(.NZ)
    for voice in ["pulse", "noise"] {
        p.load(voice)
        p.cp(8)
        p.ret_if(.NC)
    }
    p.load("pulse")
    p.test_a()
    p.when(.Z) { p => p.call("mu_pluck") }
    p.load("noise")
    p.test_a()
    p.ret_if(.NZ)
    p.load("mu_kit")
    p.test_a()
    p.ret_if(.Z)
    p.cp(5)
    p.when(.Z) { p =>
        p.load("wicked")
        p.test_a()
        p.ret_if(.Z)
        p.a(5)
    }
    p.op([0x87, 0x5F, 0x16, 0])
    p.hl("mu_instruments")
    p.label("mu_drum_on")
    p.op([0x19, 0x2A, 0xE0, 0x21, 0x7E, 0xE0, 0x22])
    p.io(0x23, 0x80)
    p.ret()

    p.label("mu_pluck")
    p.load("mu_comp")
    p.test_a()
    p.ret_if(.Z)
    p.op([0x47, 0xCB, 0x7F])
    p.when(.NZ) { p =>
        p.load("mu_light")
        p.test_a()
        p.ret_if(.Z)
    }
    p.op([0x78])
    p.and(63)
    p.sub(16)
    p.op([0x87, 0x5F, 0x16, 0])
    p.hl("mu_instruments")
    p.label("mu_comp_on")
    p.op([0x2A, 0xE0, 0x11, 0x7E, 0xE0, 0x12])
    p.hl("mu_comp_pitch")
    p.op([0x19, 0x2A, 0xE0, 0x13, 0x7E, 0xE0, 0x14])
    p.ret()

    // Duty/envelope for comp, then envelope/polynomial pairs for K S h g w.
    p.data("mu_instruments", [0x80, 0x32, 0x81, 0x54, 0x61, 0x25, 0x11, 0x12, 0x31, 0x35, 0x31, 0x12])
    // C3 to B4. Keep the small lookup local so there is no extra bank swap.
    p.label("mu_comp_pitch")
    for hz in [130813u64,138591,146832,155563,164814,174614,184997,195998,207652,220000,233082,246942,
               261626,277183,293665,311127,329628,349228,369994,391995,415305,440000,466164,493883] {
        let pitch = 2048 - (131072000 + hz / 2) / hz
        p.op([(pitch & 255).to_u8(), (pitch >> 8 | 0x80).to_u8()])
    }

    pitches(mut p)''',1)
Path('knight_sfx.blood').write_text(s)
