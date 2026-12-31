"""Rejeu P48 par la manette uniquement. Les commandes sont dans l’archive des mesures."""
from geolith import aes,level,d,rom,w,state,c
from pathlib import Path
import zlib,struct,hashlib
assert not aes and level in (2,3)
name='mvs'+str(level)
pad=Path(name+'-pad.bin').read_bytes()
print(name,hashlib.sha256(rom.read_bytes()).hexdigest(),len(pad)//2,flush=True)
last=-1
with Path(name+'.trace').open('wb') as out:
 for i,(k,j) in enumerate(struct.iter_unpack('BB',pad)):
  addr=d.step(k,j)+16*320*4
  q=state()
  assert q[0]==0x1717 and q[55]==level and q[36]==level
  if q[39]!=last:
   print(i,q[5]+1,q[39],q[10]*10,q[34],flush=True)
   last=q[39]
  actors=struct.iter_unpack('>16H',c.string_at(w+0xc200-528,32*q[34]))
  active=sum(m[4]>0 and m[3]>=2 for m in actors)
  # Page SCB, pixels visibles, carte, mode, simulation, score, vie, reprises, acteurs.
  out.write(c.string_at(w+496,2)+struct.pack('>I9H',zlib.crc32(c.string_at(addr,320*224*4)),
            q[5]+1,q[39],q[18],q[10],q[38],q[43],q[34],active,q[62]))
print('fin',i,q[39],q[10]*10,d.errors25(),d.overflow25())
assert q[39]==9 and q[68] and not d.errors25() and not d.overflow25()
