"""Zero's Ryuenjin (rising flame slash) for build_zero_sprites.py: his move for X's Shoryuken input.

Art: the rising uppercut row of hansungkee's "Zero X3 Expanded" sheet (art/hsk.png, y 852-923, 72x72
cells at x 2-446; with Justin3009 and Maverick Blue Warrior): the crouch, the low swing, the rise with his
fist up (3 frames), the turn at the top and the spread pose. Only his body (WITH_BLADE = False: the
sheet's saber swings for these poses, at x 526-970, are left out): the flame on his fist is the game's
own Shoryuken fire, which the move keeps. Remapped to Zero's palette (G. Crush's color map), mirrored
(Zero's graphics face left), feet of the crouch on his idle ground line (the poses keep their places
on the sheet), cut into sprite pieces within 40 tiles at VRAM $6000 (tiles $28-$31 hold the fire's
tiles) and given new graphic numbers, each with its own tile upload (as the combo frames).
(The X4 Ryuenjin from art/x5_zero.png was tried first: cut()/CELLS; it looked too unlike his X2 sprites.)

The move itself is X's (Y after forward, down, down-forward: zgiga.build_trigger runs the game's own
check and start for Zero), so its rules, its rise, its damage and its invincibility are the game's.
While Zero is in X's Shoryuken state ($42) his hook shows these frames by the sub-state:
  $02 (the crouch, 4 frames): the crouch, then the low slash;
  $04 (the rise): the 3 rise frames in turn (RISE); $06 (the top): the turn; $08/$0A (the drop): the spread pose.
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'art')
BG = [(27, 89, 153), (147, 187, 236)]
# the sheet's colors -> Zero's palette
CMAP = {(96, 0, 0): 1, (144, 0, 0): 8, (240, 16, 0): 7, (232, 104, 104): 7,
        (232, 200, 56): 2, (200, 128, 96): 3, (152, 88, 64): 11, (240, 192, 144): 10,
        (240, 240, 240): 13, (168, 176, 200): 14, (96, 104, 128): 9, (32, 40, 72): 15,
        (0, 128, 248): 4, (64, 192, 112): 12, (24, 120, 40): 5}
# (y0, x0, y1, x1) on the sheet, and a shift (dx, dy; facing left) from his feet on his idle ground
# line and his middle on the idle frame's
CELLS = [
    ((2503, 1, 2551, 65), (0, 0)),      # 0 the crouch
    ((2503, 66, 2551, 130), (0, 0)),    # 1 the low slash
    ((2487, 131, 2551, 163), (-4, 16)),   # 2-5 the rise
    ((2487, 164, 2551, 196), (-4, 16)),
    ((2487, 197, 2551, 229), (-4, 16)),
    ((2487, 230, 2551, 262), (-4, 16)),
    ((2487, 263, 2551, 311), (0, 0)),   # 6 the turn at the top
    ((2487, 312, 2551, 360), (0, 0)),   # 7 the spread pose
]


def cut(rect):
    im = np.array(Image.open(os.path.join(ART, 'x5_zero.png')).convert('RGB')).astype(int)
    y0, x0, y1, x1 = rect
    sub = im[y0:y1, x0:x1]
    idx = np.zeros(sub.shape[:2], np.uint8)
    for y in range(sub.shape[0]):
        for x in range(sub.shape[1]):
            c = tuple(int(v) for v in sub[y, x])
            if c not in BG:
                idx[y, x] = CMAP[c]
    return idx


PAL = np.array([(255, 0, 255), (104, 48, 24), (240, 204, 24), (176, 112, 0), (96, 180, 240), (48, 164, 48),
                (24, 88, 176), (240, 48, 0), (160, 48, 8), (96, 96, 96), (248, 180, 128), (184, 96, 72),
                (72, 228, 72), (248, 244, 216), (160, 164, 160), (32, 24, 24)], np.uint8)

IDLE_FEET_Y = 15          # Zero's idle graphic: lowest pixel row, relative to his origin
IDLE_MID_X = -3           # ... and the middle of its columns (facing left, as stored)
MAX_TILES = 40            # tiles $00-$27 (the fire's tiles are $28-$31)


HSK_Y, HSK_CELL = 852, 72
HSK_BODY_X = [2, 76, 150, 224, 298, 372, 446]       # the poses
HSK_BLADE_X = [526, 600, 674, 748, 822, 896, 970]   # the saber swing for each pose (same place in the cell)
HSK_BG = [(71, 0, 71), (132, 21, 132), (100, 6, 100)]
BLADE = {(224, 224, 224): 13, (160, 224, 160): 12, (96, 224, 96): 12, (64, 192, 64): 5, (64, 160, 64): 5}


def hsk_cell(im, x0, cmap):
    sub = im[HSK_Y:HSK_Y + HSK_CELL, x0:x0 + HSK_CELL]
    idx = np.zeros((HSK_CELL, HSK_CELL), np.uint8)
    for y in range(HSK_CELL):
        for x in range(HSK_CELL):
            c = tuple(int(v) for v in sub[y, x])
            if c not in HSK_BG:
                idx[y, x] = cmap[c]
    return idx


def frames(with_blade=None):
    """-> list of index images on a 160x160 canvas, Zero's origin at (100, 100), facing left.
    with_blade (v0.58): the sheet's saber swing drawn behind him (Speed Burner's fire sword: the blade is in
    his saber colors 13/12/5, which the weapon turns to fire)"""
    if with_blade is None: with_blade = WITH_BLADE
    import zgiga
    im = np.array(Image.open(os.path.join(ART, 'hsk.png')).convert('RGB')).astype(int)
    cells = []
    for bx, sx in zip(HSK_BODY_X, HSK_BLADE_X):
        body = hsk_cell(im, bx, zgiga.CMAP)
        c = body
        if with_blade:
            blade = hsk_cell(im, sx, BLADE)
            m = (blade > 0) & (body == 0); c = body.copy(); c[m] = blade[m]  # his body in front of the blade
        cells.append(np.ascontiguousarray(c[:, ::-1]))                     # face left
    ys, xs = np.nonzero(cells[0])
    top = 100 + IDLE_FEET_Y - int(ys.max())                     # the crouch's feet on the idle ground line
    left = 100 + IDLE_MID_X - (int(xs.min()) + int(xs.max())) // 2
    out = []
    for k, c in enumerate(cells):
        dx, dy = SHIFT[k]
        can = np.zeros((160, 160), np.uint8)
        can[top + dy:top + dy + HSK_CELL, left + dx:left + dx + HSK_CELL] = c
        out.append(can)
    return out


SHIFT = [(0, 0)] * 7
WITH_BLADE = False      # the uppercut without the blade: the game's fire is on his fist


# graphic to show: the crouch for the first CROUCH frames of sub-state $02, then the low slash; in the
# rise the 4 rise frames, RISE_TICKS frames each
CROUCH = 2
RISE = [2, 3, 4, 3]     # the rise frames in turn (4 entries)
TURN, SPREAD = 5, 6
RISE_TICKS = 4


def pick_code(g, ids, CNT, far=False, sword_ids=None, tech=None):
    """RyuPick (bank B3, JSR from ZHook; M=8, X=8, X = player index): carry set and A = the graphic to
    show while Zero is in X's Shoryuken state ($42), else carry clear. CNT,X counts the move's frames.
    (v0.58) sword_ids: player 1's Speed Burner technique (TECH = 8) shows the fire sword's frames."""
    g.label('RSEQ'); g.db([ids[i] for i in RISE])
    if sword_ids:
        g.label('RSEQS'); g.db([sword_ids[i] for i in RISE])
    g.label('RyuPick')
    g.op('LDA.l', 0x7E09DA); g.op('CMP.b', 0x42); g.op('BEQ', 'rp_on'); g.op('JMP.a', 'rp_no')
    g.label('rp_on')
    g.op('LDA.lx', CNT); g.op('INC'); g.op('BEQ', 'rp_sat'); g.op('STA.lx', CNT)
    g.label('rp_sat')
    if sword_ids:
        g.op('CPX.b', 0x00); g.op('BNE', 'rp_plain')
        g.op('LDA.l', tech); g.op('CMP.b', 8); g.op('BNE', 'rp_plain')
        _pick_body(g, sword_ids, CNT, far, 's', 'RSEQS')
    g.label('rp_plain')
    _pick_body(g, ids, CNT, far, '', 'RSEQ')
    if far:
        g.label('rp_yes'); g.op('SEC'); g.op('RTL')
        g.label('rp_no'); g.op('CLC'); g.op('RTL')
    else:
        g.label('rp_yes'); g.op('SEC'); g.op('RTS')
        g.label('rp_no'); g.op('CLC'); g.op('RTS')


def _pick_body(g, ids, CNT, far, sfx, seq):
    g.op('LDA.l', 0x7E09DB); g.op('CMP.b', 0x04); g.op('BEQ', 'rp_rise' + sfx); g.op('BCS', 'rp_late' + sfx)
    g.op('LDA.lx', CNT); g.op('CMP.b', CROUCH + 1); g.op('LDA.b', ids[0]); g.op('BCC', 'rp_yes')
    g.op('LDA.b', ids[1]); g.op('BRA', 'rp_yes')
    g.label('rp_late' + sfx)
    g.op('CMP.b', 0x06); g.op('BNE', 'rp_drop' + sfx)
    g.op('LDA.b', ids[TURN]); g.op('BRA', 'rp_yes')
    g.label('rp_drop' + sfx); g.op('LDA.b', ids[SPREAD]); g.op('BRA', 'rp_yes')
    g.label('rp_rise' + sfx)
    g.op('LDA.lx', CNT)
    for _ in range({1: 0, 2: 1, 4: 2, 8: 3}[RISE_TICKS]): g.op('LSR')
    if far:     # (v0.57: in bank B2, by JSL from ZHook: the table read long, RTL)
        g.op('AND.b', 0x03); g.op('PHX'); g.op('TAX'); g.op('LDA.lx', seq); g.op('PLX')
    else:
        g.op('AND.b', 0x03); g.op('TAY'); g.op('LDA.ay', seq)
    g.op('BRA', 'rp_yes')


if __name__ == '__main__':
    cs = [cut(r) for r, _ in CELLS]
    import zcombo
    for f in frames():
        print(zcombo.pack(f, max_tiles=MAX_TILES)[:3])
    H = max(c.shape[0] for c in cs)
    S = np.concatenate([np.pad(c, ((H - c.shape[0], 0), (2, 2))) for c in cs], axis=1)
    Image.fromarray(PAL[S]).resize((S.shape[1] * 4, H * 4), Image.NEAREST).save('/tmp/gc/ryu_frames.png')


# ---------------------------------------------------------------- the fire (v0.56)
# The Shoryuken's fire is an object (type 04) the game puts on the player every frame (81:8C88: x, y =
# the player's) and draws from there (81:8CA6 JML 00:D859: the on-screen check, +$0E bit 7, and the
# draw; made at 88:B511). For Zero's Ryuenjin (marked when it is made: FireTag) it is moved up and back onto
# his raised fist (FIRE_DY, FIRE_BACK), and it is not drawn while he is still near the floor (the move's first
# HIDE_UNTIL frames: the crouch, the low swing and the first frames of the rise).
FIRE_AT = (0xB2, 0xD800)    # (v0.58: was B2:C480, outgrown: up to the G. Crush code at C520)
FIRE_DY = 12
FIRE_BACK = 2          # ... and back toward his fist (his frames raise the fist behind his head)
HIDE_UNTIL = 8


def fire_code(d, off, Asm, first, last, CNT, CUR, tech=None):
    b, at = FIRE_AT
    a = Asm((b << 16) | at)
    # FireTag (JSL from 88:B51A, in the player's own update: X = the new fire's slot, 16-bit; M = 8): as the
    # game (type 04), then marks the fire with its owner (+$3F, unused by the fire): $80 | the player
    # index when he is Zero in his Ryuenjin (his hook shows its frames), else 0. Both players can be in the
    # move at once, and the partner's fire is run with him in $09D8 but the "which player" flag at 1, so
    # the fire's own code asks its mark, not the flag.
    a.label('FireTag')
    a.op('LDA.b', 0x04); a.op('STA.ax', 0x000A)
    a.op('PHX'); a.op('PHP'); a.op('SEP.b', 0x30)
    a.op('LDA.l', 0x7F9731); a.op('DEC'); a.op('AND.b', 0x01); a.op('TAX')
    if tech:    # (v0.58) player 1's Speed Burner technique (the fire sword's frames are numbered elsewhere)
        a.op('CPX.b', 0x00); a.op('BNE', 'ft_cur')
        a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x42); a.op('BNE', 'ft_cur')
        a.op('LDA.l', tech); a.op('CMP.b', 8); a.op('BEQ', 'ft_tag')
        a.label('ft_cur')
    a.op('LDA.lx', CUR); a.op('CMP.b', first); a.op('BCC', 'ft_x')
    a.op('CMP.b', last + 1); a.op('BCS', 'ft_x')
    a.label('ft_tag')
    a.op('TXA'); a.op('ORA.b', 0x80); a.op('BRA', 'ft_st')
    a.label('ft_x'); a.op('LDA.b', 0x00)
    a.label('ft_st'); a.op('PLP'); a.op('PLX'); a.op('STA.ax', 0x003F); a.op('RTL')
    # IsRyu (D = the fire): carry set and X = Zero's player index for a Ryuenjin's fire
    a.label('IsRyu')
    a.op('LDA.dp', 0x3F); a.op('BPL', 'ir_no')
    a.op('AND.b', 0x01); a.op('TAX'); a.op('SEC'); a.op('RTS')
    a.label('ir_no'); a.op('CLC'); a.op('RTS')
    # FireXY (JSL from 81:8C88, D = the fire): as the game, then up for Zero
    a.label('FireXY')
    a.op('PHP'); a.op('PHX')
    a.op('REP.b', 0x20); a.op('LDA.l', 0x7E09DD); a.op('STA.dp', 0x05)
    a.op('LDA.l', 0x7E09E0); a.op('STA.dp', 0x08)
    a.op('SEP.b', 0x30); a.op('JSR.a', 'IsRyu'); a.op('BCC', 'fx_done')
    a.op('REP.b', 0x20); a.op('LDA.dp', 0x08); a.op('SEC'); a.op('SBC.w', FIRE_DY); a.op('STA.dp', 0x08)
    a.op('SEP.b', 0x20); a.op('LDA.l', 0x7E09E9); a.op('AND.b', 0x40); a.op('REP.b', 0x20)  # facing right?
    a.op('BEQ', 'fx_left')
    a.op('LDA.dp', 0x05); a.op('SEC'); a.op('SBC.w', FIRE_BACK); a.op('BRA', 'fx_x')
    a.label('fx_left'); a.op('LDA.dp', 0x05); a.op('CLC'); a.op('ADC.w', FIRE_BACK)
    a.label('fx_x'); a.op('STA.dp', 0x05)
    a.label('fx_done')
    a.op('PLX'); a.op('PLP'); a.op('RTL')
    # FireDraw (JML from 81:8CA6): not drawn near the floor
    a.label('FireDraw')
    a.op('PHP'); a.op('PHX'); a.op('SEP.b', 0x30)
    a.op('JSR.a', 'IsRyu'); a.op('BCC', 'fd_draw')
    a.op('LDA.lx', CNT); a.op('CMP.b', HIDE_UNTIL); a.op('BCC', 'fd_hide')
    if tech:    # (v0.58) the Speed Burner technique: the fire sword is the flame; the fire is on screen (so it
                # still hits, as 80:D859 would mark it: $0E = $81) but not drawn
        a.op('CPX.b', 0x00); a.op('BNE', 'fd_draw')
        a.op('LDA.l', tech); a.op('CMP.b', 8); a.op('BNE', 'fd_draw')
        a.op('LDA.b', 0x81); a.op('STA.dp', 0x0E)
        a.op('PLX'); a.op('PLP'); a.op('RTL')
    a.op('BRA', 'fd_draw')
    a.label('fd_hide')
    a.op('LDA.dp', 0x0E); a.op('AND.b', 0x7F); a.op('STA.dp', 0x0E)
    a.op('PLX'); a.op('PLP'); a.op('RTL')
    a.label('fd_draw')
    a.op('PLX'); a.op('PLP'); a.op('JML.l', 0x80D859)
    if tech:    # (v0.58) Ember (JSL from 81:8C94, D = the fire, M=8): the fire's embers (81:8CB1, a type-09
                # object every other frame) as the game, but none for the Speed Burner technique. A = 0 /
                # Z set: no ember
        a.label('Ember')
        a.op('PHP'); a.op('REP.b', 0x10); a.op('PHX'); a.op('SEP.b', 0x30)
        a.op('LDA.a', 0x09CC); a.op('AND.b', 0x01); a.op('STA.dp', 0x30); a.op('BEQ', 'em_no')
        a.op('JSR.a', 'IsRyu'); a.op('BCC', 'em_yes')
        a.op('CPX.b', 0x00); a.op('BNE', 'em_yes')
        a.op('LDA.l', tech); a.op('CMP.b', 8); a.op('BNE', 'em_yes')
        a.label('em_no'); a.op('REP.b', 0x10); a.op('PLX'); a.op('PLP'); a.op('SEP.b', 0x20); a.op('LDA.b', 0); a.op('RTL')
        a.label('em_yes'); a.op('REP.b', 0x10); a.op('PLX'); a.op('PLP'); a.op('SEP.b', 0x20); a.op('LDA.b', 1); a.op('RTL')
        # ShoGfx (JSL from 88:B46A, was LDY #$1A / JSL $008707 as the Shoryuken state starts: graphics set $1A,
        # the flame, into the weapon's VRAM, over the HUD's weapon icon): not for player 1's Speed Burner
        # technique (the flame isn't drawn), so the icon stays
        a.label('ShoGfx')
        a.op('LDA.l', 0x7F9731); a.op('DEC'); a.op('AND.b', 0x01); a.op('BNE', 'sg_load')
        a.op('LDA.l', tech); a.op('CMP.b', 8); a.op('BNE', 'sg_load'); a.op('RTL')
        a.label('sg_load'); a.op('LDY.b', 0x1A); a.op('JSL.l', 0x808707); a.op('RTL')
    code = a.build()
    o = off(b, at); assert all(c == 0xFF for c in d[o:o + len(code)]), f'B2:{at:04X} not free'
    d[o:o + len(code)] = code
    o = off(0x81, 0x8C88); assert bytes(d[o:o + 12]).hex() == 'c220addd098505ade0098508', d[o:o + 12].hex()
    fx = a.addr('FireXY'); d[o:o + 12] = bytes([0x22, fx & 0xFF, (fx >> 8) & 0xFF, b] + [0xEA] * 8)
    o = off(0x81, 0x8CA6); assert bytes(d[o:o + 4]).hex() == '5c59d800', d[o:o + 4].hex()
    fd = a.addr('FireDraw'); d[o:o + 4] = bytes([0x5C, fd & 0xFF, (fd >> 8) & 0xFF, b])
    o = off(0x88, 0xB51A); assert bytes(d[o:o + 5]).hex() == 'a9049d0a00', d[o:o + 5].hex()
    ft = a.addr('FireTag'); d[o:o + 5] = bytes([0x22, ft & 0xFF, (ft >> 8) & 0xFF, b, 0xEA])
    if tech:
        o = off(0x81, 0x8C94); assert bytes(d[o:o + 14]).hex() == 'e220adcc0929018530f00320b18c', d[o:o + 14].hex()
        em = a.addr('Ember')
        d[o:o + 14] = bytes([0x22, em & 0xFF, (em >> 8) & 0xFF, b] + [0xEA] * 5 + [0xF0, 0x03, 0x20, 0xB1, 0x8C])
        o = off(0x88, 0xB46A); assert bytes(d[o:o + 6]).hex() == 'a01a22078700', d[o:o + 6].hex()
        sg = a.addr('ShoGfx'); d[o:o + 6] = bytes([0x22, sg & 0xFF, (sg >> 8) & 0xFF, b, 0xEA, 0xEA])
    return len(code)


# ---------------------------------------------------------------- (v0.58) Speed Burner's fire sword
# The SABER-style Speed Burner technique (ztech: the uppercut, state $42) shows these frames instead: the
# same poses with the sheet's saber swing, in Zero's saber colors (Speed Burner makes them fire: ZWCOL). The
# game's fire still makes the hits, but is not drawn (FireDraw: on screen, $0E = $81, without the drawing). Within the same 40 tiles: a frame over
# that loses the lowest rows of its blade (the arc's tail) until it fits.
def sword_frames():
    import zcombo
    plain, sword = frames(False), frames(True)
    out = []
    for p, f in zip(plain, sword):
        f = f.copy()
        blade = (f > 0) & (p == 0)
        while not zcombo.pack(f, max_tiles=MAX_TILES)[0]:
            rows = np.nonzero(blade.any(axis=1))[0]
            r = rows.max()
            f[r][blade[r]] = 0; blade[r] = False
        out.append(f)
    return out
