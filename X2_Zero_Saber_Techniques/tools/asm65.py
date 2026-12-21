"""Tiny 65816 assembler for patch routines: labels, relative branches, explicit operand sizes.

Usage:
    a = Asm(origin=0xF100)
    a.op('PHP'); a.op('LDA.l', 0x7E1FD0); a.op('BEQ', 'skip'); a.label('skip'); a.op('RTL')
    code = a.build()

Mnemonic suffixes pick the addressing mode:
    .b  #imm8      .w  #imm16     .dp  direct page    .a  absolute
    .ax absolute,X .ay absolute,Y .l   long           .lx long,X
    .s  stack-rel (n,S)
Branches (BRA BEQ BNE BCC BCS BMI BPL BVC BVS) take a label.
"""

OPC = {
    ('PHP', ''): 0x08, ('PLP', ''): 0x28, ('PHA', ''): 0x48, ('PLA', ''): 0x68, ('PHX', ''): 0xDA, ('PLX', ''): 0xFA,
    ('PHY', ''): 0x5A, ('PLY', ''): 0x7A, ('PHB', ''): 0x8B, ('PLB', ''): 0xAB, ('PHK', ''): 0x4B, ('PHD', ''): 0x0B,
    ('PLD', ''): 0x2B, ('RTS', ''): 0x60, ('RTL', ''): 0x6B, ('NOP', ''): 0xEA, ('CLC', ''): 0x18, ('SEC', ''): 0x38,
    ('TAX', ''): 0xAA, ('TAY', ''): 0xA8, ('TXA', ''): 0x8A, ('TYA', ''): 0x98, ('INX', ''): 0xE8, ('INY', ''): 0xC8,
    ('DEX', ''): 0xCA, ('DEY', ''): 0x88, ('INC', ''): 0x1A, ('DEC', ''): 0x3A, ('ASL', ''): 0x0A, ('LSR', ''): 0x4A,
    ('XBA', ''): 0xEB, ('ROL', ''): 0x2A, ('ROR', ''): 0x6A, ('TYX', ''): 0xBB, ('TXY', ''): 0x9B, ('TCD', ''): 0x5B, ('TDC', ''): 0x7B,
    ('REP', 'b'): 0xC2, ('SEP', 'b'): 0xE2,
    ('LDA', 'b'): 0xA9, ('LDA', 'w'): 0xA9, ('LDA', 'dp'): 0xA5, ('LDA', 'a'): 0xAD, ('LDA', 'ax'): 0xBD,
    ('LDA', 'ay'): 0xB9, ('LDA', 'l'): 0xAF, ('LDA', 'lx'): 0xBF, ('LDA', 's'): 0xA3,
    ('STA', 'dp'): 0x85, ('STA', 'a'): 0x8D, ('STA', 'ax'): 0x9D, ('STA', 'ay'): 0x99, ('STA', 'l'): 0x8F,
    ('STA', 'lx'): 0x9F, ('STA', 's'): 0x83,
    ('STZ', 'dp'): 0x64, ('STZ', 'a'): 0x9C, ('STZ', 'ax'): 0x9E,
    ('LDX', 'b'): 0xA2, ('LDX', 'w'): 0xA2, ('LDX', 'a'): 0xAE, ('LDY', 'b'): 0xA0, ('LDY', 'w'): 0xA0,
    ('STX', 'dp'): 0x86, ('STY', 'dp'): 0x84,
    ('CMP', 'b'): 0xC9, ('CMP', 'dp'): 0xC5, ('CMP', 'w'): 0xC9, ('CMP', 'l'): 0xCF, ('CMP', 'lx'): 0xDF, ('CMP', 'ax'): 0xDD, ('CMP', 's'): 0xC3,
    ('CPX', 'b'): 0xE0, ('CPX', 'w'): 0xE0, ('CPY', 'b'): 0xC0, ('CPY', 'w'): 0xC0,
    ('AND', 'b'): 0x29, ('AND', 'w'): 0x29, ('ORA', 'b'): 0x09, ('ORA', 'w'): 0x09, ('ORA', 'l'): 0x0F, ('ORA', 's'): 0x03,
    ('EOR', 'b'): 0x49, ('BIT', 'b'): 0x89, ('BIT', 'w'): 0x89,
    ('ADC','lx'): 0x7F, ('ADC', 'b'): 0x69, ('ADC', 'w'): 0x69, ('ADC', 's'): 0x63, ('ADC', 'l'): 0x6F,
    ('SBC', 'b'): 0xE9, ('SBC', 'w'): 0xE9,
    ('JSR', 'a'): 0x20, ('JSL', 'l'): 0x22, ('JMP', 'a'): 0x4C, ('JML', 'l'): 0x5C,
    ('LSR', 'a'): 0x4E, ('INC', 'a'): 0xEE, ('TSB', 'a'): 0x0C, ('TRB', 'a'): 0x1C,
    ('LDX', 'dp'): 0xA6, ('LDY', 'dp'): 0xA4, ('INC', 'dp'): 0xE6, ('DEC', 'dp'): 0xC6, ('BIT', 'dp'): 0x24,
    ('SBC', 'l'): 0xEF, ('AND', 'l'): 0x2F, ('AND', 'lx'): 0x3F, ('SBC', 'lx'): 0xFF, ('ORA', 'lx'): 0x1F, ('EOR', 'l'): 0x4F, ('AND', 'dp'): 0x25, ('ORA', 'dp'): 0x05,
    ('SBC', 'dp'): 0xE5, ('ADC', 'dp'): 0x65, ('EOR', 'dp'): 0x45, ('TSB', 'dp'): 0x04, ('TRB', 'dp'): 0x14,
}
BR = {'BRA': 0x80, 'BEQ': 0xF0, 'BNE': 0xD0, 'BCC': 0x90, 'BCS': 0xB0, 'BMI': 0x30, 'BPL': 0x10, 'BVC': 0x50, 'BVS': 0x70}
SIZE = {'': 0, 'b': 1, 'w': 2, 'dp': 1, 'a': 2, 'ax': 2, 'ay': 2, 'l': 3, 'lx': 3, 's': 1}


class Asm:
    def __init__(self, origin):
        self.origin = origin
        self.items = []      # (kind, ...)
        self.labels = {}
        self.pos = 0

    def label(self, name):
        assert name not in self.labels, name
        self.labels[name] = self.origin + self.pos

    def op(self, m, arg=None):
        mn, _, mode = m.partition('.')
        if mn in BR:
            self.items.append(('br', BR[mn], arg, self.pos)); self.pos += 2; return
        key = (mn, mode)
        assert key in OPC, key
        n = SIZE[mode]
        self.items.append(('op', OPC[key], arg, n)); self.pos += 1 + n

    def db(self, data):
        self.items.append(('raw', bytes(data))); self.pos += len(data)

    def build(self):
        out = bytearray()
        for it in self.items:
            if it[0] == 'raw':
                out += it[1]
            elif it[0] == 'op':
                _, code, arg, n = it
                if isinstance(arg, str):
                    arg = self.labels[arg]
                elif isinstance(arg, tuple):        # (label, offset)
                    arg = self.labels[arg[0]] + arg[1]
                out.append(code)
                if n:
                    out += int(arg & ((1 << (8 * n)) - 1)).to_bytes(n, 'little')
            else:
                _, code, target, at = it
                t = self.labels[target]
                rel = t - (self.origin + at + 2)
                assert -128 <= rel <= 127, (target, rel)
                out += bytes([code, rel & 0xFF])
        assert len(out) == self.pos
        return bytes(out)

    def addr(self, name):
        return self.labels[name]
