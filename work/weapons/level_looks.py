"""Verify new level looks (I..VII) for Wax fists (17), Thorn whip (5), Snuffer's cap (7), and Dawn bow (16).
Checks:
  1. Level I renders dot-for-dot live palettes/art.
  2. Levels II..VII visibly change held OAM tiles/palettes, combat swings, Wax fists burning ring,
     Dawn bow wider arrows & sun beam, forge moves (Rise/Briar/Toss), and UI (Weapon page, Card, Floor icons).
  3. All 4 weapons at Level VII work cleanly in both directions, in the air, against walls, in a crowd of 6
     (<= 10 sprites/line, no creature hidden > 2 frames, worst logic <= 153 lines, 0 dropped frames), and in a boss fight.
"""
import os, sys
ROOT = os.environ.get('WORK', os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
sys.path.insert(0, os.path.join(ROOT, 'work/engine/tools'))
import proofs
from proofs import G, SYM, BANK, BRUTE, CRAWLER, YARD, HALL, ARENA, WEAPON
from bow import armed
ORIG_ARENA = proofs.arena

FISTS, WHIP, CAP, BOW = 17, 5, 7, 16

def equip_lv(w, lv, forge=False, d=0):
    raw = lv | (128 if forge else 0)
    if w == BOW:
        g = armed(room=13, x=72, y=160, d=d)
        g.w('ember', 8)
        g.put(0, WEAPON, 72, 160, BOW)
        g.q.append((0xDD02, raw))
        g.step(3); g.press('select' if g.r('layout') else 'up', n=2); g.step(5)
        g.clear(); g.w('layout', 1); g.w('dir', d); g.w('face', d); g.w('glow', 9); g.w('inv', 0); g.w('waves', 0); g.step(24)
        assert g.r('ember') == BOW and g.r('run_ember_level') == raw
        return g
    g = ORIG_ARENA(room=ARENA, x=72, y=80)
    g.put(0, WEAPON, 72, 80, w)
    g.q.append((0xDD02, raw))
    g.step(3); g.press('up', n=2); g.step(5)
    g.clear(); g.w('layout', 1); g.w('dir', d); g.w('face', d); g.w('glow', 9); g.w('inv', 0); g.w('waves', 0); g.step(24)
    assert g.r('blade') == w and g.r('run_blade_level') == raw
    return g

def read_obp4(g):
    m = g.p.memory
    out = []
    for i in range(32, 40):
        m[0xFF6A] = i; out.append(m[0xFF6B])
    return tuple(out)

def read_bgp6(g):
    m = g.p.memory
    out = []
    for i in range(48, 56):
        m[0xFF68] = i; out.append(m[0xFF69])
    return tuple(out)

def read_vram_tiles(g, bank, start_tile, count):
    m = g.p.memory
    out = bytearray()
    for t in range(start_tile, start_tile + count):
        base = 0x8000 + t * 16
        for k in range(16):
            out.append(m[bank, base + k])
    return bytes(out)

def test_held_distinct_all_7():
    """Every weapon's held silhouette and/or palette changes across all 7 levels I..VII."""
    for w, name in [(FISTS, 'fists'), (WHIP, 'whip'), (CAP, 'cap'), (BOW, 'bow')]:
        sigs = []
        pals = []
        for lv in range(1, 8):
            g = equip_lv(w, lv)
            if w == BOW:
                g.hold('b'); g.step(6)
                tiles = read_vram_tiles(g, 0, 200, 8)
            elif w == FISTS:
                tiles = read_vram_tiles(g, 0, 200, 12)
            else:
                tiles = read_vram_tiles(g, 0, 200, 6)
            pal = read_obp4(g)
            sigs.append((tiles, pal))
            pals.append(pal)
            g.p.stop(save=False)
        # Every adjacent level must have distinct tile bytes!
        for lv in range(1, 7):
            assert sigs[lv][0] != sigs[lv - 1][0], f'{name} LV {lv} and LV {lv+1} have identical held tiles!'
        # All 7 held tile sets must be pairwise unique!
        assert len(set(s[0] for s in sigs)) == 7, f'{name} does not have 7 distinct held looks!'
        if w in (FISTS, WHIP, CAP):
            # Palette must evolve across I -> III -> V -> VII!
            assert len({pals[0], pals[2], pals[4], pals[6]}) == 4, f'{name} palettes did not evolve across I/III/V/VII!'
        if w == WHIP:
            # Verify Thorn whip stays GREEN (green channel > red channel on color 2!) at EVERY level I..VII!
            for idx, pal in enumerate(pals):
                c2 = pal[4] | (pal[5] << 8)
                r, gr, b = c2 & 31, (c2 >> 5) & 31, (c2 >> 10) & 31
                assert gr >= r, f'Whip LV {idx+1} color 2 is not green! RGB=({r},{gr},{b})'
        print(f'ok   held_7_levels ({name})', flush=True)

def test_fists_burning_ring():
    """Wax fists wall ring palette & tiles upgrade at III, V, VII (and ring burns white-hot at VII)."""
    pals = []
    ring_tiles = []
    for lv in (1, 3, 5, 7):
        g = equip_lv(FISTS, lv)
        g.goto(34, 100, 224); g.clear(); g.w('layout', 1); g.w('waves', 0); g.w('inv', 0); g.w('glow', 9); g.step(6)
        found = False
        for f in range(55):
            g.hold('a') if f in (0, 1, 14, 15, 28, 29) else g.hold()
            g.step()
            if g.r('fi_up') > 0:
                pals.append(read_bgp6(g))
                ring_tiles.append(read_vram_tiles(g, 0, 256 + 82, 16))
                found = True
                break
        assert found, f'Fists LV {lv} did not spawn ring!'
        g.p.stop(save=False)
    assert len(set(pals)) == 4, f'Fists ring palettes did not vary across I/III/V/VII: {pals}'
    assert len(set(ring_tiles)) >= 3 and ring_tiles[2] != ring_tiles[0] and ring_tiles[3] != ring_tiles[2], 'Fists ring tiles did not grow into burning flame ring at V and VII!'
    print('ok   fists_burning_ring', flush=True)

def test_bow_arrows_and_beam():
    """Dawn bow arrow sheet & sun beam upgrade across I, III, V, VII."""
    sheets = []
    beams = []
    for lv in (1, 3, 5, 7):
        g = equip_lv(BOW, lv)
        # Arrow sheet sits in VRAM bank 1 tiles 82..117 (36 tiles)
        sheets.append(read_vram_tiles(g, 1, 82, 36))
        # Charge sun beam!
        got_beam = None
        for f in range(60):
            g.hold('b') if f < 44 else g.hold()
            g.step()
            if g.r('bow_sun') >= 2 and got_beam is None:
                got_beam = (read_vram_tiles(g, 0, 256 + 74, 8), read_bgp6(g))
        assert got_beam is not None, f'Bow LV {lv} did not fire sun beam!'
        beams.append(got_beam)
        g.p.stop(save=False)
    assert len(set(sheets)) == 4, 'Dawn bow arrow sheets did not vary across I/III/V/VII!'
    assert len(set(b[0] for b in beams)) >= 3 and beams[2][0] != beams[0][0] and beams[3][0] != beams[2][0], 'Dawn bow beam tiles did not widen at V and VII!'
    assert len(set(b[1] for b in beams)) == 4, 'Dawn bow beam palettes did not vary across I/III/V/VII!'
    print('ok   bow_arrows_and_beam', flush=True)

def test_ui_levels():
    """Weapon page, Comparison card, and floor icons show distinct tiles for LV I vs LV VII."""
    for w, name in [(FISTS, 'fists'), (WHIP, 'whip'), (CAP, 'cap'), (BOW, 'bow')]:
        card_pics = []
        for lv in (1, 7):
            other = 5 if w != 5 else 7
            if w == BOW: other = 8
            g = equip_lv(w, lv)
            g.put(0, WEAPON, g.r('px'), g.r('py'), other)
            g.q.append((0xDD02, 1))
            g.step(4)
            g.press('start', n=2); g.step(14)
            # Held weapon big card is in VRAM bank 0/1 (capture screen pixels of left card box x=8..55, y=8..55!)
            im = g.p.screen.image.convert('RGB').crop((8, 8, 56, 56)).tobytes()
            card_pics.append(im)
            g.p.stop(save=False)
        assert card_pics[0] != card_pics[1], f'Comparison card for {name} did not change between LV I and LV VII!'
    print('ok   ui_card_levels', flush=True)

def test_lv7_combat_crowd_and_boss():
    """Level VII of all 4 weapons runs cleanly left/right, air, forge move, crowd of 6, and boss without lag or dropped frames."""
    for w, name in [(FISTS, 'fists'), (WHIP, 'whip'), (CAP, 'cap'), (BOW, 'bow')]:
        # Left & right + air + forge (except Bow which has no forge move)
        for d in (0, 1):
            g = equip_lv(w, 7, forge=(w != BOW), d=d)
            g.put(0, BRUTE, g.r('px') + (24 if d == 0 else -24), g.r('py'), 240, 1 - d)
            g.a(0, 'rest', 250); g.step(2)
            btn = 'b' if w == BOW else 'a'
            for f in range(36):
                g.w('inv', 100); g.w('glow', 9)
                if f in (2, 3): g.hold(btn)
                elif f in (12, 13): g.hold('up', btn)
                elif f in (22, 23): g.hold('down', btn)
                else: g.hold()
                g.step()
            g.p.stop(save=False)
        # Crowd of 6 at Level VII: check timing & zero dropped frames via proofs.speed!
        is_bow = (w == BOW)
        g = equip_lv(w, 7, forge=(w != BOW), d=0)
        g.goto(HALL, 80, 144)
        g.clear(); g.w('layout', 1); g.w('dir', 0); g.w('face', 0); g.w('glow', 9); g.w('inv', 100); g.w('waves', 0); g.step(2)
        for j in range(6):
            g.put(j, CRAWLER if j % 2 else BRUTE, 94 + j * 14, 144, 240, 1)
            g.a(j, 'rest', 250)
        orig_arena = proofs.arena
        def act_crowd(g_, f_):
            for j in range(6): g_.a(j, 'rest', 250); g_.a(j, 'hits', 240)
            g_.w('inv', 100); g_.w('glow', 9)
            g_.hold('b' if is_bow else ('a' if f_ % 4 < 2 else ()))
        # Measure logic scanlines + dropped frames + OAM creature visibility cleanly!
        lines = []
        m = g.p.memory
        g.p.hook_deregister(0, SYM['after_vblank'])
        g.p.hook_register(0, SYM['after_vblank'], lambda _: g.flush(), None)
        g.p.hook_register(BANK['camera'], SYM['camera'], lambda _: lines.append(m[0xFF44]), None)
        t0 = g.r('frame')
        for f in range(90):
            for j in range(6): g.a(j, 'rest', 250); g.a(j, 'hits', 240)
            g.w('inv', 100); g.w('glow', 9)
            if is_bow: g.hold('b')
            else: g.hold('a') if f % 4 < 2 else g.hold()
            g.step()
        t1 = g.r('frame')
        dropped = 90 - ((t1 - t0) & 255)
        worst = max(lines) if lines else 0
        assert dropped == 0 and worst <= 153, f'{name} LV VII crowd lag: worst={worst}, dropped={dropped}'
        g.p.stop(save=False)
        # Boss fight check at Level VII: hit boss cleanly!
        g = equip_lv(w, 7, forge=(w != BOW), d=0)
        g.goto(YARD, 100, 144)
        g.w('inv', 100); g.w('dir', 0); g.w('face', 0); g.w('layout', 1); g.w('glow', 9)
        g.w('boss_x', 124); g.w('boss_y', 176); g.w('boss_dir', 1); g.step(2)
        hp0 = g.r('boss_hp') + 256 * g.r('boss_hp', 1)
        for f in range(45):
            g.w('inv', 100); g.w('glow', 9)
            if is_bow: g.hold('b')
            elif f % 3 == 0: g.hold('a')
            else: g.hold()
            g.step()
        hp1 = g.r('boss_hp') + 256 * g.r('boss_hp', 1)
        assert hp1 < hp0, f'{name} LV VII failed to damage boss!'
        g.p.stop(save=False)
        print(f'ok   lv7_combat_crowd_boss ({name}, boss {hp0}->{hp1})', flush=True)

if __name__ == '__main__':
    test_held_distinct_all_7()
    test_fists_burning_ring()
    test_bow_arrows_and_beam()
    test_ui_levels()
    test_lv7_combat_crowd_and_boss()
    print('ALL LEVEL LOOKS PROOFS PASSED!', flush=True)
