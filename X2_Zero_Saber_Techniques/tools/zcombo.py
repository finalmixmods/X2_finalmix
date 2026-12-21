"""Zero's 3-hit ground combo with Mega Man X5's saber swings (Hu Ha Ho), for build_zero_sprites.py.

Zero's body in each frame stays the game's own; only the blade changes. For every frame of the
three combo slashes (attack scripts 1, 4 and 5) that shows a blade:
  * the frame is decoded from the ROM, and its blade (the connected areas in the blade colors
    5/12/13 with some green in them) is taken out;
  * an X5 blade is drawn in its place (art/combo_blades.png, one per frame, already in Zero's
    palette; where it goes: art/combo_blades.json). The blades come from the X5 Zero sheet
    (art/x5_zero.png, Slash A/B/C parts; ripped by Random Talking Bush), scaled and
    turned to follow the swing, with the hilt on Zero's fist; tools/combo_dev/ made them (needs scipy; not run by
    the build).
  * the frame is cut into sprite pieces again within Zero's sprite memory: at most 48 tiles
    (VRAM $6000-$62FF, one upload) and 30 pieces.
The new frames get new graphic numbers (the old ones stay, other moves share some of them), and
the three attack scripts are pointed at them.
"""
import json
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'art')
SCRIPTS = {1: 0xA801, 4: 0xA903, 5: 0xA936}     # B3: Zero's attack scripts (5 bytes an entry, $FF ends)
# Where the old blade was drawn over Zero, his body under it was never drawn (in 0x47 the top of his
# helmet). Those pixels come from another of his frames with the same body (identical wherever both
# are drawn), taken only where the old blade was: frame -> donor.
BORROW = {0x47: 0x5E, 0x48: 0x64, 0x49: 0x64, 0x4A: 0x64, 0x5B: 0x64, 0x5E: 0x47, 0x5F: 0x47}


def label8(mask):
    """8-connected components: list of index arrays"""
    seen = np.zeros_like(mask, bool); comps = []
    H, W = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]: continue
        st = [(y0, x0)]; seen[y0, x0] = True; pts = []
        while st:
            y, x = st.pop(); pts.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True; st.append((yy, xx))
        comps.append(tuple(np.array(pts).T))
    return comps


def blade_mask(img):
    bl = np.isin(img, [5, 12, 13]); out = np.zeros_like(bl)
    for c in label8(bl):
        v = img[c]
        if len(v) >= 10 and ((v == 5) | (v == 12)).sum() >= 3: out[c] = True
    return out

def _key(t):
    c=[(t.tobytes(),0),(t[:,::-1].tobytes(),0x40),(t[::-1].tobytes(),0x80),(t[::-1,::-1].tobytes(),0xC0)]
    return min(c)
def pack(img, org=(100,100), max_tiles=48, max_ents=30, max_big=8):
    best=None
    H,W=img.shape
    for oy in range(8):
        for ox in range(8):
            P=8; pad=np.zeros((H+16,W+16),np.uint8); pad[P:P+H,P:P+W]=img
            # cell (r,c) covers pad[oy+8r:..., ox+8c:...]
            R=(H+16-oy)//8; C=(W+16-ox)//8
            cells={}
            for r in range(R):
                for c in range(C):
                    t=pad[oy+8*r:oy+8*r+8, ox+8*c:ox+8*c+8]
                    if t.any(): cells[(r,c)]=t.copy()
            if best is not None and len(cells)>best[0]+12: continue
            # count tile uses
            from collections import Counter
            kc=Counter(_key(t)[0] for t in cells.values())
            used=set(); bigs=[]
            while len(bigs)<max_big:
                cand=None
                for (r,c) in cells:
                    for (r0,c0) in ((r,c),(r-1,c),(r,c-1),(r-1,c-1)):
                        blk=[(r0,c0),(r0,c0+1),(r0+1,c0),(r0+1,c0+1)]
                        if any(b in used for b in blk): continue
                        n=sum(b in cells for b in blk)
                        if n<3: continue
                        # cost: tiles in block that are shared elsewhere can't be dropped -> we still pay 4
                        uniq=sum(1 for b in blk if b in cells and kc[_key(cells[b])[0]]==1)
                        sc=(n,uniq)
                        if cand is None or sc>cand[0]: cand=(sc,(r0,c0),blk)
                if cand is None: break
                bigs.append(cand[1]); used.update(cand[2])
            smalls=[k for k in cells if k not in used]
            # tiles: 4 per big; smalls dedupe, and may reuse a tile inside a big
            bigkeys={}
            for i,(r0,c0) in enumerate(bigs):
                for dr,dc,off in ((0,0,0),(0,1,1),(1,0,16),(1,1,17)):
                    b=(r0+dr,c0+dc)
                    if b in cells:
                        k,_=_key(cells[b]); bigkeys.setdefault(k,(i,off,b))
            sk={}
            for b in smalls:
                k,_=_key(cells[b])
                if k not in bigkeys: sk.setdefault(k,b)
            ntiles=4*len(bigs)+len(sk); nents=len(bigs)+len(smalls)
            score=(ntiles>max_tiles or nents>max_ents, nents+ntiles*0.5)
            if best is None or score<best[1]:
                best=(len(cells),score,(oy,ox,bigs,smalls,cells,bigkeys,sk,ntiles,nents))
    ok=not best[1][0]
    oy,ox,bigs,smalls,cells,bigkeys,sk,ntiles,nents=best[2]
    return ok,ntiles,nents,(oy,ox,bigs,smalls,cells,bigkeys,sk)
