"""(v0.57) Zero's diving stab and ground stab frames (SABER style: Crystal Hunter, Silk Shot), for
build_zero_sprites.py.

Art: hansungkee's "Zero X3 Expanded" sheet (art/hsk.png; with Justin3009 and Maverick Blue Warrior), the row
at y 926: 12 panels of 56x80 (x 2-702), Zero's bodies in panels 0-6 and the saber for them in panels 7-11
(drawn over his silhouette, in the same place in the panel). Body + blade, his body in front, remapped to his
palette (zgiga.CMAP, zryu.BLADE), mirrored (his graphics face left), the body's feet on his idle ground line.
  DIVE: bodies 1-3 with blades 7-9 (the dive, saber down)
  STAB: body 4 with blade 10 (the plunge), bodies 5-6 with blade 11 (kneeling, the saber in the ground);
        (v0.58) with zmoves' crackle on the floor: in front for body 5, behind him for body 6
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'art')
ROW_Y, PW, PH = 926, 56, 80
PANEL_X = [2, 60, 118, 176, 234, 292, 350, 414, 472, 530, 588, 646]
BG = [(71, 0, 71), (132, 21, 132), (100, 6, 100), (180, 64, 180)]
PAIRS = [(1, 7), (2, 8), (3, 9), (4, 10), (5, 11), (6, 11)]
DIVE = [0, 1, 2]           # indices into PAIRS
STAB = [3, 4, 5]


def panel(im, k, cmap, keep_unknown=False):
    sub = im[ROW_Y:ROW_Y + PH, PANEL_X[k]:PANEL_X[k] + PW]
    idx = np.zeros((PH, PW), np.uint8)
    for y in range(PH):
        for x in range(PW):
            c = tuple(int(v) for v in sub[y, x])
            if c in BG: continue
            if c in cmap: idx[y, x] = cmap[c]
            elif not keep_unknown: raise KeyError((k, x, y, c))
    return idx


# (v0.58) the diving stab's saber (DIVE 1, 2: straight down) longer and wider: the blade's pixels scaled from
# its top (the hilt), BLADE_LONG times as long and BLADE_WIDE times as wide (nearest neighbour, so its light
# core stays in the middle); his body stays in front. The dive's hit box goes down with the tip (DIVE_HIT).
BLADE_LONG, BLADE_WIDE = 1.6, 2
DIVE_HIT = [(4, 28), (4, 44)]        # (x, y) of the hit box for DIVE 1, 2 (ztech's dive script; was 20, 28,
                                     # then 24, 40; v0.58: 4 px lower for the icicle's tip)


def _big_blade(can, bm):
    """(v0.58) the dive's blade, BLADE_LONG times as long and BLADE_WIDE times as wide as the sheet's, from its
    top (the hilt) down, drawn clean and solid (scaling the sheet's pixels came out rough): a white core,
    light, a dark edge, tapering to its point"""
    ys, xs = np.nonzero(bm)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    h, w = y1 - y0 + 1, x1 - x0 + 1
    nh, nw = int(round(h * BLADE_LONG)), w * BLADE_WIDE
    out = can.copy(); out[bm] = 0
    cx = (x0 + x1) / 2; half = nw / 2
    H, W = out.shape
    for y in range(y0, min(H, y0 + nh)):
        t = (y - y0) / nh
        wy = half if t < 0.7 else max(0.6, half * (1 - t) / 0.3)          # the point: its last 30%
        for x in range(int(cx - half - 1), int(cx + half + 2)):
            dx = abs(x + 0.5 - (cx + 0.5))
            if dx > wy or not (0 <= x < W) or out[y, x]: continue
            out[y, x] = 13 if dx <= max(0.6, wy * 0.35) else (12 if dx <= wy * 0.72 else 5)
    return out


# (v0.58) Crystal Hunter's dive: an icicle (user's pick, "option A, from the hilt, a sharper point"). It
# replaces the big blade: from the hilt (the first row the blade shows its full width under his hands) down,
# ICE_TOP_HALF px either side at the hilt, a straight taper to a needle tip, ICE_LONG times the big blade's
# length (kept inside the 160 px canvas). Faceted: a light face left of its ridge with a white glint, a dark
# face right, a dark rim, in his saber colours 13/12/5 (Crystal Hunter's cyan in game).
ICE_TOP_HALF, ICE_LONG, ICE_MAX_Y = 10.0, 1.1, 158


def _icicle(f):
    bl = np.isin(f, (13, 12, 5)); ys, xs = np.nonzero(bl)
    y1 = ys.max(); low = ys > y1 - 10; cx = float(np.median(xs[low])) + 0.5
    y0 = min(y for y in range(f.shape[0]) if np.count_nonzero(bl[y, int(cx) - 7:int(cx) + 7]) >= 8)
    bl[:y0 - 2] = False                                     # (those colours above the hilt are his armour)
    out = f.copy(); out[bl] = 0
    length = min(int((y1 - y0 + 1) * ICE_LONG), ICE_MAX_Y - int(y0))
    H, W = out.shape
    for y in range(int(y0), min(H, int(y0 + length))):
        t = (y - y0) / length
        half = ICE_TOP_HALF * (1 - t) ** 0.85
        if t > 0.72: half *= 1 - 0.55 * (t - 0.72) / 0.28
        half = max(half, 0.45)
        for x in range(int(cx - half - 2), int(cx + half + 3)):
            if not (0 <= x < W) or out[y, x]: continue
            dd = x + 0.5 - cx
            if abs(dd) > half: continue
            if abs(dd) > half - 1.0: v = 5
            elif -1.4 <= dd < -0.4: v = 13
            elif dd < 0: v = 12
            else: v = 12 if dd < half * 0.35 else 5
            out[y, x] = v
    return out


def _big_blade_old(can, bm):
    ys, xs = np.nonzero(bm)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    blade = np.where(bm, can, 0)[y0:y1 + 1, x0:x1 + 1]
    h, w = blade.shape
    nh, nw = int(round(h * BLADE_LONG)), w * BLADE_WIDE
    big = blade[(np.arange(nh) * h // nh)][:, np.arange(nw) // BLADE_WIDE]
    out = can.copy(); out[bm] = 0
    cx = (x0 + x1) // 2; nx0 = cx - nw // 2
    reg = out[y0:y0 + nh, nx0:nx0 + nw]
    big = big[:reg.shape[0], :reg.shape[1]]
    put = (big > 0) & (reg == 0); reg[put] = big[put]
    return out


def frames():
    """-> list of index images on a 160x160 canvas, Zero's origin at (100, 100), facing left"""
    import zgiga, zryu
    im = np.array(Image.open(os.path.join(ART, 'hsk.png')).convert('RGB')).astype(int)
    out = []
    for b, s in PAIRS:
        body = panel(im, b, zgiga.CMAP)
        blade = panel(im, s, zryu.BLADE, keep_unknown=True)
        c = body.copy(); m = (blade > 0) & (body == 0); c[m] = blade[m]
        c = np.ascontiguousarray(c[:, ::-1]); bm = np.ascontiguousarray(body[:, ::-1])   # face left
        ys, xs = np.nonzero(bm)
        top = 100 + zryu.IDLE_FEET_Y - int(ys.max())
        left = 100 + zryu.IDLE_MID_X - (int(xs.min()) + int(xs.max())) // 2
        can = np.zeros((160, 160), np.uint8)
        can[top:top + PH, left:left + PW] = c
        bcan = np.zeros((160, 160), bool)
        bcan[top:top + PH, left:left + PW] = np.ascontiguousarray(m[:, ::-1])
        if len(out) in DIVE[1:]:
            can = _icicle(_big_blade(can, bcan))
        out.append(can)
    # (v0.58) the shockwave: zmoves' crackle on the floor, in front of the blade as it goes in (STAB 1),
    # behind him on the back hit (STAB 2)
    import zmoves
    cr = zmoves.crackle(); ch, cw = cr.shape
    feet = 100 + zryu.IDLE_FEET_Y
    for i, front in ((STAB[1], True), (STAB[2], False)):
        f = out[i]; ys, xs = np.nonzero(f)
        x0 = int(xs.min()) - cw + 6 if front else int(xs.max()) - 6
        reg = f[feet - ch + 1:feet + 1, x0:x0 + cw]
        m = (cr > 0) & (reg == 0); reg[m] = cr[m]
    return out


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    import zryu, zcombo
    fr = frames()
    for f in fr: print(zcombo.pack(f)[:3])
    S = np.concatenate([f[40:130, 50:150] for f in fr], axis=1)
    Image.fromarray(zryu.PAL[S]).resize((S.shape[1] * 3, S.shape[0] * 3), Image.NEAREST).save('/tmp/stab_frames.png')
