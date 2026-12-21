"""Zero's G. Crush (Giga Crush) for build_zero_sprites.py: he punches the ground.

Art: 9 frames from hansungkee's "Zero X3 Expanded" sheet (art/hsk.png, the ground-punch row at
x 710-1163, y 942-989, 48x48 cells): stance, fists up, fist raised, the swing down, then the punch on
the ground with his hair whipping (5 frames). Remapped to Zero's palette (the somersault's color map),
mirrored (Zero's graphics face left), feet on his idle frame's ground line, cut into sprite pieces within
Zero's sprite memory (48 tiles at VRAM $6000, 30 pieces) and given new graphic numbers, each with its
own tile upload (as the combo frames).

The game's own Giga Crush runs: Y with G.CRUSH selected and its energy full (Zero standing, player 1)
empties the energy and sets the request bit X's weapon code sets (player $87 bit 5, 88:B915); the state
machine then puts him in state $58 (88:C520) and the game does the rest (the dark screen, the sphere,
the blast and its damage). While Zero is in state $58 his hook (ZHook) shows these frames:
  sub-states $18, $1A, $02-$0A (wind-up and charging): stance, fists, then the raised fist held;
  sub-states $0C-$12 (the blast): the swing down, the punch, then the hair frames in a loop.
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'art')
CELLS_X = [710, 766, 816, 866, 916, 966, 1016, 1066, 1116]   # left edge of each 48-wide cell (inner box)
CELL_Y, CELL = 942, 48
BG = [(71, 0, 71), (132, 21, 132), (180, 64, 180)]
CMAP = {(24, 24, 24): 15, (96, 32, 0): 1, (160, 32, 0): 8, (224, 32, 0): 7, (160, 96, 0): 3,
        (224, 192, 0): 2, (224, 224, 192): 13, (160, 160, 160): 14, (96, 96, 96): 9, (0, 64, 160): 6,
        (96, 160, 224): 4, (160, 96, 64): 11, (224, 160, 128): 10, (64, 224, 64): 12, (96, 224, 96): 12,
        (32, 160, 32): 5, (64, 160, 64): 5, (64, 192, 64): 5}
IDLE_FEET_Y = 15          # Zero's idle graphic: lowest pixel row, relative to his origin
IDLE_MID_X = -3           # ... and the middle of its columns (facing left, as stored)

HOLD = 12                 # SEQ index held while charging (the raised fist)
PUNCH = 13                # SEQ index the blast jumps to
WIND = [0] * 6 + [1] * 6 + [2]                       # indexes 0-12
HIT = [3] * 3 + [4] * 4                              # 13-19
LOOP = [5] * 4 + [6] * 4 + [7] * 4 + [8] * 4         # 20-35, repeated
SEQ = WIND + HIT + LOOP
LOOP_AT = len(WIND) + len(HIT)


def frames():
    """-> list of 9 index images on a 160x160 canvas, Zero's origin at (100, 100), facing left"""
    im = np.array(Image.open(os.path.join(ART, 'hsk.png')).convert('RGB')).astype(int)
    cells = []
    for x0 in CELLS_X:
        sub = im[CELL_Y:CELL_Y + CELL, x0:x0 + CELL]
        idx = np.zeros((CELL, CELL), np.uint8)
        for y in range(CELL):
            for x in range(CELL):
                c = tuple(int(v) for v in sub[y, x])
                if c not in BG:
                    idx[y, x] = CMAP[c]
        cells.append(np.ascontiguousarray(idx[:, ::-1]))       # face left
    ground = max(int(np.nonzero(c)[0].max()) for c in cells)    # the cells' common ground row
    ys, xs = np.nonzero(cells[0])
    mid0 = (int(xs.min()) + int(xs.max())) // 2                  # the stance's middle
    top = 100 + IDLE_FEET_Y - ground
    left = 100 + IDLE_MID_X - mid0
    out = []
    for c in cells:
        can = np.zeros((160, 160), np.uint8)
        can[top:top + CELL, left:left + CELL] = c
        out.append(can)
    return out


