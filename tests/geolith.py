"""Banc Geolith instrumenté. Un processus Linux neuf par ROM et par test."""
import ctypes as c
from pathlib import Path
import struct
import sys

aes=sys.argv[1]=='aes'
assert aes or sys.argv[1]=='mvs'
rom=Path(sys.argv[1]+'.neo')
cart=bytearray(rom.read_bytes())
bios=Path('aes.zip' if aes else 'neogeo.zip').read_bytes()
d=c.CDLL('./geo28.so')
d.boot.argtypes=[c.c_void_p,c.c_size_t,c.c_char_p,c.c_size_t,c.c_int]
for name in ['step','workram']:getattr(d,name).restype=c.c_void_p
d.set_region25(0)
if d.boot((c.c_uint8*len(cart)).from_buffer(cart),len(cart),bios,len(bios),int(not aes))!=1:
 raise RuntimeError("Échec du chargement")
d.board(0)
d.geo_lspc_set_palette(0)
w=d.workram()+528

def state():
 return struct.unpack('>144H',c.string_at(w,288))

def run(n=6,k=0,j=0):
 for _ in range(n):d.step(k,j)
 return state()

def tap(key):
 run(6,key)
 run(13)

# Sur le BIOS de référence du banc, le commutateur 1 ouvre le mode réglage.
# Piloter le menu avec les boutons, sans modifier la ROM ou sa RAM.
level=int(sys.argv[2]) if len(sys.argv)>2 else 2
assert 0<=level<=3
if not aes and len(sys.argv)>2:
 dip=254
 callback=c.CFUNCTYPE(c.c_uint8)(lambda:dip)
 d.geo_input_sys_set_callback(3,callback)
 run(360)
 for key in (2,2,16,2,16):tap(key)
 if '--options' in sys.argv:
  tap(16);tap(16)   # 5 vies
 tap(2)
 for _ in range((level-2)%4):tap(16)
 if '--options' in sys.argv:
  tap(2);tap(16)    # son de démo coupé
 tap(64);tap(64)
 dip=255
 for key in (2,2,2,2,16):tap(key)

for f in range(900):
 j=0 if aes else 2 if f%139<5 and f<640 else 1 if 410<f<650 and f%109<5 else 0
 if run(1,0,j)[0]==0x1717:break
else:raise RuntimeError('Amorçage')
assert state()[39]==6
if not aes:
 q=state()
 assert (q[54],q[55],q[102])==((5,level,1) if '--options' in sys.argv else (3,level,0)),(q[54],q[55],q[102])
