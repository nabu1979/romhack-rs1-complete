"""Finite offline interpretation of the actual emitted guard/controller opcodes.

No emulator, native scheduler, NMI, or runtime busy experiment is performed here.
Structural frame rejection is separately identified; it is not an emitted guard.
"""
from fixture import need

BASE = 0x1ed9

class Controller:
    def __init__(self, rom, meta, ram):
        self.rom, self.m, self.r = rom, meta, bytearray(ram)
        self.a, self.m8, self.c, self.z = 0, True, False, False
        self.sp, self.pc, self.writes, self.steps = BASE - 1, 0, [], 0

    def fetch(self, n):
        off = (self.pc >> 16) * 0x8000 + (self.pc & 0x7fff)
        need(off + n <= len(self.rom), 'offline instruction bounds')
        v = int.from_bytes(self.rom[off:off+n], 'little')
        self.pc += n
        return v

    def addr(self, a):
        return a - 0x7e0000 if 0x7e0000 <= a <= 0x7fffff else a & 0x1fff

    def rd(self, a, n):
        return int.from_bytes(self.r[a:a+n], 'little')

    def put(self, a, v, n):
        self.r[a:a+n] = v.to_bytes(n, 'little')
        self.writes.append((a, v, n, self.pc))

    def run(self, start, stops):
        self.pc = start
        while self.pc not in stops:
            self.steps += 1
            need(self.steps < 5000, 'offline controller instruction ceiling')
            op = self.fetch(1)
            n = 1 if self.m8 else 2
            mask = (1 << (8*n)) - 1
            if op in (0xc2, 0xe2):
                need(self.fetch(1) == 0x20, 'offline width-only opcode')
                self.m8 = op == 0xe2
                continue
            if op == 0xea:
                continue
            if op == 0x82:
                v = self.fetch(2)
                self.pc += v - 65536 if v & 0x8000 else v
                continue
            if op in (0xf0, 0xd0, 0x90, 0xb0):
                v = self.fetch(1)
                if {0xf0:self.z, 0xd0:not self.z, 0x90:not self.c, 0xb0:self.c}[op]:
                    self.pc += v - 256 if v & 128 else v
                continue
            if op in (0xa9, 0xad, 0xaf, 0xa3):
                if op == 0xa9:
                    v = self.fetch(n)
                else:
                    a = self.sp + self.fetch(1) if op == 0xa3 else self.addr(self.fetch(3 if op == 0xaf else 2))
                    v = self.rd(a, n)
                self.a = (self.a & 0xff00 | v) if self.m8 else v
                self.z = v == 0
                continue
            if op in (0x83, 0x8f):
                a = self.sp + self.fetch(1) if op == 0x83 else self.addr(self.fetch(3))
                self.put(a, self.a & mask, n)
                continue
            if op == 0xc9:
                v = self.fetch(n)
                self.c, self.z = (self.a & mask) >= v, (self.a & mask) == v
                continue
            if op in (0x29, 0x0d, 0x1a, 0x3a):
                if op == 0x29:
                    v = self.a & self.fetch(n)
                elif op == 0x0d:
                    v = self.a | self.rd(self.addr(self.fetch(2)), n)
                else:
                    v = self.a + (1 if op == 0x1a else -1)
                v &= mask
                self.a = (self.a & 0xff00 | v) if self.m8 else v
                self.z = v == 0
                continue
            raise ValueError(f'unmodeled opcode {op:02X} at {self.pc-1:06X}')
        return stops[self.pc]


def frame(meta, tick, before=False):
    """Independent exact expected local frame at a specified logical update."""
    need(1 <= tick <= 56, 'frame update range')
    b = bytearray.fromhex(meta['frame_hex'][0 if tick == 1 else 1])
    need(len(b) == 40, 'frame length')
    b[2:4] = tick.to_bytes(2, 'little')
    R = 0 if tick == 1 else (56-tick if before else max(55-tick, 0))
    ph = 0x81 if tick == 1 else (1 if meta['side'] == 'candidate' else 0x41)
    if tick == 56 and not before:
        ph += 1
    b[16:18], b[18] = R.to_bytes(2, 'little'), ph
    return bytes(b)


