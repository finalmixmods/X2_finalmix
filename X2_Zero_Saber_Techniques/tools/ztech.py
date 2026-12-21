"""(v0.57) Zero's SABER style: saber techniques with X's weapons, for build_zero_sprites.py.

As the MMX3 mod's SABER style: with a Maverick weapon picked (player 1's Zero), a tap of Y does the weapon's
saber technique instead of its shot, a part charge fires nothing, and only a full charge let go (with the
buster part) fires the weapon's charged shot (zgiga WeapRel).

Techniques (pass 1: the ones built from Zero's own moves):
  Bubble Splash  X's bubbles     (v0.58) no technique: a tap fires X's plain bubble shot (zgiga WEAP_AT, A=0)
  Silk Shot      slash + circle  (v0.58) the combo's slash 3 (attack 5), switched at its swing's end to attack
                                 20: the saber circling him back to his hand (zmoves.swing_frames); was the stab
  Crystal Hunter diving stab     in the air only (v0.58: its saber longer and wider, zstab.DIVE)
  Spin Wheel     punch combo     attack 21 (v0.58, zmoves.punch_frames: hansungkee's row 7): a jab, a
                                 straight punch, a rising punch; on the ground (was the spinning slash)
  Strike Chain   stab+lightning  attack 19 (v0.58): the ground stab's frames, then lightning bolts strike
                                 in front and behind, alternating (zmoves.bolt_frames); was the dashing slash
  Magnet Mine    dashing slash   (v0.58) the game's dash + attack 15 (zmoves.dash_frames, a really big saber);
                                 in the air an air dash at his height, once a jump (was the cyclone)
  Speed Burner   rising uppercut the Ryuenjin: X's Shoryuken state ($42) started for Zero, without the input
Not yet (a tap is his usual slash): Crystal Hunter (diving stab), Silk Shot (ground stab), Sonic Slicer
(saber throw).

Energy: each costs 2 units of the weapon's energy, the triple slash 4. Too little energy, or not where the
technique works (e.g. the triple slash in the air): his usual attack.
Damage (his hit box, TechDmg in zcharge's damage hook): 4, or 6 where the weapon is the target's weakness
(v0.58: halved, was 8 and 12; story bosses the same, were 5 and 8; Speed Burner's fire: once each enemy a move)
(from the game's damage table, 06:F3A4: a weapon doing at least twice the median of the eight, or, where
only one or two weapons hurt the target at all, the strongest of them). Where the saber (type 3) does
nothing (0) or has a special reaction ($80+), that stays. (v0.58) Story bosses take the same (were 2/3, as in
the MMX3 mod).  Boss Rush: the full value too.

Hooks (bank B3): 8188 (JSR $882A / TXA, the attack number) -> TechPick; 811D (JSR $8849, the "does the
attack go on" check) -> a stub after the cyclone's script -> TechKeep; 8696 (ADC $A7E5,x) -> the moved script table with attack 15.
GigaGo (zgiga) -> TechGo; ZPadMask (zgiga, his buttons for the game) -> TechTick.
"""
import statistics
from asm65 import Asm

CODE_AT = (0xB2, 0xE200)      # TechDmg first (zcharge's damage hook calls it at this address)
PUNCH_AT = (0xB2, 0xD000)    # (v0.58) PunchTick
SPINBLK_AT = (0x88, 0xFFC0)  # (v0.58) SpinBlk: Spin Wheel's punches break what its saw breaks
BUBBLE_AT = (0x88, 0xFF00)    # (v0.58) zgiga.WEAP_AT: X's shot routine, A = 0 (uncharged)
ACT_AT = (0x88, 0xFF40)       # the game's moves, run for player 1 (D = $09D8, DB = $06)
# B3 data (the moved script table with attacks 15-17, their scripts, the TechKeep stub): after the graphics
# tables and their code (build_zero_sprites' G_END), up to the yellow wave's lists at B3:FE50
B3_LIMIT = 0xFE4A               # (v0.58: was $FE50; FE4A-FE4F holds 1 upload list, build_zero_sprites XSPOTS)
OLD_TBL = 0xA7E5               # the old script table (14 pointers): free once the copy is read
TECH, TCNT, TLIFT, TPEND, TPAD, TDMG = 0x7F9350, 0x7F9351, 0x7F9352, 0x7F9353, 0x7F9354, 0x7F9356
ALLOW = 0x7F935A             # frames left in which his full charge's shot may fire (zgiga's WEAP_AT sets 40)
TOBJ = 0x7F9358              # (word) his hit box object while the technique runs (the mod clears $7F9726 early)
# (7F9350-937F: never written by the game or the mod: write-watched in Boss Rush, co-op, a stage start, the bike)
ATK_CYCLONE, ATK_DIVE, ATK_STAB, ATK_THROW, ATK_STRIKE, ATK_SWING, ATK_PUNCH = 15, 16, 17, 18, 19, 20, 21   # (19: Strike Chain's stab + lightning; 21: Spin Wheel's punches)
# (v0.58) the swing's script: in the $FF padding the build leaves after the shortened script of attack 7
# (B3:A9F1 is its end, script 8 starts at AA0B)
SWING_AT, SWING_END = 0xA9F2, 0xAA0B
SWING_ROOM = 36              # (v0.58) attack 20's script: after the punches' (punch_at + 64)
TROT = 0x7F935B             # the cyclone's turns done
TDASHED = 0x7F935D          # (v0.58) Magnet Mine's dash used in this jump (cleared on the ground)
TFIRE = 0x7F935E            # (v0.58, word) the enemy Speed Burner's fire hit this time (one hit each a move)
# (v0.58) the techniques' damage, halved (was 8, 12; story bosses 5, 8)
DMG, DMG_WEAK, DMG_STORY, DMG_WEAK_STORY = 6, 8, 6, 8     # (v0.58: 6 and 8, were 4 and 6; story bosses as the rest)
SB_BOX, SB_BOX_SHAPE = 0xFF8C, (0, 8, 26, 34)   # (v0.58, 86:FF8C) Speed Burner's fire near the ground: the game's
                             # fire box is (-6, -8, 12, 23), about 12 px round the flame; this one reaches ~26 px
                             # either side and down to the floor
DIVE_DMG = 12                # (v0.58) Crystal Hunter's dive on a regular enemy: at least this (bosses: 6/8)
SB_LOW = 14                  # (TCNT) frames from the tap the bigger box lasts: the fire shows at 4, he rises from 5
SB_GAME_BOX = 0xB690         # the game's own box for the fire (86:B690), back after SB_LOW
FIRE_SOUND = 0x38             # (v0.58) the sound X's Speed Burner shot plays (80:8549's queue, $09A2)
ATK_LIMIT = 0x18              # attacks below this go on (was $0F)
BOSS_AT = 0xFD80              # zcharge's boss check (B2, JSR)

