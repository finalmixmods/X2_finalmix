"""(v0.57) Zero's saber throw (SABER style: Sonic Slicer), for build_zero_sprites.py.

Zero's low swing without its blade (the Ryuenjin's second frame, zryu.py: hansungkee's rising uppercut row)
is his throwing pose; the saber is the straight blade of hansungkee's diving stab (zstab.py, blade panel 8),
turned in steps of 45 degrees as it spins. Each frame of the throw is the pose with the spinning saber
DIST px in front of him (out and back), drawn into his own graphic (as his long combo blades are), so the
throw needs no projectile of its own; his hit box follows the saber (the attack script's offsets).
"""
import os
import numpy as np
from PIL import Image

DIST = [20, 40, 60, 70, 70, 70, 70, 50, 30]     # px in front of him, out and back; (v0.58) a full turn at 70
SPIN = (3, 6)                                    # (v0.58) the frames at the far point (a full turn: 3, 0, 1, 2 x 45
                                                 # degrees), which ztech's TechTick plays SPIN_LOOPS more times
SPIN_LOOPS = 2
SABER_DY = -6                                    # the saber's centre: px from his origin (up is negative)
POSE = 1                                         # zryu.frames() index: the low swing


def blade():
    import zstab, zryu
    im = np.array(Image.open(os.path.join(zstab.ART, 'hsk.png')).convert('RGB')).astype(int)
    b = zstab.panel(im, 8, zryu.BLADE, keep_unknown=True)
    ys, xs = np.nonzero(b)
    return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def turned(b, k):
    """the blade turned by k * 45 degrees, on a square canvas (nearest neighbour keeps its colours)"""
    n = max(b.shape) + 4
    can = np.zeros((n, n), np.uint8)
    y0, x0 = (n - b.shape[0]) // 2, (n - b.shape[1]) // 2
    can[y0:y0 + b.shape[0], x0:x0 + b.shape[1]] = b
    r = np.array(Image.fromarray(can).rotate(-45 * k, resample=Image.NEAREST))
    ys, xs = np.nonzero(r)
    return r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


# (v0.58) flashier, as the MMX3 mod's Acid Burst throw (its saber a tight ring of the spin's arcs): round
# the spinning blade a glowing ring, a solid crescent trailing each tip (RING_SPAN degrees behind it, as it
# turns), and a white hub
RING_SPAN = 140
HUB_R = 3


def ring(can, cx, cy, k, R):
    """the ring round the saber's centre (cx, cy), its tips at k * 45 degrees (clockwise from up), radius R"""
    import math
    H, W = can.shape
    for tip in (90 - 45 * k, 270 - 45 * k):         # (maths angles, up = 90; it turns clockwise)
        for y in range(int(cy - R - 3), int(cy + R + 4)):
            for x in range(int(cx - R - 3), int(cx + R + 4)):
                if not (0 <= y < H and 0 <= x < W) or can[y, x]: continue
                dx, dy = x - cx, y - cy; r = math.hypot(dx, dy)
                a = math.degrees(math.atan2(-dy, dx))
                t = ((a - tip) % 360) / RING_SPAN         # 0 at the tip, 1 at the trail's end (behind it)
                if t > 1: continue
                rout = R + 2 - 2 * t; rin = R - 9 + 8 * t ** 0.7
                if not (rin <= r <= rout): continue
                can[y, x] = 13 if (r >= rout - 1.6 and t < 0.5) else (12 if t < 0.7 else 5)
    for y in range(int(cy - HUB_R), int(cy + HUB_R + 1)):
        for x in range(int(cx - HUB_R), int(cx + HUB_R + 1)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= HUB_R * HUB_R and 0 <= y < H and 0 <= x < W and not can[y, x]:
                can[y, x] = 13


def frames():
    """-> list of index images on a 160x160 canvas, Zero's origin at (100, 100), facing left"""
    import zryu
    pose = zryu.frames()[POSE]
    b = blade()
    R = max(b.shape) // 2
    out = []
    for i, dist in enumerate(DIST):
        s = turned(b, i % 4)
        can = pose.copy()
        cy = 100 + SABER_DY - s.shape[0] // 2
        cx = 100 - dist - s.shape[1] // 2           # in front: to his left as stored
        reg = can[cy:cy + s.shape[0], cx:cx + s.shape[1]]
        m = (s > 0) & (reg == 0); reg[m] = s[m]
        ring(can, 100 - dist, 100 + SABER_DY, i % 4, R)
        out.append(can)
    return out


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import zryu, zcombo
    fr = frames()
    for f in fr: print(zcombo.pack(f)[:3])
    S = np.concatenate([f[50:125, 15:130] for f in fr], axis=1)
    Image.fromarray(zryu.PAL[S]).resize((S.shape[1] * 2, S.shape[0] * 2), Image.NEAREST).save('/tmp/throw_frames.png')
