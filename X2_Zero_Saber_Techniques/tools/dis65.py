"""Minimal 65816 disassembler for LoROM. Usage: python3 dis.py BANK:ADDR count [m=1] [x=1]"""
import sys

import os
ROM = open(os.environ.get('MMX2_ROM', 'rom/MMX2_Coop.sfc'), 'rb').read()

def off(bank, addr):
    return ((bank & 0x7F) * 0x8000) + (addr & 0x7FFF)

# mnemonic, mode
OPS = {}
def op(code, mn, mode): OPS[code] = (mn, mode)
tbl = """
00 BRK imm8;01 ORA dxi;02 COP imm8;03 ORA sr;04 TSB dp;05 ORA dp;06 ASL dp;07 ORA dil;08 PHP imp;09 ORA immm;0A ASL imp;0B PHD imp;0C TSB abs;0D ORA abs;0E ASL abs;0F ORA long
10 BPL rel;11 ORA diy;12 ORA di;13 ORA sry;14 TRB dp;15 ORA dpx;16 ASL dpx;17 ORA dily;18 CLC imp;19 ORA absy;1A INC imp;1B TCS imp;1C TRB abs;1D ORA absx;1E ASL absx;1F ORA longx
20 JSR abs;21 AND dxi;22 JSL long;23 AND sr;24 BIT dp;25 AND dp;26 ROL dp;27 AND dil;28 PLP imp;29 AND immm;2A ROL imp;2B PLD imp;2C BIT abs;2D AND abs;2E ROL abs;2F AND long
30 BMI rel;31 AND diy;32 AND di;33 AND sry;34 BIT dpx;35 AND dpx;36 ROL dpx;37 AND dily;38 SEC imp;39 AND absy;3A DEC imp;3B TSC imp;3C BIT absx;3D AND absx;3E ROL absx;3F AND longx
40 RTI imp;41 EOR dxi;42 WDM imm8;43 EOR sr;44 MVP mv;45 EOR dp;46 LSR dp;47 EOR dil;48 PHA imp;49 EOR immm;4A LSR imp;4B PHK imp;4C JMP abs;4D EOR abs;4E LSR abs;4F EOR long
50 BVC rel;51 EOR diy;52 EOR di;53 EOR sry;54 MVN mv;55 EOR dpx;56 LSR dpx;57 EOR dily;58 CLI imp;59 EOR absy;5A PHY imp;5B TCD imp;5C JML long;5D EOR absx;5E LSR absx;5F EOR longx
60 RTS imp;61 ADC dxi;62 PER rell;63 ADC sr;64 STZ dp;65 ADC dp;66 ROR dp;67 ADC dil;68 PLA imp;69 ADC immm;6A ROR imp;6B RTL imp;6C JMP ind;6D ADC abs;6E ROR abs;6F ADC long
70 BVS rel;71 ADC diy;72 ADC di;73 ADC sry;74 STZ dpx;75 ADC dpx;76 ROR dpx;77 ADC dily;78 SEI imp;79 ADC absy;7A PLY imp;7B TDC imp;7C JMP absxi;7D ADC absx;7E ROR absx;7F ADC longx
80 BRA rel;81 STA dxi;82 BRL rell;83 STA sr;84 STY dp;85 STA dp;86 STX dp;87 STA dil;88 DEY imp;89 BIT immm;8A TXA imp;8B PHB imp;8C STY abs;8D STA abs;8E STX abs;8F STA long
90 BCC rel;91 STA diy;92 STA di;93 STA sry;94 STY dpx;95 STA dpx;96 STX dpy;97 STA dily;98 TYA imp;99 STA absy;9A TXS imp;9B TXY imp;9C STZ abs;9D STA absx;9E STZ absx;9F STA longx
A0 LDY immx;A1 LDA dxi;A2 LDX immx;A3 LDA sr;A4 LDY dp;A5 LDA dp;A6 LDX dp;A7 LDA dil;A8 TAY imp;A9 LDA immm;AA TAX imp;AB PLB imp;AC LDY abs;AD LDA abs;AE LDX abs;AF LDA long
B0 BCS rel;B1 LDA diy;B2 LDA di;B3 LDA sry;B4 LDY dpx;B5 LDA dpx;B6 LDX dpy;B7 LDA dily;B8 CLV imp;B9 LDA absy;BA TSX imp;BB TYX imp;BC LDY absx;BD LDA absx;BE LDX absy;BF LDA longx
C0 CPY immx;C1 CMP dxi;C2 REP imm8;C3 CMP sr;C4 CPY dp;C5 CMP dp;C6 DEC dp;C7 CMP dil;C8 INY imp;C9 CMP immm;CA DEX imp;CB WAI imp;CC CPY abs;CD CMP abs;CE DEC abs;CF CMP long
D0 BNE rel;D1 CMP diy;D2 CMP di;D3 CMP sry;D4 PEI dp;D5 CMP dpx;D6 DEC dpx;D7 CMP dily;D8 CLD imp;D9 CMP absy;DA PHX imp;DB STP imp;DC JML indl;DD CMP absx;DE DEC absx;DF CMP longx
E0 CPX immx;E1 SBC dxi;E2 SEP imm8;E3 SBC sr;E4 CPX dp;E5 SBC dp;E6 INC dp;E7 SBC dil;E8 INX imp;E9 SBC immm;EA NOP imp;EB XBA imp;EC CPX abs;ED SBC abs;EE INC abs;EF SBC long
F0 BEQ rel;F1 SBC diy;F2 SBC di;F3 SBC sry;F4 PEA abs;F5 SBC dpx;F6 INC dpx;F7 SBC dily;F8 SED imp;F9 SBC absy;FA PLX imp;FB XCE imp;FC JSR absxi;FD SBC absx;FE INC absx;FF SBC longx
"""
for e in tbl.replace('\n', ';').split(';'):
    e = e.strip()
    if e:
        c, mn, mode = e.split()
        op(int(c, 16), mn, mode)

