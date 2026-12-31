"""Une patrouille par processus. Lire les tuiles publiées dans la VRAM."""
from geolith import *
import os
assert not aes and level==3
from pathlib import Path
# Reprendre la même salle ouverte que le test à 32 ennemis.
from salle import center, sw, setram, write, read, j, r
d.vram.restype=c.c_void_p
v=(c.c_uint16*0x8600).from_address(d.vram())
dog='DOG' in os.environ
kind=int(os.getenv("KIND","0")) if not dog else 1
face=int(os.getenv("DIR","0"))
sw(2,*center(j),0);sw(6,100,99);sw(34,1);sw(44,280);sw(60,1,1);sw(70,0)
setram(0xb200,bytes(4096))
cell=j+(1 if dog else 3)
write(0xc200,*center(cell),face,0 if dog else 1,1 if dog else 25,0,0,kind,cell,0,0,0,0,r[cell],0,0)
setram(0xb200+cell,bytes([1]))
from collections import defaultdict
pics=defaultdict(set)
seen=set()
romdata=Path("mvs.neo").read_bytes()
def h(a):return struct.unpack_from("<H",romdata,4096+a)[0]
for k in range(50,179):
 a=0x15c00+4*k
 base=h(a)*65536+h(a+2)
 if base>=0x200000:base-=0x100000
 for off,n in [(2,2),(4,4),(6,8),(14,8)]:
  pos=h(0x7c000+k*64+off)
  if not pos:continue
  for x in range(n):
   z=tuple(h(base+pos*2+32*x+i*2)for i in range(16))
   pics[z,h(0x15202+k*4)].add(k)
for i in range(88):
 d.step(16 if 10<=i<15 and dog else 0,0)
 a=read(0xc200,16)
 base=256 if read(1024,1)[0] else 192
 hits=set()
 for b in range(base+32,base+64):
  if v[0x8200+b]==0:continue
  keys=pics[tuple(v[b*64:b*64+32:2]),v[b*64+1]]
  if len(keys)==1:hits.update(keys)
 if i>=4:
  seen.update(hits)
  if not dog:
   assert a[3] == 1
   assert a[2] == face
assert d.overflow25()==0 and d.errors25()==0
if dog:
 assert read(0xc208,1)[0]==0 and {131,132,133} <= seen
else:
 base = (58 if kind==0 else 146) + ((4-face)&7)
 assert seen == {base+8*x for x in range(4)}, (kind,face,seen)
 assert read(0xc200,2) != center(cell)
print(kind,face,sorted(seen))