def preview(path):
    pal = np.array([(255, 0, 255), (104, 48, 24), (240, 204, 24), (176, 112, 0), (96, 180, 240), (48, 164, 48),
                    (24, 88, 176), (240, 48, 0), (160, 48, 8), (96, 96, 96), (248, 180, 128), (184, 96, 72),
                    (72, 228, 72), (248, 244, 216), (160, 164, 160), (32, 24, 24)], np.uint8)
    fr = frames()
    S = np.concatenate([pal[f[60:120, 60:130]] for f in fr], axis=1)
    Image.fromarray(S).resize((S.shape[1] * 3, S.shape[0] * 3), Image.NEAREST).save(path)


if __name__ == '__main__':
    preview('/tmp/gc/giga_frames.png')


# ---------------------------------------------------------------- code
GO_AT = (0xB2, 0xC400)        # the Y-press check (JSL from B3:8155)
GROUND_Y = 0x7F9346           # (word) Zero's height when his G. Crush started (free RAM, write-watched)
TRACE_AT = (0x88, 0xFE20)    # Zero's I. Tracer: X's shot routine, called in bank 88 (free 88:FE1A-FFDF)
GAUGE_AT = (0x88, 0xFE60)    # contact hits fill the G. Crush gauge too
RYU_AT = (0x88, 0xFEA0)      # (v0.56) Zero's Ryuenjin: X's Shoryuken check and start, run for Zero
WEAP_AT = (0x88, 0xFF00)     # (v0.57) Zero's weapons 1-8: X's shot routine with $59 = A (0 or 4, charged)
MUZ_AT = (0x88, 0xFFA0)      # (v0.58) MuzzleZ: his muzzle point for the charged chain's line
REL_AT = (0xB2, 0xC520)      # (v0.57) WeapRel (between the Ryuenjin fire code and ShoRule)
PAD_HOOK = 0x81AB            # B3: AND #$BFCF / ORA $7F97D6 (Zero's buttons for the game)
REL_HOOK = 0x8287            # B3: LDA $7E0A30 where Zero lets go of a charge (then CMP #4 / BCS)
CONTACT = 0x0400             # what a contact hit adds (4 of 28; most shots add the same)
ICON_USES = (0xB2, 0xC600)   # (v0.54) a byte per Zero graphic: 1 if it uses sprite tiles $28/$29 (the
                             # weapon icon's top half): its pieces or its upload (the blast's tiles)
ATK_HOOK = 0x8155             # B3: LDA $7F972E (Y newly pressed) / BEQ: Zero starts an attack


import ztech
TECHGO = [None]     # set by build_zero_sprites from ztech.build (TechGo's address in bank B2)
TECHTICK = [None]