# $0A0B -> (allowed: 1 ground, 2 dashing, 4 air; cost)
GROUND, DASH, AIR = 1, 2, 4
DEF = {
    0x02: (AIR, 2),                     # Crystal Hunter: the diving stab (in the air; v0.58: a longer, wider saber)
    0x04: (GROUND | DASH | AIR, 0),     # Bubble Splash: X's bubbles (v0.58; X's shot routine takes its energy)
    0x06: (GROUND, 2),                  # Silk Shot: the triple slash (v0.58; was the ground stab)
    0x08: (GROUND, 2),                  # Spin Wheel: the punch combo (v0.58; was the spinning slash)
    0x0A: (GROUND, 2),                  # Sonic Slicer: the saber throw
    0x0C: (GROUND, 2),                  # Strike Chain: the ground stab, then lightning (v0.58; was the dashing slash)
    0x0E: (GROUND | DASH | AIR, 2),     # Magnet Mine: the dashing slash (v0.58, as X3's Tornado Fang; was the cyclone)
    0x10: (GROUND | DASH, 2),           # Speed Burner: the rising uppercut
}
WTYPES = [0x07, 0x08, 0x1B, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E]     # X's shot objects, weapons 1-8


def weak_table(d, off):
    """per damage class (0-31): bit n-1 set = weapon n is its weakness"""
    def w(a): o = off(0x06, a); return d[o] | d[o + 1] << 8
    def b(a): return d[off(0x06, a)]
    out = []
    for c in range(32):
        row = 0xF3A4 + w(0xF3A4 + 2 * c)
        vals = [b(row + t) for t in WTYPES]
        ok = [v for v in vals if 0 < v < 0x80]
        bits = 0
        if len(ok) <= 2 and ok:
            bits = sum(1 << i for i, v in enumerate(vals) if v == max(ok))
        elif ok:
            med = statistics.median(ok)
            bits = sum(1 << i for i, v in enumerate(vals) if 0 < v < 0x80 and v >= 2 * med)
        out.append(bits)
    return out


