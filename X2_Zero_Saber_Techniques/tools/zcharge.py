"""Zero's third charge (with the buster part): a yellow saber wave, for build_zero_sprites.py.

How Zero's charge works in the mod (bank B3):
  * $7E0A30 counts the charge up: 4 = level 1, 6 = level 2, and with the buster part (bit 1 of $7E1FD0)
    it goes on to 8 and 10, as X's does. Letting go (B3:82AB...) picks the charged attack: 6/7 on the
    ground (8/9, 10/11, 13/14 in the other poses), the higher one at level 2 ($0A30 >= 6).
  * The swing's flag 4 launches the projectile: $7F97EA = its kind (0 = the green saber wave,
    1 = the yellow blast), $7F97D2 = flying.
  * While Zero swings, the projectile's tiles come with his own drawings' uploads (the tiles his layout
    doesn't use: drawings 0x71-0x74 carry the wave's, 0x75-0x7C the blast's). After the swing the mod
    uploads them itself (drawing $7F97E9: 0 = wave, 1/2 = blast; lists from table B3:A22D).
  * Its hits come from Zero's hit box object ($7F9726) with weapon number 3, the same as his saber:
    every charged hit does what one saber hit does to that enemy (B2:8366 reads the damage).

New: at $0A30 >= 8 (level 3, only with the buster part) letting go starts the level-1 attack (the wave)
with $7F97C8 = 1. Then:
  * every upload list of the wave's drawings (both the full and the follow-on lists of WAVE_GFX) is
    swapped for a copy whose projectile tiles are yellow (B3:8DB2, where the list pointer is used);
  * after the swing the yellow tiles are uploaded (drawing 3, a 4th entry in copies of A22D/A233);
  * damage of Zero's hits (B2:8366): regular enemies take 4 from the saber and the green wave, the table's
    value from the yellow blast and 1.5 times it (rounded up) from the yellow wave; bosses take the
    table's value from the saber and the green wave, 4 from the yellow blast and 6 from the yellow wave.
"""
from asm65 import Asm

L3 = 0x7F97C8          # level 3 at the release (free in Zero's block $7F97xx; $97F0-$97FF is a buffer)
LEVEL3_CHARGE = 8      # $7E0A30 for level 3
# Zero's drawings that carry the wave's tiles: the wave attacks' launch frames (scripts 6, 8, 10, 13)
WAVE_GFX = [0x71, 0x72, 0x73, 0x74, 0x7F, 0x80, 0x81, 0x8A, 0x8B, 0x8C, 0x95, 0x96, 0x97]
REMAP = {12: 2, 5: 3}  # light green -> yellow, green -> dark yellow (the blast's colors)
TILES_BANK, TILES_AT = 0xBF, 0x8000
DMG_HOOK = (0xB2, 0xFC00)
BOSS_AT = (0xB2, 0xFD80)
BLAST_ATK_AT = (0xB2, 0xFDE0)   # Z set = Zero's attack is a yellow blast from the buster (7, 9, 11, 14)
# damage classes (enemy +$28, the row of the damage table) that only bosses and their parts use
BOSS_CLASSES = {6, 7, 8, 9, 10, 13, 14, 15, 16, 20, 21, 22, 24, 25, 26, 27, 28, 30, 31}
CODE_AT = (0xB2, 0xFC90)        # hooks reached by JSL from bank B3
# (v0.58) tough enemies: a regular enemy that had 24 HP or more when the saber hit it takes the saber's table value
# (the game's own, 8 for most) instead of 4. Remembered per enemy slot (40) with the enemy's type, so the rest of a
# tough enemy's hits keep the higher value. $A5 = tough, $5A = not; anything else (power-on) = not known yet.
TOUGH_AT = (0xB2, 0xFB00)
TOUGH_TYPE, TOUGH_FLAG = 0x7F9EC0, 0x7F9EE8   # 40 bytes each, free (checked at run time)
TOUGH_HP = 24
B3_DATA = 0xA23C                # free in bank B3 (after the projectile tables, up to $A281)
B3_CODE = 0xFF80                # free at the end of bank B3: the list swap (it ends in JMP $8E66)
B3_LISTS = (0xFE50, 0xFF70)     # the yellow upload lists (bank B3; Zero's armor code goes before it; v0.58: they
                                # end at FF70, FF70-FF7F holds 2 of build_zero_sprites' XSPOTS lists)


