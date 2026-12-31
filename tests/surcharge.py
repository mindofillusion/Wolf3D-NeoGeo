"""Scène de surcharge artificielle P49. BIOS en difficulté maximale."""
from geolith import state, c, w, d, run as go, level, aes
import struct,sys,json
from pathlib import Path
assert not aes and level==3 and sys.argv[4:] in ([],["--masques"],["--couper"],["--pixels"]) and len(sys.argv)>=4
seed=int(sys.argv[3])
from salle import read, setram, write, center, sw, j, space, r
saved=c.string_at(w-528+0xc200,109*32)
count=32
assert len(space(j))>=count
sw(35,seed);sw(2,*center(j),0);sw(6,100,99);sw(44,0);sw(60,3,3);sw(70,0)
setram(0xc200,saved);setram(0xb200,bytes(4096))
for i,v in enumerate(space(j)[:count]):
 write(0xc200+32*i,*center(v),4,3,100,0,0,2,v,0,0,0,0,r[v],0,0)
 setram(0xb200+v,bytes([1]))
for i in range(count,109):
 a=0xc200+32*i
 if read(a+26,1)[0]==r[j]:write(a+8,0)
 else:setram(0xb200+read(a+16,1)[0],bytes([1]))
pixels = [] if "--pixels" in sys.argv else None
audit=__import__("masquage").start("--couper" in sys.argv) if len(sys.argv)>4 and pixels is None else None
pages=[]
for i in range(240):
 sw(6,999)
 addr=d.step((16 if i>=40 else 0)|(4 if (i+6)%24<12 else 8),0)
 q=state()
 assert q[39]==0 and q[36]==3
 pages.append(read(1024,1)[0])
 if pixels is not None:
  import zlib
  frame=bytearray(c.string_at(addr+16*320*4,320*224*4))
  crc=zlib.crc32(frame)
  # Enveloppe de contrôle de l’arme FIX, marge verticale comprise.
  for y in range(48,184):
   start=(320*y+96)*4
   frame[start:start+512]=bytes(512)
  outside=zlib.crc32(frame)
  # Les trois chiffres de santé occupent les colonnes FIX 21 à 23.
  # Conserver aussi le CRC hors arme seul pour tracer les écarts du HUD.
  for y in range(192,208):
   start=(320*y+168)*4
   frame[start:start+96]=bytes(96)
  pixels.append([crc,outside,zlib.crc32(frame)])
 if audit:audit[0](i,pages[-1],addr)
assert not d.errors25() and not d.overflow25()
if audit:audit[1](seed,pages)
print(json.dumps([seed,pages] if pixels is None else [seed,pages,pixels],separators=(',',':')))
