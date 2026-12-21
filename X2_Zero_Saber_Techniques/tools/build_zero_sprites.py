"""Zero's new sprites for MMX2_Coop: double-jump somersault, riding the Ride Chaser and Ride Armor,
and the 3-hit combo with Mega Man X5's swings (zcombo.py).

Usage: python3 build_zero_sprites.py in.sfc out.sfc [spin_ticks]

Graphics
  * Somersault: 9 frames cut from hansungkee's "Zero X3 Expanded" sheet (body only), mirrored
    to turn the way Zero faces.
  * Ride Chaser: 6 rider poses cut from Kensuyjin33's Zero sheet (Zero on the purple Ride Chaser).
    Only Zero's own pixels are kept (his palette); the bike is the game's own object and is drawn
    under him. Each pose is placed where its bike lines up with the game's bike frame (measured from
    the game's sprite list: art/ride_align.json).
  All are remapped to Zero's palette and split into at most 7 16x16 + 9 8x8 pieces (the VRAM rows
  Zero's frames use). Tiles go to bank BC, piece layouts to bank B3 (the Cx4 reads them; bank byte
  in its numbering, $33).

Tables
  Zero's per-graphic tables (tile uploads, layout, alternates) are moved from B3:9DC6.. to the end
  of bank B3 and extended with the new graphic IDs; the 12 readers are repointed.

Code
  B3:8D07  double jump fires -> StartSpin (spin counter on)
  B3:80EB  every frame, per Zero (JSR $8C95 -> ZHook): picks the graphic to force, if any:
             riding the Ride Chaser (state $2C, bike in slot 7E0CC8 with sprite set $22):
               the rider pose for the bike's frame;
             else the somersault while its counter runs and Zero is rising/falling.
           An attack (7F9720 != 0) always wins. The pick goes in the mod's own graphic override
           7F9723, with a graphics reload when it changes (7E0A7C, frame bit 7).
  B3:8149  the mod cleared the override every frame when no attack ran -> ZKeep keeps ours.
RAM: 7F9DF0/1 spin counter, 7F9DF2/3 forced graphic, per player (index = (7F9731-1)&1).
"""
import json
import os
import sys
import numpy as np
from PIL import Image
import zgfx
import zcombo
import zcharge
import zbuster
import zbike2
import zgiga
import zryu
import ztech
import zstab
import zthrow
import zmoves
from asm65 import Asm

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'art') if os.path.isdir(os.path.join(HERE, '..', 'art')) else os.path.join(HERE, 'art')
SRC, DST = sys.argv[1], sys.argv[2]
TICKS = int(sys.argv[3]) if len(sys.argv) > 3 else 3

R = zgfx.Rom(SRC)
d = R.d
off = zgfx.L
B3, BC = 0xB3, 0xBC
ZPAL = [None, (104, 48, 24), (240, 204, 24), (176, 112, 0), (96, 180, 240), (48, 164, 48), (24, 88, 176),
        (240, 48, 0), (160, 48, 8), (96, 96, 96), (248, 180, 128), (184, 96, 72), (72, 228, 72),
        (248, 244, 216), (160, 164, 160), (32, 24, 24)]


def put(bank, addr, data):
    o = off(bank, addr); d[o:o + len(data)] = bytes(data)


def free_check(bank, addr, n):
    o = off(bank, addr)
    assert all(c == 0xFF for c in d[o:o + n]), f'not free at {bank:02X}:{addr:04X}'


