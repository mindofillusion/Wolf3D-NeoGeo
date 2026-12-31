"""Scène de contrôle en difficulté maximale. Import après initialisation de Geolith."""
from geolith import c, w, run as go, state
import struct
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
