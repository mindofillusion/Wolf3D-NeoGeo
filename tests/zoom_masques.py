"""Contrôler les bornes du masque sur les tables matérielles et les tuiles livrées."""
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

with ZipFile("neogeo.zip") as archive:
    lo = archive.read("000-lo.lo")
assert len(lo) >= 65536
rom = Path("mvs.neo").read_bytes()
p = memoryview(rom)[4096:4096+(2 << 20)]
c = memoryview(rom)[-(64 << 20):]
assert unpack_from("<I", rom, 24)[0] == len(c)


def word(i):
    return unpack_from("<H", p, i)[0]


def row(k, stage, n, x, y):
    group = word(0x7c000+64*k+stage+{2:2, 4:4, 8:6}[n])
    assert group
    base = (word(0x15c00+4*k) << 16) | word(0x15c02+4*k)
    if base >= 0x200000:
        base -= 0x100000
    tile = word(base + 2*group + 32*x + 2*(y>>4))
    attr = word(0x15202 + 4*k)
    assert not (attr & 15)
    tile |= (attr & 0xf0) << 12
    offset = tile*128 + 4*(y & 15)
    def bits(i):
        return c[i] | c[i+1] | c[i+2] | c[i+3]
    return (bits(offset) << 8) | bits(offset+64)


for size in range(128, 257):
    for radius in (48, 64, 80):
        a = (radius*size >> 8)-2
        center = (size-1)*256 + size//2
        assert all(128-radius <= y < 128+radius for y in lo[center-a:center+a])
for size in range(1, 128):
    z = (size-1)*256
    assert all(y == 255 for y in lo[z+size:z+((size+15)&~15)])

count = 0
for k in range(1, 201):
    addr = 0x7c000+64*k
    if not word(addr) & 768:
        for n in (2, 4, 8):
            if word(addr+{2:2, 4:4, 8:6}[n]):
                assert all(row(k, 0, n, i, 255) == 0 for i in range(n))
    for stage in range(0, 64, 8):
        offset = 0xf6000 + 64*k + stage
        radius, left, right = unpack_from('<HHH', p, offset)
        if not radius:
            continue
        assert radius in (48,64,80) and 0 <= left < right <= 8
        assert not word(addr+stage) & 768
        for i in range(left, right):
            for y in range(128-radius,128+radius):
                assert row(k, stage, 8, i, y) == 65535
        count += 1
assert count == 379
print(count, "rectangles opaques vérifiés, 256 zooms")