def check(roms, entry):
    cases = []
    def fresh(side, tick, R=None, phase=None):
        rom, m = roms[side]
        r = bytearray(entry)
        r[BASE:BASE+40] = frame(m, tick, before=True)
        r[0x129c:0x129e] = (m['sentinel'] if tick == 1 else m['sentinel2']).to_bytes(2, 'little')
        if tick > 1:
            r[0xa4a0:0xa4a2] = bytes([1, 0 if side == 'candidate' else 0xf1])
            r[0x1448], r[0x1467] = (8, 10) if side == 'candidate' else (0, 0x68)
            r[0x1490:0x1492] = bytes.fromhex('FF00' if side == 'candidate' else 'A802')
            r[0x116f] = 1 if side == 'candidate' else 0
        if R is not None:
            r[BASE+16:BASE+18] = R.to_bytes(2, 'little')
        if phase is not None:
            r[BASE+18] = phase
        return Controller(rom, m, r)

    def run(c):
        names = ['controller_done', 'fail']
        return c.run(c.m['scene_labels']['controller_begin'], {c.m['scene_labels'][k]:k for k in names})

    def final(c):
        names = ['locals_done', 'fail', 'loop']
        return c.run(c.m['scene_labels']['sweep_restored'], {c.m['scene_labels'][k]:k for k in names})

    for side in roms:
        for tick in range(1, 57):
            c = fresh(side, tick)
            need(run(c) == 'controller_done', f'offline valid controller {side}/{tick}')
            need(c.r[BASE:BASE+40] == frame(c.m, tick), 'exact emitted R/phase/frame')
            expected = 'locals_done' if tick in (1,56) else 'loop'
            need(final(c) == expected, f'offline positive versus cap {side}/{tick}')
            need(all(BASE+16 <= a <= BASE+18 for a, _, _, _ in c.writes), 'controller writes only transient R/phase')
        cases.append(f'{side}_all56_emitted_opportunities_exact_R_phase_and_positive_vs_cap')

    motion = [a for i in range(7,13) for a in (0x1400+i, 0x14ba+2*i, 0x14bb+2*i, 0x14f8+2*i, 0x14f9+2*i)]
    for side in roms:
        for tick in (1, 2, 28, 55, 56):
            for a in motion:
                c = fresh(side, tick)
                before = bytes(c.r[BASE:BASE+40])
                c.r[a] = 1
                need(run(c) == 'controller_done', 'offline busy withholding controller path')
                need(bytes(c.r[BASE:BASE+40]) == before and not c.writes, 'offline busy preserves R/phase')
                # Busy on the finite cap cannot reach positive completion.
                outcome = final(c)
                need(outcome != 'locals_done', 'busy cannot complete at cap')
                if tick == 1:
                    need(outcome != 'locals_done', 'busy cannot publish at first sentinel')
                cases.append(f'{side}_busy_update{tick}_address{a:04X}')

        for tick in (2, 3, 28, 54, 55):
            c = fresh(side, tick, R=0)
            need(run(c) == 'fail', 'premature R0 must fail before empty update56')
            cases.append(f'{side}_premature_R0_update{tick}')
        for R in (1, 2, 54, 55, 65535):
            c = fresh(side, 56, R=R)
            need(run(c) == 'fail', 'nonzero R cannot timeout succeed')
            cases.append(f'{side}_cap_with_R{R}_fails')
        valid = 1 if side == 'candidate' else 0x41
        for phase in (0, 1, 2, 3, 0x40, 0x41, 0x42, 0x80, 0x81, 0xff):
            if phase == valid:
                continue
            c = fresh(side, 56, phase=phase)
            need(run(c) == 'fail', 'wrong phase cannot complete')
            cases.append(f'{side}_wrong_phase_{phase:02X}')

        shared = [0x129b, 0x129e, 0x129f, 0x12a0, 0x1ff10, 0x1ff11, 0x15e0, 0x15e1, 0x10f9, 0x100b, 0x100c, 0x113b, 0x113c]
        sleepers = [a for i in (7,8,9,11,12) for a in (0x1165+i,0x143e+i,0x145d+i,0x147c+2*i,0x147d+2*i,0xa400+16*i,0xa401+16*i)]
        active = [0x129c,0x129d,0x1448,0x1467,0x1490,0x1491,0xa4a0,0xa4a1]
        for a in shared + sleepers + active:
            c = fresh(side, 56)
            c.r[a] ^= 1
            need(run(c) == 'fail', f'wrong controller input {a:05X}')
            cases.append(f'{side}_controller_mutation_{a:05X}')
        c = fresh(side,56)
        c.r[0x116f] = 2 if side == 'candidate' else 1
        need(run(c) == 'fail', 'invalid full cursor rejected')
        cases.append(f'{side}_controller_cursor_range')

        good = fresh(side,56)
        need(run(good) == 'controller_done' and final(good) == 'locals_done', 'final baseline')
        final_inputs = [BASE+2,BASE+3,BASE+16,BASE+17,BASE+18,0x116f,0x140a,0x1448,0x1467,0x1490,0x1491,0x113b,0x113c,0x14ce,0x14cf,0x150c,0x150d,0xa4a0,0xa4a1,0x129b,0x129c,0x129d,0x129e,0x129f,0x12a0,0x1ff10,0x1ff11,0x10f9,0x15e0,0x15e1]
        for a in final_inputs:
            c = Controller(good.rom,good.m,good.r)
            c.r[a] ^= 1
            need(final(c) != 'locals_done', f'wrong final predicate {a:05X}')
            cases.append(f'{side}_final_predicate_mutation_{a:05X}')

        # Exact offline saved-frame comparison rejects every byte mutation.
        for which,tick in enumerate((1,56)):
            expected = frame(good.m,tick)
            for off in range(40):
                mutated = bytearray(expected); mutated[off] ^= 1
                need(bytes(mutated) != expected, 'structural frame mismatch')
                cases.append(f'{side}_structural_frame{which+1}_mutation_{off}')

        # Enter after the fixed ABI-only prologue and interpret actual bridge guards.
        rom,m = roms[side]
        off = 0x10e100
        need(rom[off:off+8] == bytes.fromhex('08c23048da5ae220'), 'bridge entry ABI prologue')
        def bridge(r):
            q = Controller(rom,m,r)
            labels = m['bridge_labels']
            return q.run(0x21e108,{labels[k]:k for k in ('entry1','entry2','delegate')})
        for pointer in (0,0xc200,0xc2ab,0xc2ac,0xc2ad,0xc2ae,0xc2c5,0xc2c6,0xc2c7,0xc2c8,0xc2c9,0xc2eb,0xc2ed,65535):
            r=bytearray(entry);r[0x129c:0x129e]=pointer.to_bytes(2,'little')
            need(bridge(r)==({0xc2ac:'entry1',0xc2c6:'entry2'}.get(pointer,'delegate')),'exact two registrations only')
            cases.append(f'{side}_bridge_pointer_{pointer:04X}')
        for pointer in (0xc2ac,0xc2c6):
            for a in (0x129b,0x129e,0x129f,0x12a0,0x1ff10,0x1ff11,0x15e0,0x15e1):
                r=bytearray(entry);r[0x129c:0x129e]=pointer.to_bytes(2,'little');r[a]^=1
                need(bridge(r)=='delegate','wrong source/scope/map delegated')
                cases.append(f'{side}_bridge_{pointer:04X}_scope_{a:05X}')
            r=bytearray(entry);r[0x129c:0x129e]=pointer.to_bytes(2,'little');r[0x10f9]^=0x10
            need(bridge(r)=='delegate','wrong scope high nibble delegated')
            cases.append(f'{side}_bridge_{pointer:04X}_wrong_B8_scope')

    return {'status':'OFFLINE_EMITTED_FIRST_WAKE_CONTROLLER_SEMANTICS_VERIFIED',
            'cases':len(cases),'case_names':cases,'runtime_busy_case_proven':False,
            'limits':['Finite offline opcode interpretation does not execute native busy, scheduler, interrupt, or render timing.',
                      'Structural saved-frame comparisons are separate from emitted guards; no claim that all 40 frame bytes are checked by ROM.',
                      'Bridge entry prologue/restoration is runtime-verified; offline registration tests start immediately after its ABI-only prologue.']}
