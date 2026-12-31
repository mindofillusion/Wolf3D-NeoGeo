"""Scène de surcharge artificielle P48. BIOS en difficulté maximale."""
from geolith import state, c, w, d, run as go, level, aes
import struct,sys,json
from pathlib import Path
assert not aes and level==3 and sys.argv[4:] in ([],["--masques"],["--couper"],["--pixels"]) and len(sys.argv)>=4
seed=int(sys.argv[3])
def read(a,n):
 return struct.unpack('>'+str(n)+'H',c.string_at(w-528+a,n*2))
def setram(a,b):
 c.memmove(w-528+a,b,len(b))
def write(a,*b):
 setram(a,struct.pack('>'+str(len(b))+'H',*b))
def center(j):return (j%64*256+128,j//64*256+128)
def sw(n,*v):write(528+2*n,*v)
def enter():
 go(10);go(6,16);go(18)
 sw(39,8);sw(67,4);go(10);go(9,16);q=go(30)
 assert q[34]==109 and q[5]==4
enter()
g=c.string_at(w-528+0x2000,32768);r=c.string_at(w-528+0xd200,4096)
# Plus grand éventail libre de la carte 5, sans supprimer ni obstacle ni porte.
fan=sorted([(i,j)for i in range(1,10)for j in range(-(i*2//3),i*2//3+1)],key=lambda p:p[0]*p[0]+p[1]*p[1])
def space(j):
 free=[]
 for x,y in fan:
  v=j+x+64*y
  if 0<=v<4096 and r[v]==r[j] and g[8*v+4]==0 and g[8*v+7]==0:
   if all(r[j+t+64*round(y*t/x)]==r[j] for t in range(1,x+1)):free.append(v)
 return free
_,j=max((len(space(j)),j) for j in range(4096) if r[j] and not g[8*j+4] and j%64<54)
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
  pixels.append([crc,zlib.crc32(frame)])
 if audit:audit[0](i,pages[-1],addr)
assert not d.errors25() and not d.overflow25()
if audit:audit[1](seed,pages)
print(json.dumps([seed,pages] if pixels is None else [seed,pages,pixels],separators=(',',':')))
