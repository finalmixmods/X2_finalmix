"""Helpers for Zero's sprite data in MMX2_Coop (bank B3 tables)."""
import numpy as np

def L(b, a):
    return ((b & 0x7F) * 0x8000) + (a & 0x7FFF)

class Rom:
    def __init__(self, path):
        self.d = bytearray(open(path, 'rb').read())
        self.path = path

    def b(self, bank, a, n=1):
        o = L(bank, a); return self.d[o:o + n]

    def w(self, bank, a):
        o = L(bank, a); return self.d[o] | self.d[o + 1] << 8

    def l(self, bank, a):
        o = L(bank, a); return self.d[o] | self.d[o + 1] << 8 | self.d[o + 2] << 16

    # table bases (patched copies may move these)
    FRM, DMA, LAY = (0xB3, 0x9D55), (0xB3, 0x9DC6), (0xB3, 0xA41F)

    def gfx_of(self, frame):
        return self.b(*self.FRM[:1], self.FRM[1] + frame)[0]

    def dma_list(self, g):
        p = self.w(0xB3, self.DMA[1] + 2 * g)
        out = []
        while True:
            e = self.b(0xB3, p, 6)
            n, src, vram = e[0], e[1] | e[2] << 8 | e[3] << 16, e[4] | e[5] << 8
            out.append((n, src, vram & 0x7FFF))
            p += 6
            if vram & 0x8000 or n == 0:
                break
        return out

    def layout(self, g):
        p = self.l(0xB3, self.LAY[1] + 3 * g)
        n = self.b(p >> 16, p & 0xFFFF)[0]
        raw = self.b(p >> 16, (p & 0xFFFF) + 1, 4 * n)
        ents = []
        for i in range(n):
            a, x, y, t = raw[4 * i:4 * i + 4]
            ents.append((a, x - 256 if x > 127 else x, y - 256 if y > 127 else y, t))
        return ents

    def vram_tiles(self, g):
        """Return dict tile_number -> 8x8 index array, for the tiles a graphic uploads."""
        tiles = {}
        for n, src, vram in self.dma_list(g):
            data = self.b(src >> 16, src & 0xFFFF, n * 16)
            base = (vram - 0x6000) // 16  # word address -> tile number
            for k in range(len(data) // 32):
                tiles[base + k] = decode_tile(data[32 * k:32 * k + 32])
        return tiles


def decode_tile(b):
    t = np.zeros((8, 8), np.uint8)
    for y in range(8):
        p0, p1, p2, p3 = b[2 * y], b[2 * y + 1], b[16 + 2 * y], b[16 + 2 * y + 1]
        for x in range(8):
            s = 7 - x
            t[y, x] = ((p0 >> s) & 1) | ((p1 >> s) & 1) << 1 | ((p2 >> s) & 1) << 2 | ((p3 >> s) & 1) << 3
    return t


def encode_tile(t):
    b = bytearray(32)
    for y in range(8):
        for x in range(8):
            v = int(t[y, x]); s = 7 - x
            b[2 * y] |= (v & 1) << s
            b[2 * y + 1] |= ((v >> 1) & 1) << s
            b[16 + 2 * y] |= ((v >> 2) & 1) << s
            b[16 + 2 * y + 1] |= ((v >> 3) & 1) << s
    return bytes(b)


def render(layout, tiles, size=96, origin=(48, 64)):
    """Compose index image (0 = transparent). Later entries are drawn under earlier ones."""
    img = np.zeros((size, size), np.uint8)
    for a, x, y, t in reversed(layout):
        big = a & 0x20
        parts = [(0, 0, t), (8, 0, t + 1), (0, 8, t + 16), (8, 8, t + 17)] if big else [(0, 0, t)]
        w = 16 if big else 8
        block = np.zeros((w, w), np.uint8)
        for dx, dy, tn in parts:
            if tn in tiles:
                block[dy:dy + 8, dx:dx + 8] = tiles[tn]
        if a & 0x40: block = block[:, ::-1]
        if a & 0x80: block = block[::-1, :]
        X, Y = origin[0] + x, origin[1] + y
        m = block > 0
        img[Y:Y + w, X:X + w][m] = block[m]
    return img
