"""Call one unmodified routine at a time, with interrupts off and bank selected."""

import io

from klib import BANK, ROOT, SYM, PyBoy

START = SYM["run_saved"]
END = SYM["run_memory_end"]


class Cart:
    def __init__(self):
        self.p = PyBoy(ROOT + ".gbc", window="null", cgb=True, ram_file=io.BytesIO(bytes(8192)))
        self.p.set_emulation_speed(0)
        self.p.tick(100, False, False)
        # Leave the title wait. PyBoy keeps HALT latched if only PC changes.
        self.p.button("start")
        for _ in range(45):
            self.p.tick(1, False, False)
            if 0x4000 <= self.p.register_file.PC < 0x8000:
                break
        else:
            raise AssertionError("still waiting at boot")
        self.m = self.p.memory
        self.m[0xFFFF] = 0
        self.m[0x2000] = BANK["rx_build"]
        self.m[0x3000] = 0

    def call(self, name, a=0):
        pc = SYM["rx_" + name]
        r = self.p.register_file
        r.A, r.B, r.C, r.D, r.E, r.HL, r.F = a, 0, 0, 0, 0, 0, 0
        # DI, CALL, JR to itself. Wait for the return, including multi-frame builds.
        self.m[0xC000:0xC006] = [0xF3, 0xCD, pc & 255, pc >> 8, 0x18, 0xFE]
        r.SP, r.PC = 0xDFFF, 0xC000
        for _ in range(12):
            self.p.tick(1, False, False)
            if r.PC == 0xC004:
                return bool(r.F & 16)
        raise AssertionError((name, "no return", hex(r.PC)))

    def close(self):
        self.p.stop(False)