# ================================================================ art: somersault
def spin_frames():
    im = np.array(Image.open(os.path.join(ART, 'hsk.png')).convert('RGB')).astype(int)
    row = im[560:648, 0:745]
    BG = [(71, 0, 71), (132, 21, 132), (180, 64, 180)]
    inner = np.all(row == (132, 21, 132), axis=2)
    cols = np.where(inner.any(axis=0))[0]
    groups, s, p = [], cols[0], cols[0]
    for c in cols[1:]:
        if c != p + 1:
            groups.append((s, p)); s = c
        p = c
    groups.append((s, p))
    rows_in = np.where(inner.any(axis=1))[0]
    ry0, ry1 = rows_in.min(), rows_in.max()
    CMAP = {(24, 24, 24): 15, (96, 32, 0): 1, (160, 32, 0): 8, (224, 32, 0): 7, (160, 96, 0): 3,
            (224, 192, 0): 2, (224, 224, 192): 13, (160, 160, 160): 14, (96, 96, 96): 9, (0, 64, 160): 6,
            (96, 160, 224): 4, (160, 96, 64): 11, (224, 160, 128): 10, (64, 224, 64): 12, (96, 224, 96): 12,
            (32, 160, 32): 5, (64, 160, 64): 5, (64, 192, 64): 5}
    out = []
    for a, b in groups:
        sub = row[ry0 - 6:ry1 + 7, a - 6:b + 7]
        idx = np.zeros(sub.shape[:2], np.uint8)
        for y in range(sub.shape[0]):
            for x in range(sub.shape[1]):
                c = tuple(sub[y, x])
                if c not in BG:
                    idx[y, x] = CMAP[c]
        ys, xs = np.where(idx > 0)
        img = np.ascontiguousarray(idx[ys.min():ys.max() + 1, xs.min():xs.max() + 1][:, ::-1])
        H, W = img.shape
        out.append((img, 0 - W // 2, -7 - H // 2))      # centred on his jump pose's body
    assert len(out) == 9
    return out


# ================================================================ art: Ride Chaser rider
def ride_frames():
    im = np.array(Image.open(os.path.join(ART, 'kensuyjin33.png')).convert('RGB')).astype(int)
    bg = (0, 126, 130)
    reg = im[1655:1716, 0:594]
    fg = ~np.all(reg == bg, axis=2)
    cols = np.where(fg.any(axis=0))[0]
    groups, prev = [], None
    for c in cols:
        if prev is None or c > prev + 2: groups.append([c, c])
        else: groups[-1][1] = c
        prev = c
    al = json.load(open(os.path.join(ART, 'ride_align.json')))
    zp = np.array([(0, 0, 0)] + [c for c in ZPAL[1:]])
    out = []
    for pi, (a, b) in enumerate(groups):
        sub = reg[:, a:b + 1]; m = fg[:, a:b + 1]
        ys = np.where(m.any(axis=1))[0]
        sub = sub[ys.min():ys.max() + 1]; m = m[ys.min():ys.max() + 1]
        dist = np.abs(sub[:, :, None, :] - zp[None, None, 1:, :]).max(axis=3)
        zm = m & (dist.min(axis=2) <= 8)
        idx = np.where(zm, dist.argmin(axis=2) + 1, 0).astype(np.uint8)
        ys, xs = np.nonzero(idx)
        y0, x0 = ys.min(), xs.min()
        img = idx[y0:ys.max() + 1, x0:xs.max() + 1]
        dx, dy = al[str(pi)]                 # pose top-left relative to the player's origin (facing right)
        left = dx + int(x0); W = img.shape[1]
        # Zero's layouts face left; the game mirrors them around his origin when he faces right
        # (as for the somersault). Mirror the pose and its offset so the right-facing draw matches.
        out.append((np.ascontiguousarray(img[:, ::-1]), -(left + W), dy + int(y0)))
    assert len(out) == 6
    return out


def cut(img, max_big=7, max_small=9):
    """Greedy cover of non-zero pixels with 16x16 then 8x8 blocks."""
    H, W = img.shape
    pad = np.zeros((H + 32, W + 32), np.uint8)
    pad[16:16 + H, 16:16 + W] = img
    need = pad > 0
    big, small = [], []
    for _ in range(max_big):
        best = None
        for y in range(0, H + 17):
            for x in range(0, W + 17):
                g = need[y:y + 16, x:x + 16].sum()
                if best is None or g > best[0]: best = (g, x, y)
        if best[0] < 24: break
        _, x, y = best
        big.append((x, y)); need[y:y + 16, x:x + 16] = False
    while need.any():
        best = None
        for y in range(0, H + 25):
            for x in range(0, W + 25):
                g = need[y:y + 8, x:x + 8].sum()
                if best is None or g > best[0]: best = (g, x, y)
        _, x, y = best
        small.append((x, y)); need[y:y + 8, x:x + 8] = False
    assert len(small) <= max_small, (len(big), len(small))
    return pad, big, small


def encode(img, left, top):
    pad, big, small = cut(img)
    row0, row1, row2, ents = bytearray(), bytearray(), bytearray(), []
    for k, (x, y) in enumerate(big):
        blk = pad[y:y + 16, x:x + 16]
        row0 += zgfx.encode_tile(blk[0:8, 0:8]) + zgfx.encode_tile(blk[0:8, 8:16])
        row1 += zgfx.encode_tile(blk[8:16, 0:8]) + zgfx.encode_tile(blk[8:16, 8:16])
        ents.append((0x20, x - 16 + left, y - 16 + top, 2 * k))
    for k, (x, y) in enumerate(small):
        row2 += zgfx.encode_tile(pad[y:y + 8, x:x + 8])
        ents.append((0x00, x - 16 + left, y - 16 + top, 0x20 + k))
    for _, x, y, _ in ents:
        assert -128 <= x <= 127 and -128 <= y <= 127
    return row0, row1, row2, ents, len(big), len(small)


# ================================================================ art: Ride Armor rider (head and shoulders)
def armor_frames():
    """5 poses from Kensuyjin33's sheet and, per rider frame 00-1F, which pose and where (art/armor_align.json:
    [pose, left, top] of the pose's box relative to the player's origin, facing right; measured against X's
    rider in the same frame)."""
    im = np.array(Image.open(os.path.join(ART, 'kensuyjin33.png')).convert('RGB')).astype(int)
    bg = (0, 126, 130)
    reg = im[1595:1650, 300:500]
    fg = ~np.all(reg == bg, axis=2)
    cols = np.where(fg.any(axis=0))[0]
    groups, prev = [], None
    for c in cols:
        if prev is None or c > prev + 2: groups.append([c, c])
        else: groups[-1][1] = c
        prev = c
    zp = np.array([c for c in ZPAL[1:]])
    poses = []
    for a, b in groups:
        if a + 300 < 330:
            continue                      # (the standing Zero at the left belongs to the row above)
        sub = reg[:, a:b + 1]; m = fg[:, a:b + 1]
        ys = np.where(m.any(axis=1))[0]
        sub = sub[ys.min():ys.max() + 1]; m = m[ys.min():ys.max() + 1]
        dist = np.abs(sub[:, :, None, :] - zp[None, None, :, :]).max(axis=3)
        idx = np.where(m & (dist.min(axis=2) <= 8), dist.argmin(axis=2) + 1, 0).astype(np.uint8)
        poses.append(np.ascontiguousarray(idx[:, ::-1]))      # stored facing left, like all of Zero's art
    assert len(poses) == 5
    al = json.load(open(os.path.join(ART, 'armor_align.json')))
    frames = {}
    for f, (pi, dx, dy) in al.items():
        W = poses[pi].shape[1]
        frames[int(f)] = (pi, -(dx + W), dy)                   # mirrored box
    return poses, frames


SPIN = spin_frames()
RIDE = ride_frames()
APOSES, AFRAMES = armor_frames()

# graphics: (tile blob index, layout) ; tile blobs are uploaded once per graphic
tile_sets = []     # (row0, row1, row2)
graphics = []      # (tile_set_index, entries)
def add_tiles(img):
    r0, r1, r2, ents, nb, ns = encode(img, 0, 0)
    tile_sets.append((r0, r1, r2)); return len(tile_sets) - 1, ents, nb, ns
def shifted(ents, l, t):
    out = []
    for at, x, y, tn in ents:
        assert -128 <= x + l <= 127 and -128 <= y + t <= 127
        out.append((at, x + l, y + t, tn))
    return out
for i, (img, l, t) in enumerate(SPIN + RIDE):
    ti, ents, nb, ns = add_tiles(img)
    graphics.append((ti, shifted(ents, l, t)))
    print(f'{"spin" if i < 9 else "ride"} {i if i < 9 else i - 9}: {img.shape[1]}x{img.shape[0]}  {nb} big + {ns} small')
pose_tiles = []
for pi, img in enumerate(APOSES):
    ti, ents, nb, ns = add_tiles(img); pose_tiles.append((ti, ents))
    print(f'armor pose {pi}: {img.shape[1]}x{img.shape[0]}  {nb} big + {ns} small')
armor_gfx_of = {}          # (pose, l, t) -> index in graphics
AFRAME_G = {}
for f, (pi, l, t) in sorted(AFRAMES.items()):
    key = (pi, l, t)
    if key not in armor_gfx_of:
        ti, ents = pose_tiles[pi]
        armor_gfx_of[key] = len(graphics); graphics.append((ti, shifted(ents, l, t)))
    AFRAME_G[f] = armor_gfx_of[key]
N_ART = len(graphics)
# the 3-hit combo with X5's swings (zcombo.py): whole frames, own upload lists
COMBO = zcombo.frames(R, zgfx.render)
N_COMBO = len(COMBO)
CHARGE_LISTS = zcharge.prepare(R)       # the wave drawings' upload lists, read before the tables move
for at, g, vram, ents in COMBO:
    graphics.append((('combo', len(graphics)), ents))
# the yellow blast from the buster (zbuster.py): a new wind-up graphic, and Zero's body in $75-$7C
# replaced around the blast's own tiles (read now, before the tables move)
BUSTER = zbuster.prepare(R, zgfx)
N_BUSTER = len(graphics)
graphics.append((('buster', 'windup'), BUSTER['windup'][1]))
# Zero's G. Crush: the ground punch (zgiga.py), 9 whole frames with their own uploads
GIGA = []
for img in zgiga.frames():
    ok, nt, ne, res = zcombo.pack(img); assert ok, (nt, ne)
    GIGA.append(zcombo.emit(img, res))
N_GIGA = len(graphics)
for k, (vram, ents) in enumerate(GIGA):
    graphics.append((('giga', k), ents))
# (v0.56) Zero's Ryuenjin (zryu.py): 8 whole frames with their own uploads, within 40 tiles
RYU = []
for img in zryu.frames():
    ok, nt, ne, res = zcombo.pack(img, max_tiles=zryu.MAX_TILES); assert ok, (nt, ne)
    RYU.append(zcombo.emit(img, res))
    assert max(RYU[-1][0]) < zryu.MAX_TILES
N_RYU = len(graphics)
for k, (vram, ents) in enumerate(RYU):
    graphics.append((('ryu', k), ents))
# (v0.57) the diving stab and the ground stab (zstab.py, SABER style): 6 whole frames with their own uploads
STAB = []
for img in zstab.frames()[:5]:      # (v0.58: the ground stab's back hit (S2) is no move's any more)
    ok, nt, ne, res = zcombo.pack(img); assert ok, (nt, ne)
    STAB.append(zcombo.emit(img, res))
N_STAB = len(graphics)
for k, (vram, ents) in enumerate(STAB):
    graphics.append((('stab', k), ents))
# (v0.57) the saber throw (zthrow.py): 9 whole frames, the spinning saber drawn into his graphic
THROW = []
for img in zthrow.frames():
    ok, nt, ne, res = zcombo.pack(img); assert ok, (nt, ne)
    THROW.append(zcombo.emit(img, res))
N_THROW = len(graphics)
for k, (vram, ents) in enumerate(THROW):
    graphics.append((('throw', k), ents))
# (v0.58) Speed Burner's fire sword (zryu.sword_frames: the uppercut's poses with the blade, within its 40
# tiles)
SWORD = []
for img in zryu.sword_frames():
    ok, nt, ne, res = zcombo.pack(img, max_tiles=zryu.MAX_TILES); assert ok, (nt, ne)
    SWORD.append(zcombo.emit(img, res))
    assert max(SWORD[-1][0]) < zryu.MAX_TILES
N_SWORD = len(graphics)
for k, (vram, ents) in enumerate(SWORD):
    graphics.append((('sword', k), ents))
# (v0.58) Strike Chain's lightning, Bubble Splash's big swing (zmoves.py)
BOLT, SWING = [], []
for FR, imgs in ((BOLT, zmoves.bolt_frames()), (SWING, zmoves.swing_frames(R, zgfx.render))):
    for img in imgs:
        ok, nt, ne, res = zcombo.pack(img); assert ok, (nt, ne)
        FR.append(zcombo.emit(img, res))
N_BOLT = len(graphics)
for k, (vram, ents) in enumerate(BOLT):
    graphics.append((('bolt', k), ents))
N_SWING = len(graphics)
for k, (vram, ents) in enumerate(SWING):
    graphics.append((('swing', k), ents))
# (v0.58) Spin Wheel's punch combo (zmoves.punch_frames)
PUNCH = []
for img in zmoves.punch_frames():
    ok, nt, ne, res = zcombo.pack(img); assert ok, (nt, ne)
    PUNCH.append(zcombo.emit(img, res))
N_PUNCH = len(graphics)
for k, (vram, ents) in enumerate(PUNCH):
    graphics.append((('punch', k), ents))
# (v0.58) Magnet Mine's dashing slash with its big saber (zmoves.dash_frames: a wider canvas, origin x 128)
DASH = []
for img in zmoves.dash_frames():
    ok, nt, ne, res = zcombo.pack(img); assert ok, (nt, ne)
    DASH.append(zcombo.emit(img, res, org=(zmoves.DASH_OX, 100)))
N_DASH = len(graphics)
for k, (vram, ents) in enumerate(DASH):
    graphics.append((('dash', k), ents))
# (v0.58) Zero holding Silk Shot's charged block (zbuster.silk_frame): one whole frame, its own uploads;
# last, so the numbers before it stay as they were (it takes the last free one)
_ok, _nt, _ne, _res = zcombo.pack(zbuster.silk_frame()); assert _ok, (_nt, _ne)
SILK_G = zcombo.emit(zbuster.silk_frame(), _res)
N_SILK = len(graphics)
graphics.append((('silkhold', 0), SILK_G[1]))
print(f'{len(graphics)} new graphics ({len(COMBO)} combo), {len(tile_sets)} tile sets')

# ================================================================ bank BC: tiles, then layouts (Cx4 reads them)
ptr = 0x8000
tile_dma = []
for blobs3 in tile_sets:
    srcs = []
    for blob in blobs3:
        if blob:
            free_check(BC, ptr, len(blob)); put(BC, ptr, blob)
            srcs.append((len(blob) // 16, ptr)); ptr += len(blob)
        else:
            srcs.append((0, None))
    tile_dma.append(srcs)
# combo tiles: bank BD (free), one upload per frame (tiles 0..n-1 to VRAM $6000)
combo_dma = {}
cptr, cbank = 0x8000, 0xBD
# then: BE, BF after the yellow wave's tiles (BF:8000), the free ends of BB and BA
CMORE = [(0xBE, 0x8000), (zcharge.TILES_BANK, 0x8200), (0xBB, 0x9800), (0xBA, 0xC100), (0xBC, 0xE000), (0xB1, 0xCA60)]   # (v0.58: BC:E000 on, past the layouts: checked below; B1:CA53-F000 was blank in the whole build)
def cput(blob):
    global cptr, cbank
    if cptr + len(blob) > 0x10000:
        cbank, cptr = CMORE.pop(0)
    o = off(cbank, cptr); assert all(c == 0xFF for c in d[o:o + len(blob)])
    d[o:o + len(blob)] = blob
    a = (cbank, cptr); cptr += len(blob); return a
for (at, g, vram, ents), (key, _) in zip(COMBO, graphics[N_ART:]):
    n = max(vram) + 1
    blob = b''.join(zgfx.encode_tile(vram.get(t, np.zeros((8, 8), np.uint8))) for t in range(n))
    bk, ad = cput(blob)
    combo_dma[key] = [(len(blob) // 16, ad, bk, 0x6000)]
vram_w = BUSTER['windup'][0]
blob = b''.join(zgfx.encode_tile(vram_w.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram_w) + 1))
bk, ad = cput(blob)
combo_dma[('buster', 'windup')] = [(len(blob) // 16, ad, bk, 0x6000)]
BLAST_UP = {}
for g, (vram_b, ents_b) in BUSTER['blast'].items():
    blob = b''.join(zgfx.encode_tile(vram_b.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram_b) + 1))
    BLAST_UP[g] = (len(blob) // 16,) + cput(blob)
for k, (vram, ents) in enumerate(GIGA):
    blob = b''.join(zgfx.encode_tile(vram.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram) + 1))
    bk, ad = cput(blob)
    combo_dma[('giga', k)] = [(len(blob) // 16, ad, bk, 0x6000)]
for k, (vram, ents) in enumerate(RYU):
    blob = b''.join(zgfx.encode_tile(vram.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram) + 1))
    bk, ad = cput(blob)
    combo_dma[('ryu', k)] = [(len(blob) // 16, ad, bk, 0x6000)]
for k, (vram, ents) in enumerate(STAB):
    blob = b''.join(zgfx.encode_tile(vram.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram) + 1))
    bk, ad = cput(blob)
    combo_dma[('stab', k)] = [(len(blob) // 16, ad, bk, 0x6000)]
for k, (vram, ents) in enumerate(THROW):
    blob = b''.join(zgfx.encode_tile(vram.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram) + 1))
    bk, ad = cput(blob)
    combo_dma[('throw', k)] = [(len(blob) // 16, ad, bk, 0x6000)]
for nm, FR in (('silkhold', [SILK_G]), ('sword', SWORD), ('bolt', BOLT), ('swing', SWING), ('punch', PUNCH), ('dash', DASH)):
    for k, (vram, ents) in enumerate(FR):
        blob = b''.join(zgfx.encode_tile(vram.get(t, np.zeros((8, 8), np.uint8))) for t in range(max(vram) + 1))
        bk, ad = cput(blob)
        combo_dma[(nm, k)] = [(len(blob) // 16, ad, bk, 0x6000)]
print(f'combo tiles: up to {cbank:02X}:{cptr:04X}')
lay_addr = []
for ti, ents in graphics:
    lay = bytearray([len(ents)])
    for at, x, y, tn in ents:
        lay += bytes([at, x & 0xFF, y & 0xFF, tn])
    free_check(BC, ptr, len(lay)); put(BC, ptr, lay)
    lay_addr.append(ptr); ptr += len(lay)
BLAST_LAY = {}
for g, (vram_b, ents_b) in BUSTER['blast'].items():
    lay = bytearray([len(ents_b)])
    for at, x, y, tn in ents_b:
        lay += bytes([at, x & 0xFF, y & 0xFF, tn])
    free_check(BC, ptr, len(lay)); put(BC, ptr, lay); BLAST_LAY[g] = ptr; ptr += len(lay)
print(f'bank BC used: {ptr - 0x8000:#x} bytes')
assert ptr <= 0xE000, 'the layouts run into the tiles at BC:E000 (CMORE)'

# ================================================================ bank B3: moved tables (end of the bank)
N_OLD = 0xA1
# graphic numbers: new ones from $A1 up to $FE ($FF = none); past that (v0.57) numbers of the base's old
# combo frames, which no script, frame map or code uses any more since zcombo's frames replaced them
RECYCLE = [0x46, 0x47, 0x48, 0x49, 0x4A, 0x4B, 0x4C, 0x4D, 0x4E, 0x4F]
# (v0.58) more of the base's old numbers that no frame map or script uses (5B, 60, 62 and 69 left out: they
# turned up in $7F9DF2-4 in a fortress stage, as something else, with X as player 1)
RECYCLE += [0x5C, 0x5D, 0x5E, 0x5F, 0x65, 0x66, 0x67, 0x68, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E]
RECYCLE += [0x5B, 0x60, 0x62, 0x69]     # (only seen in $7F9DF2-4 with X as player 1: not his graphic numbers)
NEW_IDS, _nx = [], N_OLD
for _ in graphics:
    if _nx <= 0xFE: NEW_IDS.append(_nx); _nx += 1
    else: NEW_IDS.append(RECYCLE.pop(0))
SPIN_IDS, RIDE_IDS = NEW_IDS[:9], NEW_IDS[9:15]
N_NEW = max(NEW_IDS) + 1
assert N_NEW <= 0xFF
base = 0xEF40                      # free to the end of the bank (B3:EF2B-FFFF)
free_check(B3, base, 0x10C0)
cur = base

def alloc(n):
    global cur
    a = cur; cur += n; return a

T_DMA, T_ALTDMA, T_9F08 = alloc(2 * N_NEW), alloc(2 * N_NEW), alloc(2 * N_NEW)
T_GRP, T_LAY, T_ALTLAY, T_FRM = alloc(N_NEW), alloc(3 * N_NEW), alloc(3 * N_NEW), alloc(0x80)
# (v0.57) the stab frames' upload lists (B3:9D55-A22C below is full): 6 bytes each, after the tables
T_STABLISTS = alloc(6 * (len(STAB) + len(THROW)))      # (and the throw's)
TABLES_END = cur
old = lambda a, n: bytes(R.b(B3, a, n))
put(B3, T_DMA, old(0x9DC6, 2 * N_OLD)); put(B3, T_ALTDMA, old(0xA2DD, 2 * N_OLD))
put(B3, T_9F08, old(0x9F08, 2 * N_OLD)); put(B3, T_GRP, old(0xA23C, N_OLD))
put(B3, T_LAY, old(0xA41F, 3 * N_OLD)); put(B3, T_ALTLAY, old(0xA04A, 3 * N_OLD))
put(B3, T_FRM, old(0x9D55, 0x71) + bytes([0x04] * (0x80 - 0x71)))

# ---- the old tables' place (B3:9D55-A22C) is free now that every reader uses the copies above:
# upload lists, the hook's data and code go there (copied first, overwritten now)
R2, R2_END = 0x9D55, 0xA22D
cur2 = R2
def alloc2(n):
    global cur2
    a = cur2; cur2 += n; assert cur2 <= R2_END, 'B3:9D55-A22C full'; return a
put(B3, R2, b'\xFF' * (R2_END - R2))
zbuster.patch_other(d, off)                 # the jump and wall blasts start with the buster frame
# ((v0.58) before the lists below: it pads the shortened scripts 9 and 11 with $FF, and AAC8 holds lists)

# (v0.58) 6-byte upload lists for the new frames (fire sword, lightning, swing), in free bits of bank B3:
# its end; below the yellow wave's lists (the saber techniques' B3 data stops at ztech.B3_LIMIT); past them
# (zcharge.B3_LISTS ends at FF70); before the graphics tables (EF40); the end of attack 11's script (shortened
# by the build: B3:AAC7 is its $FF, no script starts before AAD7)
ALTDMA_CODE = T_ALTDMA + 2 * N_OLD                  # (v0.58: AltDma, below; then ALT_FREE)
PUNCH_AT = ALTDMA_CODE + 16                          # Spin Wheel's punch script (ztech, 64 bytes), then Silk
                                                     # Shot's circle (attack 20, ztech.SWING_ROOM bytes)
ALT_FREE = (PUNCH_AT, T_ALTDMA + 2 * N_NEW)
XSPOTS = [[0xFFD0, 0x10000], [ztech.B3_LIMIT, 0xFE50], [0xFF70, 0xFF80], [0xEF2B, 0xEF40], [0xAAC8, 0xAAD7],
          [PUNCH_AT + 64 + ztech.SWING_ROOM, ALT_FREE[1]], [0xA25A, 0xA282]]   # (v0.58: past zcharge's
                                                                          # wave layout, before A282's table)
def xlist():
    while XSPOTS[0][0] + 6 > XSPOTS[0][1]: XSPOTS.pop(0)
    a = XSPOTS[0][0]; XSPOTS[0][0] += 6
    free_check(B3, a, 6); return a
list_of_tiles = {}
for ti, srcs in enumerate(tile_dma):
    ents = [(n, src, v) for (n, src), v in zip(srcs, (0x6000, 0x6100, 0x6200)) if n]
    lst = bytearray()
    for k, (n, src, v) in enumerate(ents):
        vv = v | (0x8000 if k == len(ents) - 1 else 0)
        lst += bytes([n, src & 0xFF, src >> 8, BC, vv & 0xFF, vv >> 8])
    a = alloc2(len(lst)); put(B3, a, lst); list_of_tiles[ti] = a
for key, ents_ in combo_dma.items():
    lst = bytearray()
    for k, (n, src, bank, v) in enumerate(ents_):
        vv = v | (0x8000 if k == len(ents_) - 1 else 0)
        lst += bytes([n, src & 0xFF, src >> 8, bank, vv & 0xFF, vv >> 8])
    if key[0] in ('sword', 'bolt', 'swing', 'punch', 'dash'):
        assert len(lst) == 6
        a = xlist()                 # (v0.58) B3:9D55-A22C is full: free ends of bank B3
    elif key[0] in ('stab', 'throw'):
        assert len(lst) == 6
        a = T_STABLISTS + 6 * (key[1] + (len(STAB) if key[0] == 'throw' else 0))
    else:
        a = alloc2(len(lst))
    put(B3, a, lst); list_of_tiles[key] = a
for i, g in enumerate(NEW_IDS):
    ti, _ = graphics[i]
    a = list_of_tiles[ti]
    put(B3, T_DMA + 2 * g, a.to_bytes(2, 'little'))
    if g < N_OLD: put(B3, T_ALTDMA + 2 * g, a.to_bytes(2, 'little'))   # (v0.58: AltDma)
    put(B3, T_9F08 + 2 * g, b'\x00\x00'); put(B3, T_GRP + g, b'\xff')
    put(B3, T_LAY + 3 * g, (lay_addr[i] | ((BC & 0x7F) << 16)).to_bytes(3, 'little'))   # Cx4 bank numbering
    put(B3, T_ALTLAY + 3 * g, b'\x00\x00\x00')

# $75-$7C: Zero's new body + the blast's tiles, one upload each; always the full upload (no follow-on)
for g, (n, bk, ad) in BLAST_UP.items():
    lst = bytes([n, ad & 0xFF, ad >> 8, bk, 0x00, 0x60 | 0x80])
    a_ = alloc2(len(lst)); put(B3, a_, lst)
    put(B3, T_DMA + 2 * g, a_.to_bytes(2, 'little'))
    if g < N_OLD: put(B3, T_ALTDMA + 2 * g, a_.to_bytes(2, 'little'))   # (v0.58: AltDma)
    put(B3, T_GRP + g, b'\xff'); put(B3, T_ALTLAY + 3 * g, b'\x00\x00\x00')
    put(B3, T_LAY + 3 * g, (BLAST_LAY[g] | ((BC & 0x7F) << 16)).to_bytes(3, 'little'))
WINDUP_ID = NEW_IDS[N_BUSTER]
o_ = off(B3, zbuster.SCRIPT7); assert bytes(d[o_:o_ + len(zbuster.OLD_SCRIPT7)]) == zbuster.OLD_SCRIPT7
new7 = zbuster.script7(WINDUP_ID); assert len(new7) <= len(zbuster.OLD_SCRIPT7)
d[o_:o_ + len(zbuster.OLD_SCRIPT7)] = new7 + b'\xff' * (len(zbuster.OLD_SCRIPT7) - len(new7))

def patch_operand(addr, opcode, old_val, new_val, size=2):
    o = off(B3, addr)
    assert d[o] == opcode and int.from_bytes(d[o + 1:o + 1 + size], 'little') == old_val, f'{addr:04X}'
    d[o + 1:o + 1 + size] = new_val.to_bytes(size, 'little')

patch_operand(0x8EE8, 0xBF, 0xB39D55, (B3 << 16) | T_FRM, 3)
patch_operand(0x8DAF, 0xBD, 0x9DC6, T_DMA); patch_operand(0x8E0F, 0xBD, 0x9DC6, T_DMA)
patch_operand(0x8DC1, 0xBD, 0x9F08, T_9F08)
patch_operand(0x8F59, 0xBD, 0xA04A, T_ALTLAY); patch_operand(0x8F61, 0xBD, 0xA04A, T_ALTLAY)
patch_operand(0x8F5C, 0x1D, 0xA04B, T_ALTLAY + 1); patch_operand(0x8F69, 0xBD, 0xA04C, T_ALTLAY + 2)
patch_operand(0x8D61, 0xBD, 0xA23C, T_GRP)
# (v0.58) B3:8DAA (LDA alt list,X; X = 2 * graphic, 16-bit) -> JSR AltDma: graphics from A1 on (the mod's
# own) have the same list either way, so their part of T_ALTDMA (188 bytes) is free for more lists and
# scripts (ALT_FREE)
_o = off(B3, 0x8DAA); assert bytes(d[_o:_o + 3]).hex() == 'bddda2', d[_o:_o + 3].hex()
_ad = Asm((B3 << 16) | ALTDMA_CODE)
_ad.label('AltDma'); _ad.op('CPX.w', 2 * N_OLD); _ad.op('BCS', 'ad_main'); _ad.op('LDA.ax', T_ALTDMA); _ad.op('RTS')
_ad.label('ad_main'); _ad.op('LDA.ax', T_DMA); _ad.op('RTS')
_adc = _ad.build(); assert ALTDMA_CODE + len(_adc) <= ALT_FREE[0]
free_check(B3, ALTDMA_CODE, len(_adc)); put(B3, ALTDMA_CODE, _adc)
d[_o:_o + 3] = bytes([0x20, ALTDMA_CODE & 0xFF, ALTDMA_CODE >> 8])
patch_operand(0x8F71, 0xBD, 0xA41F, T_LAY); patch_operand(0x8F79, 0xBD, 0xA421, T_LAY + 2)

# ---- data for the hook
SEQ = []
for g in SPIN_IDS: SEQ += [g] * TICKS
SEQ.append(0xFF)
BIKE_POSE = {0x00: 0, 0x01: 1, 0x02: 2, 0x0E: 3, 0x12: 3, 0x0F: 4, 0x10: 5, 0x11: 5}
RIDEMAP = [0] * 0x20
for bf, pose in BIKE_POSE.items(): RIDEMAP[bf] = RIDE_IDS[pose]
ARMORMAP = [0] * 0x20
for f, gi in AFRAME_G.items(): ARMORMAP[f] = NEW_IDS[gi]

CNT, CUR, OVR = 0x7F9DF0, 0x7F9DF2, 0x7F9723
# (v0.54) the hook's data and the G. Crush picker live after the tables (B3:9D55-A22C was full)
g = Asm(TABLES_END)
g.label('SEQ'); g.db(SEQ)
g.label('RIDEMAP'); g.db(RIDEMAP)
g.label('ARMORMAP'); g.db(ARMORMAP)
if zbike2.ENABLED:
    # the back bike shows the bike's tilt (a mirror image): Zero in the back gets the driver's riding
    # graphic for it, mirrored (zbike2 Seat gives him the driver's frame for it too, v0.54)
    g.label('RIDEMAP2'); g.db([RIDEMAP[f] for f in zbike2.tables()[0]])
# (v0.57) the G. Crush and Ryuenjin pickers moved to bank B2 (B2:E700, JSL from ZHook): bank B3 had no room
# left for the saber techniques' data
PICK_AT = 0xE700
pk = Asm((0xB2 << 16) | PICK_AT)
zgiga.pick_code(pk, [NEW_IDS[N_GIGA + i] for i in zgiga.SEQ], CNT, far=True)
zryu.pick_code(pk, [NEW_IDS[N_RYU + i] for i in range(len(RYU))], CNT, far=True,
               sword_ids=[NEW_IDS[N_SWORD + i] for i in range(len(SWORD))], tech=ztech.TECH)
zbuster.silk_code(pk, CNT, NEW_IDS[N_SILK])
pkcode = pk.build()
o_ = off(0xB2, PICK_AT); assert all(c == 0xFF for c in d[o_:o_ + len(pkcode)]), 'B2:E700 not free'
d[o_:o_ + len(pkcode)] = pkcode
# (v0.58) the held Silk Shot block a little further forward for Zero (zbuster.silk_code: SilkX)
o_ = off(0x81, 0xA4A1); assert bytes(d[o_:o_ + 5]) == bytes.fromhex('1865058505'), d[o_:o_ + 5].hex()
_h = pk.addr('SilkX'); d[o_:o_ + 5] = bytes([0x22, _h & 0xFF, (_h >> 8) & 0xFF, 0xB2, 0xEA])
print(f'Silk Shot (charged) for Zero: buster poses and block at his buster, B2:{pk.addr("SilkPick") & 0xFFFF:04X}')
print(f'Ryuenjin: graphics {NEW_IDS[N_RYU]:02X}-{NEW_IDS[N_RYU + len(RYU) - 1]:02X}, fire hooks '
      f'{zryu.fire_code(d, off, Asm, NEW_IDS[N_RYU], NEW_IDS[N_RYU + len(RYU) - 1], CNT, CUR, tech=ztech.TECH)} bytes at B2:{zryu.FIRE_AT[1]:04X}')
gcode = g.build()
o_ = off(B3, TABLES_END); assert all(c == 0xFF for c in d[o_:o_ + len(gcode)]), 'B3 after the tables not free'
assert TABLES_END + len(gcode) <= 0xFE50, hex(TABLES_END + len(gcode))     # (the yellow wave's lists)
d[o_:o_ + len(gcode)] = gcode
G_END = TABLES_END + len(gcode)
a = Asm(cur2)

def player_x():
    a.op('LDA.l', 0x7F9731); a.op('DEC'); a.op('AND.b', 0x01); a.op('TAX')

REFRESH = lambda: (a.op('LDA.b', 0xFF), a.op('STA.l', 0x7E0A7C), a.op('LDA.l', 0x7E09EF),
                   a.op('ORA.b', 0x80), a.op('STA.l', 0x7E09EF))

# StartSpin (M=8, X=8, X = player index), from the double jump
a.label('StartSpin')
a.op('LDA.b', 0x01); a.op('STA.lx', 0x7F9596)        # (as replaced)
a.op('LDA.b', 0x01); a.op('STA.lx', CNT)
a.op('RTS')

# ZHook: per frame, per Zero (replaces JSR $8C95)
a.label('ZHook')
a.op('JSR.a', 0x8C95)
a.op('PHP'); a.op('SEP.b', 0x30); a.op('PHY')
player_x()
a.op('LDA.l', 0x7F9720); a.op('BEQ', 'noatk'); a.op('JMP.a', 'quiet')   # an attack owns the override
a.label('noatk')
a.op('JSL.l', pk.addr('GigaPick')); a.op('BCC', 'nogiga'); a.op('JMP.a', 'show')   # G. Crush (zgiga.py)
a.label('nogiga')
a.op('JSL.l', pk.addr('RyuPick')); a.op('BCC', 'noryu'); a.op('JMP.a', 'show')     # Ryuenjin (zryu.py)
a.label('noryu')
a.op('JSL.l', pk.addr('SilkPick')); a.op('BCC', 'nosilk'); a.op('JMP.a', 'show')   # (v0.58) holding Silk Shot's block
a.label('nosilk')
# -- riding? (state $2C: the Ride Chaser, sprite set $22, or the Ride Armor, set $1E, in slot 7E0CC8)
if zbike2.ENABLED:
    a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x2C); a.op('BEQ', 'rider')
    a.op('CMP.b', zbike2.STATE); a.op('BNE', 'spin')               # on the back seat (zbike2.py):
    a.op('LDA.l', 0x7E09D8 + 0x50); a.op('BEQ', 'rider2')          # the rider pose for the back bike's
    a.op('JMP.a', 'stop')                                          # tilt, not while the shooting pose shows ($50)
    a.label('rider2')
    a.op('LDA.l', zbike2.NTILT); a.op('TAY')                       # (the tilt, gun frames read as theirs)
    a.op('LDA.ay', g.addr('RIDEMAP2')); a.op('BNE', 'ride')
    a.op('JMP.a', 'stop')
else:
    a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x2C); a.op('BNE', 'spin')
a.label('rider')
a.op('LDA.l', 0x7E0CC8 + 0x16); a.op('CMP.b', 0x1E); a.op('BEQ', 'armor')
a.op('CMP.b', 0x22); a.op('BNE', 'spin')
# (v0.54) the bike's gun frames (its shooting animation: $19 level, $32 nose up, $31 steep) give the pose
# of their tilt (zbike2 TiltY, Y = the frame & $3F through its NORM). Read & $1F they gave no pose ($19:
# Zero's own frame drawn) or a turning one ($11/$12), so Zero twisted about whenever the bike fired.
a.op('JSL.l', (zbike2.TILTY_AT[0] << 16) | zbike2.TILTY_AT[1])
a.op('LDA.ay', g.addr('RIDEMAP')); a.op('BEQ', 'stop')
a.op('BRA', 'ride')
a.label('armor')                                     # his frame (= the armor's) picks the head pose
a.op('LDA.l', 0x7E09EF); a.op('AND.b', 0x1F); a.op('TAY')
a.op('LDA.ay', g.addr('ARMORMAP')); a.op('BEQ', 'stop')
a.label('ride')
a.op('PHA'); a.op('LDA.b', 0x00); a.op('STA.lx', CNT); a.op('PLA')   # no spin while riding
a.op('BRA', 'show')
# -- the somersault
a.label('spin')
a.op('LDA.lx', CNT); a.op('BEQ', 'off')
a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x06); a.op('BEQ', 'sp_ok')
a.op('CMP.b', 0x08); a.op('BNE', 'stop')
a.label('sp_ok')
a.op('LDA.lx', CNT); a.op('DEC'); a.op('TAY'); a.op('LDA.ay', g.addr('SEQ'))
a.op('CMP.b', 0xFF); a.op('BEQ', 'stop')
a.op('PHA'); a.op('LDA.lx', CNT); a.op('INC'); a.op('STA.lx', CNT); a.op('PLA')
# -- force graphic A
a.label('show')
a.op('CMP.lx', CUR); a.op('BEQ', 'done')
a.op('STA.lx', CUR); a.op('STA.l', OVR); REFRESH()
a.op('BRA', 'done')
# -- nothing forced (was something forced? then hand back and reload)
a.label('off')
a.op('LDA.lx', CUR); a.op('BEQ', 'done')
a.label('stop')
a.op('LDA.b', 0x00); a.op('STA.lx', CNT); a.op('STA.lx', CUR)
a.op('LDA.b', 0xFF); a.op('STA.l', OVR); REFRESH()
a.op('BRA', 'done')
a.label('quiet')
a.op('LDA.b', 0x00); a.op('STA.lx', CNT); a.op('STA.lx', CUR)
a.label('done')
a.op('PLY'); a.op('PLP'); a.op('RTS')

# ZKeep: replaces "LDA #$FF / STA $7F9723" at B3:8149 (every frame without an attack)
a.label('ZKeep')
a.op('PHX'); a.op('PHP'); a.op('SEP.b', 0x30)
player_x()
a.op('LDA.lx', CUR); a.op('BNE', 'zk_set'); a.op('LDA.b', 0xFF)
a.label('zk_set'); a.op('STA.l', OVR)
a.op('PLP'); a.op('PLX'); a.op('RTS')

# Gates: the mod draws and uploads Zero's own graphics only with sprite set 0 (B3:8036, B3:9416) and his
# graphics pointer $31 = $9609 (B3:93F5). In the Ride Armor the game gives the player X's head set ($6A, or
# $6B with his helmet; pointer $9B46), so Zero came out as X's head in his colors. Zero in the armor now counts as Zero there.
a.label('GateSet')                                  # M=8; Z set = draw as Zero
a.op('LDA.l', 0x7E09EE); a.op('BEQ', 'gs_r')
a.op('AND.b', 0xFE); a.op('CMP.b', 0x6A); a.op('BNE', 'gs_r')        # $6A, or $6B with X's helmet
a.op('LDA.l', 0x7E09DA); a.op('CMP.b', 0x2C); a.op('BNE', 'gs_r')
a.op('LDA.l', 0x7E0CC8 + 0x16); a.op('CMP.b', 0x1E); a.op('BNE', 'gs_r')
a.op('LDA.b', 0x00)
a.label('gs_r'); a.op('RTL')
a.label('GatePtr')                                  # M=16, D = player; Z set = Zero's graphics
a.op('LDA.dp', 0x31); a.op('CMP.w', 0x9609); a.op('BEQ', 'gp_r')
a.op('CMP.w', 0x9B46); a.op('BNE', 'gp_r')
a.op('LDA.l', 0x7E0CC8 + 0x16); a.op('AND.w', 0x00FF); a.op('CMP.w', 0x001E)
a.label('gp_r'); a.op('RTL')

# FrameGfx: Zero's frame -> graphic when nothing is forced (B3:8EE8, M=16, X=frame). In the Ride Armor
# the armor's head pose for the frame, so the frame he drops in is right too (the hook runs earlier).
a.label('FrameGfx')
a.op('PHX')
a.op('LDA.l', 0x7E09EE); a.op('AND.w', 0x00FE); a.op('CMP.w', 0x006A); a.op('BNE', 'fg_n')
a.op('LDA.l', 0x7E0CC8 + 0x16); a.op('AND.w', 0x00FF); a.op('CMP.w', 0x001E); a.op('BNE', 'fg_n')
a.op('TXA'); a.op('AND.w', 0x001F); a.op('TAX')
a.op('LDA.lx', (B3 << 16) | g.addr('ARMORMAP')); a.op('AND.w', 0x00FF); a.op('BEQ', 'fg_n')
a.op('PLX'); a.op('RTL')
a.label('fg_n'); a.op('PLX'); a.op('LDA.lx', (B3 << 16) | T_FRM); a.op('RTL')

code = a.build()
_cid = {g: NEW_IDS[N_ART + k] for k, (at, g, _, _) in enumerate(COMBO[:N_COMBO])}
_cid.update({g: _cid[h] for g, h in zcombo.MERGE.items()})          # (v0.58: shared frames)
zcombo.patch_scripts(d, off, _cid)
put(B3, a.origin, code)
cur2 += len(code); assert cur2 <= R2_END, (hex(cur2), hex(R2_END))
_hook = alloc2(len(zcombo.chain_hook(0)))
put(B3, _hook, zcombo.chain_hook(_hook)); zcombo.patch_chain(d, off, _hook)
zcharge.build(d, off, alloc2, put, CHARGE_LISTS, cput)
if zbike2.ENABLED:
    zbike2.build(d, off)                # co-op: two bikes back to back (work in progress, HANDOFF.md)
zcombo.patch_dash(d, off)
# (v0.54) which graphics use the weapon icon's tiles ($28/$29): build_coop_fixes part 15 hides the icon
# while Zero shows one of them and reloads it afterwards
import tempfile
_tmp = tempfile.NamedTemporaryFile(suffix='.sfc', delete=False); _tmp.write(bytes(d)); _tmp.close()
_R = zgfx.Rom(_tmp.name); _R.LAY = (B3, T_LAY); _R.DMA = (B3, T_DMA)
uses = []
for g_ in range(N_NEW):
    t_ = set()
    for a_, x_, y_, tt in _R.layout(g_):
        t_ |= {tt, tt + 1, tt + 16, tt + 17} if a_ & 0x20 else {tt}
    for n_, s_, v_ in _R.dma_list(g_):
        b_ = (v_ - 0x6000) // 16; t_ |= set(range(b_, b_ + (n_ + 1) // 2))     # n in 16-byte units
    uses.append(1 if t_ & {0x28, 0x29} else 0)
os.unlink(_tmp.name)
ub, ua = zgiga.ICON_USES
o_ = off(ub, ua); assert all(c == 0xFF for c in d[o_:o_ + 0x100]), 'B2:C600 not free'
d[o_:o_ + N_NEW] = bytes(uses)
print(f'icon tiles: {sum(uses)} of {N_NEW} graphics use them (table B2:{ua:04X})')
_zt = ztech.build(d, off, [NEW_IDS[N_STAB + i] for i in range(len(STAB))], G_END,
                 [NEW_IDS[N_RYU]] + [NEW_IDS[N_THROW + i] for i in range(len(THROW))],
                 bolt_ids=[NEW_IDS[N_BOLT + i] for i in range(len(BOLT))],
                 swing_ids=[NEW_IDS[N_SWING + i] for i in range(len(SWING))],
                 punch_ids=[NEW_IDS[N_PUNCH + i] for i in range(len(PUNCH))], punch_at=PUNCH_AT,
                 dash_ids=[NEW_IDS[N_DASH + i] for i in range(len(DASH))])               # (v0.57) SABER style: the saber techniques
zgiga.TECHGO[0] = _zt['TechGo'] & 0xFFFF; zgiga.TECHTICK[0] = _zt['TechTick'] & 0xFFFF
print(f"saber techniques: {_zt['size']} bytes at B2:{ztech.CODE_AT[1]:04X}, B3 data {G_END:04X}-{_zt['b3_end']:04X}, stab graphics {NEW_IDS[N_STAB]:02X}-{NEW_IDS[N_STAB + len(STAB) - 1]:02X}, throw {' '.join('%02X' % NEW_IDS[N_THROW + i] for i in range(len(THROW)))}")
print(f'G. Crush: trigger {zgiga.build_trigger(d, off, Asm)} bytes at B2:{zgiga.GO_AT[1]:04X}, pickers B2:{PICK_AT:04X}-{PICK_AT + len(pkcode):04X}, B3 data to {G_END:04X}')               # the dash slash plays out when the dash stops      # level 3 charge with the buster part: the yellow saber wave
print(f'bank B3 tables {base:#06x}-{TABLES_END:#06x}; lists+code {R2:#06x}-{cur2:#06x}; ZHook B3:{a.addr("ZHook"):04X}')

def patch(bank, addr, oldb, new):
    o = off(bank, addr)
    assert bytes(d[o:o + len(oldb)]) == bytes(oldb), f'{bank:02X}:{addr:04X} {d[o:o + len(oldb)].hex()}'
    d[o:o + len(oldb)] = bytes(new) + b'\xEA' * (len(oldb) - len(new))

L = a.addr
patch(B3, 0x80EB, bytes.fromhex('20958c'), [0x20, L('ZHook') & 0xFF, L('ZHook') >> 8])
patch(B3, 0x8D07, bytes.fromhex('a9019f96957f'), [0x20, L('StartSpin') & 0xFF, L('StartSpin') >> 8])
patch(B3, 0x8149, bytes.fromhex('a9ff8f23977f'), [0x20, L('ZKeep') & 0xFF, L('ZKeep') >> 8])
patch(B3, 0x8036, bytes.fromhex('afee097e'), [0x22, L('GateSet') & 0xFF, L('GateSet') >> 8, B3])
patch(B3, 0x9416, bytes.fromhex('afee097e'), [0x22, L('GateSet') & 0xFF, L('GateSet') >> 8, B3])
patch(B3, 0x93F5, bytes.fromhex('a531c90996'), [0x22, L('GatePtr') & 0xFF, L('GatePtr') >> 8, B3])
patch(B3, 0x8EE8, bytes([0xBF]) + ((B3 << 16) | T_FRM).to_bytes(3, 'little'), [0x22, L('FrameGfx') & 0xFF, L('FrameGfx') >> 8, B3])

d[0x7FDC:0x7FE0] = b'\xff\xff\x00\x00'
s = sum(d) & 0xFFFF
d[0x7FDE:0x7FE0] = s.to_bytes(2, 'little')
d[0x7FDC:0x7FDE] = (s ^ 0xFFFF).to_bytes(2, 'little')
open(DST, 'wb').write(d)
print('wrote', DST)
