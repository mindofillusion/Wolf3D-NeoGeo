"""Tables P49. Le programme P est déjà en ordre .neo, comme les données C."""
from struct import pack_into, unpack_from


def prepare(p, c):
    def word(at):
        return unpack_from('<H', p, at)[0]


    for level in range(10):
        start = 0x100000 + 0xc000 * level
        for cell in range(start, start + 32768, 8):
            p[cell + 7] = 128 if any(p[cell:cell + 4]) else 0

    # Marges pour les essais latéraux à +/- 26, sans écrêtage dans la boucle.
    for x in range(-192, 512):
        pack_into('<H', p, 0x4b400 + 2*x, min(319, max(0, x)) // 5 * 8)

    # Une seule bande présentant un trou est exclue du rectangle.
    # Les 16 colonnes sont testées avant réduction matérielle en X.
    def full(at, y):
        tile = word(at + 2*(y >> 4)) | ((word(0x15202+4*k)&0x70)<<12)
        row = 128*tile + 4*(y & 15)
        for i in (row, row + 64):
            if (c[i] | c[i+1] | c[i+2] | c[i+3]) != 255:
                return False
        return True

    for k in range(1, 201):
        if word(0x15200 + 4*k) or word(0x15202 + 4*k) & 0x8f:
            continue
        for stage in range(0, 64, 8):
            offset = 64*k + stage
            data = 0x7c000 + offset
            bands = word(data + 6)
            if not bands or word(data) & 768:
                continue
            at = (word(0x15c00+4*k)<<16 | word(0x15c02+4*k)) + 2*bands
            if at >= 0x200000: at -= 0x100000
            best = (0, 0, 0, 0)
            for radius in (48, 64, 80):
                start = 0
                for i in range(8):
                    if not all(full(at + i*32, y) for y in range(128-radius, 128+radius)):
                        start = i+1
                    else:
                        best = max(best, ((i+1-start)*(radius-20), radius, start, i+1))
            _, radius, left, right = best
            pack_into('<HHH', p, 0xf6000 + offset, radius, left, right)


    for level in range(10):
        start = 0x100000 + 0xc000*level
        zones = [p[start+0xa000+(i^1)] for i in range(4096)]
        best = {}
        # Rectangle convexe maximal par zone. Les deux sens de chaque
        # arête intérieure doivent être ouverts, même aux coins.
        for cell, zone in enumerate(zones):
            if not zone:
                continue
            x, y = cell % 64, cell // 64
            end = 64
            for row in range(y, 64):
                for i in range(x, end):
                    j = 64*row+i
                    a = start+8*j
                    if (zones[j] != zone or
                        (i > x and (p[a-8] or p[a+2])) or
                        (row > y and (p[a-512+1] or p[a+3]))):
                        end = i
                        break
                if end == x:
                    break
                if end-x+row-y <= 63:
                    rect = ((end-x)*(row+1-y), x, end, y, row+1)
                    best[zone] = max(best.get(zone, (0,)), rect)
        for zone, (_, x, end, y, bottom) in best.items():
            pos = 0xfa000 + 512*level + 4*zone
            p[pos:pos+4] = bytes((end, x, bottom, y))