def emit(img, res, org=(100,100)):
    """-> tiles (list of 8x8 arrays, index = tile number) and layout entries"""
    oy,ox,bigs,smalls,cells,bigkeys,sk=res
    vram={}; ents=[]
    # bigs: rows 0-1, cols 2i
    for i,(r0,c0) in enumerate(bigs):
        base=2*i
        for dr,dc,off in ((0,0,0),(0,1,1),(1,0,16),(1,1,17)):
            b=(r0+dr,c0+dc); vram[base+off]=cells.get(b,np.zeros((8,8),np.uint8))
        x=ox+8*c0-8-org[0]; y=oy+8*r0-8-org[1]
        ents.append((0x20,x,y,base))
    free=[t for t in range(48) if t not in vram and not (t<32 and t%2==0 and t//2<len(bigs)) ]
    free=[t for t in range(48) if t not in vram and not (t%16<2*len(bigs) and t<32)]
    tile_of={}
    for k,(i,off,b) in bigkeys.items(): tile_of[k]=(2*i+off, cells[b])
    for k,b in sk.items():
        t=free.pop(0); vram[t]=cells[b]; tile_of[k]=(t,cells[b])
    for b in smalls:
        tt=cells[b]; k,_=_key(tt); t,src=tile_of[k]
        # find flip so that flip(src)==tt
        for f,fn in ((0,lambda a:a),(0x40,lambda a:a[:,::-1]),(0x80,lambda a:a[::-1]),(0xC0,lambda a:a[::-1,::-1])):
            if np.array_equal(fn(src),tt): break
        else: raise Exception('flip')
        x=ox+8*b[1]-8-org[0]; y=oy+8*b[0]-8-org[1]
        ents.append((f,x,y,t))
    for a,x,y,t in ents: assert -128<=x<=127 and -128<=y<=127,(x,y)
    return vram, ents


# (v0.58) frames that share another's graphic (number freed for new moves): 68 = 67 and 6A = 69 exactly;
# 4F and 6E, the fades' last steps, as 4E and 6D (52 and 64 pixels apart)
MERGE = {0x68: 0x67, 0x6A: 0x69, 0x4F: 0x4E, 0x6E: 0x6D}


def frames(R, render):
    """-> list of (attack, old graphic, vram tiles {n: 8x8}, layout entries)"""
    meta = json.load(open(os.path.join(ART, 'combo_blades.json')))
    out = []
    for m in meta:
        g = m['graphic']
        if g in MERGE: continue
        img = combo_image(R, render, m)
        ok, nt, ne, res = pack(img)
        assert ok, (hex(g), nt, ne)
        vram, ents = emit(img, res)
        out.append((m['attack'], g, vram, ents))
    return out


def combo_image(R, render, m):
    """the combo frame m (an entry of combo_blades.json, or a graphic number) with its X5 blade: 160x160"""
    meta = json.load(open(os.path.join(ART, 'combo_blades.json')))
    if isinstance(m, int): m = next(e for e in meta if e['graphic'] == m)
    strip = np.array(Image.open(os.path.join(ART, 'combo_blades.png')))
    if True:
        g = m['graphic']
        img = render(R.layout(g), R.vram_tiles(g), 160, (100, 100))
        old = blade_mask(img)
        orig = img.copy()
        img[old] = 0
        if g in BORROW:
            don = render(R.layout(BORROW[g]), R.vram_tiles(BORROW[g]), 160, (100, 100))
            don[blade_mask(don)] = 0
            both = (img > 0) & (don > 0)
            assert (img[both] == don[both]).all(), hex(g)
            grow = np.zeros_like(old)
            grow[1:-1, 1:-1] = old[1:-1, 1:-1] | old[:-2, 1:-1] | old[2:, 1:-1] | old[1:-1, :-2] | old[1:-1, 2:]
            take = grow & (img == 0) & (don > 0)
            img[take] = don[take]
        # the old beam where it runs through his fist (the hilt) stays: blade pixels with his body on
        # both sides (left and right, or above and below, within 3 pixels)
        body = img > 0
        for yy, xx in zip(*np.nonzero(old)):
            if img[yy, xx]: continue
            l = body[yy, max(0, xx - 3):xx].any(); r = body[yy, xx + 1:xx + 4].any()
            u = body[max(0, yy - 3):yy, xx].any(); dn = body[yy + 1:yy + 4, xx].any()
            if (l and r) or (u and dn): img[yy, xx] = orig[yy, xx]
        if m.get('shaft'):   # a short piece of the old saber shaft at the fist joins the new blade to the hilt
            sy_, sx_, rad = m['shaft']
            yy_, xx_ = np.mgrid[:img.shape[0], :img.shape[1]]
            near = old & ((yy_ - sy_ - 100) ** 2 + (xx_ - sx_ - 100) ** 2 <= rad * rad) & (img == 0)
            img[near] = orig[near]
        T = strip[:m['h'], m['sx']:m['sx'] + m['w']]
        y, x = m['y'] + 100, m['x'] + 100
        P = 48; pad = np.pad(img, P); sub = pad[y + P:y + P + m['h'], x + P:x + P + m['w']]
        m_ = (T > 0) & ((sub == 0) | bool(m.get('front')))    # Zero's body is drawn over the blade
        sub[m_] = T[m_]
        img = pad[P:-P, P:-P]
    return img


def patch_scripts(d, off, newid):
    """newid: old graphic -> new graphic. The blade's fading frames (the cancel window, flag 2, after the
    swing) are held 2 frames instead of 1, so the trail lingers as in X5; the next slash, a dash or a jump
    can still cut them short (the window is unchanged)."""
    for at, p in SCRIPTS.items():
        while True:
            o = off(0xB3, p)
            if d[o] == 0xFF: break
            g, dur, fl = d[o], d[o + 1], d[o + 2]
            if g in newid:
                d[o] = newid[g]
                if fl & 2 and dur == 1: d[o + 1] = 2
            p += 5


# After slash 3 the game lets Y start the combo again on the first frame of the cancel window, so
# mashing Y loops the combo with slash 3's trail cut off at once. Y now restarts the combo only from
# this entry of slash 3's script on (byte offset into the script, 5 per entry). $FF = never inside the
# window: slash 3 plays to its end (14 frames after the swing) before Y starts slash 1 again. Dash, jump
# and moving still cancel the trail at once, as before.
RESTART_AT = 0xFF


def chain_hook(addr):
    """code for B3:8447 (M=8): the 'Y after slash 3' check; Z set = don't restart yet"""
    return bytes([
        0xA9, 0x00, 0x8F, 0x39, 0x97, 0x7F,          # LDA #0 / STA $7F9739   (as replaced)
        0xAF, 0x21, 0x97, 0x7F, 0xC9, RESTART_AT,    # LDA $7F9721 / CMP #RESTART_AT
        0x90, 0x05,                                  # BCC wait
        0xAF, 0x2E, 0x97, 0x7F, 0x60,                # LDA $7F972E (Y pressed) / RTS
        0xA9, 0x00, 0x60])                           # wait: LDA #0 / RTS


def patch_chain(d, off, hook):
    o = off(0xB3, 0x8447)
    assert bytes(d[o:o + 12]) == bytes.fromhex('a9008f39977faf2e977ff027'), d[o:o + 12].hex()
    d[o:o + 12] = bytes([0x20, hook & 0xFF, hook >> 8, 0xF0, 0x847A - 0x844C]) + b'\xEA' * 7


# The dash slash (attack 3) was cut off the moment the dash ended (Zero's state $20, the dash's
# stop, or letting go of dash): the attack's keep-going check (B3:8849, attack 3 at B3:88A0) keeps it
# only in states $14 (dashing), below 5 (standing, walking), 6 and 8 (jump, fall). So a quick dash
# slash showed its blade for a frame or two. Now the dash's stop ($20) keeps it too: the swing plays
# out (14 frames) while Zero slides to a stop.
DASH_HOOK = (0xB2, 0xFD40)


def patch_dash(d, off):
    b, a = DASH_HOOK
    o = off(b, a); assert all(c == 0xFF for c in d[o:o + 16])
    code = bytes([0xE0, 0x20, 0x00, 0xD0, 0x03, 0xA2, 0x00, 0x00,     # CPX #$20 / BNE + / LDX #0
                  0xE0, 0x14, 0x00, 0xD0, 0x03, 0xA2, 0x00, 0x00,     # CPX #$14 / BNE + / LDX #0
                  0x6B])                                              # RTL (then CPX #5 / BCC keep)
    d[o:o + len(code)] = code
    o = off(0xB3, 0x88A0)
    assert bytes(d[o:o + 5]) == bytes.fromhex('e01400f011'), d[o:o + 5].hex()
    d[o:o + 5] = bytes([0x22, a & 0xFF, a >> 8, b, 0xEA])
    # and its blade stays a frame longer in each of its four blade drawings (0x56-0x59): 2,2,3,3 ->
    # 3,3,4,4 frames, so the whole dash slash takes 18 frames instead of 14
    p = 0xA8E4                                        # attack 3's script (5 bytes an entry)
    for g, old, new in ((0x55, 2, 2), (0x56, 2, 3), (0x57, 2, 3), (0x58, 3, 4), (0x59, 3, 4), (0x5A, 2, 2)):
        o = off(0xB3, p); assert d[o] == g and d[o + 1] == old, (hex(p), d[o:o + 5].hex())
        d[o + 1] = new; p += 5
