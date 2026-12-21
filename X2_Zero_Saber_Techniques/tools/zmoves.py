"""(v0.58) More of Zero's SABER-style moves, for build_zero_sprites.py and ztech.py.

Art: hansungkee's "Zero X3 Expanded" sheet (art/hsk.png; with Justin3009 and Maverick Blue Warrior).
  SWING (Bubble Splash): the big overhead swing, row y 416 (cells 106 x 74): his body in cells at x 0 + 106k,
    the saber for it in the cell at x 748 + 106k (drawn over his silhouette, the same place in the cell).
    Poses 0, 2, 3, 4 (the wind-up, the big arc over him, the arc in front, its end).
  BOLT (Strike Chain, after its ground stab): a lightning bolt striking the floor in front of him, drawn here
    (Wire Sponge's own bolt wasn't to be had: in the Boss Rush refight he never calls it), in X2's lightning
    colors (white core, gold edges: his colors 13 and 2); two zigzags that flicker, over the stab's frame with
    the saber in the floor (zstab STAB 1).
  PUNCH (Spin Wheel): a punch combo, row 7 (y 342-404), its first 8 cells (PUNCH_CELLS).
  CRACKLE (Silk Shot's ground stab): the yellow crackle along the floor, row y 1008, cell x 2 (48 x 56): drawn
    by zstab in front of the blade when it goes in, behind him on the back hit.
Remapped to his palette (zgiga.CMAP; the saber zryu.BLADE: his saber colors, which the weapon tints),
mirrored (his graphics face left), the body's feet on his idle ground line, middle on the idle frame's.
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'art')
BG = [(71, 0, 71), (132, 21, 132), (100, 6, 100), (180, 64, 180)]

SWING_Y, SWING_W, SWING_H = 416, 106, 74
SWING_BODY_X, SWING_BLADE_DX = 0, 748
SWING_POSES = [0, 2, 3, 4]          # (pose 1 left out: B3 has room for 4 lists and a 4-entry script)
CRACKLE = (2, 1008, 48, 56)
CRACKLE_MAP = {(232, 224, 64): 2, (248, 248, 248): 13}     # yellow -> his gold (2), white -> 13

# scripts (ztech): (frame index, frames held, flags, hit box x, y); flag 1 = his hit box is out
# (v0.58) Silk Shot's slash and circling saber
# attack 20, after slash 1's swing: (frame, frames held, flags, hit box x, y); a frame ('g', n) is the game's
# graphic n
SWING_SCRIPT = [(0, 3, 1, 0, 8), (1, 3, 1, -24, 4), (2, 3, 1, -24, -28), (3, 3, 1, 0, -40),
                (('a5', 15), 4, 1, 26, -26), (('g', 0x6F), 8, 0, 0, 0)]
# (the circle closes on slash 3's own 0x64, its entry at offset 15: the wave over the front, back in his hand)
SLASH_FROM = (5, 50)                    # attack 5 at this offset (its last swing entry, 0x68), its last frame:
                                        # attack 20 next
SLASH_SOUND_AT = (0,)                   # script offsets (5 an entry): the throw's swing sound
SLASH_BOSS_AT = (5, 15, 20)             # behind him, over his head and back in front hit a boss again
SLASH_BOX, SLASH_BOX_SHAPE = 0xFF84, (10, 0, 30, 30)   # (86:FF84, after the punches' box) the blade's reach


def _sheet():
    return np.array(Image.open(os.path.join(ART, 'hsk.png')).convert('RGB')).astype(int)


def _cut(im, x0, y0, w, h, cmap, strict=True):
    sub = im[y0:y0 + h, x0:x0 + w]
    idx = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            c = tuple(int(v) for v in sub[y, x])
            if c in BG: continue
            if c in cmap: idx[y, x] = cmap[c]
            elif strict: raise KeyError((x0, y0, x, y, c))
    return idx


def _place(img, body, width=160, ox=100):
    """img (with body's pixels) on the canvas (160 high, his origin at (ox, 100)): mirrored, body's
    feet/middle on his idle frame's"""
    import zryu
    img = np.ascontiguousarray(img[:, ::-1]); body = np.ascontiguousarray(body[:, ::-1])
    ys, xs = np.nonzero(body)
    top = 100 + zryu.IDLE_FEET_Y - int(ys.max())
    left = ox + zryu.IDLE_MID_X - (int(xs.min()) + int(xs.max())) // 2
    can = np.zeros((160, width), np.uint8)
    h, w = img.shape
    can[top:top + h, left:left + w] = img
    return can


# (v0.58) Silk Shot: the third slash of his 3-hit combo (attack 5, its X5 wave), then the wave goes on round
# him (along his feet, behind his back, over his head) back to his hand: ztech PunchTick switches attack 5 to
# attack 20 at the swing's low point (SLASH_FROM). Attack 20's frames: his body from the combo's frame after
# the swing (ORBIT_BODY, its blade taken out: his hand empty), and the swing's own wave (WAVE_FROM's blade)
# turned round his middle to each ORBIT angle, on an ellipse (ORBIT_SQ as high as wide) whose bottom is at
# his feet (the floor covers sprites below it); then the game's end of slash 3 (CATCH).
WAVE_FROM = 0x65                       # (the combo's graphic with the wave out in front)
ORBIT_BODY = 0x68                      # (slash 3's follow-through)
CATCH = 0x6F                           # (the game's graphic: slash 3's last)
ORBIT_UP = 22                          # the ellipse's middle this far above his feet
ORBIT_SQ = 0.75                        # (above his middle; below it, squashed just enough to end at his feet)
ORBIT = [-95, -150, 155, 100]          # the wave's way round, a step a frame (deg; 0 = ahead): along his feet,
                                        # behind him low, behind him high, over his head (slash 3's own last
                                        # frames are its low front; graphic numbers ran out for more)
ORBIT_TRAIL = 70                        # each frame's trail: the path the wave's edge just ran (deg behind it)


def _blade(img, bx, by, ux, uy, L, feet=None, hilt=0):
    """a saber from (bx, by) along (ux, uy): hilt (gold) first if hilt > 0, then the blade"""
    H, W = img.shape
    for y in range(H):
        for x in range(W):
            if feet is not None and y > feet: continue
            dx, dy = x - bx, y - by
            along = dx * ux + dy * uy; side = abs(-dx * uy + dy * ux)
            if hilt and -hilt <= along < 0 and side <= 1.6:
                img[y, x] = 2 if side <= 0.7 else 3
                continue
            if not (2 <= along <= L): continue
            w = 2.6 if along < L - 3 else 2.6 * (L - along) / 3 + 0.4
            if side <= min(0.8, w): img[y, x] = 13
            elif side <= min(1.8, w): img[y, x] = 12
            elif side <= w: img[y, x] = 5


def _trail(img, cx, cy, a_from, a_to, rin_f, rout_f, feet=None, ex=1.0):
    """a solid crescent round (cx, cy) from angle a_from to a_to (thick at a_to), on empty pixels
    (ex > 1: round an ellipse ex times wider than high; the radii are the height's)"""
    import math
    H, W = img.shape
    a0, a1 = sorted((a_from, a_to)); span = a1 - a0
    for y in range(H):
        for x in range(W):
            if img[y, x] or (feet is not None and y > feet): continue
            dx, dy = (x - cx) / ex, y - cy; r = math.hypot(dx, dy)
            t_ang = math.degrees(math.atan2(-dy, dx))
            for cand in (t_ang, t_ang + 360, t_ang - 360, t_ang - 720, t_ang + 720):
                if a0 <= cand <= a1: break
            else: continue
            t = abs(cand - a_to) / span                       # 0 at the saber, 1 at the far end
            rin, rout = rin_f(t), rout_f(t)
            if not (rin <= r <= rout): continue
            if r >= rout - 2.2: c = 13 if t < 0.55 else 12
            elif t < 0.6: c = 12
            else: c = 5
            img[y, x] = c


def swing_frames(R, render):
    import math, zcombo
    def facing_right(a): return np.ascontiguousarray(a[:, ::-1])
    base = zcombo.combo_image(R, render, ORBIT_BODY)
    base[zcombo.blade_mask(base)] = 0
    body = facing_right(base)
    w = zcombo.combo_image(R, render, WAVE_FROM)
    wave = facing_right(np.where(zcombo.blade_mask(w), w, 0))
    ys, xs = np.nonzero(body)
    feet = int(ys.max())
    cx, cy = (int(xs.min()) + int(xs.max())) / 2, feet - ORBIT_UP
    wy, wx = np.nonzero(wave)
    rr = np.hypot(wx - cx, wy - cy)
    a0 = math.degrees(math.atan2(-(wy.mean() - cy), wx.mean() - cx))   # where the wave is now
    r_edge = float(np.percentile(rr, 90))             # its outer edge: the trail runs there
    H, W = body.shape
    out = []
    for ang in ORBIT:
        img = body.copy()
        r = math.radians(ang - a0)                     # turn it (counter-clockwise by r) round (cx, cy)
        c, s_ = math.cos(r), math.sin(r)
        dys = (wx - cx) * -s_ + (wy - cy) * c         # how far below his middle the turned wave reaches
        low = min(ORBIT_SQ, (ORBIT_UP + 1) / max(1.0, float(dys.max())))
        # the trail first (the wave over it): a band along the path just run, thinning away from the wave
        lowt = min(ORBIT_SQ, (ORBIT_UP + 1) / (r_edge + 2))
        for k in range(0, ORBIT_TRAIL * 2 + 1):
            t = k / (ORBIT_TRAIL * 2)                   # 0 at the wave, 1 at the far end
            aa = math.radians(ang + ORBIT_TRAIL * t)    # (it came round clockwise: behind it is +angle)
            half = 3.2 * (1 - t) + 0.6
            for dr in np.arange(-half, half + 0.01, 0.5):
                rad = r_edge - 2 + dr
                x = cx + rad * math.cos(aa); dy = -rad * math.sin(aa)
                y = cy + dy * (ORBIT_SQ if dy < 0 else lowt)
                ix, iy = int(round(x)), int(round(y))
                if not (0 <= ix < W and 0 <= iy <= feet + 1) or img[iy, ix]: continue
                edge = abs(dr) > half - 1.1
                img[iy, ix] = (5 if edge else (13 if t < 0.35 else 12))
        for y in range(H):
            for x in range(W):
                if y > feet + 1: continue
                if img[y, x] and img[y, x] not in (5, 12, 13): continue      # (his body stays in front)
                dx, dy = x - cx, (y - cy) / (ORBIT_SQ if y < cy else low)   # (the ellipse: back to the circle)
                sx = cx + dx * c - dy * s_; sy = cy + dx * s_ + dy * c
                ix, iy = int(round(sx)), int(round(sy))
                if 0 <= ix < W and 0 <= iy < H and wave[iy, ix]: img[y, x] = wave[iy, ix]
        out.append(facing_right(img))
    return out


# (v0.58) Magnet Mine: the dashing slash, as Tornado Fang's in the MMX3 mod (on the ground with his dash,
# in the air at his height, once a jump), with a really big saber. Art: hansungkee's dashing slash row
# (y 802, cells 80 x 48 every 82 px: bodies from x 2, their blades from x 664), poses 0-3 (wind-up, the
# low slash, on, and up out of it). The blade grows from where it meets his fist: DASH_SX wider, DASH_SY taller.
DASH_Y, DASH_W, DASH_H, DASH_STEP = 802, 80, 48, 82
DASH_BODY_X, DASH_BLADE_X = 2, 664
DASH_POSES = [0, 1, 2, 3]
DASH_SX, DASH_SY = 1.9, 1.35
DASH_CANVAS, DASH_OX = 240, 128       # (a wider canvas, his origin at x 128: sprite pieces reach 128 px ahead)
# attack 15: (frame, frames held, flags, hit box x, y); the box (86:FF88) long and low, round the big saber
DASH_SCRIPT = [(0, 3, 0, 0, 0), (1, 5, 1, 40, 4), (2, 5, 1, 40, 4), (3, 8, 1, 36, -6)]
DASH_SOUND_AT = 5
DASH_BOX, DASH_BOX_SHAPE = 0xFF88, (8, 0, 48, 20)
DASH_SPEED = 0x0375                    # (the game's dash speed, 8.8: in the air at the same speed)


def dash_frames():
    import zgiga, zryu
    im = _sheet(); out = []
    P = 70
    for k in DASH_POSES:
        body = _cut(im, DASH_BODY_X + DASH_STEP * k, DASH_Y, DASH_W, DASH_H, zgiga.CMAP)
        blade = _cut(im, DASH_BLADE_X + DASH_STEP * k, DASH_Y, DASH_W, DASH_H, zryu.BLADE, strict=False)
        blade[body > 0] = 0
        feet = int(np.nonzero(body)[0].max()) + P
        bp = np.pad(body, P); bl = np.pad(blade, P)
        img = bp.copy()
        by, bx = np.nonzero(bl)
        if len(by):
            ys_, xs_ = np.nonzero(bp)                  # the anchor: the blade's end nearest his middle (x);
            mx, my = xs_.mean(), ys_.mean()            # its bottom when it's low (it grows up, not into the
            ax = bx[np.abs(bx - mx).argmin()]          # floor), else its row nearest his middle
            ay = by.max() if by.mean() > my else by[np.abs(by - my).argmin()]
            H, W = img.shape
            for y in range(H):
                for x in range(W):
                    if img[y, x] or y > feet: continue
                    sy = int(round(ay + (y - ay) / DASH_SY)); sx = int(round(ax + (x - ax) / DASH_SX))
                    if 0 <= sy < H and 0 <= sx < W and bl[sy, sx]: img[y, x] = bl[sy, sx]
        ys, xs = np.nonzero(img); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append(_place(img[y0:y1, x0:x1], bp[y0:y1, x0:x1], DASH_CANVAS, DASH_OX))
    return out


def crackle():
    """-> the crackle's index image (cropped to its pixels), facing left"""
    x0, y0, w, h = CRACKLE
    im = _sheet()
    sub = im[y0:y0 + h, x0:x0 + w]
    idx = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            c = tuple(int(v) for v in sub[y, x])
            if c in CRACKLE_MAP: idx[y, x] = CRACKLE_MAP[c]
    ys, xs = np.nonzero(idx)
    return np.ascontiguousarray(idx[ys.min():ys.max() + 1, xs.min():xs.max() + 1][:, ::-1])


# ---------------------------------------------------------------- (v0.58) Strike Chain's lightning
BOLT_TOP = 6                 # canvas row where the bolt starts (his feet are at 100 + zryu.IDLE_FEET_Y)
BOLT_FRONT = 14              # the bolt lands this far in front of the saber's point (on the crackle)
BOLT_HIT = (26, -30)         # the hit box while it strikes (x in front, y up from his origin)
BOLT_BACK = 10               # (v0.58) the second bolt lands this far behind his body
BOLT_HIT_BACK = (-24, -30)   # its hit box (the script alternates the two)
# the zigzag's corners: (fraction of the way down, x offset); a short fork off one corner
_ZIG = [([(0, 0), (.12, 4), (.22, -2), (.35, 4), (.47, -3), (.6, 3), (.72, -4), (.85, 2), (1, 0)], (.47, -9, .58)),
        ([(0, 2), (.1, -3), (.24, 3), (.36, -4), (.5, 2), (.62, -3), (.75, 4), (.88, -1), (1, 0)], (.36, 8, .46))]


def _line(f, ya, xa, yb, xb, guard):
    for y in range(ya, yb + 1):
        x = round(xa + (xb - xa) * (y - ya) / max(1, yb - ya))
        for dx, c in ((-2, 2), (-1, 13), (0, 13), (1, 2)):
            if not guard[y, x + dx] and (f[y, x + dx] in (0, 2) or c == 13): f[y, x + dx] = c


def bolt_frames():
    """-> 2 index images (160x160): zstab's STAB 1 frame with a bolt striking the floor in front of him (0) and
    behind him (1). Both at once would be 59-66 tiles (48 max): the script alternates them every 4 frames."""
    import zstab, zryu
    base = zstab.frames()[zstab.STAB[1]]
    feet = 100 + zryu.IDLE_FEET_Y
    body = base > 0
    ys, xs = np.nonzero((base == 12) | (base == 5))           # the saber in the floor: its point
    x0 = int(xs[ys == ys.max()].mean()) - BOLT_FRONT          # (he faces left: in front = smaller x)
    ys, xs = np.nonzero(body[:feet - 8])
    x1 = int(xs.max()) + BOLT_BACK                            # (v0.58) the second bolt, behind him
    out = []
    for bx, (pts, (fy, fdx, fy2)) in zip((x0, x1), _ZIG):    # front (frame 0), behind (frame 1)
        f = base.copy(); h = feet - BOLT_TOP
        P = [(BOLT_TOP + round(t * h), bx + dx) for t, dx in pts]
        for (ya, xa), (yb, xb) in zip(P, P[1:]): _line(f, ya, xa, yb, xb, body)
        ya = BOLT_TOP + round(fy * h); xa = dict(P).get(ya, bx)
        _line(f, ya, xa, BOLT_TOP + round(fy2 * h), xa + fdx, body)
        out.append(f)
    return out


# ---------------------------------------------------------------- (v0.58) Spin Wheel's punch combo
# hsk.png row 7 (cells between the light gutters, y 342-404): its first 8 cells (0-7), in order: the guard,
# the wind-up, a jab going out with its swoosh, all the way out; a wind-up, the cross, the straight punch with
# its swoosh, all the way out (the user's pick; the last 8 and a picked set were tried first)
PUNCH_Y0, PUNCH_Y1 = 342, 405
PUNCH_CELLS = [(2, 57), (60, 115), (118, 173), (176, 231), (240, 303), (306, 369), (372, 435), (438, 501)]
# (frame, frames held, flags, hit box x, y); flag 1 = his hit box is out
PUNCH_SCRIPT = [(0, 3, 0, 0, 0), (1, 3, 0, 0, 0), (2, 3, 1, 24, -8), (3, 9, 1, 28, -8), (4, 3, 0, 0, 0),
                (5, 3, 0, 0, 0), (6, 3, 1, 24, -8), (7, 14, 1, 30, -8)]     # (the punches out held: hit-stop)
# (ztech TechTick) by script offset (5 a entry): his swing sound ($3B, as his saber's) as each swoosh starts,
# (no lunge), the boss's blink ended for the second
PUNCH_SOUND, PUNCH_SOUND_AT = 0x3B, (10, 30)
PUNCH_LUNGE_AT = ()                    # (none: walking him a step, even on the wind-ups, took his hits away)
PUNCH_SHOT_AT = ()                     # (tried: X's buster shot from his fist; the bigger flash instead)
PUNCH_BOSS_AT = 30                     # the straight punch's swoosh: the boss's blink from the jab ends
# his punches' hit box shape (the game's 4-byte record: x, y offset, half width, half height; his saber's is
# 9, 0, 24, 18 at 86:B68C), in bank 86 at PUNCH_BOX: wider and taller, round the bigger flash in his fist
PUNCH_BOX, PUNCH_BOX_SHAPE = 0xFF80, (22, 0, 45, 26)


# (v0.58) the flash in his fist, bigger: where the sheet has the fist's glow (his saber colors 12/5, before
# the swoosh is tinted) a burst is drawn on it: a white core (13), rings of 12 and 5, short rays; it stays on
# his fist and glows in the weapon's color. The punches' hit box grows with it (ztech PUNCH_BOX).
FLASH_R = 9                             # (v0.58) a circle from the end of his buster (tried: a flare 1.7 x 11
FLASH_EX = 1.0                          # long, then a circle of 17; the user's pick: half that)
FLASH_BACK = 3                          # its back edge this far into the fist (it starts at the fist)
FLASH_FRAMES = (2, 3, 6, 7)             # both punches, going out and all the way out
def _flash(img, on=True):
    from scipy import ndimage
    RX = FLASH_R * FLASH_EX
    pad = int(2 * RX) + 4
    if not on: return np.pad(img, pad)
    lab, n = ndimage.label(np.isin(img, (12, 5)), structure=np.ones((3, 3)))
    if not n: return np.pad(img, pad)
    k = max(range(1, n + 1), key=lambda k: np.nonzero(lab == k)[1].mean())   # the frontmost (the fist; the
    ys, xs = np.nonzero(lab == k)                                             # sheet faces right)
    cy, cx = int(round(ys.mean())), int(round(xs.max() - FLASH_BACK + RX))   # (the sheet faces right)
    h, w = img.shape
    big = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8); big[pad:pad + h, pad:pad + w] = img
    cy += pad; cx += pad
    for y in range(cy - FLASH_R - 3, cy + FLASH_R + 4):
        for x in range(int(cx - RX - 4), int(cx + RX + 5)):
            dy, dx = y - cy, (x - cx) / FLASH_EX; r2 = dy * dy + dx * dx   # (an ellipse: back to a circle)
            ray = (dy == 0 or abs(dx) < 0.5 or abs(abs(dy) - abs(dx)) < 0.5) and r2 <= (FLASH_R + 3) ** 2
            if r2 <= (FLASH_R * 0.45) ** 2: c = 13                  # solid bands, no dither (it looked grainy)
            elif r2 <= (FLASH_R - 3) ** 2: c = 12
            elif r2 <= FLASH_R * FLASH_R: c = 5
            elif ray: c = 12 if r2 <= (FLASH_R + 1) ** 2 else 5
            else: continue
            if r2 <= 16 or big[y, x] in (0, 12, 5, 4, 6): big[y, x] = c       # (over the swoosh too)
    return big


def _tint_swoosh(img):
    """the punches' motion swoosh (its blues 4/6 and white 13, in pieces of 25+ pixels: not his helmet's gem)
    in his saber colors (12 light, 5 dark; 13 stays): it glows in the weapon's color"""
    from scipy import ndimage
    m = np.isin(img, (4, 6, 13))
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    out = img.copy()
    for k in range(1, n + 1):
        part = lab == k
        if part.sum() < 25 or not np.isin(img[part], (4, 6)).any(): continue
        out[part & (img == 4)] = 12; out[part & (img == 6)] = 5
    return out


def punch_frames():
    import zgiga
    im = _sheet(); out = []
    for x0, x1 in PUNCH_CELLS:
        body = _cut(im, x0, PUNCH_Y0, x1 - x0 + 1, PUNCH_Y1 - PUNCH_Y0, zgiga.CMAP)
        img = _tint_swoosh(_flash(body, len(out) in FLASH_FRAMES))   # (padded all round)
        bp = np.pad(body, int(2 * FLASH_R * FLASH_EX) + 4)
        ys, xs = np.nonzero(img); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append(_place(img[y0:y1, x0:x1], bp[y0:y1, x0:x1]))
    return out
