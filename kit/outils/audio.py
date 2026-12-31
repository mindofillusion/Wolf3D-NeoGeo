"""Conversion locale des événements et échantillons de la source WL1 fournie.
Pas de données musicales dans le kit. Le Z80 ne lit aucune piste externe."""
import struct,zipfile
from wlart import u16,u32

from ir68_audio import encode_pcm
from fm2610 import fm,arrange
import json

def adlib_effect(head, data, effect):
 # Le bloc des bruitages AdLib suit les 87 sons du haut-parleur PC.
 # Canal 0, opérateurs 0 et 3. Le pilote DOS force la connexion à zéro.
 import pyopl
 index=87+effect
 start,end=u32(head,4*index),u32(head,4*(index+1))
 size=u32(data,start)
 if not size or start+23+size>end or end>len(data):raise ValueError(('Effet AdLib',effect))
 patch=data[start+6:start+22]
 block=32|((data[start+22]&7)<<2)
 rate=49716
 chip=pyopl.opl(rate,2,1)
 chip.writeReg(1,32)
 for i,base in enumerate((32,64,96,128,224)):
  chip.writeReg(base,patch[2*i])
  chip.writeReg(base+3,patch[2*i+1])
 chip.writeReg(192,0)
 raw=[]
 for tick,value in enumerate(data[start+23:start+23+size],1):
  if value:chip.writeReg(160,value)
  chip.writeReg(176,block if value else 0)
  n=round(tick*rate/140)-len(raw)
  buf=bytearray(2*n)
  chip.getSamples(buf)
  raw.extend(struct.unpack('<%dh'%n,buf))
 chip.writeReg(176,0)
 # Rééchantillonner à la fréquence du convertisseur ADPCM-A existant.
 peak=max(map(abs,raw))
 if not peak:raise ValueError(('Effet AdLib silencieux',effect))
 pcm=bytearray()
 for i in range(round(len(raw)*7042/rate)):
  lo=round(i*rate/7042)
  hi=min(len(raw),round((i+1)*rate/7042))
  pcm.append(128+round(96*sum(raw[lo:hi])/((hi-lo)*peak)))
 return pcm


def banks(source,r,driver):
 if len(driver)>0x700:raise ValueError("Taille du pilote")
 m=bytearray(driver.ljust(0x800,bytes(1)))
 v=bytearray()
 with zipfile.ZipFile(source) as z:
  head=z.read("AUDIOHED.WL1");data=z.read("AUDIOT.WL1")
 drums=bytearray()
 tracks={};report={}
 # 16 accueil, 17 bilan, 18 victoire, 19..28 étages, 29 scores, 30 aide.
 order=[7,16,24,3,11,9,12,3,11,9,12,2,0,23,14]
 names={0:'CORNER',2:'WARMARCH',3:'GETTHEM',7:'NAZI_NOR',9:'POW',11:'SEARCHN',12:'SUSPENSE',14:'WONDERIN',16:'ENDLEVEL',23:'ROSTER',24:'URAHERO'}
 for k in order:
  if k not in tracks:
   at=u32(head,4*(261+k));size=u16(data,at)
   if not size or size%4 or at+2+size>len(data):raise ValueError("Piste absente")
   if not data[at+2+size:].startswith(b'\x01\0'+names[k].encode()+b'\0'):raise ValueError('Index musical WL1 incorrect')
   tracks[k],report[k]=fm(data[at+2:at+2+size],drums,order=[2,4,3,5,1,6] if k==7 else None,modulator_db_steps={4:-7} if k==7 else None,percussion_patch=(14,6,0,240,247))
   report[k]['nom']=names[k]
 end=arrange(m,tracks,order)
 with open('fm.json','w') as f:json.dump(dict(taille=end,percussions=len(drums),pistes=report,commandes={16+i:names[k] for i,k in enumerate(order)}),f)
 table=u32(r.data,6+4*(r.total-1))
 cache={}
 for i,k in enumerate([0,1,2,3,4,5,6,7,8,11,12,16,20,9,22,-9,-23,-6,15,10,21,14,30,-12,-31,-30,-38,-35,-33]):
  if k not in cache:
   if k<0:
    at=u32(head,-4*k)
    size=struct.unpack_from('<I',data,at)[0]
    tones=data[at+6:at+6+size]
    pcm=bytearray();phase=0
    for j,d in enumerate(tones):
     for _ in range(round((j+1)*7042/140)-round(j*7042/140)):
      if d:phase=(phase+1193182/(60*d*7042))%1
      pcm.append(128 if not d else 152 if phase<0.5 else 104)
    if not pcm:raise ValueError(('Effet vide',k))
    block=encode_pcm(pcm);lo=len(v)//256;v.extend(block)
    struct.pack_into('<HH',m,0x740+4*i,lo,len(v)//256-1)
    continue
   page,size=struct.unpack_from('<HH',r.data,table+4*k)
   # Les entrées VSWAP 16 et 30 sont réservées mais non livrées en WL1.
   # Un offset nul pointe dans le répertoire du fichier, jamais dans du PCM.
   if r.sound+page>=r.total-1 or not size:raise ValueError(('Index PCM',k))
   if not u32(r.data,6+4*(r.sound+page)):
    fallback={16:10,30:40}
    if k not in fallback:raise ValueError(('Page PCM absente',k))
    pcm=adlib_effect(head,data,fallback[k])
    size=len(pcm)
   else:pcm=bytearray()
   while len(pcm)<size:
    j=r.sound+page
    if j>=r.total-1:raise ValueError("Page PCM")
    start=u32(r.data,6+4*j);length=u16(r.data,6+4*r.total+2*j)
    if not start or not length or start+length>len(r.data):raise ValueError(('Page PCM invalide',k,j))
    pcm.extend(r.data[start:start+length]);page+=1
   block=encode_pcm(pcm[:size]);lo=len(v)//256;v.extend(block)
   cache[k]=(lo,len(v)//256-1)
  struct.pack_into('<HH',m,0x740+4*i,*cache[k])
 if len(v)>524288 or len(drums)>524288:raise ValueError("Taille V")
 v=v.ljust(524288,bytes(1));v.extend(drums)
 print('Sons',len(v),'Z80',len(m),'pistes',len(tracks))
 return m.ljust(131072,bytes(1)),v.ljust(1048576,bytes(1))