def build(d, off, stab_ids, b3_at, throw_ids, bolt_ids, swing_ids, punch_ids, punch_at, dash_ids):
    import zmoves
    import zthrow
    THROW_FIRST, THROW_LAST = 5 * (1 + zthrow.SPIN[0]), 5 * (1 + zthrow.SPIN[1])   # script offsets (after WIND)
    weak = weak_table(d, off)
    b, at = CODE_AT
    a = Asm((b << 16) | at)
    L = lambda n: (b << 16) | (a.addr(n) & 0xFFFF)

    # ---- TechDmg (zcharge's hook: M=8, X = his hit box, D = the enemy, DB = $06; A = the saber's value,
    # 1-$7F). Carry set: TDMG = the technique's damage.
    a.label('TechDmg')
    a.op('PHA')
    a.op('LDA.l', TECH); a.op('BEQ', 'td_no')
    a.op('CMP.b', 8); a.op('BNE', 'td_obj')
    a.op('LDA.ax', 0x000A); a.op('CMP.b', 0x04); a.op('BNE', 'td_no'); a.op('BRA', 'td_val')   # the fire
    a.label('td_obj')
    # his hit box: a shot-slot object of type 3 (the mod clears $7F9726 before some of its hits land; a
    # partner X's level-2 charged shot, also type 3, would count too during one of Zero's techniques)
    a.op('REP.b', 0x20); a.op('TXA'); a.op('CMP.w', 0x10D8); a.op('BCC', 'td_no16'); a.op('CMP.w', 0x1318)
    a.op('BCS', 'td_no16'); a.op('SEP.b', 0x20)
    a.op('LDA.ax', 0x000A); a.op('CMP.b', 0x03); a.op('BNE', 'td_no'); a.op('BRA', 'td_val')
    a.label('td_no16'); a.op('SEP.b', 0x20); a.op('BRA', 'td_no')
    a.label('td_val')
    a.op('PLA'); a.op('PHA'); a.op('BEQ', 'td_alt'); a.op('CMP.b', 0x80); a.op('BCS', 'td_alt')
    a.op('BRA', 'td_on')
    # (v0.58) Spin Wheel's punches: where the saber does nothing (0) or has a special reaction ($80+), as
    # breakable blocks, they hit as the Spin Wheel saw does: the game's damage table (06:F3A4 + the row offset at
    # F3A4 + 2 * class $28, + the hitting object's type, the saw's $0A) gives the value
    a.label('td_alt')
    a.op('LDA.l', TECH); a.op('CMP.b', 4); a.op('BNE', 'td_no')
    a.op('PHY'); a.op('REP.b', 0x30)
    a.op('LDA.dp', 0x28); a.op('AND.w', 0x00FF); a.op('ASL'); a.op('TAY')
    a.op('LDA.ay', 0xF3A4); a.op('CLC'); a.op('ADC.w', 0x000A); a.op('TAY')
    a.op('SEP.b', 0x20); a.op('LDA.ay', 0xF3A4); a.op('PLY'); a.op('CMP.b', 0x00); a.op('BEQ', 'td_no')
    a.op('STA.l', TDMG); a.op('PLA'); a.op('SEC'); a.op('RTL')
    a.label('td_no'); a.op('PLA'); a.op('CLC'); a.op('RTL')
    a.label('td_on')
    a.op('LDA.l', TECH)
    a.op('PHX'); a.op('REP.b', 0x20); a.op('AND.w', 0x00FF); a.op('TAX'); a.op('SEP.b', 0x20)   # (X is 16-bit
    a.op('LDA.lx', 0); a.label('td_bit_ref'); a.op('STA.l', TDMG)                              # here)
    a.op('REP.b', 0x20); a.op('LDA.dp', 0x28); a.op('AND.w', 0x001F); a.op('TAX'); a.op('SEP.b', 0x20)
    a.op('LDA.lx', 0); a.label('td_weak_ref')
    a.op('AND.l', TDMG); a.op('BEQ', 'td_8'); a.op('LDA.b', DMG_WEAK); a.op('BRA', 'td_st')
    a.label('td_8'); a.op('LDA.b', DMG)
    a.label('td_st'); a.op('STA.l', TDMG)
    a.op('LDA.l', 0x7F9500); a.op('CMP.b', 0xA5); a.op('BEQ', 'td_done')      # Boss Rush: the full value
    a.op('PLX'); a.op('PHX'); a.op('JSR.a', BOSS_AT); a.op('BEQ', 'td_done')   # story boss: about 2/3
    a.op('LDA.l', TDMG); a.op('CMP.b', DMG_WEAK); a.op('LDA.b', DMG_STORY); a.op('BCC', 'td_23'); a.op('LDA.b', DMG_WEAK_STORY)
    a.label('td_23'); a.op('STA.l', TDMG)
    a.label('td_done')
    # (v0.58) never less than his plain saber would do to this enemy (the value it came with, 1-$7F, on the
    # stack under his X): a technique left level enemies alive that one slash kills
    a.op('LDA.s', 3); a.op('CMP.l', TDMG); a.op('BCC', 'td_max'); a.op('STA.l', TDMG)
    a.label('td_max')
    a.op('JSL.l', 0); a.label('dv_call_ref')                                    # (-> DiveDmg, fixed below)
    # (v0.58) Speed Burner's fire (X's Shoryuken under it) hit a boss twice in one rise, 2 frames apart, before
    # its blink began: one hit each enemy a move (TFIRE: the last one hit, by D; TechGo clears it)
    a.op('LDA.l', TECH); a.op('CMP.b', 8); a.op('BNE', 'td_out')
    a.op('REP.b', 0x20); a.op('TDC'); a.op('CMP.l', TFIRE); a.op('STA.l', TFIRE); a.op('SEP.b', 0x20)
    a.op('BNE', 'td_out'); a.op('LDA.b', 0); a.op('STA.l', TDMG)
    a.label('td_out'); a.op('PLX'); a.op('PLA'); a.op('SEC'); a.op('RTL')
    a.label('BITS'); a.db(bytes([0] + [1 << i for i in range(8)]))           # by TECH (1-8)
    a.label('WEAK'); a.db(bytes(weak))

    # ---- TechGo (GigaGo, a Maverick weapon picked: M=8, X=8, A = $0A0B 2-$10). A back: 0 = no attack,
    # else an attack starts (with TPEND, TechPick makes it the technique's)
    a.label('TechGo')
    a.op('CMP.b', 0x11); a.op('BCS', 'tg_far'); a.op('CMP.b', 0x02); a.op('BCS', 'tg_w8')
    a.label('tg_far'); a.op('LDA.l', 0x7F972E); a.op('RTL')            # nothing picked, or not a Maverick's
    a.label('tg_w8')
    a.op('TAX')
    a.op('LDA.l', 0x7E09DA)                                     # where he is: A = 1 / 2 / 4, or 0
    a.op('CMP.b', 0x05); a.op('BCC', 'tg_g')
    a.op('CMP.b', 0x14); a.op('BEQ', 'tg_d'); a.op('CMP.b', 0x20); a.op('BEQ', 'tg_d')
    a.op('CMP.b', 0x06); a.op('BEQ', 'tg_a'); a.op('CMP.b', 0x08); a.op('BEQ', 'tg_a')
    a.op('CMP.b', 0x54); a.op('BEQ', 'tg_a'); a.op('CMP.b', 0x56); a.op('BEQ', 'tg_a')
    a.op('BRA', 'tg_plain')
    a.label('tg_g'); a.op('LDA.b', GROUND); a.op('BRA', 'tg_w')
    a.label('tg_d'); a.op('LDA.b', DASH); a.op('BRA', 'tg_w')
    a.label('tg_a'); a.op('LDA.b', AIR)
    a.label('tg_w'); a.op('STA.l', TDMG)                        # (scratch: where he is)
    a.op('AND.lx', 0); a.label('tg_cond_ref'); a.op('BEQ', 'tg_plain')
    a.op('CPX.b', 0x0E); a.op('BNE', 'tg_nrg')                   # (v0.58) the dash: once a jump in the air
    a.op('LDA.l', TDMG); a.op('CMP.b', AIR); a.op('BNE', 'tg_nrg')
    a.op('LDA.l', TDASHED); a.op('BNE', 'tg_plain'); a.op('BRA', 'tg_nrg')
    a.label('tg_plain'); a.op('LDA.l', 0x7F972E); a.op('RTL')        # his usual attack
    a.label('tg_nrg')
    a.op('LDA.lx', 0x7E1FB9); a.op('AND.b', 0x3F); a.op('CMP.lx', 0); a.label('tg_cost_ref')
    a.op('BCS', 'tg_pay'); a.op('JMP.a', 'tg_plain')
    a.label('tg_pay'); a.op('SEC'); a.op('SBC.lx', 0); a.label('tg_cost_ref2'); a.op('ORA.b', 0xC0); a.op('STA.lx', 0x7E1FB9)
    a.op('TXA'); a.op('LSR'); a.op('STA.l', TECH)
    a.op('LDA.b', 0); a.op('STA.l', TCNT); a.op('STA.l', TPAD); a.op('STA.l', TPAD + 1)
    a.op('STA.l', TOBJ); a.op('STA.l', TOBJ + 1); a.op('STA.l', TFIRE); a.op('STA.l', TFIRE + 1)
    a.op('LDA.b', 0); a.op('STA.l', TROT)
    a.op('CPX.b', 0x02); a.op('BNE', 'tg_n2')
    a.op('LDA.b', ATK_DIVE); a.op('STA.l', TPEND); a.op('JMP.a', 'tg_atk')            # the diving stab
    a.label('tg_n2'); a.op('CPX.b', 0x06); a.op('BNE', 'tg_n6')
    a.op('LDA.b', zmoves.SLASH_FROM[0]); a.op('STA.l', TPEND); a.op('JMP.a', 'tg_atk')   # (v0.58) slash 3 + the circle
    a.label('tg_n6'); a.op('CPX.b', 0x0C); a.op('BNE', 'tg_nC')
    a.op('LDA.b', ATK_STRIKE); a.op('STA.l', TPEND); a.op('JMP.a', 'tg_atk')          # (v0.58) stab + lightning
    a.label('tg_nC'); a.op('CPX.b', 0x0A); a.op('BNE', 'tg_nA')
    a.op('LDA.b', ATK_THROW); a.op('STA.l', TPEND); a.op('JMP.a', 'tg_atk')           # the saber throw
    a.label('tg_nA')
    a.op('CPX.b', 0x04); a.op('BNE', 'tg_n4')
    # (v0.58) Bubble Splash: just X's bubbles (the joke), his weapon shot uncharged (zgiga WEAP_AT)
    a.op('LDA.b', 0); a.op('STA.l', TECH)
    a.op('JSL.l', (BUBBLE_AT[0] << 16) | BUBBLE_AT[1]); a.op('LDA.b', 0); a.op('RTL')
    a.label('tg_n4'); a.op('CPX.b', 0x08); a.op('BNE', 'tg_n8')
    a.op('LDA.b', ATK_PUNCH); a.op('STA.l', TPEND); a.op('JMP.a', 'tg_atk')       # (v0.58) the punch combo
    a.label('tg_n8'); a.op('CPX.b', 0x10); a.op('BNE', 'tg_dashes')
    a.op('LDA.b', FIRE_SOUND); a.op('JSL.l', 0x808549)                         # (v0.58) X's Speed Burner sound
    a.op('LDA.b', 3); a.op('JSL.l', (ACT_AT[0] << 16) | ACT_AT[1])               # the uppercut
    a.op('LDA.b', 0); a.op('RTL')
    a.label('tg_dashes')                          # (v0.58) the dashing slash (attack 15, was the cyclone)
    a.op('LDA.l', TDMG); a.op('CMP.b', AIR); a.op('BNE', 'tg_dg')                 # in the air: the game's
    a.op('LDA.b', 1); a.op('STA.l', TDASHED)                                      # air dash (once a jump)
    a.op('LDA.b', ATK_CYCLONE); a.op('STA.l', TPEND)
    a.op('LDA.b', 0x80); a.op('STA.l', TPAD)                                      # (the dash button held)
    a.op('LDA.b', 4); a.op('JSL.l', (ACT_AT[0] << 16) | ACT_AT[1]); a.op('JMP.a', 'tg_atk')
    a.label('tg_dg')
    a.op('LDA.b', ATK_CYCLONE); a.op('STA.l', TPEND)
    a.op('LDA.b', 0x80); a.op('STA.l', TPAD)                                      # the dash button held
    a.op('LDA.l', 0x7E0A0E); a.op('ORA.b', 0x80); a.op('STA.l', 0x7E0A0E)          # (this frame's too:
    a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x14); a.op('BEQ', 'tg_atk')           # the game read it first)
    a.op('LDA.b', 1); a.op('JSL.l', (ACT_AT[0] << 16) | ACT_AT[1])
    a.label('tg_atk'); a.op('LDA.b', 1); a.op('RTL')
    a.label('COND')
    for wv in range(2, 0x12, 2):
        a.db(bytes(DEF[wv]))

    # ---- TechPick (B3:8188, was JSR $882A / TXA; M=8, X=16 = the attack the mod picked)
    a.label('TechPick')
    a.op('LDA.l', 0x7F97E8); a.op('BEQ', 'tp_go')                 # as B3:882A
    a.op('LDA.b', 0); a.op('STA.l', 0x7F97E8); a.op('STA.l', 0x7F97D2)
    a.op('LDA.b', 0xFF); a.op('STA.l', 0x7F97E9); a.op('STA.l', 0x7F9724); a.op('STA.l', 0x7E0A7C)
    a.label('tp_go')
    a.op('LDA.l', TPEND); a.op('BEQ', 'tp_x')
    # (attacks 8 and up keep the facing in $7F97E1, B3:88F0, set only for a charged attack: his own now)
    a.op('LDA.l', 0x7E09E9); a.op('AND.b', 0x40); a.op('STA.l', 0x7F97E1)
    a.op('LDA.l', TPEND); a.op('PHA'); a.op('LDA.b', 0); a.op('STA.l', TPEND); a.op('PLA'); a.op('RTL')
    a.label('tp_x'); a.op('TXA'); a.op('RTL')

    # ---- TechKeep (B3:811D's JSR $8849, "does the attack go on", goes through a stub: JSL TechKeep /
    # BNE mine / JMP $8849 / mine: RTS). A = 0: not ours (the mod's check runs); else carry = the answer
    # for the cyclone (attack 15): on (clear) on the ground, dashing or in the air, else it ends.
    a.label('TechKeep')
    a.op('PHP'); a.op('SEP.b', 0x20)
    a.op('LDA.l', 0x7F9720); a.op('CMP.b', ATK_CYCLONE); a.op('BCS', 'tk_mine')
    a.op('PLP'); a.op('LDA.b', 0x00); a.op('RTL')
    a.label('tk_mine')
    a.op('LDA.l', 0x7F9720); a.op('CMP.b', ATK_DIVE); a.op('BEQ', 'tk_air'); a.op('CMP.b', ATK_STAB); a.op('BEQ', 'tk_gnd')
    a.op('CMP.b', ATK_THROW); a.op('BEQ', 'tk_gnd'); a.op('CMP.b', ATK_STRIKE); a.op('BEQ', 'tk_gnd')
    a.op('CMP.b', ATK_PUNCH); a.op('BEQ', 'tk_gnd')
    a.op('LDA.l', 0x7E09DA)                                          # the cyclone: ground, dashing, air
    for st in (0x00, 0x02, 0x04, 0x14, 0x20, 0x06, 0x08, 0x54, 0x56):   # (v0.58: the air dash, its end)
        a.op('CMP.b', st); a.op('BEQ', 'tk_keep')
    a.op('BRA', 'tk_end')
    a.label('tk_air'); a.op('LDA.l', 0x7E09DA)                       # the dive: until he lands
    a.op('CMP.b', 0x06); a.op('BEQ', 'tk_keep'); a.op('CMP.b', 0x08); a.op('BEQ', 'tk_keep'); a.op('BRA', 'tk_end')
    a.label('tk_gnd'); a.op('LDA.l', 0x7E09DA)                       # the stab: on his feet
    a.op('CMP.b', 0x05); a.op('BCC', 'tk_keep'); a.op('CMP.b', 0x20); a.op('BEQ', 'tk_keep')
    a.label('tk_end'); a.op('PLP'); a.op('LDA.b', 0x01); a.op('SEC'); a.op('RTL')
    a.label('tk_keep'); a.op('PLP'); a.op('LDA.b', 0x01); a.op('CLC'); a.op('RTL')

    # ---- TechTick (ZPadMask, player 1, every frame: M=16, A = the buttons the game will see)
    a.label('TechTick')
    a.op('PHP'); a.op('PHA'); a.op('SEP.b', 0x30)
    a.op('LDA.l', 0x7E09DA)                                     # on the ground: the spin may lift him again
    a.op('CMP.b', 0x05); a.op('BCC', 'tt_land'); a.op('CMP.b', 0x14); a.op('BEQ', 'tt_land')
    a.op('CMP.b', 0x20); a.op('BNE', 'tt_air')
    a.label('tt_land'); a.op('LDA.b', 0); a.op('STA.l', TLIFT); a.op('STA.l', TDASHED)
    a.label('tt_air')
    a.op('LDA.l', ALLOW); a.op('BEQ', 'tt_al'); a.op('DEC'); a.op('STA.l', ALLOW)
    a.label('tt_al')
    a.op('LDA.l', TECH); a.op('BNE', 'tt_on'); a.op('JMP.a', 'tt_out')
    a.label('tt_on')
    a.op('REP.b', 0x20); a.op('LDA.l', 0x7F9726); a.op('BEQ', 'tt_nobj'); a.op('STA.l', TOBJ)
    a.label('tt_nobj'); a.op('SEP.b', 0x20)
    a.op('LDA.l', TCNT); a.op('INC'); a.op('BEQ', 'tt_sat'); a.op('STA.l', TCNT)
    a.label('tt_sat')
    a.op('CMP.b', 180); a.op('BCC', 'tt_go')                    # (a safety net)
    a.label('tt_end')
    a.op('LDA.b', 0); a.op('STA.l', TECH); a.op('STA.l', TPAD); a.op('STA.l', TPAD + 1)
    a.op('JMP.a', 'tt_keep')
    a.label('tt_go')
    a.op('LDA.l', TECH); a.op('CMP.b', 8); a.op('BNE', 'tt_atk')
    a.op('LDA.l', TCNT); a.op('CMP.b', 3); a.op('BCS', 'tt_s1'); a.op('JMP.a', 'tt_keep'); a.label('tt_s1')                # the uppercut: until
    a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x42); a.op('BNE', 'tt_end')      # state $42 ends
    a.op('JSL.l', 0); a.label('sb_call_ref'); a.op('JMP.a', 'tt_keep')            # (-> SbBox, fixed below)
    a.label('tt_atk')
    a.op('LDA.l', TCNT); a.op('CMP.b', 2); a.op('BCS', 'tt_s2'); a.op('JMP.a', 'tt_keep'); a.label('tt_s2')
    a.op('LDA.l', 0x7F9720); a.op('BEQ', 'tt_end')               # the attack is over
    a.op('LDA.l', TECH); a.op('CMP.b', 1); a.op('BNE', 'tt_n1')
    a.op('REP.b', 0x20); a.op('LDA.w', 0x0000); a.op('STA.l', 0x7E09F2)                 # the dive: no drift,
    a.op('SEP.b', 0x20); a.op('LDA.l', TCNT); a.op('CMP.b', 7); a.op('REP.b', 0x20)     # a moment in the air,
    a.op('LDA.w', 0x0040); a.op('BCC', 'tt_hang'); a.op('LDA.w', 0xF900)                  # then down at 7 px
    a.label('tt_hang'); a.op('STA.l', 0x7E09F4); a.op('SEP.b', 0x20); a.op('JMP.a', 'tt_keep')
    a.label('tt_n1'); a.op('CMP.b', 7); a.op('BNE', 'tt_n7')
    a.label('tt_dk')
    a.op('JSL.l', (PUNCH_AT[0] << 16) | PUNCH_AT[1]); a.op('JMP.a', 'tt_keep')        # (its box, its sound)
    a.label('tt_n7')
    a.op('CMP.b', 5); a.op('BNE', 'tt_n5')                                        # (v0.58) the saber throw:
    a.op('LDA.l', 0x7F9721); a.op('CMP.b', THROW_LAST); a.op('BNE', 'tt_t9')      # at the far point it spins
    a.op('LDA.l', 0x7F9722); a.op('CMP.b', 1); a.op('BNE', 'tt_t9')                # a while (its 4 frames there
    a.op('LDA.l', TROT); a.op('CMP.b', zthrow.SPIN_LOOPS); a.op('BCS', 'tt_t9')    # played again, as the
    a.op('INC'); a.op('STA.l', TROT)                                               # cyclone's turns)
    a.op('LDA.b', THROW_FIRST - 5); a.op('STA.l', 0x7F9721)
    a.label('tt_t9'); a.op('JMP.a', 'tt_keep')
    a.label('tt_n5'); a.op('LDA.l', TECH)
    a.op('CMP.b', 4); a.op('BEQ', 'tt_s7'); a.op('CMP.b', 3); a.op('BEQ', 'tt_s7'); a.op('JMP.a', 'tt_keep'); a.label('tt_s7')
    a.op('JSL.l', (PUNCH_AT[0] << 16) | PUNCH_AT[1]); a.op('JMP.a', 'tt_keep')        # (PunchTick, below)
    a.label('tt_keep')
    a.op('LDA.l', TECH); a.op('CMP.b', 1); a.op('BEQ', 'tt_still'); a.op('CMP.b', 3); a.op('BEQ', 'tt_still')
    a.op('CMP.b', 6); a.op('BEQ', 'tt_still')                                          # (v0.58: Strike Chain's stab)
    a.op('CMP.b', 4); a.op('BEQ', 'tt_still')                                          # (v0.58: Spin Wheel's punches)
    a.op('CMP.b', 5); a.op('BEQ', 'tt_still')
    a.op('REP.b', 0x20); a.op('PLA'); a.op('ORA.l', TPAD); a.op('PLP'); a.op('RTL')
    a.label('tt_still')                                               # the stabs: no walking, jumping or dashing
    a.op('REP.b', 0x20); a.op('PLA'); a.op('AND.w', 0x7C7F); a.op('ORA.l', TPAD); a.op('PLP'); a.op('RTL')   # (v0.58: TPAD through)
    a.label('tt_out')
    a.op('REP.b', 0x20); a.op('PLA'); a.op('PLP'); a.op('RTL')

    # ---- the game's shot routines (88:B6E7, 88:B79A; was STA $0000 / LDA $35): for player 1's Zero with a
    # Maverick weapon they fire only when asked by zgiga's WEAP_AT (ALLOW = 1: his full charge). X's charge
    # code runs for him too (his charge is X's $58), and a part charge let go set $59 and fired the weapon.
    for nm, back in (('GateA', 0xB6E2), ('GateB', 0xB795)):
        a.label(nm)
        a.op('STA.a', 0x0000); a.op('PHP'); a.op('SEP.b', 0x20)
        a.op('LDA.l', 0x7F9731); a.op('CMP.b', 0x02); a.op('BEQ', nm + '_ok')
        a.op('LDA.l', 0x7F9730); a.op('CMP.b', 0x5A); a.op('BNE', nm + '_ok')
        a.op('LDA.dp', 0x33); a.op('CMP.b', 0x02); a.op('BCC', nm + '_ok'); a.op('CMP.b', 0x11); a.op('BCS', nm + '_ok')
        a.op('LDA.l', ALLOW); a.op('BNE', nm + '_ok')
        a.op('REP.b', 0x20); a.op('LDA.w', back - 1); a.op('STA.s', 0x02); a.op('PLP'); a.op('RTL')   # to its
        a.label(nm + '_ok'); a.op('PLP'); a.op('LDA.dp', 0x35); a.op('RTL')                        # "no shot" end

    # ---- (v0.58) PunchTick (JSL from TechTick for TECH 4; M=8): Spin Wheel's punches. Each new script
    # entry (TROT keeps the last offset) may play his swing sound (the swooshes) or let the straight punch hit
    # the boss too; each frame his hit box gets the punches' bigger shape (zmoves.PUNCH_*)
    import zmoves
    p = Asm((PUNCH_AT[0] << 16) | PUNCH_AT[1])
    p.label('PunchTick')
    p.op('LDA.l', 0x7F9720); p.op('CMP.b', ATK_PUNCH); p.op('BNE', 'pk_np'); p.op('JMP.a', 'pk_on')
    p.label('pk_np'); p.op('CMP.b', ATK_SWING); p.op('BEQ', 'sl_on')
    p.op('CMP.b', ATK_CYCLONE); p.op('BNE', 'dk_n')
    # (v0.58) Magnet Mine's dashing slash: the swing sound as the slash starts, the big saber's box
    p.op('LDA.l', 0x7F9721); p.op('CMP.l', TROT); p.op('BEQ', 'dk_box'); p.op('STA.l', TROT)
    p.op('CMP.b', zmoves.DASH_SOUND_AT); p.op('BNE', 'dk_box')
    p.op('LDA.b', zmoves.PUNCH_SOUND); p.op('JSL.l', 0x808549)
    p.label('dk_box')
    p.op('PHP'); p.op('REP.b', 0x30); p.op('LDA.l', 0x7F9726); p.op('BEQ', 'dk_nbox')
    p.op('TAX'); p.op('LDA.w', zmoves.DASH_BOX); p.op('STA.lx', 0x7E0020)
    p.label('dk_nbox'); p.op('PLP'); p.op('RTL')
    p.label('dk_n')
    # (v0.58) Silk Shot (TECH 3) runs the combo's slash 3 (attack 5); on the last frame of its swing
    # (zmoves.SLASH_FROM) it becomes attack 20 (+5 -> its entry 0): the saber circling him
    p.op('CMP.b', zmoves.SLASH_FROM[0]); p.op('BNE', 'sl_x')
    p.op('LDA.l', TECH); p.op('CMP.b', 3); p.op('BNE', 'sl_x')
    p.op('LDA.l', 0x7F9721); p.op('CMP.b', zmoves.SLASH_FROM[1]); p.op('BNE', 'sl_x')
    p.op('LDA.l', 0x7F9722); p.op('CMP.b', 1); p.op('BNE', 'sl_x')
    p.op('LDA.b', ATK_SWING); p.op('STA.l', 0x7F9720)
    p.op('LDA.b', 0xFB); p.op('STA.l', 0x7F9721)
    p.op('LDA.b', 0xFF); p.op('STA.l', TROT)
    p.label('sl_x'); p.op('RTL')
    # (v0.58) Silk Shot's triple slash: each slash's swing sound, the boss's blink cleared for the 2nd and
    # 3rd, the blade's bigger box
    p.label('sl_on')
    # each new entry: the swing sound (the slash, the throw), the boss's blink ended (under, behind)
    p.op('LDA.l', 0x7F9721); p.op('CMP.l', TROT); p.op('BEQ', 'sl_box'); p.op('STA.l', TROT)
    for o_ in zmoves.SLASH_BOSS_AT:
        p.op('CMP.b', o_); p.op('BEQ', 'sl_boss')
    p.op('BRA', 'sl_snd0')
    p.label('sl_boss')
    p.op('PHP'); p.op('REP.b', 0x30); p.op('LDA.l', 0x7E1F1F); p.op('BEQ', 'sl_nb')
    p.op('TAX'); p.op('SEP.b', 0x20); p.op('LDA.b', 0x00); p.op('STA.lx', 0x7E0039)
    p.label('sl_nb'); p.op('PLP')
    p.label('sl_snd0'); p.op('LDA.l', 0x7F9721)
    for o_ in zmoves.SLASH_SOUND_AT:
        p.op('CMP.b', o_); p.op('BEQ', 'sl_snd')
    p.op('BRA', 'sl_box')
    p.label('sl_snd'); p.op('LDA.b', zmoves.PUNCH_SOUND); p.op('JSL.l', 0x808549)
    p.label('sl_box')
    p.op('PHP'); p.op('REP.b', 0x30); p.op('LDA.l', 0x7F9726); p.op('BEQ', 'sl_nbox')
    p.op('TAX'); p.op('LDA.w', zmoves.SLASH_BOX); p.op('STA.lx', 0x7E0020)
    p.label('sl_nbox'); p.op('PLP'); p.op('RTL')
    p.label('pk_on')
    p.op('LDA.l', 0x7F9721); p.op('CMP.l', TROT); p.op('BEQ', 'pk_same'); p.op('STA.l', TROT)
    # the straight punch: the boss (the HP bar's object, $1F1F) loses what's left of its blink after the jab
    # (+$39, 59 frames a hit), so this punch hits it too
    p.op('CMP.b', zmoves.PUNCH_BOSS_AT); p.op('BNE', 'pk_nb0')
    p.op('PHP'); p.op('REP.b', 0x30); p.op('LDA.l', 0x7E1F1F); p.op('BEQ', 'pk_nb')
    p.op('TAX'); p.op('SEP.b', 0x20); p.op('LDA.b', 0x00); p.op('STA.lx', 0x7E0039)
    p.label('pk_nb'); p.op('PLP')
    p.label('pk_nb0')
    p.op('LDA.l', 0x7F9721)
    for o_ in zmoves.PUNCH_SOUND_AT:
        p.op('CMP.b', o_); p.op('BEQ', 'pk_snd')
    p.op('BRA', 'pk_same')
    p.label('pk_snd'); p.op('LDA.b', zmoves.PUNCH_SOUND); p.op('JSL.l', 0x808549)
    p.label('pk_same')
    p.op('PHP'); p.op('REP.b', 0x30); p.op('LDA.l', 0x7F9726); p.op('BEQ', 'pk_nbox')   # his hit box: the
    p.op('TAX'); p.op('LDA.w', zmoves.PUNCH_BOX); p.op('STA.lx', 0x7E0020)               # punches' bigger shape
    p.label('pk_nbox'); p.op('PLP')
    p.op('LDA.l', 0x7F9721)
    for o_ in zmoves.PUNCH_LUNGE_AT:
        p.op('CMP.b', o_); p.op('BEQ', 'pk_lunge')
    p.op('LDA.b', 0); p.op('STA.l', TPAD + 1); p.op('RTL')
    p.label('pk_lunge')                                           # (his facing held: the game walks him,
    p.op('LDA.l', 0x7E09E9); p.op('AND.b', 0x40); p.op('BEQ', 'pk_l')   # walls stop him)
    p.op('LDA.b', 0x01); p.op('BRA', 'pk_d')
    p.label('pk_l'); p.op('LDA.b', 0x02)
    p.label('pk_d'); p.op('STA.l', TPAD + 1); p.op('RTL')
    # (v0.58) DiveDmg (from TechDmg, M=8, D = the enemy): Crystal Hunter's dive hits a regular enemy (not the
    # boss or its parts, zcharge's check) for at least DIVE_DMG (user: the smaller enemies should die to it)
    p.label('DiveDmg')
    p.op('LDA.l', TECH); p.op('CMP.b', 1); p.op('BNE', 'dv_out')
    p.op('JSR.a', BOSS_AT); p.op('BNE', 'dv_out')
    p.op('LDA.b', DIVE_DMG); p.op('CMP.l', TDMG); p.op('BCC', 'dv_out'); p.op('STA.l', TDMG)
    p.label('dv_out'); p.op('RTL')
    # (v0.58) SbBox: Speed Burner's fire (X's Shoryuken fire, a shot-slot object of type 4) gets a bigger box
    # for its first frames, while he is still near the floor (user: it didn't hit unless he was really close)
    p.label('SbBox')
    p.op('PHP'); p.op('REP.b', 0x30); p.op('LDX.w', 0x10D8)
    p.label('sb_lp')
    p.op('LDA.lx', 0x7E0000); p.op('AND.w', 0x00FF); p.op('BEQ', 'sb_nx')
    p.op('LDA.lx', 0x7E000A); p.op('AND.w', 0x00FF); p.op('CMP.w', 0x0004); p.op('BNE', 'sb_nx')
    p.op('LDA.l', TCNT); p.op('AND.w', 0x00FF); p.op('CMP.w', SB_LOW)
    p.op('LDA.w', SB_BOX); p.op('BCC', 'sb_set'); p.op('LDA.w', SB_GAME_BOX)
    p.label('sb_set'); p.op('STA.lx', 0x7E0020)
    p.label('sb_nx'); p.op('TXA'); p.op('CLC'); p.op('ADC.w', 0x0040); p.op('TAX'); p.op('CPX.w', 0x1318); p.op('BCC', 'sb_lp')
    p.op('PLP'); p.op('RTL')
    o_ = off(0x86, zmoves.PUNCH_BOX); assert all(c == 0xFF for c in d[o_:o_ + 4]), '86:FF80 not free'
    d[o_:o_ + 4] = bytes(v & 0xFF for v in zmoves.PUNCH_BOX_SHAPE)
    o_ = off(0x86, zmoves.DASH_BOX); assert all(c == 0xFF for c in d[o_:o_ + 4]), '86:FF88 not free'
    d[o_:o_ + 4] = bytes(v & 0xFF for v in zmoves.DASH_BOX_SHAPE)
    o_ = off(0x86, SB_BOX); assert all(c == 0xFF for c in d[o_:o_ + 4]), '86:FF8C not free'
    d[o_:o_ + 4] = bytes(v & 0xFF for v in SB_BOX_SHAPE)
    o_ = off(0x86, zmoves.SLASH_BOX); assert all(c == 0xFF for c in d[o_:o_ + 4]), '86:FF84 not free'
    d[o_:o_ + 4] = bytes(v & 0xFF for v in zmoves.SLASH_BOX_SHAPE)
    pcode = p.build()
    o_ = off(*PUNCH_AT); assert all(c == 0xFF for c in d[o_:o_ + len(pcode)]), 'B2:D000 not free'
    d[o_:o_ + len(pcode)] = pcode

    code = bytearray(a.build())
    base = a.addr('TechDmg') & 0xFFFF
    def fix(ref, target, back=4):
        i = (a.addr(ref) & 0xFFFF) - base - back
        assert code[i] in (0xBF, 0x3F, 0xDF, 0xFF, 0x22), (ref, hex(code[i]))
        code[i + 1:i + 4] = bytes([target & 0xFF, (target >> 8) & 0xFF, b])
    assert PUNCH_AT[0] == b
    fix('sb_call_ref', p.addr('SbBox') & 0xFFFF)
    fix('dv_call_ref', p.addr('DiveDmg') & 0xFFFF)
    fix('td_bit_ref', a.addr('BITS') & 0xFFFF)
    fix('td_weak_ref', a.addr('WEAK') & 0xFFFF)
    fix('tg_cond_ref', (a.addr('COND') & 0xFFFF) - 2)
    fix('tg_cost_ref', (a.addr('COND') & 0xFFFF) - 1)
    fix('tg_cost_ref2', (a.addr('COND') & 0xFFFF) - 1)
    o = off(b, at); assert all(c == 0xFF for c in d[o:o + len(code)]), 'B2:E200 not free'
    d[o:o + len(code)] = code

    # ---- (v0.58) SpinBlk (JSR from 88:DAD4, was LDA $F3A4,Y: the game's hit on a target that takes no
    # damage from the mod's hook, such as breakable blocks; M=8, Y = the table row + the hitter's column,
    # $0000 = the hitter's type). The value read decides: 1-$7F damage, 0 nothing, $80+ a special reaction
    # (a block's: the saber bounces off). For Zero's hit box (type 3) during Spin Wheel's punches (TECH 4),
    # where the saber's value is 0 or $80+, the Spin Wheel saw's ($0A: 7 columns on) is used: they break
    # what it breaks
    sb, sa = SPINBLK_AT
    k = Asm((sb << 16) | sa)
    k.op('LDA.ay', 0xF3A4); k.op('BEQ', 'sb_chk'); k.op('BMI', 'sb_chk'); k.op('RTS')
    k.label('sb_chk'); k.op('PHA')
    k.op('LDA.a', 0x0000); k.op('CMP.b', 0x03); k.op('BNE', 'sb_no')
    k.op('LDA.l', TECH); k.op('CMP.b', 4); k.op('BNE', 'sb_no')
    k.op('PLA'); k.op('LDA.ay', 0xF3A4 + 0x0A - 0x03); k.op('RTS')
    k.label('sb_no'); k.op('PLA'); k.op('RTS')
    kcode = k.build()
    o_ = off(sb, sa); assert all(c == 0xFF for c in d[o_:o_ + len(kcode)]), '88:FFC0 not free'
    d[o_:o_ + len(kcode)] = kcode
    o_ = off(0x88, 0xDAD4); assert bytes(d[o_:o_ + 3]).hex() == 'b9a4f3', d[o_:o_ + 3].hex()
    d[o_:o_ + 3] = bytes([0x20, sa & 0xFF, sa >> 8])

    # ---- the game's moves, for player 1 (bank 88): A = 1 dash, 2 jump, 3 the Shoryuken state, 4 air dash
    t = Asm((ACT_AT[0] << 16) | ACT_AT[1])
    t.op('PHB'); t.op('PHD'); t.op('PHP')
    t.op('SEP.b', 0x30); t.op('PHA'); t.op('LDA.b', 0x06); t.op('PHA'); t.op('PLB')
    t.op('REP.b', 0x20); t.op('LDA.w', 0x09D8); t.op('TCD'); t.op('SEP.b', 0x30)
    t.op('PLA'); t.op('CMP.b', 1); t.op('BNE', 'ac_n1')
    t.op('LDA.b', 0x40); t.op('TSB.dp', 0x7E); t.op('JSR.a', 0xBA64); t.op('BRA', 'ac_out')   # as 88:BBBD: a
                                                                  # button dash (it lasts while the button is held)
    t.label('ac_n1'); t.op('CMP.b', 2); t.op('BNE', 'ac_n2'); t.op('JSR.a', 0xB9C8); t.op('BRA', 'ac_out')
    t.label('ac_n2'); t.op('CMP.b', 4); t.op('BNE', 'ac_n4')
    t.op('LDA.b', 0x40); t.op('TSB.dp', 0x7E); t.op('JSR.a', 0xBA6B); t.op('BRA', 'ac_out')   # (v0.58) 88:BA6B:
    t.label('ac_n4')                                              # the air dash (state $54, X's with the legs)
    t.op('LDA.b', 0x42); t.op('JSR.a', 0xC664); t.op('LDA.b', 0x01); t.op('TSB.dp', 0x7E); t.op('STZ.dp', 0x7F)
    t.label('ac_out'); t.op('PLP'); t.op('PLD'); t.op('PLB'); t.op('RTL')
    tc = t.build()
    o = off(*ACT_AT); assert all(c == 0xFF for c in d[o:o + len(tc)]), '88:FF40 not free'
    assert ACT_AT[1] + len(tc) <= 0xFFE0
    d[o:o + len(tc)] = tc

    # ---- B3 (after the graphics tables): the script table moved, with attacks 15-17
    def rd16(bank, ad): o_ = off(bank, ad); return d[o_] | d[o_ + 1] << 8
    old = [rd16(0xB3, 0xA7E5 + 2 * i) for i in range(14)]
    spin = bytes(d[off(0xB3, old[1]):off(0xB3, old[1]) + 20])                 # the spin slash's turn (4 entries)
    assert spin[2] & 1 and spin[7] & 1, spin.hex()
    D0, D1, D2, S0, S1 = stab_ids[:5]; S2 = S1      # (v0.58: S2 no longer built; the stab is no move)
    e = lambda g, t, f, x, y: bytes([g, t, f, x & 0xFF, y & 0xFF])
    # (v0.58) attack 15: Magnet Mine's dashing slash (zmoves.dash_frames), was the cyclone (the spin's turn)
    cyc = b''.join(e(dash_ids[f], t, fl, x, y) for f, t, fl, x, y in zmoves.DASH_SCRIPT) + b'\xFF'
    assert len(cyc) <= len(spin) + 1, len(cyc)
    import zstab
    (h1x, h1y), (h2x, h2y) = zstab.DIVE_HIT
    dive = e(D0, 5, 0, 0, 0) + e(D1, 3, 1, h1x, h1y) + e(D2, 90, 1, h2x, h2y) + b'\xFF'   # down to the saber's tip
    stab = (e(D0, 5, 0, 0, 0) + e(S0, 3, 1, 8, 12) + e(S1, 4, 1, 20, 12) + e(S2, 6, 1, -20, 12)
            + e(S2, 10, 0, 0, 0) + b'\xFF')                                     # low, in front then behind
    import zthrow
    WIND = throw_ids[0]
    throw = e(WIND, 4, 0, 0, 0) + b''.join(e(g, 3, 1, dist, zthrow.SABER_DY) for g, dist in zip(throw_ids[1:], zthrow.DIST)) + b'\xFF'
    import zmoves
    # (v0.58) Strike Chain: the ground stab, then the lightning strikes in front (zmoves.bolt_frames)
    B0, B1 = bolt_ids
    strike = (e(D0, 5, 0, 0, 0) + e(S0, 3, 1, 8, 12) + e(S1, 5, 1, 20, 12)
              + 3 * (e(B0, 4, 1, *zmoves.BOLT_HIT) + e(B1, 4, 1, *zmoves.BOLT_HIT_BACK))
              + e(S1, 8, 0, 0, 0) + b'\xFF')                     # (bolts in front and behind, alternating)
    def sw_gfx(f):
        if isinstance(f, int): return swing_ids[f]
        if f[0] == 'g': return f[1]                                    # the game's graphic
        return d[off(0xB3, 0xA936 + f[1])]                             # ('a5', o): slash 3's (attack 5's)
    swing = b''.join(e(sw_gfx(f), t, fl, x, y)                         # graphic at its script offset o
                     for f, t, fl, x, y in zmoves.SWING_SCRIPT) + b'\xFF'    # (zcombo's, already patched in)
    assert len(swing) <= SWING_ROOM, len(swing)
    swing_at = punch_at + 64      # (v0.58: after the punches' script; the ground stab's is kept, unused)
    o_ = off(0xB3, swing_at); assert all(c == 0xFF for c in d[o_:o_ + SWING_ROOM]), hex(swing_at)
    d[o_:o_ + len(swing)] = swing
    for adr, end, blob_ in ():
        assert adr + len(blob_) <= end, (hex(adr), len(blob_))
        o_ = off(0xB3, adr); assert all(c == 0xFF for c in d[o_:off(0xB3, end)]), hex(adr)
        assert d[o_ - 1] == 0xFF          # (right after a script's end)
        d[o_:o_ + len(blob_)] = blob_
    at = b3_at
    tbl_at = at; at += 2 * ATK_PUNCH
    punch = b''.join(e(punch_ids[f], t, fl, x, y) for f, t, fl, x, y in zmoves.PUNCH_SCRIPT) + b'\xFF'
    assert len(punch) <= 64
    o_ = off(0xB3, punch_at); assert all(c == 0xFF for c in d[o_:o_ + 64]), hex(punch_at)
    d[o_:o_ + len(punch)] = punch
    cyc_at = at; at += len(cyc)
    stab_at = at; at += len(stab)
    throw_at = at; at += len(throw)
    strike_at = at; at += len(strike)
    assert at <= B3_LIMIT, hex(at)
    tbl = b''.join(p.to_bytes(2, 'little') for p in old + [cyc_at, OLD_TBL, stab_at, throw_at, strike_at,
                                                            swing_at, punch_at])
    blob = tbl + cyc + stab + throw + strike
    o = off(0xB3, tbl_at); assert all(c == 0xFF for c in d[o:o + len(blob)]), 'B3 after the tables not free'
    d[o:o + len(blob)] = blob
    # the old table's place (28 bytes, no longer read): the dive's script, then the TechKeep stub
    assert len(dive) + 10 <= 28
    dive_at = OLD_TBL; stub_at = OLD_TBL + len(dive)
    d[off(0xB3, OLD_TBL):off(0xB3, OLD_TBL) + 28] = dive + b'\xFF' * (28 - len(dive))

    def patch(addr, old_hex, new):
        o_ = off(0xB3, addr); assert bytes(d[o_:o_ + len(new)]) == bytes.fromhex(old_hex), (hex(addr), d[o_:o_ + len(new)].hex())
        d[o_:o_ + len(new)] = bytes(new)
    jl = lambda n: [0x22, a.addr(n) & 0xFF, (a.addr(n) >> 8) & 0xFF, b]
    patch(0x8696, '7de5a7', [0x7D, tbl_at & 0xFF, tbl_at >> 8])
    patch(0x8655, 'c90f', [0xC9, ATK_LIMIT])          # B3:863C ended any attack from $0F on
    patch(0x8188, '202a888a', jl('TechPick'))
    stub = bytes(jl('TechKeep') + [0xD0, 0x03, 0x4C, 0x49, 0x88, 0x60])     # JSL / BNE +3 / JMP $8849 / RTS
    sa = stub_at
    o = off(0xB3, sa); assert all(c == 0xFF for c in d[o:o + len(stub)]), 'B3 stub not free'
    assert sa + len(stub) <= OLD_TBL + 28
    d[o:o + len(stub)] = stub
    patch(0x811D, '204988', [0x20, sa & 0xFF, sa >> 8])
    for at88, nm in ((0xB6E7, 'GateA'), (0xB79A, 'GateB')):
        o_ = off(0x88, at88); assert bytes(d[o_:o_ + 5]) == bytes.fromhex('8d0000a535'), d[o_:o_ + 5].hex()
        d[o_:o_ + 5] = bytes(jl(nm) + [0xEA])
    return {'TechGo': a.addr('TechGo'), 'TechTick': a.addr('TechTick'), 'size': len(code), 'weak': weak, 'b3_end': at}
