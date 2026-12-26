"""Cold boots from the cartridge battery only. Keep the original play uninterrupted."""
from klib import BANK, SYM


def saved(p):
    m = p.memory
    return bytes(m[SYM['run_saved']:SYM['run_saved_end']] + [m[SYM['masks']], m[SYM['glow']]])


class Saves:
    def __init__(self, game):
        self.copies = []
        self.game = game
        self.attach()

    def attach(self):
        # Capture after the last write to SRAM, before the engine disables it.
        self.game.p.hook_register(BANK['rx_battery_off'], SYM['rx_battery_off'], Saves.capture, self)

    def capture(self):
        g = self.game
        m = g.p.memory
        state = saved(g.p)
        # Also called during the startup check. Skip blank or unchanged copies.
        if not state[1] or (self.copies and self.copies[-1][2][1] == state[1]):
            return
        ram = bytes(m[0xa000:0xc000])
        self.copies.append((g.frames, ram, state, m[SYM['run_room']]))

    def check(self):
        blocked = []
        failed = []
        route = []
        for _, _, _, room in self.copies:
            if not route or room != route[-1]:
                route.append(room)
        if route != self.game.visited:
            failed.append(('saved route', route, 'visited', self.game.visited))
        for frame, ram, expected, room in self.copies:
            g = type(self.game)(ram)
            loaded = []
            try:
                # The title sees the loaded bytes before boot refills empty health.
                g.p.hook_register(BANK['page_open'], SYM['page_open'],
                                  lambda _: loaded.append(saved(g.p)), None)
                g.play("95 s2 58")
                r = g.r
                if loaded[:1] != [expected] or r('room') != room:
                    diff = [i for i, (a,b) in enumerate(zip(expected, loaded[0])) if a != b] if loaded else []
                    failed.append((frame, room, r('room'), diff))
                if r('room_boss') and r('mu_wait'):
                    failed.append((frame, room, 'song', r('mu_song')))
                x, y = g.pos()
                g.step(g.steer(r('room_right')//2) or 'b', 16)
                if g.pos() == (x, y):
                    g.play('3 rb10 15 lb12')
                    if g.pos() == (x, y):
                        blocked.append((frame, room, x, y))
            finally:
                g.p.stop(False)
        print('cold boots', len(self.copies), 'room visits', len(route), 'state/room/music errors', failed,
              'no movement after restart (frame, room, x, y)', blocked, flush=True)
        assert self.copies and not failed and not blocked, (failed, blocked)
