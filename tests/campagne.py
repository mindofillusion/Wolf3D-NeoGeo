"""Parcours sans injection. P49 AES ou MVS très facile, manette pad44.bin."""
from geolith import aes,run,state,d,w,c,sys,rom,level
from pathlib import Path
import json,zlib,hashlib,struct
from collections import Counter,deque

if not aes:assert level==0, 'Utiliser campagne.py mvs 0 pour ce parcours historique'
pad=Path('pad44.bin').read_bytes()
if aes:
 run(6,k=16);run()
 for _ in range(2):run(5,k=1);run()
 assert state()[39]==12 and state()[55]==0
hist=[]
last=-1
prev=None
dates=Counter()
window=deque(maxlen=59)
low=59
changes=intervals=0
last_change=None
with Path(sys.argv[1]+'.bin').open('wb') as trace:
 for i,(k,j) in enumerate(struct.iter_unpack('BB',pad)):
  addr=d.step(k,j)+16*320*4
  q=state()
  if last!=q[39]:
   hist.append([i,q[39],q[5]+1,q[10]])
   last=q[39]
  page=c.string_at(w+496,2)
  crc=zlib.crc32(c.string_at(addr,320*224*4))
  trace.write(struct.pack('>I2s11H',crc,page,*q[2:11],*q[38:40]))
  if not last and prev and prev[0]==q[5]:
   changed=page!=prev[1]
   intervals+=1
   changes+=changed
   window.append(changed)
   if len(window)==59:low=min(low,sum(window))
   if changed:
    if last_change is not None:dates[i-last_change]+=1
    last_change=i
  else:
   window.clear()
   last_change=None
  prev=None if last else (q[5],page)
info=dict(sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),balayages=len(pad)//2,transitions=hist,
          presentations_s=round(59.185*changes/intervals,3),minimum_59=low,intervalles=dict(dates),erreurs=d.errors25())
print(hist[-1],info['presentations_s'],low,dates,info['erreurs'])
assert hist[-1]==[66263,9,9,3030] and not info['erreurs']
Path(sys.argv[1]+'-campagne.json').write_text(json.dumps(info,indent=2)+'\n')
