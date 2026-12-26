"""Reads the scores back out of the cartridge and lists held tune notes a semitone from the chord under them."""
from cart import *

NAMES = 'C C# D Eb E F F# G G# A Bb B'.split()
rom = ROM.read_bytes()
sym = dict((n, int(a)) for a, n in (l.split() for l in open(ROM.with_suffix('.sym'))))
total = 0
for i, song in enumerate(SONGS):
    trans = rom[sym['ws_songs'] + i * 8 + 1]
    a, bar = sym[f'ws_order_{i}'], 0
    while rom[a] != 0xFF:
        chord = rom[sym['ws_chords'] + rom[a] * 32:][:32]
        tones = {n % 12 for n in chord[2:9]}
        tune = rom[sym['ws_tunes'] + rom[a + 2] * 16:][:16]
        for step, n in enumerate(tune):
            if n < 36:
                continue
            held = next((k for k in range(1, 16 - step) if tune[step + k]), 16 - step)
            pc = ((n & 127) + trans) % 256 % 12
            if pc not in tones and held >= 3 and ((pc + 1) % 12 in tones or (pc - 1) % 12 in tones):
                print(f'{song:12} bar {bar + 1:2} step {step:2} {NAMES[pc]:2} held {held:2} over {"-".join(NAMES[t] for t in sorted(tones))}')
                total += 1
        a, bar = a + 6, bar + 1
print(total, 'to look at')
