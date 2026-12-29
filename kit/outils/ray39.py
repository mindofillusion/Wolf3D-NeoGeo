"""Paramètres arithmétiques indépendants du niveau. P1 est encore en big-endian."""
from struct import iter_unpack,pack

BASE = 0x182800
PRODUCT = 0x1a7000
def fill(p):
    def write(at, data, end):
        if at+len(data)>end or any(p[at:at+len(data)]):
            raise ValueError(f'P39 zone P occupée à {at:x}')
        p[at:at+len(data)]=data
    table = bytearray()
    for i,(dx,dy,sx,sy) in enumerate(iter_unpack('>hhHH',p[0x20000:0x40000])):
        quadrant = 2*(dx<0)+(dy<0)
        assert min(sx,sy)>=200 and min(sx,sy)<520
        kind = 3 if dx==0 else 4 if dy==0 else 1 if sx>=520 else 2 if sy>=520 else 0
        tilt = p[0x1c000+i]
        table += pack('>3H',4*(quadrant*5+kind),(tilt&15)<<11,(tilt>>4)<<11)
    write(BASE,table,0x1a0000)
    write(PRODUCT,b''.join(pack('>H',v*step>>8) for v in range(257) for step in range(200,520)),0x1d0000)