def build_trigger(d, off, Asm):
    """B3:8155 LDA $7F972E -> JSL GigaGo: A = 0 (no attack this frame) when G. Crush starts, else as before."""
    b, at = GO_AT
    a = Asm((b << 16) | at)
    a.label('GigaGo')
    a.op('PHP'); a.op('SEP.b', 0x30)
    a.op('LDA.l', 0x7F972E); a.op('BEQ', 'gg_none')
    # the Ryuenjin first: X's Shoryuken input and rules (either player)
    a.op('JSL.l', (RYU_AT[0] << 16) | RYU_AT[1]); a.op('BCS', 'gg_used')
    a.op('LDA.l', 0x7F9731); a.op('CMP.b', 0x02); a.op('BEQ', 'gg_none')     # player 1 only (the menu's weapon)
    a.op('LDA.l', 0x7E0A0B); a.op('CMP.b', 0x14); a.op('BEQ', 'gg_trace')    # I.TRACER selected
    a.op('CMP.b', 0x12); a.op('BEQ', 'gg_gc')                                # G.CRUSH selected
    # (v0.57) a Maverick weapon ($0A0B = 2-$10): X's shot routine fires it uncharged, as the tracer
    # (SABER style) a Maverick weapon: its saber technique (ztech.TechGo), never its shot on a tap
    # (TechGo checks the weapon: 2-$10, else his usual attack)
    a.op('JSL.l', (ztech.CODE_AT[0] << 16) | TECHGO[0]); a.op('PLP'); a.op('ORA.b', 0x00); a.op('RTL')
    a.label('gg_gc')
    a.op('LDA.l', 0x7E1FCB); a.op('AND.b', 0x3F); a.op('CMP.b', 0x1C); a.op('BCC', 'gg_none')   # full
    a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x06); a.op('BCS', 'gg_none')     # standing or walking
    a.op('LDA.l', 0x7E0A5F); a.op('AND.b', 0x20); a.op('BNE', 'gg_none')     # (not already asked)
    # as X's weapon code (88:B8C3-B91D): energy out, the request, the shot counters
    a.op('LDA.b', 0xC0); a.op('STA.l', 0x7E1FCB)
    a.op('LDA.l', 0x7E0A5F); a.op('ORA.b', 0x20); a.op('STA.l', 0x7E0A5F)
    a.op('LDA.l', 0x7E1F1D); a.op('CLC'); a.op('ADC.b', 0x02); a.op('STA.l', 0x7E1F1D)
    a.op('LDA.l', 0x7E0A0D); a.op('INC'); a.op('STA.l', 0x7E0A0D)
    a.label('gg_used')
    a.op('PLP'); a.op('LDA.b', 0x00); a.op('RTL')                            # no saber swing
    # I. Tracer: X's own shot routine fires the tracer (the game finds it a slot, aims it, counts its energy)
    a.label('gg_trace')
    a.op('JSL.l', (TRACE_AT[0] << 16) | TRACE_AT[1]); a.op('BRA', 'gg_used')
    a.label('gg_none')
    a.op('PLP'); a.op('LDA.l', 0x7F972E); a.op('RTL')
    # (v0.57) B3:8287, Zero lets go of a charge (M=8): with a Maverick weapon picked (player 1), the weapon
    # fires instead of his charged attacks, as X's does: its charged shot at a full charge ($0A30 >= 8, only
    # with the buster part, as X needs the arm part), its plain shot from a part charge. A = 0 then, so the
    # mod goes straight to clearing the charge (B3:82F1); otherwise A = the charge as before.
    code = a.build()
    o = off(b, at); assert all(c == 0xFF for c in d[o:o + len(code)]), 'B2:C400 not free'
    assert at + len(code) <= 0xC480, 'GigaGo runs into the Ryuenjin fire code (B2:C480)'
    d[o:o + len(code)] = code
    rb_, ra_ = REL_AT
    a = Asm((rb_ << 16) | ra_)
    a.label('WeapRel')
    a.op('PHP'); a.op('SEP.b', 0x30)
    a.op('LDA.l', 0x7F9731); a.op('CMP.b', 0x02); a.op('BEQ', 'wr_plain')
    a.op('LDA.l', 0x7E0A0B); a.op('CMP.b', 0x02); a.op('BCC', 'wr_plain'); a.op('CMP.b', 0x11); a.op('BCS', 'wr_plain')
    a.op('LDA.l', 0x7E0A30); a.op('CMP.b', 0x04); a.op('BCC', 'wr_plain')
    # (SABER style) only a full charge fires the weapon (its charged shot); a part charge fires nothing
    a.op('CMP.b', 0x08); a.op('BCC', 'wr_none'); a.op('LDA.b', 0x04)
    a.op('JSL.l', (WEAP_AT[0] << 16) | WEAP_AT[1])
    a.label('wr_none'); a.op('PLP'); a.op('LDA.b', 0x00); a.op('RTL')
    a.label('wr_plain')
    a.op('PLP'); a.op('LDA.l', 0x7E0A30); a.op('RTL')
    # (v0.57) B3:81A7 builds the buttons the game sees for Zero: LDA $7F972A / AND #$BFCF / ORA $7F97D6.
    # $BFCF took out Y (his own attacks) and L and R. Player 1 keeps L and R now, so they switch his weapons
    # as X's (88:BF09); player 2's Zero has no weapons and still loses them. (M=16)
    a.label('ZPadMask')
    a.op('AND.w', 0xBFFF); a.op('PHA')
    a.op('LDA.l', 0x7F9731); a.op('AND.w', 0x00FF); a.op('CMP.w', 0x0002); a.op('BEQ', 'pm_p2')
    a.op('PLA'); a.op('JSL.l', (ztech.CODE_AT[0] << 16) | TECHTICK[0]); a.op('BRA', 'pm_out')   # techniques
    a.label('pm_p2'); a.op('PLA'); a.op('AND.w', 0xFFCF)
    a.label('pm_out'); a.op('ORA.l', 0x7F97D6); a.op('RTL')
    rcode_ = a.build()
    o = off(rb_, ra_); assert all(c == 0xFF for c in d[o:o + len(rcode_)]), 'B2:C520 not free'
    assert ra_ + len(rcode_) <= 0xC580, 'WeapRel runs into ShoRule (B2:C580)'
    d[o:o + len(rcode_)] = rcode_
    rel_addr = a.addr('WeapRel')
    o = off(0xB3, PAD_HOOK); assert bytes(d[o:o + 7]) == bytes.fromhex('29cfbf0fd6977f'), d[o:o + 7].hex()
    pm = a.addr('ZPadMask')
    d[o:o + 7] = bytes([0x22, pm & 0xFF, (pm >> 8) & 0xFF, rb_, 0xEA, 0xEA, 0xEA])
    # the bank-88 part: as X's standing shot (88:97D8: no charge, his standing shot pose 9), D = player 1,
    # DB = $06 as the game runs him
    tb, ta = TRACE_AT
    t = Asm((tb << 16) | ta)
    t.op('PHB'); t.op('PHD'); t.op('PHP')
    t.op('SEP.b', 0x30); t.op('LDA.b', 0x06); t.op('PHA'); t.op('PLB')
    t.op('REP.b', 0x20); t.op('LDA.w', 0x09D8); t.op('TCD'); t.op('SEP.b', 0x30)
    t.op('STZ.dp', 0x59)
    t.op('LDA.b', 0x09); t.op('JSR.a', 0xB6E7)
    t.op('PLP'); t.op('PLD'); t.op('PLB'); t.op('RTL')
    tcode = t.build()
    o = off(tb, ta); assert all(c == 0xFF for c in d[o:o + len(tcode)]), '88:FE20 not free'
    d[o:o + len(tcode)] = tcode
    # the gauge: the hurt code (88:D981, body part on) adds to it only for hits from enemy shots (the
    # attacker's slot D >= $1318; the amount from 06:B0E6 by the shot's type). Contact hits (enemies and
    # bosses themselves, D below $1318) now add CONTACT. (M=16 there, A = D, DB = $06)
    gb, ga = GAUGE_AT
    u = Asm((gb << 16) | ga)
    u.op('CMP.w', 0x1318); u.op('BCC', 'ga_body'); u.op('JMP.a', 0xD990)      # a shot: as before
    u.label('ga_body')
    u.op('LDA.a', 0x1FCA); u.op('AND.w', 0x3FFF); u.op('CMP.w', 0x1C00); u.op('BCC', 'ga_add')
    u.op('JMP.a', 0xD9CA)                                                     # full
    u.label('ga_add')
    u.op('INC.a', 0x0001)
    u.op('CLC'); u.op('ADC.w', CONTACT); u.op('JMP.a', 0xD9AF)               # the game's cap, sound, store
    ucode = u.build()
    o = off(gb, ga); assert all(c == 0xFF for c in d[o:o + len(ucode)]), '88:FE60 not free'
    d[o:o + len(ucode)] = ucode
    o = off(0x88, 0xD98B); assert bytes(d[o:o + 5]) == bytes.fromhex('c918139 03a'.replace(' ', '')), d[o:o + 5].hex()
    d[o:o + 5] = bytes([0x4C, ga & 0xFF, ga >> 8, 0xEA, 0xEA])
    # the Ryuenjin: as 88:C5A8-C5B6 (X's Shoryuken: the motion done ($7F = 6, cleared by the game when
    # its window $80 runs out), the rules at 88:C5B9, then state $42), D = the player running, DB = $06
    rb, ra = RYU_AT
    r = Asm((rb << 16) | ra)
    r.op('PHB'); r.op('PHD'); r.op('PHP')
    r.op('SEP.b', 0x30); r.op('LDA.b', 0x06); r.op('PHA'); r.op('PLB')
    r.op('REP.b', 0x20); r.op('LDA.w', 0x09D8); r.op('TCD'); r.op('SEP.b', 0x30)
    r.op('LDA.dp', 0x7F); r.op('CMP.b', 0x06); r.op('BNE', 'ry_no')
    r.op('JSR.a', 0xC5B9); r.op('BNE', 'ry_no')
    r.op('LDA.b', 0x42); r.op('JSR.a', 0xC664)
    r.op('LDA.b', 0x01); r.op('TSB.dp', 0x7E); r.op('STZ.dp', 0x7F)
    r.op('PLP'); r.op('PLD'); r.op('PLB'); r.op('SEC'); r.op('RTL')
    r.label('ry_no')
    r.op('PLP'); r.op('PLD'); r.op('PLB'); r.op('CLC'); r.op('RTL')
    rcode = r.build()
    o = off(rb, ra); assert all(c == 0xFF for c in d[o:o + len(rcode)]), '88:FEA0 not free'
    d[o:o + len(rcode)] = rcode
    o = off(0xB3, ATK_HOOK); assert bytes(d[o:o + 4]) == bytes.fromhex('af2e977f'), d[o:o + 4].hex()
    d[o:o + 4] = bytes([0x22, at & 0xFF, at >> 8, b])
    # (v0.57) the weapons: as the tracer's call, with $59 (charged weapon = 4) from A
    wb, wa = WEAP_AT
    w = Asm((wb << 16) | wa)
    w.op('PHB'); w.op('PHD'); w.op('PHP')
    w.op('SEP.b', 0x30); w.op('PHA'); w.op('LDA.b', 0x06); w.op('PHA'); w.op('PLB')
    w.op('REP.b', 0x20); w.op('LDA.w', 0x09D8); w.op('TCD'); w.op('SEP.b', 0x30)
    w.op('PLA'); w.op('STA.dp', 0x59)
    w.op('LDA.b', 40); w.op('STA.l', 0x7F935A)              # (ztech's gate lets the charged shot through,
    w.op('LDA.b', 0x09); w.op('JSR.a', 0xB6E7)              # and its parts fired over the next 40 frames)
    w.op('PLP'); w.op('PLD'); w.op('PLB'); w.op('RTL')
    wcode = w.build()
    o = off(wb, wa); assert all(c == 0xFF for c in d[o:o + len(wcode)]), '88:FF00 not free'
    d[o:o + len(wcode)] = wcode
    # (v0.58) MuzzleZ (JSR from 88:B829, was STA $1F44; M=8, A = the pose's muzzle index * 2): $1F44 picks the
    # muzzle point (86:B5F6: dx/dy pairs) that Strike Chain's charged chain draws its line from (81:9ABF).
    # X's pose code sets it from the current pose; Zero's standing pose is X's 0 (16 px out, 3 up: under his
    # arm), so for player 1's Zero a 0 becomes $12 (pose 9: 27 px out, 5 up, his buster's tip)
    mb, ma = MUZ_AT
    m = Asm((mb << 16) | ma)
    m.op('CMP.b', 0x00); m.op('BNE', 'mz_st')
    m.op('LDA.l', 0x7F9731); m.op('CMP.b', 0x02); m.op('BEQ', 'mz_0')
    m.op('LDA.l', 0x7F9730); m.op('CMP.b', 0x5A); m.op('BNE', 'mz_0')
    m.op('LDA.b', 0x12); m.op('BRA', 'mz_st')
    m.label('mz_0'); m.op('LDA.b', 0x00)
    m.label('mz_st'); m.op('STA.a', 0x1F44); m.op('RTS')
    mcode = m.build()
    o = off(mb, ma); assert all(c == 0xFF for c in d[o:o + len(mcode)]), '88:FFA0 not free'
    d[o:o + len(mcode)] = mcode
    o = off(0x88, 0xB829); assert bytes(d[o:o + 3]).hex() == '8d441f', d[o:o + 3].hex()
    d[o:o + 3] = bytes([0x20, ma & 0xFF, ma >> 8])
    o = off(0xB3, REL_HOOK); assert bytes(d[o:o + 4]) == bytes.fromhex('af300a7e'), d[o:o + 4].hex()
    d[o:o + 4] = bytes([0x22, rel_addr & 0xFF, (rel_addr >> 8) & 0xFF, rb_])
    return len(code)