FMT = {'imp': (0, '{}'), 'imm8': (1, '#${:02X}'), 'dp': (1, '${:02X}'), 'dpx': (1, '${:02X},X'),
       'dpy': (1, '${:02X},Y'), 'dxi': (1, '(${:02X},X)'), 'diy': (1, '(${:02X}),Y'), 'di': (1, '(${:02X})'),
       'dil': (1, '[${:02X}]'), 'dily': (1, '[${:02X}],Y'), 'sr': (1, '${:02X},S'), 'sry': (1, '(${:02X},S),Y'),
       'abs': (2, '${:04X}'), 'absx': (2, '${:04X},X'), 'absy': (2, '${:04X},Y'), 'ind': (2, '(${:04X})'),
       'absxi': (2, '(${:04X},X)'), 'indl': (2, '[${:04X}]'), 'long': (3, '${:06X}'), 'longx': (3, '${:06X},X'),
       'mv': (2, '{}'), 'rel': (1, '{}'), 'rell': (2, '{}')}


def dis(bank, addr, n, m=1, x=1, out=print):
    for _ in range(n):
        o = off(bank, addr)
        c = ROM[o]
        mn, mode = OPS[c]
        if mode == 'immm':
            size, f = (1, '#${:02X}') if m else (2, '#${:04X}')
        elif mode == 'immx':
            size, f = (1, '#${:02X}') if x else (2, '#${:04X}')
        else:
            size, f = FMT[mode]
        raw = ROM[o + 1:o + 1 + size]
        v = int.from_bytes(raw, 'little') if size else 0
        if mode == 'rel':
            t = (addr + 2 + (v - 256 if v > 127 else v)) & 0xFFFF
            s = f'${t:04X}'
        elif mode == 'rell':
            t = (addr + 3 + (v - 65536 if v > 32767 else v)) & 0xFFFF
            s = f'${t:04X}'
        elif mode == 'mv':
            s = f'${raw[1]:02X},${raw[0]:02X}'
        elif mode == 'imp':
            s = ''
        else:
            s = f.format(v)
        out(f'{bank:02X}:{addr:04X}  {ROM[o:o+1+size].hex(" "):12s} {mn} {s}')
        if c == 0xC2:
            if v & 0x20: m = 0
            if v & 0x10: x = 0
        if c == 0xE2:
            if v & 0x20: m = 1
            if v & 0x10: x = 1
        addr = (addr + 1 + size) & 0xFFFF


if __name__ == '__main__':
    b, a = sys.argv[1].split(':')
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    m = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    x = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    dis(int(b, 16), int(a, 16), n, m, x)