def _dec(b):
    t = [[0] * 8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            s = 7 - x
            t[y][x] = ((b[2*y] >> s) & 1) | ((b[2*y+1] >> s) & 1) << 1 | ((b[16+2*y] >> s) & 1) << 2 | ((b[16+2*y+1] >> s) & 1) << 3
    return t


def _enc(t):
    b = bytearray(32)
    for y in range(8):
        for x in range(8):
            v = t[y][x]; s = 7 - x
            b[2*y] |= (v & 1) << s; b[2*y+1] |= ((v >> 1) & 1) << s
            b[16+2*y] |= ((v >> 2) & 1) << s; b[16+2*y+1] |= ((v >> 3) & 1) << s
    return bytes(b)


def _yellow(tile_bytes):
    return _enc([[REMAP.get(v, v) for v in row] for row in _dec(tile_bytes)])


def prepare(R):
    """before Zero's tables move: for each wave drawing, its full and follow-on upload lists and the
    tiles its layout uses -> {list pointer: ([(n, src, vram)], used tiles)}"""
    out = {}
    for g in WAVE_GFX:
        used = set()
        for a, x, y, t in R.layout(g):
            used |= {t, t + 1, t + 16, t + 17} if a & 0x20 else {t}
        for table in (0x9DC6, 0xA2DD):            # Zero's full / follow-on upload lists (B3)
            p = R.w(0xB3, table + 2 * g)
            if p in out: continue
            ents, q = [], p
            while True:
                e = R.b(0xB3, q, 6); n, src, v = e[0], e[1] | e[2] << 8 | e[3] << 16, e[4] | e[5] << 8
                ents.append((n, src, v)); q += 6
                if v & 0x8000 or n == 0: break
            out[p] = (ents, used)
    return out


def build(d, off, alloc2, put, lists, cput):
    """lists: from prepare(); cput(blob) -> (bank, addr) puts tiles in free banks"""
    def expect(bank, addr, hexs):
        o = off(bank, addr); assert bytes(d[o:o + len(hexs) // 2]) == bytes.fromhex(hexs), (hex(addr), d[o:o + 8].hex())

    # ---- yellow copies of the wave drawings' upload lists (only the projectile's tiles change)
    swap = []
    lp, lend = B3_LISTS
    o = off(0xB3, lp); assert all(c == 0xFF for c in d[o:off(0xB3, lend)]), 'B3 lists'
    for p, (ents, used) in lists.items():
        lst = bytearray(); changed = False
        for n, src, v in ents:
            o = off(src >> 16, src & 0xFFFF); raw = bytes(d[o:o + n * 16])
            t0 = ((v & 0x7FFF) - 0x6000) // 16
            blob = b''.join(raw[32*k:32*k+32] if t0 + k in used else _yellow(raw[32*k:32*k+32])
                            for k in range(len(raw) // 32)) + raw[len(raw) // 32 * 32:]
            if blob == raw:
                lst += bytes([n, src & 0xFF, (src >> 8) & 0xFF, src >> 16, v & 0xFF, v >> 8]); continue
            changed = True
            bk, ad = cput(blob)
            lst += bytes([n, ad & 0xFF, ad >> 8, bk, v & 0xFF, v >> 8])
        if not changed: continue
        assert lp + len(lst) <= lend, 'B3 lists full'
        put(0xB3, lp, lst); swap.append((p, lp)); lp += len(lst)
    print(f'yellow wave: {len(swap)} upload lists swapped, B3:{B3_LISTS[0]:04X}-{lp:04X}')

    # ---- after the swing: drawing 3 = the wave's tiles in yellow (lists for $8E66, tables copied)
    o = off(0xBA, 0xBAE0); raw = bytes(d[o:o + 28 * 16])
    tiles = b''.join(_yellow(raw[32*k:32*k+32]) for k in range(14))
    o = off(TILES_BANK, TILES_AT); assert all(c == 0xFF for c in d[o:o + len(tiles)]); d[o:o + len(tiles)] = tiles
    o = off(0xB3, B3_DATA); assert all(c == 0xFF for c in d[o:o + 0x46])
    a_lst = B3_DATA
    lst = bytes([28, TILES_AT & 0xFF, TILES_AT >> 8, TILES_BANK, 0x00, 0xE2])
    t_up = a_lst + len(lst)
    up = bytes(d[off(0xB3, 0xA22D):off(0xB3, 0xA22D) + 6]) + a_lst.to_bytes(2, 'little')
    t_lay = t_up + len(up)
    lay = bytes(d[off(0xB3, 0xA233):off(0xB3, 0xA233) + 9])
    lay += lay[0:3]                                   # drawing 3 = the wave's layout
    put(0xB3, a_lst, lst); put(0xB3, t_up, up); put(0xB3, t_lay, lay)
    assert t_lay + len(lay) <= 0xA25A     # (v0.58: A25A-A281 holds upload lists, build_zero_sprites XSPOTS)
    for addr, old, new in ((0x8E59, 0xA22D, t_up), (0x9010, 0xA233, t_lay), (0x9017, 0xA234, t_lay + 1)):
        expect(0xB3, addr, 'bd' + old.to_bytes(2, 'little').hex())
        d[off(0xB3, addr) + 1:off(0xB3, addr) + 3] = new.to_bytes(2, 'little')
    expect(0xB3, 0x8FFD, 'c90300'); d[off(0xB3, 0x8FFE)] = 0x04      # drawings 0-3 (was 0-2)

    # ---- hooks in bank B2 (M=8)
    pairs = b''.join(p.to_bytes(2, 'little') + a.to_bytes(2, 'little') for p, a in swap)
    cb, ca = CODE_AT
    a = Asm((cb << 16) | ca)
    a.label('Release')                                # B3:82DF (replaces LDA #0 / STA $7F9721)
    a.op('LDA.l', 0x7E0A30); a.op('CMP.b', LEVEL3_CHARGE); a.op('LDA.b', 0x00); a.op('BCC', 'r_st')
    a.op('LDA.l', 0x7F9720); a.op('DEC'); a.op('STA.l', 0x7F9720)   # the level-1 attack (the wave)
    a.op('LDA.b', 0x01)
    a.label('r_st'); a.op('STA.l', L3)
    a.op('LDA.b', 0x00); a.op('STA.l', 0x7F9721); a.op('RTL')
    a.label('Pic')                                    # B3:8E3A: the drawing uploaded after the swing
    a.op('LDA.l', 0x7F97EA); a.op('BEQ', 'p_wave')
    a.op('LDA.l', 0x7F97EC); a.op('LSR'); a.op('AND.b', 0x01); a.op('INC'); a.op('RTL')
    a.label('p_wave'); a.op('LDA.l', L3); a.op('BEQ', 'p_r'); a.op('LDA.b', 0x03)
    a.label('p_r'); a.op('RTL')
    a.label('PAIRS'); a.db(pairs)
    code = a.build()
    o = off(cb, ca); assert all(c == 0xFF for c in d[o:o + len(code)]), 'B2 space'; d[o:o + len(code)] = code
    pa = a.addr('PAIRS')

    # ---- the list swap, in bank B3 (M=16, X=16, A = the upload list about to be used)
    s = Asm((0xB3 << 16) | B3_CODE)
    s.op('PHA')
    s.op('SEP.b', 0x20); s.op('LDA.l', L3); s.op('REP.b', 0x20); s.op('BEQ', 's_plain')
    s.op('LDX.w', 0x0000)
    s.label('s_loop'); s.op('LDA.s', 0x01); s.op('CMP.lx', pa); s.op('BEQ', 's_hit')
    s.op('INX'); s.op('INX'); s.op('INX'); s.op('INX'); s.op('CPX.w', len(pairs)); s.op('BCC', 's_loop')
    s.label('s_plain'); s.op('PLA'); s.op('TAX'); s.op('JMP.a', 0x8E66)
    s.label('s_hit'); s.op('PLA'); s.op('LDA.lx', pa + 2); s.op('TAX'); s.op('JMP.a', 0x8E66)
    code_s = s.build()
    o = off(0xB3, B3_CODE); assert all(c == 0xFF for c in d[o:o + len(code_s)]), 'B3 end'
    assert B3_CODE + len(code_s) <= 0x10000
    d[o:o + len(code_s)] = code_s

    J = lambda lbl: [0x22, a.addr(lbl) & 0xFF, (a.addr(lbl) >> 8) & 0xFF, cb]
    expect(0xB3, 0x82DF, 'a9008f21977f'); d[off(0xB3, 0x82DF):off(0xB3, 0x82DF) + 6] = bytes(J('Release') + [0xEA] * 2)
    expect(0xB3, 0x8E3A, 'afea977ff008afec977f4a29011a')
    d[off(0xB3, 0x8E3A):off(0xB3, 0x8E3A) + 14] = bytes(J('Pic') + [0xEA] * 10)
    expect(0xB3, 0x8DB2, 'aa20668e'); d[off(0xB3, 0x8DB2):off(0xB3, 0x8DB2) + 4] = bytes([0x20, B3_CODE & 0xFF, B3_CODE >> 8, 0xEA])

    # ---- damage (bank B2, B2:8366: LDA $F3A4,Y / STA $7F9585; M=8, X = the hit box object, D = the enemy).
    # "Boss" = a boss HP bar is up and the enemy is the boss or one of its parts (see BOSS_AT below). For Zero's hits
    # (X = $7F9726; the green wave's own swing counts as the saber, the projectile from its launch on; the
    # yellow blast (attacks 7, 9, 11, 14) is fired from the buster, so all its hits count as the blast):
    #   regular enemies: saber slash 4, green wave 4, yellow blast as the table, yellow wave 1.5x the table
    #   bosses: slash and green wave as the table, yellow blast 4, yellow wave 6
    # An enemy the saber can't hurt (0) or with a special reaction ($80+) keeps that.
    b, at = DMG_HOOK
    o = off(b, at); assert all(c == 0xFF for c in d[o:o + 0x90])
    h = Asm((b << 16) | at)
    h.op('LDA.ay', 0xF3A4)
    h.op('PHP'); h.op('PHA')
    # (v0.57) a saber technique's hit (ztech.TechDmg: his hit box while it runs, or the uppercut's fire):
    # 8, 12 on the weapon's weakness (story bosses 2/3)
    h.op('JSL.l', (0xB2 << 16) | 0xE200); h.op('BCC', 'd_notech')
    h.op('PLA'); h.op('LDA.l', 0x7F9356); h.op('BRA', 'd_out')
    h.label('d_notech')
    h.op('REP.b', 0x20); h.op('TXA'); h.op('CMP.l', 0x7F9726); h.op('SEP.b', 0x20); h.op('BNE', 'd_no')
    h.op('PLA'); h.op('PHA'); h.op('BEQ', 'd_no'); h.op('CMP.b', 0x80); h.op('BCS', 'd_no')
    h.op('JSR.a', BOSS_AT[1]); h.op('BNE', 'd_boss')                  # the boss or one of its parts
    # regular enemy
    h.op('LDA.l', 0x7F97D2); h.op('BNE', 'r_proj')
    h.op('JSR.a', BLAST_ATK_AT[1]); h.op('BEQ', 'd_no')               # buster blast: the table
    h.op('JSR.a', TOUGH_AT[1]); h.op('BCS', 'd_no'); h.op('BRA', 'd_4')   # saber: the table on tough ones, else 4
    h.label('r_proj')
    h.op('LDA.l', 0x7F97EA); h.op('BEQ', 'd_wave')
    h.op('BRA', 'd_no')                                                # yellow blast: the table
    h.label('d_wave'); h.op('LDA.l', L3); h.op('BEQ', 'd_4')            # green wave: 4
    h.op('PLA'); h.op('STA.l', 0x7F9585); h.op('INC'); h.op('LSR'); h.op('CLC'); h.op('ADC.l', 0x7F9585)
    h.op('BRA', 'd_out')                                               # yellow wave: 1.5x, rounded up
    h.label('d_4'); h.op('PLA'); h.op('LDA.b', 4); h.op('BRA', 'd_out')
    # boss
    h.label('d_boss')
    h.op('LDA.l', 0x7F97D2); h.op('BNE', 'b_proj')
    h.op('JSR.a', BLAST_ATK_AT[1]); h.op('BEQ', 'd_4'); h.op('BRA', 'd_no')   # buster blast / saber
    h.label('b_proj')
    h.op('LDA.l', 0x7F97EA); h.op('BNE', 'd_4')                       # yellow blast: 4
    h.op('LDA.l', L3); h.op('BEQ', 'd_no')                            # green wave: the table
    h.op('PLA'); h.op('LDA.b', 6); h.op('BRA', 'd_out')               # yellow wave: 6
    h.label('d_no'); h.op('PLA')
    h.label('d_out'); h.op('STA.l', 0x7F9585); h.op('PLP'); h.op('RTL')
    hc = h.build(); d[o:o + len(hc)] = hc
    assert len(hc) <= 0x90
    # Tough (JSR from the hook; M=8, X=16, D = the enemy). Carry set: use the table's value.
    t = Asm((TOUGH_AT[0] << 16) | TOUGH_AT[1])
    t.op('PHX'); t.op('PHP'); t.op('REP.b', 0x30)
    t.op('TDC'); t.op('SEC'); t.op('SBC.w', 0x0D18); t.op('BCC', 't_no')
    for _ in range(6): t.op('LSR')
    t.op('CMP.w', 40); t.op('BCS', 't_no'); t.op('TAX'); t.op('SEP.b', 0x20)
    t.op('LDA.dp', 0x0A); t.op('CMP.lx', TOUGH_TYPE); t.op('BNE', 't_new')
    t.op('LDA.lx', TOUGH_FLAG); t.op('CMP.b', 0xA5); t.op('BEQ', 't_yes')
    t.label('t_new'); t.op('LDA.dp', 0x0A); t.op('STA.lx', TOUGH_TYPE)
    t.op('LDA.dp', 0x27); t.op('AND.b', 0x7F); t.op('CMP.b', TOUGH_HP); t.op('BCC', 't_norm')
    t.op('LDA.b', 0xA5); t.op('STA.lx', TOUGH_FLAG)
    t.label('t_yes'); t.op('PLP'); t.op('PLX'); t.op('SEC'); t.op('RTS')
    t.label('t_norm'); t.op('LDA.b', 0x5A); t.op('STA.lx', TOUGH_FLAG)
    t.label('t_no'); t.op('PLP'); t.op('PLX'); t.op('CLC'); t.op('RTS')
    tc = t.build(); o = off(*TOUGH_AT)
    assert all(c == 0xFF for c in d[o:o + len(tc)]), 'B2:FB00 not free'
    assert TOUGH_AT[1] + len(tc) <= 0xFC00
    d[o:o + len(tc)] = tc
    # Boss check (D = the hit enemy, M=8, X=16, DB=$06 so $0000-$1FFF is WRAM). A = 1 if a boss HP bar
    # is up and the enemy is the bar's object, has the bar object's type (+$0A), or a boss damage class.
    # Small enemies in a boss room (other type, regular class) take the regular-enemy values.
    bb, ba = BOSS_AT
    o2 = off(bb, ba); assert all(c == 0xFF for c in d[o2:o2 + 0x60])
    k = Asm((bb << 16) | ba)
    k.op('PHX'); k.op('REP.b', 0x20)
    k.op('LDA.l', 0x7E1F1F); k.op('BEQ', 'k_no')                       # no boss bar
    k.op('TAX'); k.op('TDC'); k.op('CMP.l', 0x7E1F1F); k.op('BEQ', 'k_yes')   # the bar's own object
    k.op('SEP.b', 0x20); k.op('LDA.ax', 0x000A); k.op('CMP.dp', 0x0A); k.op('BEQ', 'k_yes')   # same type
    k.op('REP.b', 0x20); k.op('LDA.dp', 0x28); k.op('AND.w', 0x00FF); k.op('CMP.w', 32); k.op('BCS', 'k_no')
    k.op('TAX'); k.op('SEP.b', 0x20); k.op('LDA.lx', (bb << 16) | (ba + 0x40)); k.op('BNE', 'k_yes')
    k.label('k_no'); k.op('SEP.b', 0x20); k.op('PLX'); k.op('LDA.b', 0); k.op('RTS')
    k.label('k_yes'); k.op('SEP.b', 0x20); k.op('PLX'); k.op('LDA.b', 1); k.op('RTS')
    kc = k.build(); assert len(kc) <= 0x40, len(kc); d[o2:o2 + len(kc)] = kc
    d[o2 + 0x40:o2 + 0x60] = bytes(1 if c in BOSS_CLASSES else 0 for c in range(32))
    import zbuster
    o3 = off(*BLAST_ATK_AT); assert all(c == 0xFF for c in d[o3:o3 + 0x20])
    q = Asm((BLAST_ATK_AT[0] << 16) | BLAST_ATK_AT[1])
    q.op('LDA.l', 0x7F9720)
    for atk in zbuster.BUSTER_ATTACKS:
        q.op('CMP.b', atk); q.op('BEQ', 'q_r')
    q.label('q_r'); q.op('RTS')
    qc = q.build(); assert len(qc) <= 0x20; d[o3:o3 + len(qc)] = qc
    expect(0xB2, 0x8366, 'b9a4f38f85957f')
    d[off(0xB2, 0x8366):off(0xB2, 0x8366) + 7] = bytes([0x22, at & 0xFF, at >> 8, b, 0xEA, 0xEA, 0xEA])