def pick_code(g, gseq_ids, CNT, far=False):
    """GigaPick (bank B3, JSR from ZHook; M=8, X=8, X = player index): carry set and A = the graphic to show
    while Zero is in the G. Crush state ($58), else carry clear. CNT,X counts through SEQ."""
    g.label('GSEQ'); g.db(gseq_ids)
    g.label('GigaPick')
    g.op('LDA.l', 0x7E09DA); g.op('CMP.b', 0x58); g.op('BNE', 'gp_no')
    # the game lifts the player 15 px for the move; Zero punches the floor, so he keeps the height he had
    # when it started (GROUND_Y)
    g.op('LDA.lx', CNT); g.op('BNE', 'gp_keep')
    g.op('REP.b', 0x20); g.op('LDA.l', 0x7E09E0); g.op('STA.l', GROUND_Y); g.op('SEP.b', 0x20)
    g.label('gp_keep')
    g.op('REP.b', 0x20); g.op('LDA.l', GROUND_Y); g.op('STA.l', 0x7E09E0); g.op('SEP.b', 0x20)
    # the lift is taken off after this hook (80:D9C7: y - speed $1C, half a pixel a frame): the sub-pixel
    # at its top absorbs it, so he stays on the line every frame
    g.op('LDA.b', 0xFF); g.op('STA.l', 0x7E09DF)
    g.op('LDA.lx', CNT); g.op('TAY')
    g.op('LDA.l', 0x7E09DB); g.op('CMP.b', 0x0C); g.op('BCC', 'gp_wind')    # the blast: sub-states $0C-$12
    g.op('CMP.b', 0x18); g.op('BCC', 'gp_hit')                               # ($18/$1A: the wind-up, first)
    g.label('gp_wind')
    g.op('CPY.b', HOLD); g.op('BCS', 'gp_y')                                 # hold the raised fist
    g.op('INY'); g.op('BRA', 'gp_st')
    g.label('gp_hit')
    g.op('CPY.b', PUNCH); g.op('BCS', 'gp_inc'); g.op('LDY.b', PUNCH); g.op('BRA', 'gp_st')
    g.label('gp_inc')
    g.op('INY'); g.op('CPY.b', len(SEQ)); g.op('BCC', 'gp_st'); g.op('LDY.b', LOOP_AT)
    g.label('gp_st')
    g.op('TYA'); g.op('STA.lx', CNT)
    g.label('gp_y')
    if far:     # (v0.57: in bank B2, by JSL from ZHook: the table read long, RTL)
        g.op('PHX'); g.op('TYX'); g.op('LDA.lx', 'GSEQ'); g.op('PLX'); g.op('SEC'); g.op('RTL')
        g.label('gp_no'); g.op('CLC'); g.op('RTL')
    else:
        g.op('LDA.ay', 'GSEQ'); g.op('SEC'); g.op('RTS')
        g.label('gp_no'); g.op('CLC'); g.op('RTS')
