"""Everything about the sound that can be proved without ears."""
import re
from cart import *

ROOT = pathlib.Path(__file__).resolve().parents[3]
C1 = 131072


def hz(lo, hi):
    return C1 / (2048 - (lo | (hi & 7) << 8))


def midi(f):
    return round(69 + 12 * np.log2(f / 440))


def old_song():
    """The well song's 64 notes and its bass still sound on the same steps."""
    text = (ROOT / 'sound.blood').read_text()
    get = lambda n: [int(x) for x in re.findall(r'\d+', re.search(n + r': \[u64; \d+\] = \[(.*?)\]', text, re.S)[1])]
    tune, roots = get('WELL_MELODY'), get('WELL_ROOTS')
    c = Cart()
    c.play('well')
    c.tick(2)
    for step in range(128):
        want = tune[step % 64]
        if want:
            assert c['lead_age'] == 0 and midi(hz(c['lead_pitch'], c.m[c.sym['ws_lead_pitch'] + 1])) == want, step
        else:
            assert c['lead_age'] != 0, step
        root = roots[step % 64 // 16]
        bass = {0: root, 2: root + 12}.get(step % 4)
        if bass:
            assert c['bass_age'] == 0 and midi(hz(c['bass_pitch'], c.m[c.sym['ws_bass_pitch'] + 1]) / 2) == bass, step
        c.tick(8)
    c.stop()
    print('well song: 128 steps of tune and bass match the old game')


def worst(fights=(False, True)):
    """The dearest tick: every song in full, alone and with a brutal fight on top."""
    for fight in fights:
        top, sums, n = (0, ''), 0, 0
        for name in SONGS:
            c = Cart()
            c['heat'] = 2
            c['low'] = 1
            c.play(name)
            rng = np.random.default_rng(1)
            for t in range(2700):
                if fight:
                    if t % 6 == 0:
                        c.ask('shot')
                    if rng.random() < .3:
                        c.ask(*rng.choice(EFFECTS, rng.integers(1, 5)))
                    c['chain'] = int(rng.integers(0, 10))
                c.tick()
                c.sound = []
                top = max(top, (c.costs[-1], f'{name} tick {t}'))
            sums += sum(c.costs)
            n += len(c.costs)
            c.stop()
        print(f'worst tick {"with a fight" if fight else "songs alone"}: {top[0]} cycles ({top[1]}), mean {sums / n:.0f}')
    c = Cart()
    c['heat'] = 2
    c['low'] = 1
    c.play('hall')
    top = 0
    for t in range(200):
        c['ask0'] = c['ask1'] = 255
        c['ask2'] = 63
        c.tick()
        top = max(top, c.costs[-1])
    c.stop()
    print(f'all 22 effects asked at once, every tick: {top} cycles')


def give_back():
    """After every effect the channel is the song's again: the same note and loudness as if nothing had happened."""
    for name in EFFECTS:
        for at in (40, 47, 53):
            a, b = Cart(), None
            a.play('well')
            a.tick(300 + at)
            a.ask(name)
            a.tick(130)
            keep = [a[k] for k in 'second_env second_pitch lead_pitch row wait pulse noise'.split()]
            a.stop()
            b = Cart()
            b.play('well')
            b.tick(430 + at)
            want = [b[k] for k in 'second_env second_pitch lead_pitch row wait pulse noise'.split()]
            b.stop()
            assert keep == want, (name, at, keep, want)
    print('all effects give their channels back: same notes, same envelope, same place in the song')


def tune_untouched():
    """Pulse 2 and wave get the same notes on the same pictures, and sound the same, with a fight on top."""
    states, takes = [], []
    for fight, mask in ((False, 0x22), (True, 0x22), (False, 0x44), (True, 0x44)):
        c = Cart()
        c.play('hall')
        c.tick()
        c.m[0xFF25] = mask
        c.take()
        state = []
        for t in range(1200):
            if fight:
                c.ask(EFFECTS[t // 3 % len(EFFECTS)])
                c['chain'] = t // 30 % 10
            c.tick()
            state.append([c[k] for k in 'lead_on lead_age lead_pitch bass_state bass_age bass_pitch row wait'.split()])
        states.append(state)
        takes.append(flat(c.take()))
        c.stop()
    assert states[0] == states[1] == states[2] == states[3]
    loud = [np.sqrt([np.mean(np.square(b)) for b in np.array_split(t, 1200)]) for t in takes]
    off = max(np.abs(loud[i] - loud[i + 1]).max() / loud[i].max() for i in (0, 2))
    print(f'tune and bass keep every note under fire; loudness of any picture differs by at most {off * 100:.1f}% of full')


def changes():
    """The jump in the wave at a song change, against the biggest one inside the songs themselves."""
    worst = 0
    for at in (101, 118, 126, 133, 141):
        for a, b in (('well', 'camp'), ('camp', 'roots'), ('hall', 'over'), ('roots', 'best'), ('silk', 'camp')):
            c = Cart()
            c.play(a)
            c.tick(at)
            inside = np.abs(np.diff(c.take())).max()
            c.play(b)
            c.tick(1)
            jump = np.abs(np.diff(c.take())).max()
            assert c['second_env'] == 0 and c['lead_on'] == 0 and c['bass_state'] == 0
            worst = max(worst, jump / inside)
            c.stop()
    print(f'song changes: the biggest jump is {worst:.2f} of the biggest inside the songs')


def silence():
    """The end of 'over' is almost silent, and nothing hangs."""
    c = Cart()
    c.play('hall')
    c.tick(333)
    c.play('over')
    c.tick(3 * 128 + 2)
    c.take()
    c.tick(4 * 128)
    print(f'quiet loop after the end: {rms(flat(c.take())):.1f} dB')
    c.stop()


def chain():
    """The ring climbs with the chain, stays in the chord and starts on a step."""
    notes = []
    for n in range(10):
        c = Cart()
        c.play('well')
        c.tick(4)
        c['chain'] = n
        c.ask('boom')
        for t in range(12):
            c.tick()
            if c['ring_age'] == 0:
                break
        assert c['row_now'] == 1
        chord = c.sym['ws_chords'] + 0
        at = c['chord'] | c.m[c.sym['ws_chord'] + 1] << 8
        notes.append(c.m[at + c['ring']])
        assert notes[-1] % 12 in (9, 0, 4)
        c.stop()
    assert notes == sorted(set(notes))
    print('chain 0 to 9 rings', notes, f'{440 * 2 ** ((notes[0] - 69) / 12):.0f} to {440 * 2 ** ((notes[-1] - 69) / 12):.0f} Hz')


if __name__ == '__main__':
    import sys
    for name in sys.argv[1:] or 'old_song chain tune_untouched changes silence give_back worst'.split():
        globals()[name]()
