"""Diagnostic only. Restore snapshots and stage the opposite door in WRAM.

Play the recorded approach on 340e623. Run this beside either version of
route.py to compare them with the same health, equipment and entry delays.
"""
from collections import deque
from pathlib import Path
import io

from playthrough import Player, klib
from route import RouteMiss


def escapes(d):
    yield 'roll', [''] + [d+'db']*2 + [d]*17 + ['']*28
    yield 'jump', [''] + [d+'b']*18 + ['']*2 + [d+'b']*14 + ['']*13
    yield 'dash', ['', d, '', d] + [d]*10 + [d+'b']*18 + ['']*16
    yield 'cut', ([d+'a']*4 + [d]*5)*5 + [d]*3
    yield 'shelf', ['', d+'db'] + [d]*13 + [d+'b']*18 + ['']*15
    yield 'vault', [d+'b']*8 + [d+'a']*6 + [d]*4 + [d+'b']*18 + ['']*12


class Checkpoint(Player):
    capture = False

    def w(self, name, value, offset=0):
        # Only klib's door fixture uses this. No writes in a fight.
        self.p.memory[klib.SYM[name]+offset] = value

    def snapshot(self):
        data = io.BytesIO()
        self.p.save_state(data)
        return self.frames, data.getvalue(), self.held, self.mem

    def restore(self, snap):
        self.frames, data, self.held, self.mem = snap
        self.p.load_state(io.BytesIO(data))
        self.tape = []
        self.damage.clear()
        self.pending_map = None

    def exit(self, side=None):
        pass  # Stop in the cleared room.

    def log(self, *args):
        if self.capture and args[0] in ('hit', 'killed by') and args[3]:
            self.hits.append((self.frames, self.r('waves'), args[1], list(self.history)))

    def step(self, keys='', count=1):
        if not self.capture:
            return super().step(keys, count)
        for _ in range(count):
            if self.frames % 4 == 0 and self.r('ambush'):
                actors = self.actors_in_attack()
                melee = actors.intersection({10, 11, 18, 19})
                ranged = 20 in actors or self.r('throws_n')
                self.history.append((self.snapshot(), bool(melee and ranged)))
            super().step(keys)

    def actors_in_attack(self):
        return {self.mem[i] for i in range(0x400, 0x4c0, 16) if self.mem[i+6] in (1, 2)}

    def safe(self, snap, keys):
        self.restore(snap)
        for key in keys:
            self.step(key)
            if self.damage[79] or self.r('room') != 79:
                return False
        return True

    def trial(self, entry, delay):
        self.restore(entry)
        flip = self.r('room_flip')
        self.history = deque(maxlen=12)
        self.hits = []
        self.step('', delay)
        self.capture = True
        try:
            self.room()
            result = 'win'
        except RouteMiss:
            result = 'stall' if self.r('masks') else 'death'
        self.capture = False
        print('RESULT', flip, delay, result, self.damage[79], len(self.hits), flush=True)
        tape = [key for key, count in self.tape for _ in range(count)]
        for hit, wave, killer, history in self.hits:
            for lead in (12, 24, 36):
                snap = next(s for s, _ in reversed(history) if s[0] <= hit-lead)
                overlap = any(both for s, both in history if s[0] >= snap[0])
                # Positive control. Discard a branch if the hit doesn't reproduce.
                assert not self.safe(snap, tape[snap[0]-entry[0]:hit-entry[0]])
                escape = next(((name, d or 'neutral') for d in ('l', 'r', '')
                               for name, keys in escapes(d) if self.safe(snap, keys)), ('none',))
                print('SEARCH', flip, delay, hit-entry[0], wave, killer, lead,
                      hit-snap[0], int(overlap), *escape, flush=True)

    def compare(self):
        self.play(Path(__file__).with_name('replays').joinpath('checkpoint.keys').read_text())
        assert (self.r('room'), self.r('room_flip'), self.r('masks'), self.r('glow')) == (79, 1, 2, 9)
        original = self.snapshot()
        for flip in (1, 0):
            self.restore(original)
            if not flip:
                klib.G.door(self, 79, side=0, kind=klib.AMBUSH, exits=(2, 4, 255, 255), area=5)
                self.w('run_leave', 1)
                self.w('run_enter', 0)
                self.step('', 35)
            assert self.r('room_flip') == flip and self.r('masks') == 2
            entry = self.snapshot()
            for delay in range(0, 48, 3):
                self.trial(entry, delay)


if __name__ == '__main__':
    game = Checkpoint()
    try:
        game.compare()
    finally:
        game.p.stop(False)
